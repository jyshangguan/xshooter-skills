#!/usr/bin/env python3
"""
08_wavecal.py — wavelength calibration (recipe xsh_2dmap).

Frames per arm: arc (WAVE) frames — MUST be MULTI-PINHOLE technique
(the recipe needs pinhole position info; slit arcs fail with
'fail to find number of pinholes info').
  UVB/VIS: 1 frame -> WAVE_<ARM>
  NIR:     ON+OFF pair -> WAVE_NIR_ON / WAVE_NIR_OFF
Inputs also: ARC_LINE_LIST, SPECTRAL_FORMAT_TAB, ORDER_TAB_EDGES_SLIT,
             XSH_MOD_CFG_OPT_FMT (from predict), MASTER_BIAS (UVB/VIS), BP map.
Products: red/calib/<ARM>/WAVE_MAP_<ARM>.fits, DISP_TAB_<ARM>.fits,
          XSH_MOD_CFG_OPT_2D_<ARM>.fits (needed by scired), WAVE_ON, ...

Usage: python3 08_wavecal.py --workdir /path/to/work [--arms UVB VIS NIR]
"""
import argparse
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import xslib  # noqa: E402


def pinhole_waves(frames, arm, n_need=1):
    waves = frames.select(arm=arm, typ="LAMP,WAVE", tpl_sub=None)
    # DPR.TECH = 'ECHELLE,MULTI-PINHOLE' (hyphen!) or template
    # '...MultiplePinhole' — match case-insensitively
    pin = [f for f in waves
           if ("multi" in f["tech"].lower() and "pinhole" in f["tech"].lower())
           or "multiplepinhole" in f["tpl"].lower()]
    if len(pin) < n_need:
        sys.exit(f"{arm}: need {n_need} MULTI-PINHOLE LAMP,WAVE frame(s), "
                 f"found {len(pin)} (slit arcs won't work for xsh_2dmap)")
    pin.sort(key=lambda f: f["name"])
    return pin[:n_need]


def run_arm(d, arm, frames):
    S = xslib.STATIC_FILES[arm]
    edges = os.path.join(d["calib"], arm, f"ORDER_TAB_EDGES_SLIT_{arm}.fits")
    opt_fmt = os.path.join(d["calib"], arm, f"XSH_MOD_CFG_OPT_FMT_{arm}.fits")
    for req in (edges, opt_fmt):
        if not os.path.exists(req):
            sys.exit(f"{arm}: {os.path.basename(req)} missing — run 05/06 first")

    if arm == "NIR":
        pin = pinhole_waves(frames, "NIR", 2)
        on, off = xslib.FrameSet.pair_on_off(pin)
        entries = [(on[0]["path"], "WAVE_NIR_ON"),
                   (off[0]["path"], "WAVE_NIR_OFF"),
                   (S["spec_format"], "SPECTRAL_FORMAT_TAB_NIR"),
                   (xslib.ARC_LISTS["NIR"], "ARC_LINE_LIST_NIR"),
                   (edges, "ORDER_TAB_EDGES_SLIT_NIR"),
                   (opt_fmt, "XSH_MOD_CFG_OPT_FMT_NIR"),
                   (xslib.static_bp_map("NIR"), "BP_MAP_RP_NIR")]
        n = 2
    else:
        wave = pinhole_waves(frames, arm, 1)
        bias = os.path.join(d["calib"], arm, f"MASTER_BIAS_{arm}.fits")
        entries = [(wave[0]["path"], f"WAVE_{arm}"),
                   (xslib.ARC_LISTS[arm], f"ARC_LINE_LIST_{arm}"),
                   (S["spec_format"], f"SPECTRAL_FORMAT_TAB_{arm}"),
                   (edges, f"ORDER_TAB_EDGES_SLIT_{arm}"),
                   (bias, f"MASTER_BIAS_{arm}"),
                   (opt_fmt, f"XSH_MOD_CFG_OPT_FMT_{arm}"),
                   (xslib.static_bp_map(arm), f"BP_MAP_RP_{arm}")]
        n = 1

    sof = xslib.write_sof(os.path.join(d["sofs"], f"wavecal_{arm.lower()}.sof"),
                          entries)
    wd = os.path.join(d["work"], f"wavecal_{arm.lower()}")
    ok, log = xslib.run_esorex("xsh_2dmap", sof, wd, d["logs"], timeout=7200)
    if not ok:
        sys.exit(f"{arm}: xsh_2dmap failed — see {log}")
    prod = xslib.move_products(wd, os.path.join(d["calib"], arm),
                               prefixes=[f"WAVE_MAP_{arm}", f"DISP_TAB_{arm}",
                                         f"XSH_MOD_CFG_OPT_2D_{arm}",
                                         f"WAVE_ON_{arm}",
                                         f"WAVE_RESID_TAB_LINES_{arm}",
                                         f"SLIT_MAP_{arm}"])
    print(f"[{arm}] wavecal <- {n} pinhole arc frame(s) -> "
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
    print("[done] xsh_2dmap (all arms)")


if __name__ == "__main__":
    main()
