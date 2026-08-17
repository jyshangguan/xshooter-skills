#!/usr/bin/env python3
"""
03_mbias.py — master bias for UVB and VIS (recipe xsh_mbias).

Builds master biases at TWO binnings when science binning != 1x1:
  - MASTER_BIAS_<ARM>.fits          : 1x1 (for geometry recipes: predict,
                                       orderpos, response — their raw frames
                                       are always 1x1)
  - MASTER_BIAS_<ARM>_<Bx>B<By>.fits : science binning (for mflat, scired —
                                       pixel-space subtraction must match)

Frames: BIAS, SEQ ARM in (UVB,VIS), tpl_sub=None.
Products: red/calib/<ARM>/MASTER_BIAS_<ARM>[.fits | _1x2.fits | _2x2.fits]

Usage: python3 03_mbias.py --workdir /path/to/work [--arms UVB VIS]
"""
import argparse
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import xslib  # noqa: E402


def build_bias(d, frames, arm, binx, biny, tag_suffix=""):
    """Build one master bias at the given binning. Returns product path."""
    biases = frames.select(arm=arm, typ="BIAS", tpl_sub=None,
                           binx=binx, biny=biny, min_n=5)
    shapes = {f["shape"] for f in biases}
    if len(shapes) != 1:
        sys.exit(f"{arm}: inconsistent bias shapes {shapes} at {binx}x{biny}")
    sof = xslib.write_sof(
        os.path.join(d["sofs"], f"mbias_{arm.lower()}_{binx}x{biny}.sof"),
        [(f["path"], f"BIAS_{arm}") for f in biases] +
        [(xslib.static_bp_map(arm, binx, biny), f"BP_MAP_RP_{arm}")])
    wd = os.path.join(d["work"], f"mbias_{arm.lower()}_{binx}x{biny}")
    ok, log = xslib.run_esorex("xsh_mbias", sof, wd, d["logs"])
    if not ok:
        sys.exit(f"{arm}: xsh_mbias ({binx}x{biny}) failed — see {log}")
    # rename inside the workdir BEFORE moving, so a non-1x1 master does not
    # overwrite the canonical MASTER_BIAS_<ARM>.fits
    if tag_suffix:
        for fn in os.listdir(wd):
            if fn.startswith(f"MASTER_BIAS_{arm}") and fn.endswith(".fits"):
                os.rename(os.path.join(wd, fn),
                          os.path.join(wd, f"MASTER_BIAS_{arm}{tag_suffix}.fits"))
    prod = xslib.move_products(wd, os.path.join(d["calib"], arm),
                               prefixes=[f"MASTER_BIAS_{arm}"])
    print(f"[{arm}] master bias ({binx}x{biny}) <- {len(biases)} frames")
    return prod


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--workdir", required=True)
    ap.add_argument("--arms", nargs="*", default=["UVB", "VIS"])
    args = ap.parse_args()
    d = xslib.layout(args.workdir)
    frames = xslib.FrameSet(xslib.scan_frames(d["raw_calib"]))
    binx, biny = xslib.science_binning(d)
    print(f"[binning] science UVB/VIS binning = {binx}x{biny}")

    for arm in args.arms:
        # always build the 1x1 master bias (geometry recipes need it)
        dest = os.path.join(d["calib"], arm)
        want_1x1 = os.path.join(dest, f"MASTER_BIAS_{arm}.fits")
        if not os.path.exists(want_1x1):
            build_bias(d, frames, arm, "1", "1")
        else:
            print(f"[{arm}] master bias (1x1) already exists — skip")

        # if science is binned, also build the science-binning master bias
        if (binx, biny) != ("1", "1"):
            suffix = f"_{binx}x{biny}"
            want_bin = os.path.join(dest, f"MASTER_BIAS_{arm}{suffix}.fits")
            if not os.path.exists(want_bin):
                build_bias(d, frames, arm, binx, biny, tag_suffix=suffix)
            else:
                print(f"[{arm}] master bias ({binx}x{biny}) already exists — skip")
    print("[done] master biases")


if __name__ == "__main__":
    main()
