#!/usr/bin/env python3
"""make_xsh_molecfit_files.py

Generate *working* X-Shooter MOLECFIT .sof files + a runnable shell script,
matching Ric's minimal, proven setup.

This script is intentionally simple:
- Run only on VIS and/or NIR (default: VIS NIR)
- No WAVE_INCLUDE file by default (you can optionally pass --wave-include-vis / --wave-include-nir)
- Writes per-arm directories under <reduction_root>/red/telluric_molecfit/<ARM>/

Expected inputs
---------------
The flux-calibrated merged 1D pipeline product:
  <reduction_root>/red/science/<ARM>/SCI_SLIT_FLUX_MERGE1D_<ARM>.fits

Outputs
-------
<reduction_root>/red/telluric_molecfit/
  run_molecfit.sh
  VIS/
    <OBJECT>_VIS_1dspec.fits  (symlink to the science product)
    mol_model_vis.sof
    mol_calctrans_vis.sof
    mol_correct_vis.sof
  NIR/
    ... analogous ...

Usage
-----
  python make_xsh_molecfit_files.py --reduction-root /path/to/xshoo_reduction \
      --telluriccorrdir $TELLURICCORRDIR

  bash /path/to/xshoo_reduction/red/telluric_molecfit/run_molecfit.sh

Notes
-----
- The MOLECFIT recipes create products in-place in the current working directory.
  The generated run script `cd`s into each arm directory before calling esorex,
  so all relative file names inside the .sof resolve correctly.
- If you *do* want to restrict fitting ranges, pass comma-separated boundaries
  in microns, e.g.:
    --wave-include-vis '0.686,0.698,0.718,0.732'
  (must be an even number of values: start,end,start,end,...)

"""

from __future__ import annotations

import argparse
import os
import re
from pathlib import Path

try:
    from astropy.io import fits
except Exception:
    fits = None


def _read_object_from_fits(path: Path) -> str | None:
    if fits is None:
        return None
    try:
        with fits.open(path) as hdul:
            obj = hdul[0].header.get("OBJECT")
        if obj is None:
            return None
        obj = str(obj).strip()
        return obj if obj else None
    except Exception:
        return None


def _sanitize_name(s: str) -> str:
    # Keep it filename-friendly
    s = s.strip()
    s = re.sub(r"\s+", "_", s)
    s = re.sub(r"[^A-Za-z0-9_.+-]", "_", s)
    return s


def _write_text(path: Path, text: str) -> None:
    path.write_text(text)


def _write_sof(path: Path, lines: list[tuple[str, str]]) -> None:
    # ESO sof: "filename\tTAG" per line
    content = "".join([f"{fn}\t{tag}\n" for fn, tag in lines])
    _write_text(path, content)


def _validate_wave_include(s: str) -> str:
    # Return normalized comma-separated string and validate even count.
    parts = [p.strip() for p in s.replace(" ", ",").split(",") if p.strip()]
    if len(parts) == 0:
        return ""
    if len(parts) % 2 != 0:
        raise ValueError(
            f"WAVE_INCLUDE must have an even number of boundaries (start,end,...). Got {len(parts)}: {parts}"
        )
    # Validate numeric
    for p in parts:
        float(p)
    return ",".join(parts)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument(
        "--reduction-root",
        required=True,
        type=Path,
        help="Path to xshoo_reduction directory (the one containing red/)",
    )
    ap.add_argument(
        "--arms",
        nargs="+",
        default=["VIS", "NIR"],
        help="Arms to run: VIS NIR (default: VIS NIR). UVB is not recommended for MOLECFIT.",
    )
    ap.add_argument(
        "--object",
        default=None,
        help="Override OBJECT name used for the symlink (default: read OBJECT from FITS header).",
    )
    ap.add_argument(
        "--telluriccorrdir",
        default=None,
        help="Set TELLURICCORRDIR (pipeline install root; should contain bin/lnfl).",
    )
    ap.add_argument(
        "--wave-include-vis",
        default="0.686,0.694,0.725,0.730,0.758,0.770,0.815,0.830,0.890,0.910,0.930,0.960,0.970,0.980",
        help="Optional WAVE_INCLUDE boundaries for VIS in microns, comma- or space-separated.",
    )
    ap.add_argument(
        "--wave-include-nir",
        default="1.11,1.13,1.45,1.49,1.56,1.64,1.74,1.79,1.95,1.97,1.995,2.10,2.25,2.30",
        help="Optional WAVE_INCLUDE boundaries for NIR in microns, comma- or space-separated.",
    )

    args = ap.parse_args()

    # Handle TELLURICCORRDIR: use argument, environment variable, or fail with helpful message
    telluriccorrdir = args.telluriccorrdir
    if not telluriccorrdir:
        telluriccorrdir = os.getenv("TELLURICCORRDIR")
    if not telluriccorrdir:
        raise SystemExit(
            "ERROR: TELLURICCORRDIR not set. Please run Step 0 (step-00-setup-skills.md) "
            "to configure your X-Shooter installation paths.\n"
            "Run: python scripts/find_xshoo_paths.py\n"
            "Or pass --telluriccorrdir argument."
        )

    red = args.reduction_root / "red"
    sci_root = red / "science"
    out_root = red / "telluric_molecfit"
    out_root.mkdir(parents=True, exist_ok=True)

    arms = [a.upper() for a in args.arms]
    for a in arms:
        if a not in {"VIS", "NIR"}:
            raise SystemExit(f"Unsupported arm '{a}'. Use VIS and/or NIR.")

    # Normalize optional wave include strings
    wave_include = {
        "VIS": _validate_wave_include(args.wave_include_vis) if args.wave_include_vis else "",
        "NIR": _validate_wave_include(args.wave_include_nir) if args.wave_include_nir else "",
    }

    # Create per-arm folders and SOFs
    run_lines = [
        "#!/usr/bin/env bash",
        "set -euo pipefail",
        "",
        "# Auto-generated by make_xsh_molecfit_files.py",
        "# Run from anywhere; each block cd's into its arm directory.",
        "",
    ]
    if telluriccorrdir:
        run_lines += [f'export TELLURICCORRDIR="{telluriccorrdir}"', ""]
    else:
        run_lines += [
            "# IMPORTANT: MOLECFIT needs TELLURICCORRDIR to locate bin/lnfl and LBLRTM",
            "# export TELLURICCORRDIR=/path/to/xshoo_pip",
            "",
        ]

    for arm in arms:
        sci_file = sci_root / arm / f"SCI_SLIT_FLUX_MERGE1D_{arm}.fits"
        if not sci_file.exists():
            raise SystemExit(f"Missing science product: {sci_file}")

        obj = args.object or _read_object_from_fits(sci_file) or sci_file.stem
        obj = _sanitize_name(obj)

        arm_dir = out_root / arm
        arm_dir.mkdir(parents=True, exist_ok=True)

        # Link the science product into the arm directory with Ric-like naming.
        spec_link = arm_dir / f"{obj}_{arm}_1dspec.fits"
        if spec_link.exists() or spec_link.is_symlink():
            spec_link.unlink()
        # Use relative symlink for portability
        rel_target = os.path.relpath(sci_file, start=arm_dir)
        spec_link.symlink_to(rel_target)

        # SOF files (match Ric's minimal working content)
        model_sof = arm_dir / f"mol_model_{arm.lower()}.sof"
        calctrans_sof = arm_dir / f"mol_calctrans_{arm.lower()}.sof"
        correct_sof = arm_dir / f"mol_correct_{arm.lower()}.sof"

        _write_sof(model_sof, [(spec_link.name, f"SCI_SLIT_FLUX_MERGE1D_{arm}")])

        _write_sof(
            calctrans_sof,
            [
                (spec_link.name, f"SCI_SLIT_FLUX_MERGE1D_{arm}"),
                (f"ATM_PARAMETERS_SCI_{arm}.fits", f"ATM_PARAMETERS_SCI_{arm}"),
                (f"BEST_FIT_PARAMETERS_SCI_{arm}.fits", f"BEST_FIT_PARAMETERS_SCI_{arm}"),
                (f"MODEL_MOLECULES_{arm}.fits", f"MODEL_MOLECULES_{arm}"),
            ],
        )

        # IMPORTANT: correct uses TELLURIC_CORR_{arm}.fits (NOT CALCTRANS_{arm}.fits)
        _write_sof(
            correct_sof,
            [
                (spec_link.name, f"SCI_SLIT_FLUX_MERGE1D_{arm}"),
                (f"TELLURIC_CORR_{arm}.fits", f"TELLURIC_CORR_{arm}"),
            ],
        )

        # Run script stanza
        run_lines += [
            f"echo '=== MOLECFIT {arm} ==='",
            f"cd \"{arm_dir}\"",
        ]
        wi = wave_include.get(arm, "")
        wi_flag = f" --WAVE_INCLUDE='{wi}'" if wi else ""
        run_lines += [
            f"esorex xsh_molecfit_model {wi_flag} mol_model_{arm.lower()}.sof",
            f"esorex xsh_molecfit_calctrans mol_calctrans_{arm.lower()}.sof",
            f"esorex xsh_molecfit_correct mol_correct_{arm.lower()}.sof",
            "# Create soft link to science directory for easy access",
            f"ln -sf ../../telluric_molecfit/{arm}/SCIENCE_TELLURIC_CORR_SCI_SLIT_FLUX_MERGE1D_{arm}.fits ../../science/{arm}/SCIENCE_TELLURIC_CORR_SCI_SLIT_FLUX_MERGE1D_{arm}.fits",
            "cd - >/dev/null",
            "",
        ]

    run_sh = out_root / "run_molecfit.sh"
    _write_text(run_sh, "\n".join(run_lines) + "\n")
    run_sh.chmod(0o755)

    print(f"Wrote: {run_sh}")
    for arm in arms:
        print(f"  - {out_root/arm}")


if __name__ == "__main__":
    main()
