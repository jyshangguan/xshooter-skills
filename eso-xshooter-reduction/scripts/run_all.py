#!/usr/bin/env python3
"""
run_all.py — full X-Shooter nodding-mode reduction, end to end.

Stages:
  0  download science        (00_download_science.py)
  1  find calibrations       (01_find_calibrations.py)
  2  download calibrations   (02_download_calibrations.py)
  3  master bias             (03_mbias.py)
  4  master dark             (04_mdark.py)
  5  predict                 (05_predict.py)
  6  orderpos                (06_orderpos.py)
  7  mflat                   (07_mflat.py)
  8  wavecal                 (08_wavecal.py)
  9  find/download std star  (09_find_std.py)
  10 response                (10_response.py)
  11 scired                  (11_scired.py)
  12 molecfit                (12_molecfit.py)
  13 report                  (13_report.py)

Usage:
  python3 run_all.py --workdir /path --prog-id 108.23LY.001 [--from-stage N]
  python3 run_all.py --workdir /path --from-stage 3   # resume after downloads
"""
import argparse
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
PY = sys.executable


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--workdir", required=True)
    ap.add_argument("--prog-id", default=None,
                    help="ESO program id (stage 0)")
    ap.add_argument("--target", default=None, help="target filter (stage 0)")
    ap.add_argument("--from-stage", type=int, default=0)
    ap.add_argument("--dt-max", type=float, default=1.5,
                    help="calibration search window in days (default 1.5 — "
                         "daytime pinhole calibs can be ~1 day from science)")
    args = ap.parse_args()

    # NOTE on ordering: the flux standard (stage 1) is downloaded right after
    # science so that 04_mdark knows the standard DIT and builds the matching
    # NIR dark. Calibration discovery/download then run, then master calibs.
    stages = [
        (0, "00_download_science.py",
         ["--prog-id", args.prog_id] +
         (["--target", args.target] if args.target else [])),
        (1, "09_find_std.py", []),
        (2, "01_find_calibrations.py", ["--dt-max", str(args.dt_max)]),
        (3, "02_download_calibrations.py", []),
        (4, "03_mbias.py", []),
        (5, "04_mdark.py", []),
        (6, "05_predict.py", []),
        (7, "06_orderpos.py", []),
        (8, "07_mflat.py", []),
        (9, "08_wavecal.py", []),
        (10, "10_response.py", []),
        (11, "11_scired.py", []),
        (12, "12_molecfit.py", []),
        (13, "13_report.py", []),
    ]
    for num, script, extra in stages:
        if num < args.from_stage:
            print(f"[skip] stage {num} ({script})")
            continue
        if num == 0 and not args.prog_id:
            sys.exit("stage 0 needs --prog-id (or use --from-stage 1)")
        cmd = [PY, os.path.join(HERE, script), "--workdir", args.workdir] + extra
        print(f"\n{'=' * 72}\n[stage {num}] {script}\n{'=' * 72}", flush=True)
        r = subprocess.run(cmd)
        if r.returncode != 0:
            sys.exit(f"stage {num} ({script}) FAILED (exit {r.returncode})")
    print("\n[done] full reduction complete:", args.workdir)
    print("  final spectra: red/science/<ARM>/SCI_SLIT_FLUX_MERGE1D_<ARM>.fits")
    print("  telluric-corrected: red/telluric/<ARM>/SCIENCE_TELLURIC_CORR_*.fits")
    print("  report: results/reduction_report.pdf")


if __name__ == "__main__":
    main()
