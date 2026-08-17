#!/usr/bin/env python3
"""
01_find_calibrations.py — discover the calibration frames needed to reduce
the science frames already in <workdir>/raw/science/.

The ESO archive query API does NOT expose the instrument arm per row, and
some templates are shared between arms (UVB/VIS FMTCHK and WAVE use the
same template name). So this step selects candidates by DPR TYPE + time
proximity to the science exposure, generously over-selecting across arms.
The per-arm, header-driven filtering happens in the master-calibration
scripts (steps 03–08), which read SEQ ARM from each FITS header.

Writes <workdir>/calib_manifest.json:  {dpr_type -> [dp_id, ...]}.

Usage:
  python3 01_find_calibrations.py --workdir /path/to/work [--dt-max 0.25]
"""
import argparse
import datetime
import html as htmllib
import json
import os
import re
import sys
import urllib.request

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import xslib  # noqa: E402

QUERY_URL = "https://archive.eso.org/wdb/wdb/eso/eso_archive_main/query"
UA = {"User-Agent": "astro-hermes/1.0"}


def query_night(night, top=1000):
    url = (f"{QUERY_URL}?night={urllib.request.quote(night)}"
           f"&instrument=XSHOOTER&top={top}&wdbo=html")
    req = urllib.request.Request(url, headers=UA)
    page = urllib.request.urlopen(req, timeout=60).read().decode("utf-8", "replace")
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
        frames.append({"dp_id": m.group(1),
                       "access": "public" if cls == "public" else "proprietary",
                       "type": cells[8], "tpl": cells[12],
                       "exptime": _float(cells[14]), "mjd": mjd})
    return frames


def _float(s):
    try:
        return float(s)
    except ValueError:
        return -1.0


def clusters_in_window(frames, mjd_ref, filt, dt_max, gap=0.01):
    """All temporal clusters (gap > `gap` days) of frames matching filt
    within dt_max days of mjd_ref, each sorted by time."""
    cand = sorted((f for f in frames
                   if filt(f) and abs(f["mjd"] - mjd_ref) <= dt_max),
                  key=lambda f: f["mjd"])
    out, cur = [], []
    for f in cand:
        if cur and f["mjd"] - cur[-1]["mjd"] > gap:
            out.append(cur)
            cur = [f]
        else:
            cur.append(f)
    if cur:
        out.append(cur)
    return out


def nearest_cluster(frames, mjd_ref, filt, dt_max, min_n=1):
    """The cluster whose median MJD is CLOSEST to the science exposure."""
    ok = [c for c in clusters_in_window(frames, mjd_ref, filt, dt_max)
          if len(c) >= min_n]
    if not ok:
        return []
    return min(ok, key=lambda c: abs(c[len(c) // 2]["mjd"] - mjd_ref))


def largest_block(frames, mjd_ref, filt, dt_max, min_n=1, gap=0.042):
    """The largest calibration block (clusters merged across gaps < `gap`
    days ~ 1 h, so a whole daytime session counts as one block). Flat-field
    and lamp sets are chosen this way: the FULL daytime block always has
    enough frames per arm, while a small ad-hoc block may not."""
    merged, cur = [], []
    for c in clusters_in_window(frames, mjd_ref, filt, dt_max, gap=0.01):
        if cur and c[0]["mjd"] - cur[-1]["mjd"] > gap:
            merged.append(cur)
            cur = list(c)
        else:
            cur += c
    if cur:
        merged.append(cur)
    ok = [m for m in merged if len(m) >= min_n]
    if not ok:
        return []
    best = max(ok, key=len)
    # tie-break / refinement: among the large blocks prefer the one closest
    # to the science exposure (calibs age slowly, closeness still wins ties)
    big = [m for m in ok if len(m) >= 0.8 * len(best)]
    return min(big, key=lambda m: abs(m[len(m) // 2]["mjd"] - mjd_ref))


def _mjd_of(frames):
    from astropy.io import fits
    out = []
    for f in frames:
        with fits.open(f["path"], memmap=True) as h:
            out.append(float(h[0].header.get("MJD-OBS", -1)))
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--workdir", required=True)
    ap.add_argument("--dt-max", type=float, default=1.5,
                    help="max |science_mjd - calib_mjd| in days (default 1.5; "
                         "daytime calibrations can be ~1 day from the science)")
    args = ap.parse_args()

    d = xslib.layout(args.workdir)
    sci = xslib.scan_frames(d["raw_science"])
    sci = [f for f in sci if f["typ"] == "OBJECT" and "NODDING" in f["tech"]]
    if not sci:
        sys.exit("no nodding science frames in raw/science/ — run 00 first")
    mjd_ref = sum(_mjd_of(sci)) / len(sci)
    dits = sorted({f["dit"] for f in sci if f["dit"] > 0})
    print(f"[science] {len(sci)} frames, MJD ref {mjd_ref:.4f}, DITs {dits}")

    # gather the archive catalog around the science date (UTC)
    day0 = (datetime.datetime(1858, 11, 17) +
            datetime.timedelta(days=mjd_ref)).date()
    catalog, seen = [], set()
    for delta in (-2, -1, 0, 1, 2):
        night = (day0 + datetime.timedelta(days=delta)).isoformat()
        try:
            ff = query_night(night)
        except Exception as e:
            print(f"  query {night}: {e}")
            continue
        nf = sum(1 for f in ff if f["dp_id"] not in seen)
        for f in ff:
            if f["dp_id"] not in seen:
                seen.add(f["dp_id"])
                catalog.append(f)
        print(f"  night {night}: {len(ff)} rows ({nf} new)")

    dt = args.dt_max
    sel = {}

    def by_type(t):
        return lambda f: f["type"] == t

    # BIAS (UVB+VIS share template gen_cal_BiasDark) — generous set
    sel["BIAS"] = [f["dp_id"] for f in
                   nearest_cluster(catalog, mjd_ref, by_type("BIAS"), dt, 5)]
    # DARK (NIR): keep ALL clusters within dt_max — different DITs are needed
    # for science vs std star, and dark clusters are split by DIT/exptime.
    sel["DARK"] = [f["dp_id"] for f in sorted(
        (f for f in catalog
         if f["type"] == "DARK" and abs(f["mjd"] - mjd_ref) <= dt),
        key=lambda f: f["mjd"])]
    # FMTCHK (UVB/VIS/NIR — arms resolved later by header)
    sel["FMTCHK"] = [f["dp_id"] for f in
                     nearest_cluster(catalog, mjd_ref, by_type("LAMP,FMTCHK"), dt, 1)]
    # ORDERDEF: VIS/NIR use LAMP,ORDERDEF; UVB uses LAMP,DORDERDEF
    odr = nearest_cluster(catalog, mjd_ref,
                          lambda f: f["type"] in ("LAMP,ORDERDEF", "LAMP,DORDERDEF"),
                          dt, 1)
    sel["ORDERDEF"] = [f["dp_id"] for f in odr]
    # flats: pick the FULL daytime calibration block (largest block within
    # dt_max). UVB needs DFLAT + QFLAT; VIS/NIR use LAMP,FLAT. Small ad-hoc
    # blocks near the science time often lack frames for some arms.
    sel["DFLAT"] = [f["dp_id"] for f in
                    largest_block(catalog, mjd_ref, by_type("LAMP,DFLAT"),
                                  dt, 3)]
    sel["QFLAT"] = [f["dp_id"] for f in
                    largest_block(catalog, mjd_ref, by_type("LAMP,QFLAT"),
                                  dt, 3)]
    sel["FLAT"] = [f["dp_id"] for f in
                   largest_block(catalog, mjd_ref, by_type("LAMP,FLAT"),
                                 dt, 3)]
    # WAVE: only MULTI-PINHOLE (the 2dmap recipe requires pinhole info).
    # Template name is e.g. XSHOOTER_slt_cal_UVBVisArcsMultiplePinhole.
    sel["WAVE"] = [f["dp_id"] for f in nearest_cluster(
        catalog, mjd_ref,
        lambda f: f["type"] == "LAMP,WAVE"
        and "multiplepinhole" in f["tpl"].lower(),
        dt, 1)]

    manifest = {"science_mjd": mjd_ref, "science_dits": dits, "dt_max": dt,
                "selection": sel}
    mpath = os.path.join(d["root"], "calib_manifest.json")
    with open(mpath, "w") as fh:
        json.dump(manifest, fh, indent=1)

    print("\n=== calibration selection (arm resolved later by header) ===")
    for cat, ids in sel.items():
        print(f"  [{'OK ' if ids else 'MISSING'}] {cat}: {len(ids)}")
    empty = [c for c, ids in sel.items() if not ids]
    print(f"\nmanifest -> {mpath}")
    if empty:
        print(f"WARNING: empty categories {empty} — widen --dt-max or fetch "
              f"manually before running 02.")


if __name__ == "__main__":
    main()
