#!/usr/bin/env python3
"""
00_download_science.py — download science (nodding) frames of the target.

Usage:
  python3 00_download_science.py --workdir /path/to/work --prog-id 108.23LY.001
  python3 00_download_science.py --workdir /path --prog-id ... --target "Mrk 1239"

Frames are downloaded to <workdir>/raw/science/ and verified by header:
only X-Shooter nodding science frames (DPR.TECH contains NODDING,
DPR.TYPE = OBJECT) targeting the requested object are kept.
"""
import argparse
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
    ap.add_argument("--workdir", required=True, help="reduction workdir")
    ap.add_argument("--prog-id", required=True, help="ESO program id")
    ap.add_argument("--target", default=None,
                    help="target name filter (query); default: accept all "
                         "science frames of the program")
    ap.add_argument("--category", default="SCIENCE",
                    help="archive Category to keep (default SCIENCE)")
    ap.add_argument("--list-only", action="store_true",
                    help="only list matching datasets, don't download")
    args = ap.parse_args()

    d = xslib.layout(args.workdir)
    outdir = d["raw_science"]

    cmd = [sys.executable, DOWNLOAD_SCRIPT,
           "--prog-id", args.prog_id,
           "--instrument", "XSHOOTER",
           "--category", args.category,
           "--outdir", outdir]
    if args.target:
        cmd += ["--target", args.target]
    if args.list_only:
        cmd.append("--list")
    print("[download science]", " ".join(cmd))
    r = subprocess.run(cmd)
    if args.list_only:
        sys.exit(r.returncode)
    if r.returncode != 0:
        sys.exit(f"download failed (exit {r.returncode})")

    # verify by header
    frames = xslib.scan_frames(outdir)
    sci = [f for f in frames
           if f["typ"] == "OBJECT" and "NODDING" in f["tech"]]
    by_arm = {}
    for f in sci:
        by_arm.setdefault(f["arm"], []).append(f)
    print(f"\n[verify] {len(frames)} files -> {len(sci)} nodding science frames:")
    for arm in xslib.ARMS:
        fl = by_arm.get(arm, [])
        if not fl:
            print(f"  {arm}: MISSING (no frames!)")
            continue
        targs = sorted({f["obj"] for f in fl})
        expt = sorted({f["exptime"] for f in fl})
        print(f"  {arm}: {len(fl)} frames, target(s) {targs}, exptime(s) {expt}")
    bad = [f for f in frames if f not in sci]
    if bad:
        print(f"  note: {len(bad)} file(s) are not nodding science "
              f"(e.g. acquisition) — left in place, ignored by later steps")
    if len(sci) == 0:
        sys.exit("no nodding science frames found — check --prog-id/--target")
    # remember the target name for later steps
    targets = sorted({f["obj"] for f in sci})
    with open(os.path.join(d["root"], "target.txt"), "w") as fh:
        fh.write("\n".join(targets) + "\n")
    print(f"[done] science frames in {outdir}; target name(s) -> target.txt")


if __name__ == "__main__":
    main()
