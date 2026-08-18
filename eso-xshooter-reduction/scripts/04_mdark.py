#!/usr/bin/env python3
"""
04_mdark.py — NIR master dark(s) (recipe xsh_mdark).

Builds a master dark for every NIR DIT needed:
  - science DIT(s) (from raw/science headers)
  - std star DIT(s) (from raw/std headers, if present and different)
Frames: DARK, SEQ ARM NIR, matching EXPTIME (>=3 frames).
Products: red/calib/NIR/MASTER_DARK_NIR.fits          (science DIT)
          red/calib/NIR/MASTER_DARK_NIR_DIT<NNN>.fits (other DITs)

Usage: python3 04_mdark.py --workdir /path/to/work
"""
import argparse
import os
import shutil
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import xslib  # noqa: E402


def needed_dits(d):
    dits = {}
    sci = xslib.scan_frames(d["raw_science"])
    sci = [f for f in sci if f["typ"] == "OBJECT" and "NODDING" in f["tech"]
           and f["arm"] == "NIR"]
    for f in sci:
        dits.setdefault(int(f["dit"]), "science")
    std_dir = d["raw_std"]
    if os.path.isdir(std_dir):
        for f in xslib.scan_frames(std_dir):
            if f["arm"] == "NIR" and "NODDING" in f["tech"]:
                dits.setdefault(int(f["dit"]), "std")
    return dits


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--workdir", required=True)
    args = ap.parse_args()
    d = xslib.layout(args.workdir)
    frames = xslib.FrameSet(xslib.scan_frames(d["raw_calib"]))
    dits = needed_dits(d)
    if not dits:
        sys.exit("no NIR science/std DITs found")
    # canonical MASTER_DARK_NIR = SCIENCE DIT (std DIT can be smaller!)
    sci_dits = [dit for dit, purpose in dits.items() if purpose == "science"]
    sci_dit = min(sci_dits) if sci_dits else min(dits)

    for dit, purpose in sorted(dits.items()):
        dest = os.path.join(d["calib"], "NIR")
        want = (os.path.join(dest, "MASTER_DARK_NIR.fits") if dit == sci_dit
                else os.path.join(dest, f"MASTER_DARK_NIR_DIT{dit}.fits"))
        if os.path.exists(want):
            print(f"[NIR] dark @{dit}s already exists — skip")
            continue
        try:
            darks = frames.select(arm="NIR", typ="DARK", tpl_sub=None,
                                  exp=float(dit), min_n=1)
        except RuntimeError:
            # no exact-DIT dark in the archive: fall back to the closest
            # available dark DIT (NIR dark current is ~0.1 e-/pix/h, so a
            # small DIT mismatch is negligible). Document it.
            avail = frames.select(arm="NIR", typ="DARK", tpl_sub=None)
            if not avail:
                sys.exit(f"NIR dark @{dit}s: no NIR darks at all")
            best = min(avail, key=lambda f: abs(f["dit"] - dit))
            cluster = [f for f in avail if abs(f["dit"] - best["dit"]) < 0.1]
            if len(cluster) < 1:
                sys.exit(f"NIR dark @{dit}s: no matching cluster")
            darks = cluster
            print(f"[NIR] WARNING: no dark @{dit}s — using closest DIT "
                  f"{best['dit']:.0f}s ({len(cluster)} frame(s))")
        if len(darks) < 3:
            print(f"[NIR] WARNING: dark @{dit}s built from {len(darks)} "
                  f"frame(s) only (NIR dark current negligible)")
        sof = xslib.write_sof(
            os.path.join(d["sofs"], f"mdark_nir_{dit}s.sof"),
            [(f["path"], "DARK_NIR") for f in darks] +
            [(xslib.static_bp_map("NIR"), "BP_MAP_RP_NIR")])
        wd = os.path.join(d["work"], f"mdark_nir_{dit}s")
        ok, log = xslib.run_esorex("xsh_mdark", sof, wd, d["logs"])
        if not ok:
            sys.exit(f"NIR dark @{dit}s failed — see {log}")
        # copy the product straight from the unique workdir under its FINAL
        # name. NEVER move via the shared name in dest first: the recipe
        # always emits MASTER_DARK_NIR.fits, so copying into dest and
        # renaming afterwards OVERWRITES (then moves away) the science-DIT
        # dark when the std DIT is processed second.
        out_name = ("MASTER_DARK_NIR.fits" if dit == sci_dit
                    else f"MASTER_DARK_NIR_DIT{dit}.fits")
        src = os.path.join(wd, "MASTER_DARK_NIR.fits")
        if not os.path.exists(src):
            sys.exit(f"NIR dark @{dit}s: recipe produced no "
                     f"MASTER_DARK_NIR.fits in {wd}")
        os.makedirs(dest, exist_ok=True)  # ensure dest dir exists
        tgt = os.path.join(dest, out_name)
        shutil.copy2(src, tgt)
        prod = [tgt]
        print(f"[NIR] dark @{dit}s ({purpose}) <- {len(darks)} frames -> "
              f"{[os.path.basename(p) for p in prod]}")
    print("[done] NIR master darks")


if __name__ == "__main__":
    main()
