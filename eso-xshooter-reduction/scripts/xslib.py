#!/usr/bin/env python3
"""
xslib.py — shared helpers for the X-Shooter nodding-mode pipeline scripts.

Every script in this suite imports this module. It provides:
  - pipeline environment setup (esorex on PATH, LD_LIBRARY_PATH, CPL_PLUGINS)
  - header reading / frame classification (ESO X-Shooter keyword conventions)
  - frame selection by arm / DPR.TYPE / template / binning / exptime / lamp
  - SOF writing and esorex execution (each recipe in its OWN clean workdir —
    this is required: esorex temp files from one arm clobber another otherwise)

Directory convention for a reduction workdir:
  raw/               untouched ESO frames (science, std, calib)
  red/               all pipeline products
    calib/<ARM>/     master calibrations
    response/<ARM>/  response curves (from the flux standard)
    science/<ARM>/   flux-calibrated target spectra
    telluric/<ARM>/  molecfit telluric correction
    sofs/            generated SOF files
    logs/            esorex logs
  results/           final deliverables (report PDF, plots, README)
"""
import glob
import os
import shutil
import subprocess
import sys
from collections import defaultdict

# ---------------------------------------------------------------- paths ----
ESO = os.environ.get("ESO_ROOT", "/home/shangguan/Works/hermes/eso")
PIPELINE = os.path.join(ESO, "pipeline", "install")
STATIC_XSHOO = os.path.join(PIPELINE, "share", "esopipes", "datastatic", "xshoo-3.8.3")
VENV_PYTHON = os.path.join(ESO, "venv", "bin", "python")

# astropy comes from the eso venv
_VENVP = os.path.join(ESO, "venv", "lib", "python3.11", "site-packages")
if _VENVP not in sys.path:
    sys.path.insert(0, _VENVP)

ARMS = ("UVB", "VIS", "NIR")

# static calib files per arm (from the installed pipeline)
STATIC_FILES = {
    arm: {
        "spec_format": f"{STATIC_XSHOO}/SPECTRAL_FORMAT_TAB_{arm}.fits",
        "mod_cfg_tab": f"{STATIC_XSHOO}/XS_GMCT_110710A_{arm}.fits",
        "star_cat": f"{STATIC_XSHOO}/xsh_star_catalog_{arm.lower()}.fits",
        "resp_fit_cat": f"{STATIC_XSHOO}/xsh_response_fit_waves_cat_{arm.lower()}.fits",
        "atmos_ext": f"{STATIC_XSHOO}/xsh_paranal_extinct_model_{arm.lower()}.fits",
    } for arm in ARMS
}
# arc line lists (wavelength references for the physical model)
ARC_LISTS = {
    "UVB": f"{STATIC_XSHOO}/ThAr_uvb_2012PBR.fits",
    "VIS": f"{STATIC_XSHOO}/ThAr_vis_custom.fits",
    "NIR": f"{STATIC_XSHOO}/penray_nir_custom_air_ext_2012PBR.fits",
}
# NIR also needs the OH sky model
SKY_MAP_NIR = f"{STATIC_XSHOO}/SKY_MAP_NIR_0.9.fits"


def static_bp_map(arm, binx=1, biny=1):
    """Bad-pixel map matching the detector binning (CRITICAL: a wrong-size
    map kills the recipe with 'qual image ... must have same size')."""
    if arm == "NIR":
        return f"{STATIC_XSHOO}/BP_MAP_RP_NIR.fits"
    return f"{STATIC_XSHOO}/BP_MAP_RP_{arm}_{binx}x{biny}.fits"


# ------------------------------------------------------------ environment --
def pipeline_env(extra=None):
    """Return the environment dict needed to run esorex with our source build."""
    env = dict(os.environ)
    env["PATH"] = f"{PIPELINE}/bin:" + env.get("PATH", "")
    env["LD_LIBRARY_PATH"] = f"{PIPELINE}/lib" + (
        ":" + env["LD_LIBRARY_PATH"] if env.get("LD_LIBRARY_PATH") else "")
    env["CPL_PLUGINS"] = f"{PIPELINE}/lib/esopipes-plugins"
    if extra:
        env.update(extra)
    return env


# ----------------------------------------------------------------- FITS ----
def read_header_frame(path, naxis_check=True):
    """Read classification keywords from a FITS primary header.

    Astropy exposes HIERARCH keys WITHOUT the 'HIERARCH' prefix
    (e.g. hdr['ESO SEQ ARM']).
    """
    from astropy.io import fits
    with fits.open(path, memmap=True) as h:
        hdr = h[0].header
        shape = h[0].shape
    f = {"path": os.path.abspath(path), "name": os.path.basename(path),
         "shape": shape}
    for key, hkey in (("arm", "ESO SEQ ARM"), ("typ", "ESO DPR TYPE"),
                      ("tech", "ESO DPR TECH"), ("tpl", "ESO TPL ID"),
                      ("obj", "OBJECT"), ("obsname", "ESO OBS NAME"),
                      ("tgtname", "ESO OBS TARG NAME"),
                      ("binx", "ESO DET WIN1 BINX"), ("biny", "ESO DET WIN1 BINY")):
        v = hdr.get(hkey)
        f[key] = str(v).strip() if v is not None else ""
    for key, hkey in (("exptime", "EXPTIME"), ("dit", "ESO DET DIT")):
        try:
            f[key] = float(hdr.get(hkey, -1))
        except (TypeError, ValueError):
            f[key] = -1.0
    # NIR flat-field lamp state: True = lamp ON; absent = OFF
    lamp6 = hdr.get("ESO INS LAMP6 ST")
    f["lamp6_on"] = lamp6 is True or str(lamp6).strip().upper() in ("T", "TRUE")
    # NIR filter mode (grating/filter wheel position) — determines band range
    opti5 = hdr.get("ESO INS OPTI5 NAME")
    f["opti5"] = str(opti5).strip() if opti5 is not None else ""
    return f


def scan_frames(directory, subdirs=()):
    """Scan directories for .fits files; return list of frame dicts."""
    frames = []
    dirs = [directory] + [os.path.join(directory, d) for d in subdirs]
    for d in dirs:
        if not os.path.isdir(d):
            continue
        for fn in sorted(os.listdir(d)):
            if fn.endswith(".fits"):
                frames.append(read_header_frame(os.path.join(d, fn)))
    return frames


class FrameSet:
    """Selectable collection of frames."""

    def __init__(self, frames):
        self.frames = frames

    def select(self, arm=None, typ=None, tech_sub=None, tpl_sub="slt",
               binx=None, biny=None, exp=None, lamp6=None, obj=None, min_n=0):
        """Filter frames by header properties. tpl_sub=None disables the
        template filter (needed for biases/darks: template = gen_cal_...)."""
        out = []
        for f in self.frames:
            if arm and f["arm"] != arm:
                continue
            if typ and f["typ"] != typ:
                continue
            if tech_sub and tech_sub not in f["tech"]:
                continue
            if tpl_sub and tpl_sub not in f["tpl"]:
                continue
            if binx and str(f["binx"]) != str(binx):
                continue
            if biny and str(f["biny"]) != str(biny):
                continue
            if exp is not None and abs(f["exptime"] - exp) > 0.01:
                continue
            if lamp6 is not None and f["lamp6_on"] != lamp6:
                continue
            if obj is not None and f["tgtname"] != obj and f["obj"] != obj:
                continue
            out.append(f)
        if min_n and len(out) < min_n:
            raise RuntimeError(
                f"need >= {min_n} frames for arm={arm} typ={typ} exp={exp}, "
                f"found {len(out)}. Download more calibrations (step 01/02).")
        return out

    def cluster_by_exp(self, frames):
        """Keep only the largest exposure-time group (rejects stray frames)."""
        groups = defaultdict(list)
        for f in frames:
            groups[round(f["exptime"], 2)].append(f)
        return max(groups.values(), key=len) if groups else []

    @staticmethod
    def pair_on_off(frames):
        """Pair NIR ON/OFF frames by time order (odd=ON, even=OFF)."""
        s = sorted(frames, key=lambda f: f["name"])
        return s[0::2], s[1::2]


# ------------------------------------------------------------------ SOF ----
def write_sof(path, entries):
    """entries: list of (file_path, TAG) tuples."""
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w") as fh:
        fh.write("\n".join(f"{p}\t{tag}" for p, tag in entries) + "\n")
    return path


# ---------------------------------------------------------------- esorex ---
def run_esorex(recipe, sof, workdir, logdir, params=(), env_extra=None,
               timeout=3600, clean=True):
    """Run one esorex recipe in a CLEAN working directory (mandatory:
    esorex temp products from a previous run/arm would be picked up
    otherwise). The directory is emptied of files before each run.
    Set clean=False for multi-stage chains sharing one workdir (e.g.
    the three molecfit recipes), where earlier stages' products are
    inputs of later stages.
    Returns (ok, logfile)."""
    os.makedirs(workdir, exist_ok=True)
    os.makedirs(logdir, exist_ok=True)
    if clean:
        # TRUE clean: remove leftover files (e.g. cut_nir_HJ_* tables
        # written into cwd by a previous failed run; CPL_IO_EXTEND would
        # corrupt them). Never remove the SOF itself — callers may write
        # it into the workdir.
        sof_abs = os.path.abspath(sof)
        for p in glob.glob(os.path.join(workdir, "*")):
            if os.path.abspath(p) == sof_abs:
                continue
            if os.path.isdir(p) and not os.path.islink(p):
                shutil.rmtree(p)
            else:
                os.remove(p)
    # NOTE: recipe parameters must come AFTER the recipe name
    # (esorex global options precede it).
    cmd = ["esorex", recipe]
    for p in params:
        cmd.append(p)
    cmd.append(os.path.abspath(sof))
    log = os.path.join(logdir, f"{recipe}.log")
    env = pipeline_env(env_extra)
    with open(log, "w") as lf:
        proc = subprocess.run(cmd, cwd=workdir, env=env, stdout=lf,
                              stderr=subprocess.STDOUT, timeout=timeout)
    ok = proc.returncode == 0 and os.path.exists(os.path.join(workdir, "esorex.log"))
    if not ok:
        # surface the actual CPL error for quick debugging
        tail = subprocess.run(["tail", "-n", "25", log], capture_output=True,
                              text=True).stdout
        print(f"[FAIL] {recipe} (exit {proc.returncode}); last lines:\n{tail}",
              file=sys.stderr)
    return ok, log


def find_product(workdir, prefix, ext=".fits"):
    """Locate a recipe product in the workdir by filename prefix."""
    for fn in os.listdir(workdir):
        if fn.startswith(prefix) and fn.endswith(ext):
            return os.path.join(workdir, fn)
    return None


def move_products(workdir, dest, prefixes=(), patterns=()):
    """Copy recipe products (by prefix list) into dest; returns copied paths."""
    import shutil
    os.makedirs(dest, exist_ok=True)
    moved = []
    for fn in os.listdir(workdir):
        if not fn.endswith(".fits"):
            continue
        if prefixes and not any(fn.startswith(p) for p in prefixes):
            continue
        if patterns and not any(pat in fn for pat in patterns):
            continue
        tgt = os.path.join(dest, fn)
        shutil.copy2(os.path.join(workdir, fn), tgt)
        moved.append(tgt)
    return moved


# --------------------------------------------------------------- layout ----
def science_binning(d):
    """Detector binning (BINX,BINY) of the UVB/VIS science frames.
    Returns (binx, biny) strings; defaults to ('1','1')."""
    for f in scan_frames(d["raw_science"]):
        if f["typ"] == "OBJECT" and "NODDING" in f["tech"] \
                and f["arm"] in ("UVB", "VIS") and f["binx"]:
            return f["binx"], f["biny"]
    return "1", "1"


def layout(workdir):
    """Standard directory layout for a reduction workdir."""
    d = {
        "root": workdir,
        "raw": os.path.join(workdir, "raw"),
        "raw_science": os.path.join(workdir, "raw", "science"),
        "raw_std": os.path.join(workdir, "raw", "std"),
        "raw_calib": os.path.join(workdir, "raw", "calib"),
        "red": os.path.join(workdir, "red"),
        "sofs": os.path.join(workdir, "red", "sofs"),
        "logs": os.path.join(workdir, "red", "logs"),
        "work": os.path.join(workdir, "red", "work"),
        "calib": os.path.join(workdir, "red", "calib"),
        "response": os.path.join(workdir, "red", "response"),
        "science": os.path.join(workdir, "red", "science"),
        "telluric": os.path.join(workdir, "red", "telluric"),
        "results": os.path.join(workdir, "results"),
    }
    for p in d.values():
        os.makedirs(p, exist_ok=True)
    return d
