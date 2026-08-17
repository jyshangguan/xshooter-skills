#!/usr/bin/env python3
"""
10_response.py — flux standard reduction (recipe xsh_respon_slit_nod).

For each arm, reduces the standard-star nod pair into a response curve.
Requires master calibrations from steps 03–08 and the NIR master dark at
the STANDARD DIT (step 04 auto-builds it).

SOF contents per arm:
  OBJECT_SLIT_NOD_<arm>  : std star nod frames from raw/std/
  SPECTRAL_FORMAT_TAB, ATMOS_EXT (static)
  FLUX_STD_CATALOG, RESP_FIT_POINTS_CAT (static)   <- both required!
  SKY_MAP_NIR (NIR only)
  XSH_MOD_CFG_OPT_2D, DISP_TAB, MASTER_FLAT_SLIT, ORDER_TAB_EDGES_SLIT
  MASTER_BIAS (UVB/VIS) / MASTER_DARK_NIR@stdDIT (NIR)

Products: red/response/<ARM>/RESPONSE_MERGE1D_SLIT_<ARM>.fits (+ORDER1D,
          FLUX_SLIT_MERGE1D, STD_STAR_FLUX...)

Usage: python3 10_response.py --workdir /path/to/work [--arms UVB VIS NIR]
"""
import argparse
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import xslib  # noqa: E402


def std_dit(d, arm):
    """DIT of the standard star frames for this arm."""
    for f in xslib.scan_frames(d["raw_std"]):
        if f["arm"] == arm and "NODDING" in f["tech"]:
            return int(f["dit"])
    return None


def run_arm(d, arm, std):
    S = xslib.STATIC_FILES[arm]
    cal = os.path.join(d["calib"], arm)

    frames = xslib.FrameSet(xslib.scan_frames(d["raw_std"]))
    # std frames carry DPR.TYPE = STD,FLUX (not OBJECT)
    nods = frames.select(arm=arm, typ="STD,FLUX", tech_sub="NODDING",
                         tpl_sub=None, min_n=2)

    def need(name):
        p = os.path.join(cal, name)
        if not os.path.exists(p):
            sys.exit(f"{arm}: {name} missing — run master-calib steps first")
        return p

    entries = [(f["path"], f"OBJECT_SLIT_NOD_{arm}") for f in nods]
    entries += [
        (S["spec_format"], f"SPECTRAL_FORMAT_TAB_{arm}"),
        (S["atmos_ext"], f"ATMOS_EXT_{arm}"),
    ]
    if arm == "NIR":
        entries.append((xslib.SKY_MAP_NIR, "SKY_MAP_NIR"))
    entries += [
        (S["star_cat"], f"FLUX_STD_CATALOG_{arm}"),
        (S["resp_fit_cat"], f"RESP_FIT_POINTS_CAT_{arm}"),
        (need(f"XSH_MOD_CFG_OPT_2D_{arm}.fits"), f"XSH_MOD_CFG_OPT_2D_{arm}"),
        (need(f"DISP_TAB_{arm}.fits"), f"DISP_TAB_{arm}"),
        (need(f"MASTER_FLAT_SLIT_{arm}.fits"), f"MASTER_FLAT_SLIT_{arm}"),
        (need(f"ORDER_TAB_EDGES_SLIT_{arm}.fits"), f"ORDER_TAB_EDGES_SLIT_{arm}"),
    ]
    if arm == "NIR":
        dit = std_dit(d, arm)
        dark = os.path.join(cal, f"MASTER_DARK_NIR_DIT{dit}.fits")
        if not os.path.exists(dark):  # std DIT == science DIT -> canonical
            dark = os.path.join(cal, "MASTER_DARK_NIR.fits")
        if not os.path.exists(dark):
            sys.exit(f"NIR: master dark for std DIT {dit} missing — run 04")
        entries.append((dark, "MASTER_DARK_NIR"))
    else:
        entries.append((need(f"MASTER_BIAS_{arm}.fits"), f"MASTER_BIAS_{arm}"))

    sof = xslib.write_sof(
        os.path.join(d["sofs"], f"response_{arm.lower()}.sof"), entries)
    wd = os.path.join(d["work"], f"response_{arm.lower()}")
    ok, log = xslib.run_esorex("xsh_respon_slit_nod", sof, wd, d["logs"],
                               timeout=7200)
    if not ok:
        sys.exit(f"{arm}: xsh_respon_slit_nod failed — see {log}")
    prod = xslib.move_products(wd, os.path.join(d["response"], arm),
                               prefixes=["RESPONSE_", "FLUX_SLIT_",
                                         "STD_STAR_FLUX", "ORDER1D"])
    resp = os.path.join(d["response"], arm, f"RESPONSE_MERGE1D_SLIT_{arm}.fits")
    if not os.path.exists(resp):
        sys.exit(f"{arm}: RESPONSE_MERGE1D_SLIT not produced — check that "
                 f"the std star matches FLUX_STD_CATALOG and "
                 f"RESP_FIT_POINTS_CAT is in the SOF")
    print(f"[{arm}] response <- {len(nods)} std frames -> "
          f"{len(prod)} products")


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--workdir", required=True)
    ap.add_argument("--arms", nargs="*", default=list(xslib.ARMS))
    args = ap.parse_args()
    d = xslib.layout(args.workdir)
    std = open(os.path.join(d["root"], "std_star.txt")).read().strip() \
        if os.path.exists(os.path.join(d["root"], "std_star.txt")) else "?"
    print(f"[std star] {std}")
    for arm in args.arms:
        run_arm(d, arm, std)
    print("[done] response curves (all arms)")


if __name__ == "__main__":
    main()
