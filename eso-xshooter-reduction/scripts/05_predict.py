#!/usr/bin/env python3
"""
05_predict.py — physical-model geometry optimization (recipe xsh_predict).

Frames per arm: LAMP,FMTCHK.
  UVB/VIS: 1 frame          -> FMTCHK_<ARM>
  NIR:     ON+OFF pair      -> FMTCHK_NIR_ON / FMTCHK_NIR_OFF
Inputs also: SPECTRAL_FORMAT_TAB, ARC_LINE_LIST, XSH_MOD_CFG_TAB,
             MASTER_BIAS (UVB/VIS) — NIR predict has no bias.
Products: red/calib/<ARM>/XSH_MOD_CFG_OPT_FMT_<ARM>.fits (+FMTCHK_ON etc.)

Usage: python3 05_predict.py --workdir /path/to/work [--arms UVB VIS NIR]
"""
import argparse
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import xslib  # noqa: E402


def run_arm(d, arm, frames):
    fmt = frames.select(arm=arm, typ="LAMP,FMTCHK", tpl_sub=None)
    if not fmt:
        sys.exit(f"{arm}: no FMTCHK frames in raw/calib/")
    fmt.sort(key=lambda f: f["name"])

    if arm == "NIR":
        if len(fmt) < 2:
            sys.exit(f"{arm}: need FMTCHK ON+OFF pair, found {len(fmt)}")
        on, off = xslib.FrameSet.pair_on_off(fmt)
        if len(on) != 1 or len(off) != 1:
            # fallback: take first pair time-ordered
            on, off = fmt[:1], fmt[1:2]
        entries = [(on[0]["path"], "FMTCHK_NIR_ON"),
                   (off[0]["path"], "FMTCHK_NIR_OFF"),
                   (xslib.STATIC_FILES["NIR"]["spec_format"], "SPECTRAL_FORMAT_TAB_NIR"),
                   (xslib.ARC_LISTS["NIR"], "ARC_LINE_LIST_NIR"),
                   (xslib.STATIC_FILES["NIR"]["mod_cfg_tab"], "XSH_MOD_CFG_TAB_NIR"),
                   (xslib.static_bp_map("NIR"), "BP_MAP_RP_NIR")]
    else:
        S = xslib.STATIC_FILES[arm]
        bias = os.path.join(d["calib"], arm, f"MASTER_BIAS_{arm}.fits")
        if not os.path.exists(bias):
            sys.exit(f"{arm}: MASTER_BIAS missing — run 03_mbias.py first")
        entries = [(fmt[0]["path"], f"FMTCHK_{arm}"),
                   (S["spec_format"], f"SPECTRAL_FORMAT_TAB_{arm}"),
                   (xslib.ARC_LISTS[arm], f"ARC_LINE_LIST_{arm}"),
                   (S["mod_cfg_tab"], f"XSH_MOD_CFG_TAB_{arm}"),
                   (bias, f"MASTER_BIAS_{arm}"),
                   (xslib.static_bp_map(arm), f"BP_MAP_RP_{arm}")]

    sof = xslib.write_sof(os.path.join(d["sofs"], f"predict_{arm.lower()}.sof"),
                          entries)
    wd = os.path.join(d["work"], f"predict_{arm.lower()}")
    ok, log = xslib.run_esorex("xsh_predict", sof, wd, d["logs"])
    if not ok:
        sys.exit(f"{arm}: xsh_predict failed — see {log}")
    prod = xslib.move_products(wd, os.path.join(d["calib"], arm),
                               prefixes=[f"XSH_MOD_CFG_OPT_FMT_{arm}",
                                         f"ORDER_TAB_GUESS_{arm}",
                                         f"FMTCHK_ON_{arm}",
                                         f"FMTCHK_RESID_TAB_LINES_{arm}"])
    print(f"[{arm}] predict <- {len(fmt)} FMTCHK frame(s) -> "
          f"{[os.path.basename(p) for p in prod]}")


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--workdir", required=True)
    ap.add_argument("--arms", nargs="*", default=list(xslib.ARMS))
    args = ap.parse_args()
    d = xslib.layout(args.workdir)
    frames = xslib.FrameSet(xslib.scan_frames(d["raw_calib"]))
    for arm in args.arms:
        run_arm(d, arm, frames)
    print("[done] xsh_predict (all arms)")


if __name__ == "__main__":
    main()
