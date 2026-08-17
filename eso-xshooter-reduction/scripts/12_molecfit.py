#!/usr/bin/env python3
"""
12_molecfit.py — molecfit telluric correction for VIS and NIR
(recipes xsh_molecfit_model / xsh_molecfit_calctrans / xsh_molecfit_correct).

Works on the flux-calibrated 1D spectrum from step 11. WAVE_INCLUDE
defaults follow xshooter-skills (step 07); override with --wave-include.

Products per arm (red/telluric/<ARM>/):
  SCIENCE_TELLURIC_CORR_SCI_SLIT_FLUX_MERGE1D_<ARM>.fits   <- corrected 1D
  TELLURIC_CORR_<ARM>.fits (transmission), BEST_FIT_MODEL/ATM_* products
  + soft link into red/science/<ARM>/

Usage: python3 12_molecfit.py --workdir /path/to/work [--arms VIS NIR]
       [--wave-include-arm lo,hi,lo,hi,...]
"""
import argparse
import os
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import xslib  # noqa: E402

# defaults from jyshangguan/xshooter-skills make_xsh_molecfit_sof.py
WAVE_INCLUDE = {
    "VIS": ("0.686,0.694,0.725,0.730,0.758,0.770,0.815,0.830,"
            "0.890,0.910,0.930,0.960,0.970,0.980"),
    "NIR": "1.11,1.13,1.45,1.49,1.56,1.64,1.74,1.79,1.95,1.97,1.995,2.10,2.25,2.30",
}


def target_slug(d):
    try:
        tgt = open(os.path.join(d["root"], "target.txt")).read().strip()
    except OSError:
        tgt = "TARGET"
    return tgt.split("\n")[0].replace(" ", "_")


def run_arm(d, arm, wave_include):
    flux = os.path.join(d["science"], arm, f"SCI_SLIT_FLUX_MERGE1D_{arm}.fits")
    if not os.path.exists(flux):
        sys.exit(f"{arm}: flux-calibrated spectrum missing — run 11 first")
    wd = os.path.join(d["telluric"], arm)
    os.makedirs(wd, exist_ok=True)
    logdir = os.path.join(d["logs"], f"molecfit_{arm.lower()}")
    os.makedirs(logdir, exist_ok=True)

    # stage 1: model fit
    sof1 = xslib.write_sof(os.path.join(wd, f"mol_model_{arm.lower()}.sof"),
                           [(flux, f"SCI_SLIT_FLUX_MERGE1D_{arm}")])
    ok, log = xslib.run_esorex(
        "xsh_molecfit_model", sof1, wd, logdir,
        params=[f"--WAVE_INCLUDE={wave_include}"],
        env_extra={"TELLURICCORRDIR": xslib.PIPELINE}, timeout=7200)
    if not ok:
        sys.exit(f"{arm}: xsh_molecfit_model failed — see {log}")

    # stage 2: transmission
    entries2 = [(flux, f"SCI_SLIT_FLUX_MERGE1D_{arm}"),
                (os.path.join(wd, f"ATM_PARAMETERS_SCI_{arm}.fits"),
                 f"ATM_PARAMETERS_SCI_{arm}"),
                (os.path.join(wd, f"BEST_FIT_PARAMETERS_SCI_{arm}.fits"),
                 f"BEST_FIT_PARAMETERS_SCI_{arm}"),
                (os.path.join(wd, f"MODEL_MOLECULES_{arm}.fits"),
                 f"MODEL_MOLECULES_{arm}")]
    sof2 = xslib.write_sof(os.path.join(wd, f"mol_calctrans_{arm.lower()}.sof"),
                           entries2)
    # clean=False: stage-1 products in the shared workdir are stage-2 inputs
    ok, log = xslib.run_esorex("xsh_molecfit_calctrans", sof2, wd, logdir,
                               env_extra={"TELLURICCORRDIR": xslib.PIPELINE},
                               timeout=3600, clean=False)
    if not ok:
        sys.exit(f"{arm}: xsh_molecfit_calctrans failed — see {log}")

    # stage 3: apply correction
    sof3 = xslib.write_sof(os.path.join(wd, f"mol_correct_{arm.lower()}.sof"),
                           [(flux, f"SCI_SLIT_FLUX_MERGE1D_{arm}"),
                            (os.path.join(wd, f"TELLURIC_CORR_{arm}.fits"),
                             f"TELLURIC_CORR_{arm}")])
    ok, log = xslib.run_esorex("xsh_molecfit_correct", sof3, wd, logdir,
                               env_extra={"TELLURICCORRDIR": xslib.PIPELINE},
                               timeout=3600, clean=False)
    if not ok:
        sys.exit(f"{arm}: xsh_molecfit_correct failed — see {log}")

    out = os.path.join(wd,
                       f"SCIENCE_TELLURIC_CORR_SCI_SLIT_FLUX_MERGE1D_{arm}.fits")
    if not os.path.exists(out):
        sys.exit(f"{arm}: corrected spectrum not produced")
    # convenience link next to the science products
    link = os.path.join(d["science"], arm,
                        f"SCIENCE_TELLURIC_CORR_SCI_SLIT_FLUX_MERGE1D_{arm}.fits")
    if not os.path.lexists(link):
        os.symlink(out, link)
    print(f"[{arm}] molecfit 3 stages done -> {os.path.basename(out)}")


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--workdir", required=True)
    ap.add_argument("--arms", nargs="*", default=["VIS", "NIR"])
    ap.add_argument("--wave-include-vis", default=None)
    ap.add_argument("--wave-include-nir", default=None)
    args = ap.parse_args()
    d = xslib.layout(args.workdir)
    wi = dict(WAVE_INCLUDE)
    if args.wave_include_vis:
        wi["VIS"] = args.wave_include_vis
    if args.wave_include_nir:
        wi["NIR"] = args.wave_include_nir
    for arm in args.arms:
        run_arm(d, arm, wi[arm])
    print("[done] telluric correction")


if __name__ == "__main__":
    main()
