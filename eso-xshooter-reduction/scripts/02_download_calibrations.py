#!/usr/bin/env python3
"""
02_download_calibrations.py — download all calibration frames listed in
<workdir>/calib_manifest.json into <workdir>/raw/calib/, then verify the
per-arm completeness by header.

Usage:
  python3 02_download_calibrations.py --workdir /path/to/work
"""
import argparse
import json
import os
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import xslib  # noqa: E402

DOWNLOAD_SCRIPT = os.path.join(xslib.ESO, "skills", "xshooter-skills",
                               "eso-archive-download", "scripts",
                               "eso_download.py")


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--workdir", required=True)
    ap.add_argument("--skip-existing", action="store_true", default=True)
    args = ap.parse_args()

    d = xslib.layout(args.workdir)
    mpath = os.path.join(d["root"], "calib_manifest.json")
    if not os.path.exists(mpath):
        sys.exit("calib_manifest.json not found — run 01_find_calibrations.py")
    manifest = json.load(open(mpath))
    all_ids, seen = [], set()
    for cat, ids in manifest["selection"].items():
        for i in ids:
            if i not in seen:
                seen.add(i)
                all_ids.append(i)
    print(f"[manifest] {len(all_ids)} unique calibration frames to download")

    outdir = d["raw_calib"]
    os.makedirs(outdir, exist_ok=True)

    def missing_ids():
        have = set(os.listdir(outdir))
        return [i for i in all_ids if not any(
            fn.startswith(i) or fn.replace("_", ":").startswith(i)
            for fn in have)]

    if args.skip_existing:
        todo = missing_ids()
        print(f"[skip] {len(all_ids) - len(todo)} already present")

    # robust download: several full passes; each pass cleans stale .part
    # files and decompresses stranded .fits.Z (transient portal drops were
    # the #1 failure mode in program 116.28PA.001)
    todo = missing_ids()
    passes = 0
    while todo and passes < 3:
        passes += 1
        for fn in os.listdir(outdir):
            if fn.endswith(".part"):
                os.remove(os.path.join(outdir, fn))
        cmd = [sys.executable, DOWNLOAD_SCRIPT, "--outdir", outdir]
        for i in todo:
            cmd += ["--dp-id", i]
        print(f"[download] pass {passes}: {len(todo)} frames")
        subprocess.run(cmd)
        todo = missing_ids()
    if todo:
        sys.exit(f"download failed: {len(todo)} frame(s) still missing "
                 f"after {passes} passes: {todo}")

    # header verification: what does each arm have?
    frames = xslib.scan_frames(outdir)
    print(f"\n[verify] {len(frames)} calib frames on disk:")
    req = {
        "UVB": {"BIAS": 5, "LAMP,FMTCHK": 1, "LAMP,DORDERDEF": 1,
                "LAMP,DFLAT": 3, "LAMP,QFLAT": 3, "LAMP,WAVE": 1},
        "VIS": {"BIAS": 5, "LAMP,FMTCHK": 1, "LAMP,ORDERDEF": 1,
                "LAMP,FLAT": 3, "LAMP,WAVE": 1},
        "NIR": {"DARK": 3, "LAMP,FMTCHK": 1, "LAMP,ORDERDEF": 1,
                "LAMP,FLAT": 6, "LAMP,WAVE": 1},
    }
    ok = True
    for arm in xslib.ARMS:
        print(f"  {arm}:")
        for typ, need in req[arm].items():
            if typ == "LAMP,WAVE":
                # 2dmap needs MULTI-PINHOLE waves; template is
                # '...ArcsMultiplePinhole' (case-insensitive match)
                got = [f for f in frames if f["arm"] == arm and f["typ"] == typ
                       and "multiplepinhole" in f["tpl"].lower()]
                note = " (MULTI-PINHOLE)"
            else:
                got = [f for f in frames if f["arm"] == arm and f["typ"] == typ]
                note = ""
            mark = "OK " if len(got) >= need else "MISSING"
            if mark == "MISSING":
                ok = False
            print(f"    [{mark}] {typ}{note}: {len(got)} (need >= {need})")
    if not ok:
        sys.exit("calibration set incomplete — see MISSING above")
    print("\n[done] calibrations complete:", outdir)


if __name__ == "__main__":
    main()
