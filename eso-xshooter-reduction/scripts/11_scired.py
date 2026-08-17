#!/usr/bin/env python3
"""
11_scired.py — science target reduction (recipe xsh_scired_slit_nod).

Reduces the target's nod frames per arm into flux-calibrated 1D spectra.

SOF contents per arm:
  OBJECT_SLIT_NOD_<arm>   : science frames from raw/science/
  SPECTRAL_FORMAT_TAB, ATMOS_EXT (static); SKY_MAP_NIR (NIR only)
  XSH_MOD_CFG_OPT_2D, DISP_TAB, MASTER_FLAT_SLIT, ORDER_TAB_EDGES_SLIT
  MASTER_BIAS (UVB/VIS) / MASTER_DARK_NIR@sciDIT (NIR)
  RESPONSE_MERGE1D_SLIT_<arm> (from step 10)

Products: red/science/<ARM>/SCI_SLIT_FLUX_MERGE1D_<ARM>.fits (flux-calibrated)
          SCI_SLIT_MERGE1D_<ARM>.fits (pre-flux-cal), SCI_SLIT_ST_* 2D, etc.

Usage: python3 11_scired.py --workdir /path/to/work [--arms UVB VIS NIR]
"""
import argparse
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import xslib  # noqa: E402


def sci_dit(d, arm):
    for f in xslib.scan_frames(d["raw_science"]):
        if f["arm"] == arm and f["typ"] == "OBJECT" and "NODDING" in f["tech"]:
            return int(f["dit"])
    return None


def run_arm(d, arm):
    S = xslib.STATIC_FILES[arm]
    cal = os.path.join(d["calib"], arm)
    frames = xslib.FrameSet(xslib.scan_frames(d["raw_science"]))
    nods = frames.select(arm=arm, typ="OBJECT", tech_sub="NODDING",
                         tpl_sub=None, min_n=2)
    binx, biny = xslib.science_binning(d)

    def need(subdir, name):
        p = os.path.join(d[subdir] if subdir in d else cal, arm, name) \
            if subdir in d else os.path.join(cal, name)
        if not os.path.exists(p):
            sys.exit(f"{arm}: {name} missing")
        return p

    entries = [(f["path"], f"OBJECT_SLIT_NOD_{arm}") for f in nods]
    entries += [
        (S["spec_format"], f"SPECTRAL_FORMAT_TAB_{arm}"),
        (S["atmos_ext"], f"ATMOS_EXT_{arm}"),
    ]
    if arm == "NIR":
        entries.append((xslib.SKY_MAP_NIR, "SKY_MAP_NIR"))
    entries += [
        (os.path.join(cal, f"XSH_MOD_CFG_OPT_2D_{arm}.fits"),
         f"XSH_MOD_CFG_OPT_2D_{arm}"),
        (os.path.join(cal, f"DISP_TAB_{arm}.fits"), f"DISP_TAB_{arm}"),
        (os.path.join(cal, f"MASTER_FLAT_SLIT_{arm}.fits"),
         f"MASTER_FLAT_SLIT_{arm}"),
        (os.path.join(cal, f"ORDER_TAB_EDGES_SLIT_{arm}.fits"),
         f"ORDER_TAB_EDGES_SLIT_{arm}"),
    ]
    if arm == "NIR":
        dit = sci_dit(d, arm)
        dark = os.path.join(cal, "MASTER_DARK_NIR.fits")
        if not os.path.exists(dark):
            sys.exit(f"NIR: MASTER_DARK_NIR missing — run 04")
        entries.append((dark, "MASTER_DARK_NIR"))
    else:
        bias = os.path.join(cal, f"MASTER_BIAS_{arm}.fits")
        if (binx, biny) != ("1", "1"):
            bias = os.path.join(cal, f"MASTER_BIAS_{arm}_{binx}x{biny}.fits")
        entries.append((bias, f"MASTER_BIAS_{arm}"))
    resp = os.path.join(d["response"], arm, f"RESPONSE_MERGE1D_SLIT_{arm}.fits")
    if not os.path.exists(resp):
        sys.exit(f"{arm}: response curve missing — run 10_response.py first")
    entries.append((resp, f"RESPONSE_MERGE1D_SLIT_{arm}"))

    for e in entries:
        if not os.path.exists(e[0]):
            sys.exit(f"{arm}: SOF file missing: {e[0]}")

    sof = xslib.write_sof(
        os.path.join(d["sofs"], f"scired_{arm.lower()}.sof"), entries)
    wd = os.path.join(d["work"], f"scired_{arm.lower()}")
    ok, log = xslib.run_esorex("xsh_scired_slit_nod", sof, wd, d["logs"],
                               timeout=14400)
    if not ok:
        sys.exit(f"{arm}: xsh_scired_slit_nod failed — see {log}")
    prod = xslib.move_products(wd, os.path.join(d["science"], arm),
                               prefixes=["SCI_SLIT_"])
    flux = os.path.join(d["science"], arm, f"SCI_SLIT_FLUX_MERGE1D_{arm}.fits")
    if not os.path.exists(flux):
        sys.exit(f"{arm}: SCI_SLIT_FLUX_MERGE1D not produced")
    print(f"[{arm}] scired <- {len(nods)} science frames -> "
          f"{len(prod)} products (incl. flux-calibrated 1D)")


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--workdir", required=True)
    ap.add_argument("--arms", nargs="*", default=list(xslib.ARMS))
    args = ap.parse_args()
    d = xslib.layout(args.workdir)
    tgt = open(os.path.join(d["root"], "target.txt")).read().strip() \
        if os.path.exists(os.path.join(d["root"], "target.txt")) else "?"
    print(f"[target] {tgt}")
    for arm in args.arms:
        run_arm(d, arm)
    print("[done] science reduction (all arms)")


if __name__ == "__main__":
    main()
