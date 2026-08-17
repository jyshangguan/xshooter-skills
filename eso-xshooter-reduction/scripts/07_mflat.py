#!/usr/bin/env python3
"""
07_mflat.py — master slit flat-field (recipe xsh_mflat).

Frames per arm:
  UVB: LAMP,DFLAT (D2) >=3 + LAMP,QFLAT (QTH) >=3, same exposure cluster
       -> tags FLAT_D2_SLIT_UVB / FLAT_QTH_SLIT_UVB
  VIS: LAMP,FLAT >=3 -> tag FLAT_SLIT_VIS
  NIR: LAMP,FLAT pairs, classified by lamp state (INS LAMP6 ST = ON/OFF)
       -> tags FLAT_SLIT_NIR_ON / FLAT_SLIT_NIR_OFF (>=3 each)
Inputs also: SPECTRAL_FORMAT_TAB, ORDER_TAB_CENTR (from orderpos),
             MASTER_BIAS (UVB/VIS), BP map.
Products: red/calib/<ARM>/MASTER_FLAT_SLIT_<ARM>.fits (+ lamp-split UVB
          masters, MFLAT background products).

Usage: python3 07_mflat.py --workdir /path/to/work [--arms UVB VIS NIR]
"""
import argparse
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import xslib  # noqa: E402


def ensure_binned_flats(d, frames, arm, typ, binx, biny):
    """If the pool has no raw flats at the science binning (binx,biny) but
    >=3 at 1x1, synthesize binned flats by averaging row pairs (Y-binning).
    Needed for April 2026: the calib program stopped producing 1x2 flat
    blocks, while science stayed 1x2-binned. Returns new frame dicts
    (written under raw/calib/synth_1x2/)."""
    from astropy.io import fits
    have = [f for f in frames if f["arm"] == arm and f["typ"] == typ
            and f["binx"] == binx and f["biny"] == biny]
    if have:
        return []
    if (binx, biny) != ("1", "2"):
        return []  # only 1x2 synthesis is supported
    src = sorted((f for f in frames if f["arm"] == arm and f["typ"] == typ
                  and f["binx"] == "1" and f["biny"] == "1"),
                 key=lambda f: f["name"])
    if len(src) < 3:
        return []
    outdir = os.path.join(d["raw_calib"], "synth_1x2")
    os.makedirs(outdir, exist_ok=True)
    synth = []
    for f in src:
        out = os.path.join(outdir, f"SYN_{os.path.basename(f['name'])}")
        if not os.path.exists(out):
            with fits.open(f["path"]) as h:
                data = h[0].data.astype("float32")
                hdr = h[0].header.copy()
                ny, nx = data.shape
                if ny % 2:
                    data = data[:ny - 1]
                    ny -= 1
                binned = (data[0::2] + data[1::2]) / 2.0
                hdr["NAXIS2"] = ny // 2
                hdr["ESO DET WIN1 BINX"] = 1
                hdr["ESO DET WIN1 BINY"] = 2
                fits.PrimaryHDU(binned, hdr).writeto(out, overwrite=True,
                                                     output_verify="ignore")
        synth.append(xslib.read_header_frame(out))
    print(f"[{arm}] synthesized {len(synth)} {typ} frames at 1x2 "
          f"(Y-binned from {len(src)} 1x1 frames)")
    return synth


def run_arm(d, arm, frames, binx, biny):
    S = xslib.STATIC_FILES[arm]
    centr = os.path.join(d["calib"], arm, f"ORDER_TAB_CENTR_{arm}.fits")
    if not os.path.exists(centr):
        sys.exit(f"{arm}: ORDER_TAB_CENTR missing — run 06_orderpos.py first")

    entries = []
    if arm == "UVB":
        d2 = frames.cluster_by_exp(
            frames.select(arm="UVB", typ="LAMP,DFLAT",
                          binx=binx, biny=biny, min_n=3))
        qth = frames.cluster_by_exp(
            frames.select(arm="UVB", typ="LAMP,QFLAT",
                          binx=binx, biny=biny, min_n=3))
        entries += [(f["path"], "FLAT_D2_SLIT_UVB") for f in d2]
        entries += [(f["path"], "FLAT_QTH_SLIT_UVB") for f in qth]
        n = len(d2) + len(qth)
    elif arm == "VIS":
        fl = frames.cluster_by_exp(frames.select(arm="VIS", typ="LAMP,FLAT",
                                                 binx=binx, biny=biny,
                                                 min_n=3))
        entries += [(f["path"], "FLAT_SLIT_VIS") for f in fl]
        n = len(fl)
    else:  # NIR: ON/OFF by lamp state (NIR is never binned).
        # NIR flat blocks contain several DITs/filter modes (lamp-curve
        # sequences); xsh_mflat needs ON/OFF pairs at ONE mode/DIT, and the
        # mode MUST match the science frames: mixing JH- and K-band flats
        # breaks the order-table chop (cut_nir_HJ_*) inside the recipe.
        sci = xslib.scan_frames(d["raw_science"])
        sci_nir = [f for f in sci if f["arm"] == "NIR" and f["opti5"]]
        sci_mode = sci_nir[0]["opti5"] if sci_nir else ""
        flat_all = frames.select(arm="NIR", typ="LAMP,FLAT")
        if sci_mode:
            matched = [f for f in flat_all if f["opti5"] == sci_mode]
            if len(matched) >= 6:
                print(f"[NIR] flats matched to science filter mode "
                      f"{sci_mode!r}: {len(matched)}/{len(flat_all)}")
                flat_all = matched
            else:
                print(f"[NIR] WARNING: only {len(matched)} flats match "
                      f"science mode {sci_mode!r} (need >=6); using all "
                      f"{len(flat_all)}")
        flat = frames.cluster_by_exp(flat_all)
        on = [f for f in flat if f["lamp6_on"]]
        off = [f for f in flat if not f["lamp6_on"]]
        if len(on) < 3 or len(off) < 3:
            sys.exit(f"NIR: need >=3 lamp-ON and >=3 lamp-OFF flats at one "
                     f"DIT, got {len(on)}/{len(off)}")
        on.sort(key=lambda f: f["name"])
        off.sort(key=lambda f: f["name"])
        entries += [(f["path"], "FLAT_SLIT_NIR_ON") for f in on]
        entries += [(f["path"], "FLAT_SLIT_NIR_OFF") for f in off]
        n = len(on) + len(off)

    entries += [(S["spec_format"], f"SPECTRAL_FORMAT_TAB_{arm}"),
                (centr, f"ORDER_TAB_CENTR_{arm}")]
    if arm != "NIR":
        # master bias must match the flat frames' binning
        bias = os.path.join(d["calib"], arm, f"MASTER_BIAS_{arm}.fits")
        if (binx, biny) != ("1", "1"):
            bias = os.path.join(d["calib"], arm,
                                f"MASTER_BIAS_{arm}_{binx}x{biny}.fits")
        entries.append((bias, f"MASTER_BIAS_{arm}"))
    entries.append((xslib.static_bp_map(arm, binx, biny),
                    f"BP_MAP_RP_{arm}"))

    sof = xslib.write_sof(os.path.join(d["sofs"], f"mflat_{arm.lower()}.sof"),
                          entries)
    wd = os.path.join(d["work"], f"mflat_{arm.lower()}")
    ok, log = xslib.run_esorex("xsh_mflat", sof, wd, d["logs"], timeout=7200)
    if not ok:
        sys.exit(f"{arm}: xsh_mflat failed — see {log}")
    prod = xslib.move_products(wd, os.path.join(d["calib"], arm),
                               prefixes=["MASTER_FLAT", "MFLAT_",
                                         "ORDER_TAB_EDGES"])
    print(f"[{arm}] mflat <- {n} flat frame(s) -> "
          f"{[os.path.basename(p) for p in prod]}")


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--workdir", required=True)
    ap.add_argument("--arms", nargs="*", default=list(xslib.ARMS))
    args = ap.parse_args()
    d = xslib.layout(args.workdir)
    frames = xslib.FrameSet(xslib.scan_frames(d["raw_calib"],
                                              subdirs=("synth_1x2",)))
    binx, biny = xslib.science_binning(d)
    print(f"[binning] science UVB/VIS binning = {binx}x{biny}")
    if (binx, biny) != ("1", "1"):
        extra = []
        for arm in ("UVB", "VIS"):
            types = ("LAMP,DFLAT", "LAMP,QFLAT") if arm == "UVB" \
                else ("LAMP,FLAT",)
            for t in types:
                extra += ensure_binned_flats(d, frames.frames, arm, t,
                                             binx, biny)
        if extra:
            frames = xslib.FrameSet(list(frames.frames) + extra)
    for arm in args.arms:
        run_arm(d, arm, frames, binx, biny)
    print("[done] xsh_mflat (all arms)")


if __name__ == "__main__":
    main()
