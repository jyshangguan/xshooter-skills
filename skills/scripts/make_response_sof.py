#!/usr/bin/env python3
"""
Generate SOF files for X-Shooter flux standard response curve creation.

Supported mode: SLIT+NODDING via xsh_respon_slit_nod (creates response directly).
STARED mode (xsh_respon_slit_stare) is NOT yet supported and fails early with
guidance - see references/observation-modes.md for the recipe requirements.
"""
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
# response curves are created in red/response/ and used directly from there
PROC_CALIB_DIRS = [Path("red/response")]

ARMS = ("UVB", "VIS", "NIR")
_TS_RE = re.compile(r"(\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}\.\d+)")


def parse_table(path: Path) -> List[Dict[str, str]]:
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


def is_flux_standard(row: Dict[str, str]) -> bool:
    """Identify flux standard star frames (both STARED and NODDING modes)."""
    dpr_type = row.get("DPR.TYPE", "")
    dpr_tech = row.get("DPR.TECH", "")
    target = row.get("OBS.TARG.NAME", "")

    # Flux standards can have DPR.TYPE = "STD,FLUX" or sometimes "OBJECT"
    is_flux_type = dpr_type in ["STD,FLUX", "OBJECT"] and "FLUX" in dpr_type.upper()

    return (
        is_flux_type
        and ("ECHELLE,SLIT,STARED" in dpr_tech or "ECHELLE,SLIT,NODDING" in dpr_tech)
        and row.get("SEQ.ARM", "") in ARMS
    )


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


def std_exptime_key(row: Dict[str, str]) -> Optional[float]:
    """STARED mode uses DET.DIT for all arms."""
    v = row.get("DET.DIT", "").strip()
    try:
        return float(v) if v else None
    except ValueError:
        return None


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
                exptime=std_exptime_key(r),
                binx=binx,
                biny=biny,
            )
        )
    return out


def choose_best_calib(
    entries: List[CalibEntry],
    pro_catg: str,
    arm: str,
    std_time: datetime,
    std_exptime: Optional[float],
    require_exptime_match: bool = False,
    exptime_tol: float = 1e-2,
    binx: int = 1,
    biny: int = 1,
) -> Optional[CalibEntry]:
    cands = [e for e in entries if e.pro_catg == pro_catg and (e.arm == arm or e.arm == "*")]
    # NOTE: Binning filter removed - X-Shooter pipeline handles resampling automatically
    # The pipeline can use calibrations with different binning than science frames
    if require_exptime_match and std_exptime is not None:
        c2 = []
        for e in cands:
            if e.exptime is None:
                continue
            if abs(e.exptime - std_exptime) <= exptime_tol:
                c2.append(e)
        cands = c2
    if not cands:
        return None

    def score(e: CalibEntry) -> Tuple[float, float]:
        if e.t is None:
            return (1e30, 0.0)
        dt = abs((e.t - std_time).total_seconds())
        return (dt, -e.t.timestamp())

    return sorted(cands, key=score)[0]


# Static reference tables: always from STATIC_CALIB_DIR
STATIC_TABLES = {
    "UVB": {
        "SPECTRAL_FORMAT_TAB_UVB": "SPECTRAL_FORMAT_TAB_UVB.fits",
        "ATMOS_EXT_UVB": "xsh_paranal_extinct_model_uvb.fits",
        "FLUX_STD_CATALOG_UVB": "xsh_star_catalog_uvb.fits",  # Standard star catalog
        "RESP_FIT_POINTS_CAT_UVB": "xsh_response_fit_waves_cat_uvb.fits",  # REQUIRED: without it the response curve is NOT computed (no flux calibration!)
    },
    "VIS": {
        "SPECTRAL_FORMAT_TAB_VIS": "SPECTRAL_FORMAT_TAB_VIS.fits",
        "ATMOS_EXT_VIS": "xsh_paranal_extinct_model_vis.fits",
        "FLUX_STD_CATALOG_VIS": "xsh_star_catalog_vis.fits",
        "RESP_FIT_POINTS_CAT_VIS": "xsh_response_fit_waves_cat_vis.fits",
    },
    "NIR": {
        "SPECTRAL_FORMAT_TAB_NIR": "SPECTRAL_FORMAT_TAB_NIR.fits",
        "ATMOS_EXT_NIR": "xsh_paranal_extinct_model_nir.fits",
        "SKY_MAP_NIR": "SKY_MAP_NIR_0.9.fits",
        "FLUX_STD_CATALOG_NIR": "xsh_star_catalog_nir.fits",
        "RESP_FIT_POINTS_CAT_NIR": "xsh_response_fit_waves_cat_nir.fits",
    },
}

# Calibration products needed for xsh_respon_slit_nod, per arm
REQ_PROCESSED_NOD = {
    "UVB": ["XSH_MOD_CFG_OPT_2D_UVB", "DISP_TAB_UVB", "MASTER_FLAT_SLIT_UVB", "ORDER_TAB_EDGES_SLIT_UVB", "MASTER_BIAS_UVB"],
    "VIS": ["XSH_MOD_CFG_OPT_2D_VIS", "DISP_TAB_VIS", "MASTER_FLAT_SLIT_VIS", "ORDER_TAB_EDGES_SLIT_VIS", "MASTER_BIAS_VIS"],
    "NIR": ["XSH_MOD_CFG_OPT_2D_NIR", "DISP_TAB_NIR", "MASTER_FLAT_SLIT_NIR", "ORDER_TAB_EDGES_SLIT_NIR", "MASTER_DARK_NIR"],
    # Note: NIR arm doesn't use MASTER_BIAS, uses MASTER_DARK instead
}


def main():
    import argparse
    ap = argparse.ArgumentParser(description="Generate SOF files for X-Shooter flux standard response curves")
    ap.add_argument("raw_filelist", type=Path, help="Raw file list (including flux standard)")
    ap.add_argument("calib_filelist", type=Path, help="Calibration file list")
    ap.add_argument("--outdir", type=Path, default=Path("sof/response"), help="Output directory for SOF files")
    ap.add_argument("--prefix", type=str, default="response", help="Prefix for SOF files")
    ap.add_argument("--target-name", type=str, help="Filter by target name (optional)")
    args = ap.parse_args()

    raw_rows = parse_table(args.raw_filelist)
    calib_rows = parse_table(args.calib_filelist)
    calib_entries = build_calib_entries(calib_rows)

    # Find flux standard frames (both STARED and NODDING modes)
    flux_std = [r for r in raw_rows if is_flux_standard(r)]
    if not flux_std:
        raise SystemExit("No flux standard frames found in raw_filelist.")

    # Optional filter by target name
    if args.target_name:
        flux_std = [r for r in flux_std if args.target_name.lower() in r.get("OBS.TARG.NAME", "").lower()]
        if not flux_std:
            raise SystemExit(f"No flux standard frames found for target: {args.target_name}")

    # group by (target, night, arm)
    groups: Dict[Tuple[str, str, str], List[Dict[str, str]]] = {}
    for r in flux_std:
        tgt = r.get("OBS.TARG.NAME", "UNKNOWN")
        night = night_from_filename(r.get("FILE", ""))
        arm = r.get("SEQ.ARM", "")
        groups.setdefault((tgt, night, arm), []).append(r)

    args.outdir.mkdir(parents=True, exist_ok=True)

    def to_abs(p: Path) -> str:
        """Convert path to absolute path for SOF files."""
        return str(p.resolve())

    print(f"Found {len(flux_std)} flux standard frames in {len(groups)} groups")

    for (tgt, night, arm), rr in groups.items():
        rr = sorted(rr, key=lambda r: r.get("FILE", ""))
        times = [ts_from_filename(r["FILE"]) for r in rr]
        times = [t for t in times if t is not None]
        std_time = times[len(times)//2] if times else datetime.fromisoformat(night + "T00:00:00.000")
        std_exp = std_exptime_key(rr[0])
        std_binx, std_biny = get_science_binning(rr[0])

        # Detect observation mode (STARED or NODDING)
        obs_mode = "STARED" if "STARED" in rr[0].get("DPR.TECH", "") else "NODDING"

        if obs_mode != "NODDING":
            raise SystemExit(
                f"ERROR: Flux standard '{tgt}' arm {arm} is in SLIT+{obs_mode} mode.\n"
                "Only SLIT+NODDING (xsh_respon_slit_nod) is implemented in this skill.\n"
                "See skills/references/observation-modes.md for the STARED/OFFSET recipe\n"
                "requirements needed to extend make_response_sof.py."
            )

        # Replace spaces in target name with underscores for file naming
        tgt_safe = tgt.replace(" ", "_").replace("/", "_")

        # NODDING mode: xsh_respon_slit_nod creates the response curve directly
        recipe = "xsh_respon_slit_nod"
        mode_tag = "nod"

        out_path = args.outdir / f"{args.prefix}_{tgt_safe}_{night}_{mode_tag}_{arm}.sof"
        lines: List[str] = []
        missing: List[str] = []

        # 1) raw flux standard frames (this arm only)
        # Pipeline uses NOD not NODDING for the tag
        obs_tag = f"OBJECT_SLIT_{mode_tag.upper()}_{arm}"
        for r in rr:
            raw_path = Path(r['FILE']).resolve()
            lines.append(f"{raw_path}\t{obs_tag}")

        # 2) static tables (this arm only)
        for tag, fname in STATIC_TABLES[arm].items():
            fpath = (STATIC_CALIB_DIR / fname).resolve()
            if not fpath.exists():
                missing.append(f"{tag} (static: {fpath.name})")
            else:
                lines.append(f"{fpath}\t{tag}")

        # 3) processed calibration products (this arm only)
        def add_processed(tag: str, required: bool):
            enforce_exptime = tag.startswith("MASTER_DARK_NIR")
            e = choose_best_calib(
                calib_entries,
                pro_catg=tag,
                arm=arm,
                std_time=std_time,
                std_exptime=std_exp,
                require_exptime_match=enforce_exptime,
                binx=std_binx,
                biny=std_biny,
            )
            if e is None:
                if required:
                    missing.append(f"{tag} ({arm})")
                return
            # Convert calibration file path to absolute
            calib_path = Path(e.file).resolve()
            lines.append(f"{calib_path}\t{tag}")

        # Only NODDING reaches here (STARED exits above)
        required_calibs = REQ_PROCESSED_NOD
        for tag in required_calibs[arm]:
            add_processed(tag, required=True)

        out_path.write_text("\n".join(lines) + "\n")
        print(f"Wrote: {out_path}   (N={len(rr)} flux std frames, mode={obs_mode}, exptime={std_exp})")
        if missing:
            print("  WARNING missing inputs:")
            for m in missing:
                print(f"    - {m}")

        # Create bash script to run the recipe
        sof_abs = to_abs(out_path)

        script_name = f"run_{mode_tag}_{tgt_safe}_{night}_{arm}.sh"
        script_path = Path.cwd() / script_name
        script_path.write_text(
            f"#!/usr/bin/env bash\n"
            f"set -e\n\n"
            f"mkdir -p red/response/{{UVB,VIS,NIR}} logs/response/{{UVB,VIS,NIR}}\n\n"
            f"# Create response curve with {recipe}\n"
            f"esorex --output-dir=red/response/{arm} --log-dir=logs/response/{arm} \\\n"
            f"  {recipe} {sof_abs}\n"
        )
        script_path.chmod(0o755)
        print(f"  Created: {script_name}")

        print(f"\n  After running {script_name}, you will have:")
        print(f"  - red/response/{arm}/FLUX_SLIT_MERGE1D_{arm}.fits")
        print(f"  This is the response curve for flux calibration!")

    print(f"\nNext steps:")
    print(f"1. Run the scripts to create response curves")
    print(f"2. Response files will be in red/response/<ARM>/")
    print(f"3. Run make_full_sof.py to create science reduction SOF files")
    print(f"   (response files are automatically found in red/response/)")


if __name__ == "__main__":
    main()
