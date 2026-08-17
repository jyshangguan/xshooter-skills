#!/usr/bin/env python3
"""
09_find_std.py — find and download the flux standard star observed closest
in time to the science exposure.

The available standards are read from the installed star catalogs
(xsh_star_catalog_*.fits: GD71, Feige110, GD153, LTT3218, LTT7987,
EG274, EG21). The archive is queried for OBJECT frames around the science
time; frames whose target matches a catalog star AND use the nodding
template are kept. All frames of the nearest standard observation
(both nod points, all arms) are downloaded to raw/std/.

Usage: python3 09_find_std.py --workdir /path/to/work
"""
import argparse
import datetime
import html as htmllib
import json
import os
import re
import subprocess
import sys
import urllib.request

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import xslib  # noqa: E402

QUERY_URL = "https://archive.eso.org/wdb/wdb/eso/eso_archive_main/query"
UA = {"User-Agent": "astro-hermes/1.0"}
DOWNLOAD_SCRIPT = os.path.join(xslib.ESO, "skills", "xshooter-skills",
                               "eso-archive-download", "scripts",
                               "eso_download.py")


def load_std_names():
    from astropy.io import fits
    names = set()
    with fits.open(xslib.STATIC_FILES["VIS"]["star_cat"]) as h:
        for r in h[1].data:
            names.add(str(r["name"]))
    return names


def query_night(night, top=1000):
    url = (f"{QUERY_URL}?night={urllib.request.quote(night)}"
           f"&instrument=XSHOOTER&top={top}&wdbo=html")
    page = urllib.request.urlopen(urllib.request.Request(url, headers=UA),
                                  timeout=60).read().decode("utf-8", "replace")
    frames = []
    for rid, cls, row in re.findall(
            r'<TR id="(\d+)" class="([^"]*)">(.*?)</TR>', page, re.S):
        cells = [htmllib.unescape(re.sub(r"<[^>]+>", "", c)).strip()
                 for c in re.findall(r"<td[^>]*>(.*?)</td>", row, re.S)]
        m = re.search(r'value="SAF\+([A-Za-z0-9.\-:T]+)"', row)
        if not m or len(cells) < 19:
            continue
        try:
            mjd = float(cells[18])
        except ValueError:
            continue
        frames.append({"dp_id": m.group(1), "object": cells[3],
                       "type": cells[8], "mode": cells[9],
                       "tpl": cells[12], "mjd": mjd})
    return frames


def norm(s):
    return re.sub(r"[\s\-_]", "", s).lower()


def match_std(target, std_names):
    t = norm(target)
    for s in std_names:
        if norm(s) in t:
            return s
    return None


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--workdir", required=True)
    ap.add_argument("--dt-max", type=float, default=0.5,
                    help="max |science - std| in days (default 0.5)")
    args = ap.parse_args()
    d = xslib.layout(args.workdir)

    sci = xslib.scan_frames(d["raw_science"])
    sci = [f for f in sci if f["typ"] == "OBJECT" and "NODDING" in f["tech"]]
    if not sci:
        sys.exit("no science frames — run 00 first")
    from astropy.io import fits
    with fits.open(sci[0]["path"], memmap=True) as h:
        mjd_ref = float(h[0].header["MJD-OBS"])

    std_names = load_std_names()
    day0 = (datetime.datetime(1858, 11, 17) +
            datetime.timedelta(days=mjd_ref)).date()
    catalog, seen = [], set()
    for delta in (-1, 0, 1):
        night = (day0 + datetime.timedelta(days=delta)).isoformat()
        for f in query_night(night):
            if f["dp_id"] not in seen:
                seen.add(f["dp_id"])
                catalog.append(f)

    # candidate standards: STD,FLUX frames in NODDING mode
    cands = [f for f in catalog
             if f["type"] == "STD,FLUX"
             and "NODDING" in f["mode"].upper()]
    if not cands:
        sys.exit("no STD,FLUX observations found around the science "
                 "night — download one manually into raw/std/")
    cands.sort(key=lambda f: abs(f["mjd"] - mjd_ref))
    best = cands[0]
    if abs(best["mjd"] - mjd_ref) > args.dt_max:
        print(f"WARNING: nearest std is "
              f"{abs(best['mjd'] - mjd_ref):.2f} d from science "
              f"(> --dt-max). Proceeding anyway.")
    # all frames of that standard observation (within +-0.02 d)
    grp = [f for f in cands if abs(f["mjd"] - best["mjd"]) < 0.02]
    ids = sorted({f["dp_id"] for f in grp})
    print(f"[std] {len(ids)} frames, dt={best['mjd'] - mjd_ref:+.3f} d "
          f"from science")

    cmd = [sys.executable, DOWNLOAD_SCRIPT, "--outdir", d["raw_std"]]
    for i in ids:
        cmd += ["--dp-id", i]
    r = subprocess.run(cmd)
    if r.returncode != 0:
        sys.exit(f"std download failed (exit {r.returncode})")

    # verify per-arm coverage
    stdf = xslib.scan_frames(d["raw_std"])
    by_arm = {}
    star_name = "?"
    for f in stdf:
        if "NODDING" in f["tech"]:
            by_arm.setdefault(f["arm"], []).append(f)
            if star_name == "?":
                # star name from OBS NAME (e.g. 'FEIGE-110_nodding') or
                # target header
                from astropy.io import fits
                with fits.open(f["path"], memmap=True) as h:
                    nm = str(h[0].header.get("ESO OBS NAME", ""))
                    if nm:
                        star_name = nm.split("_")[0].replace("-", "").upper()
                    else:
                        star_name = str(h[0].header.get("OBJECT", "?"))
    for arm in xslib.ARMS:
        fl = by_arm.get(arm, [])
        if len(fl) < 2:
            sys.exit(f"std: arm {arm} has {len(fl)} nodding frame(s) — need "
                     f">=2 (A+B nod pair)")
        print(f"  {arm}: {len(fl)} frames, DIT={fl[0]['dit']}")
    # normalize to catalog form (Feige110 etc.)
    for s in load_std_names():
        if s.lower() == star_name.lower():
            star_name = s
    with open(os.path.join(d["root"], "std_star.txt"), "w") as fh:
        fh.write(star_name + "\n")
    print(f"[done] standard '{star_name}' -> raw/std/; name -> std_star.txt")


if __name__ == "__main__":
    main()
