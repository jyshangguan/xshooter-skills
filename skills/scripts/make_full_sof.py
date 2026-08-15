#!/usr/bin/env python3
from __future__ import annotations
from dataclasses import dataclass
from datetime import datetime
import os
from pathlib import Path
import re
from typing import Dict, List, Optional, Tuple

# ----------------------------
# Configuration paths
# ----------------------------
# Require environment variable for robust path handling
# Run step-00-setup-skills.md to configure these paths
static_calib_env = os.getenv("XSHOOTER_STATIC_CALIB_DIR")
if not static_calib_env:
    raise SystemExit(
        "ERROR: XSHOOTER_STATIC_CALIB_DIR environment variable not set.\n"
        "Please run Step 0 (step-00-setup-skills.md) to configure your X-Shooter installation paths.\n"
        "Run: python scripts/find_xshoo_paths.py"
    )
STATIC_CALIB_DIR = Path(static_calib_env)

# where your processed calibration products are (after renaming/copying)
# response curves are in red/response/ and used directly from there
PROC_CALIB_DIRS = [Path("red/response")]

ARMS = ("UVB", "VIS", "NIR")
_TS_RE = re.compile(r"(\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}\.\d+)")


def parse_table(path: Path) -> List[Dict[str, str]]:
    """Parse tab-separated file list, preserving spaces in target names."""
    lines = [ln for ln in path.read_text().splitlines() if ln.strip()]
    # Split by tab to preserve spaces in target names
    header = [h.strip() for h in lines[0].split("\t")]
    rows: List[Dict[str, str]] = []
    for ln in lines[1:]:
        parts = [p.strip() for p in ln.split("\t")]
        if len(parts) < len(header):
            parts += [""] * (len(header) - len(parts))
        elif len(parts) > len(header):
            parts = parts[:len(header)]  # Truncate if too many
        rows.append(dict(zip(header, parts)))
    return rows


def ts_from_filename(fname: str) -> Optional[datetime]:
    m = _TS_RE.search(Path(fname).name)
    if not m:
        return None
    return datetime.fromisoformat(m.group(1))


def night_from_filename(fname: str) -> str:
    t = ts_from_filename(fname)
    return t.date().isoformat() if t else "UNKNOWNDATE"


def is_nod_science(row: Dict[str, str]) -> bool:
    return (
        row.get("DPR.TYPE", "") == "OBJECT"
        and "ECHELLE,SLIT,NODDING" in row.get("DPR.TECH", "")
        and row.get("SEQ.ARM", "") in ARMS
    )


def science_exptime_key(row: Dict[str, str]) -> Optional[float]:
    """UVB/VIS use DET.WIN1.DIT1; NIR uses DET.DIT."""
    arm = row.get("SEQ.ARM", "")
    v = row.get("DET.DIT", "").strip() if arm == "NIR" else row.get("DET.WIN1.DIT1", "").strip()
    try:
        return float(v) if v else None
    except ValueError:
        return None


def calib_exptime_key(row: Dict[str, str]) -> Optional[float]:
    arm = row.get("SEQ.ARM", "").strip()
    v = row.get("DET.DIT", "").strip() if arm == "NIR" else row.get("DET.WIN1.DIT1", "").strip()
    try:
        return float(v) if v else None
    except ValueError:
        return None


def get_procatg(row: Dict[str, str]) -> str:
    """Get PRO.CATG from row, handling both PRO.CATG and HIERARCH ESO PRO CATG."""
    # Try hierarchical keyword first (for processed calibrations)
    catg = row.get("HIERARCH ESO PRO CATG", "").strip()
    if not catg:
        # Fall back to PRO.CATG (for raw files)
        catg = row.get("PRO.CATG", "").strip()
    return catg


def get_binning(filepath: str) -> Tuple[int, int]:
    """Extract binning from FITS header."""
    try:
        from astropy.io import fits
        with fits.open(filepath) as hdul:
            hdr = hdul[0].header
            binx = hdr.get('HIERARCH ESO DET WIN1 BINX', 1)
            biny = hdr.get('HIERARCH ESO DET WIN1 BINY', 1)
            return (int(binx), int(biny))
    except Exception:
        return (1, 1)  # Default to 1x1 if header reading fails


def get_science_binning(row: Dict[str, str]) -> Tuple[int, int]:
    """Extract binning from science frame row or file."""
    try:
        filepath = row.get("FILE", "")
        if not filepath:
            return (1, 1)
        # Try to get binning from DPR.TYPE first (for quick lookup)
        binx_str = row.get("HIERARCH ESO DET WIN1 BINX", "1")
        biny_str = row.get("HIERARCH ESO DET WIN1 BINY", "1")
        if binx_str and binx_str != "1":
            return (int(binx_str), int(biny_str))
        # If not in row, read from FITS header
        return get_binning(filepath)
    except Exception:
        return (1, 1)


def resolve_in_dirs(p: str, dirs: List[Path]) -> str:
    pp = Path(p)
    if pp.exists():
        return str(pp)
    base = pp.name
    for d in dirs:
        cand = d / base
        if cand.exists():
            return str(cand)
    return p


@dataclass
class CalibEntry:
    file: str
    pro_catg: str
    arm: str
    t: Optional[datetime]
    exptime: Optional[float]
    binx: int = 1
    biny: int = 1


def build_calib_entries(calib_rows: List[Dict[str, str]]) -> List[CalibEntry]:
    out: List[CalibEntry] = []
    for r in calib_rows:
        f = r.get("FILE", "").strip()
        catg = get_procatg(r)
        arm = r.get("SEQ.ARM", "").strip() or "*"
        if not f or not catg:
            continue
        f_res = resolve_in_dirs(f, [Path(".")] + PROC_CALIB_DIRS)
        binx, biny = get_binning(f_res)
        out.append(
            CalibEntry(
                file=f_res,
                pro_catg=catg,
                arm=arm,
                t=ts_from_filename(f_res),
                exptime=calib_exptime_key(r),
                binx=binx,
                biny=biny,
            )
        )
    return out


def choose_best_calib(
    entries: List[CalibEntry],
    pro_catg: str,
    arm: str,
    sci_time: datetime,
    sci_exptime: Optional[float],
    require_exptime_match: bool = False,
    exptime_tol: float = 1e-2,
    binx: int = 1,
    biny: int = 1,
) -> Optional[CalibEntry]:
    cands = [e for e in entries if e.pro_catg == pro_catg and (e.arm == arm or e.arm == "*")]
    # NOTE: Binning filter removed - X-Shooter pipeline handles resampling automatically
    # The pipeline can use calibrations with different binning than science frames
    if require_exptime_match and sci_exptime is not None:
        c2 = []
        for e in cands:
            if e.exptime is None:
                continue
            if abs(e.exptime - sci_exptime) <= exptime_tol:
                c2.append(e)
        cands = c2
    if not cands:
        return None

    def score(e: CalibEntry) -> Tuple[float, float]:
        if e.t is None:
            return (1e30, 0.0)
        dt = abs((e.t - sci_time).total_seconds())
        return (dt, -e.t.timestamp())

    return sorted(cands, key=score)[0]


# Static reference tables: always from STATIC_CALIB_DIR
STATIC_TABLES = {
    "UVB": {
        "SPECTRAL_FORMAT_TAB_UVB": "SPECTRAL_FORMAT_TAB_UVB.fits",
        "ATMOS_EXT_UVB": "xsh_paranal_extinct_model_uvb.fits",
    },
    "VIS": {
        "SPECTRAL_FORMAT_TAB_VIS": "SPECTRAL_FORMAT_TAB_VIS.fits",
        "ATMOS_EXT_VIS": "xsh_paranal_extinct_model_vis.fits",
    },
    "NIR": {
        "SPECTRAL_FORMAT_TAB_NIR": "SPECTRAL_FORMAT_TAB_NIR.fits",
        "ATMOS_EXT_NIR": "xsh_paranal_extinct_model_nir.fits",
        "SKY_MAP_NIR": "SKY_MAP_NIR_0.9.fits",
    },
}

# Processed calibration products needed for xsh_scired_slit_nod, per arm
REQ_PROCESSED = {
    "UVB": ["XSH_MOD_CFG_OPT_2D_UVB", "DISP_TAB_UVB", "MASTER_FLAT_SLIT_UVB", "ORDER_TAB_EDGES_SLIT_UVB", "MASTER_BIAS_UVB"],
    "VIS": ["XSH_MOD_CFG_OPT_2D_VIS", "DISP_TAB_VIS", "MASTER_FLAT_SLIT_VIS", "ORDER_TAB_EDGES_SLIT_VIS", "MASTER_BIAS_VIS"],
    "NIR": ["XSH_MOD_CFG_OPT_2D_NIR", "DISP_TAB_NIR", "MASTER_FLAT_SLIT_NIR", "ORDER_TAB_EDGES_SLIT_NIR", "MASTER_DARK_NIR"],
    # Note: NIR arm doesn't use MASTER_BIAS, uses MASTER_DARK instead
}
OPT_PROCESSED = {
    "UVB": ["RESPONSE_MERGE1D_SLIT_UVB"],  # Response curve for flux calibration
    "VIS": ["RESPONSE_MERGE1D_SLIT_VIS"],
    "NIR": ["RESPONSE_MERGE1D_SLIT_NIR"],
}


def main():
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("raw_filelist", type=Path)
    ap.add_argument("calib_filelist", type=Path)
    ap.add_argument("--outdir", type=Path, default=Path("sof/byarm"))
    ap.add_argument("--prefix", type=str, default="scired")
    ap.add_argument("--script-name", type=str, default="run_scired.sh")
    args = ap.parse_args()

    raw_rows = parse_table(args.raw_filelist)
    calib_rows = parse_table(args.calib_filelist)
    calib_entries = build_calib_entries(calib_rows)

    sci = [r for r in raw_rows if is_nod_science(r)]
    if not sci:
        raise SystemExit(
            "No SLIT+NODDING OBJECT frames found in raw_filelist.\n"
            "Only SLIT+NODDING science reduction is implemented in this skill.\n"
            "For STARED/OFFSET/IFU data see skills/references/observation-modes.md."
        )

    # group by (target, night, arm)
    groups: Dict[Tuple[str, str, str], List[Dict[str, str]]] = {}
    for r in sci:
        tgt = r.get("OBS.TARG.NAME", "UNKNOWN")
        night = night_from_filename(r.get("FILE", ""))
        arm = r.get("SEQ.ARM", "")
        groups.setdefault((tgt, night, arm), []).append(r)

    args.outdir.mkdir(parents=True, exist_ok=True)

    script_lines: List[str] = [
        "#!/usr/bin/env bash",
        "set -e",
        "",
        "mkdir -p red/science/{UVB,VIS,NIR} logs/science/{UVB,VIS,NIR}",
        "",
    ]

    def to_abs(p: Path) -> str:
        """Convert path to absolute path for SOF files."""
        return str(p.resolve())

    for (tgt, night, arm), rr in groups.items():
        rr = sorted(rr, key=lambda r: r.get("FILE", ""))
        times = [ts_from_filename(r["FILE"]) for r in rr]
        times = [t for t in times if t is not None]
        sci_time = times[len(times)//2] if times else datetime.fromisoformat(night + "T00:00:00.000")
        sci_exp = science_exptime_key(rr[0])
        sci_binx, sci_biny = get_science_binning(rr[0])

        out = args.outdir / f"{args.prefix}_{tgt}_{night}_nod_{arm}.sof"
        lines: List[str] = []
        missing: List[str] = []

        # 1) raw science frames (this arm only)
        for r in rr:
            raw_path = Path(r['FILE']).resolve()
            lines.append(f"{raw_path}\tOBJECT_SLIT_NOD_{arm}")

        # 2) static tables (this arm only)
        for tag, fname in STATIC_TABLES[arm].items():
            fpath = (STATIC_CALIB_DIR / fname).resolve()
            if not fpath.exists():
                missing.append(f"{tag} (static: {fpath.name})")
            else:
                lines.append(f"{fpath}\t{tag}")

        # 3) processed products (this arm only)
        def add_processed(tag: str, required: bool):
            enforce_exptime = tag.startswith("MASTER_DARK_NIR")  # require DIT match for NIR darks

            # For response curves, prefer red/response/ (newly created) over calib_filelist.txt
            # NOTE: the pipeline's xsh_scired_slit_nod flux-calibration step loads the response
            # as a per-order binary TABLE with LAMBDA/RESPONSE columns (xsh_util_multiply_by_response_ord
            # -> cpl_table_load). FLUX_SLIT_MERGE1D_<ARM>.fits is an image/vector spectrum and causes
            # 'Illegal input in cpl_table_overload_window'. Use the RESPONSE_MERGE1D_SLIT_<ARM>.fits
            # table product created by xsh_respon_slit_nod instead.
            if tag.startswith("RESPONSE_MERGE1D_SLIT"):
                arm_tag = tag.split("_")[-1]  # Gets UVB, VIS, or NIR from RESPONSE_MERGE1D_SLIT_XXX
                response_file = (Path("red/response") / arm_tag / f"RESPONSE_MERGE1D_SLIT_{arm_tag}.fits").resolve()
                if response_file.exists():
                    lines.append(f"{response_file}\t{tag}")  # Use RESPONSE_MERGE1D_SLIT tag
                    return

            # For other calibrations, try to find in calib_entries (from calib_filelist.txt)
            e = choose_best_calib(
                calib_entries,
                pro_catg=tag,
                arm=arm,
                sci_time=sci_time,
                sci_exptime=sci_exp,
                require_exptime_match=enforce_exptime,
                binx=sci_binx,
                biny=sci_biny,
            )

            if e is None:
                if required:
                    missing.append(f"{tag} ({arm})")
                return
            # Convert calibration file path to absolute
            calib_path = Path(e.file).resolve()
            lines.append(f"{calib_path}\t{tag}")

        for tag in REQ_PROCESSED[arm]:
            add_processed(tag, required=True)
        for tag in OPT_PROCESSED[arm]:
            add_processed(tag, required=False)

        out.write_text("\n".join(lines) + "\n")
        print(f"Wrote: {out}   (N={len(rr)} science frames, exptime={sci_exp})")
        if missing:
            print("WARNING missing inputs:")
            for m in missing:
                print("  -", m)

        sof_path = to_abs(out)
        script_lines.append(
            f"esorex --output-dir=red/science/{arm} --log-dir=logs/science/{arm} "
            f"  xsh_scired_slit_nod {sof_path}"
        )
        script_lines.append("")

    script_path = Path.cwd() / args.script_name
    script_path.write_text("\n".join(script_lines).rstrip() + "\n")
    script_path.chmod(0o755)
    print(f"Wrote: {script_path}")


if __name__ == "__main__":
    main()