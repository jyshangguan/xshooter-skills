#!/usr/bin/env python3
"""
06_orderpos.py — echelle order positions (recipe xsh_orderpos).

Frames per arm: ORDERDEF lamp frames.
  UVB: 1 frame, DPR.TYPE=LAMP,DORDERDEF   -> ORDERDEF_D2_UVB
  VIS: 1 frame, DPR.TYPE=LAMP,ORDERDEF    -> ORDERDEF_VIS
  NIR: ON+OFF pair (LAMP,ORDERDEF)        -> ORDERDEF_NIR_ON / _OFF
Inputs also: MASTER_BIAS (UVB/VIS), ORDER_TAB_GUESS (from xsh_predict),
             SPECTRAL_FORMAT_TAB, BP map.
Products: red/calib/<ARM>/ORDER_TAB_EDGES_SLIT_<ARM>.fits,
          ORDER_TAB_CENTR_<ARM>.fits, ORDER_TAB_GUESS_<ARM>.fits, ...

Usage: python3 06_orderpos.py --workdir /path/to/work [--arms UVB VIS NIR]
"""
import argparse
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import xslib  # noqa: E402


def run_arm(d, arm, frames):
    typ = "LAMP,DORDERDEF" if arm == "UVB" else "LAMP,ORDERDEF"
    odr = frames.select(arm=arm, typ=typ, tpl_sub=None)
    if not odr:
        sys.exit(f"{arm}: no {typ} frames in raw/calib/")
    odr.sort(key=lambda f: f["name"])
    S = xslib.STATIC_FILES[arm]

    if arm == "NIR":
        on, off = xslib.FrameSet.pair_on_off(odr)
        entries = [(on[0]["path"], "ORDERDEF_NIR_ON"),
                   (off[0]["path"], "ORDERDEF_NIR_OFF")]
        guess = os.path.join(d["calib"], "NIR", "ORDER_TAB_GUESS_NIR.fits")
        entries += [(guess, "ORDER_TAB_GUESS_NIR"),
                    (S["spec_format"], "SPECTRAL_FORMAT_TAB_NIR"),
                    (xslib.static_bp_map("NIR"), "BP_MAP_RP_NIR")]
    else:
        tag = f"ORDERDEF_D2_{arm}" if arm == "UVB" else f"ORDERDEF_{arm}"
        bias = os.path.join(d["calib"], arm, f"MASTER_BIAS_{arm}.fits")
        guess = os.path.join(d["calib"], arm, f"ORDER_TAB_GUESS_{arm}.fits")
        if not os.path.exists(guess):
            sys.exit(f"{arm}: ORDER_TAB_GUESS missing — run 05_predict.py first")
        entries = [(odr[0]["path"], tag),
                   (bias, f"MASTER_BIAS_{arm}"),
                   (guess, f"ORDER_TAB_GUESS_{arm}"),
                   (S["spec_format"], f"SPECTRAL_FORMAT_TAB_{arm}"),
                   (xslib.static_bp_map(arm), f"BP_MAP_RP_{arm}")]

    sof = xslib.write_sof(os.path.join(d["sofs"], f"orderpos_{arm.lower()}.sof"),
                          entries)
    wd = os.path.join(d["work"], f"orderpos_{arm.lower()}")
    ok, log = xslib.run_esorex("xsh_orderpos", sof, wd, d["logs"])
    if not ok:
        sys.exit(f"{arm}: xsh_orderpos failed — see {log}")
    prod = xslib.move_products(wd, os.path.join(d["calib"], arm),
                               prefixes=[f"ORDER_TAB_EDGES_SLIT_{arm}",
                                         f"ORDER_TAB_CENTR_{arm}",
                                         f"ORDERPOS_RESID_TAB_{arm}",
                                         f"SLIT_MAP_{arm}",
                                         f"ORDERDEF_ON_{arm}"])
    print(f"[{arm}] orderpos <- {len(odr)} ORDERDEF frame(s) -> "
          f"{len(prod)} products")


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--workdir", required=True)
    ap.add_argument("--arms", nargs="*", default=list(xslib.ARMS))
    args = ap.parse_args()
    d = xslib.layout(args.workdir)
    frames = xslib.FrameSet(xslib.scan_frames(d["raw_calib"]))
    for arm in args.arms:
        run_arm(d, arm, frames)
    print("[done] xsh_orderpos (all arms)")


if __name__ == "__main__":
    main()
