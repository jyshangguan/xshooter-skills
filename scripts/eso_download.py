#!/usr/bin/env python3
"""
eso_download.py — Query and download ESO archive data programmatically.

Learned pipeline (verified 2026-08-15 against archive.eso.org):
  1. QUERY   GET  https://archive.eso.org/wdb/wdb/eso/eso_archive_main/query
                  ?prog_id=<PROGRAM_ID>&top=<N>
             NOTE: the form uses `prog_id` — NOT `progid` (which is silently
             ignored and returns a default result set!).
             Returns an HTML table; one <TR class="public|proprietary"> per
             dataset, dataset id in the checkbox value "SAF+<DP_ID>".
  2. STORE   POST https://archive.eso.org/downloadportalapi/store
             JSON body: {"requestedTargets":[{"dpIds":[<DP_ID>, ...]}]}
             -> {"id": "<REQUEST_UUID>"}
  3. LINKS   GET  https://archive.eso.org/downloadportalapi/links/<REQUEST_UUID>
             -> {"links":[{"link":"https://dataportal.eso.org/dataPortal/file/<DP_ID>",
                           "accessible":"TRUE", "filesCategory":{...}}, ...]}
  4. FETCH   GET  each link (HTTP Basic auth only needed for proprietary data;
             public data downloads anonymously). Filename comes from the
             Content-Disposition header (e.g. XSHOO.2021-12-01T07:08:12.396.fits.Z).

Standard library only (urllib). Works on Python 3.8+.

Examples:
  python3 eso_download.py --prog-id 108.23LY.001 --list
  python3 eso_download.py --prog-id 108.23LY.001 --outdir ../data
  python3 eso_download.py --prog-id 108.23LY.001 --category SCIENCE --outdir ../data
  python3 eso_download.py --dp-id XSHOO.2021-12-01T07:08:12.396 --outdir ../data
  python3 eso_download.py --prog-id 108.23LY.001 --outdir ../data \
      --username <ESO_USER> --password ***       # proprietary data
"""

import argparse
import base64
import html as htmllib
import json
import os
import re
import shutil
import subprocess
import sys
import time
import urllib.error
import urllib.request

ARCHIVE = "https://archive.eso.org"
QUERY_URL = ARCHIVE + "/wdb/wdb/eso/eso_archive_main/query"
STORE_URL = ARCHIVE + "/downloadportalapi/store"
LINKS_URL = ARCHIVE + "/downloadportalapi/links/{rid}"
CATS_URL = ARCHIVE + "/downloadportalapi/categories/{rid}"

UA = {"User-Agent": "eso-download-script/1.0 (python-urllib)"}


def log(msg):
    print(msg, flush=True)


def http_get(url, headers=None, timeout=60):
    h = dict(UA)
    if headers:
        h.update(headers)
    req = urllib.request.Request(url, headers=h)
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.read(), dict(r.headers)


def http_post_json(url, payload, timeout=60):
    data = json.dumps(payload).encode()
    req = urllib.request.Request(
        url, data=data, headers={**UA, "Content-Type": "application/json"}
    )
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return json.load(r)


def auth_header(username, password):
    token = base64.b64encode(f"{username}:{password}".encode()).decode()
    return {"Authorization": f"Basic {token}"}


# ---------------------------------------------------------------- query ----
def query_archive(prog_id=None, target=None, instrument=None, top=1000,
                  night=None, obs_mode=None):
    """Query the ESO archive; return list of dataset dicts parsed from HTML."""
    params = [f"top={top}", "wdbo=html"]
    if prog_id:
        params.append(f"prog_id={urllib.request.quote(prog_id)}")
    if target:
        params.append(f"target={urllib.request.quote(target)}")
    if instrument:
        params.append(f"instrument={urllib.request.quote(instrument)}")
    if night:
        params.append(f"night={urllib.request.quote(night)}")
    if obs_mode:
        params.append(f"obs_mode={urllib.request.quote(obs_mode)}")
    url = QUERY_URL + "?" + "&".join(params)
    log(f"[query] {url}")
    page, _ = http_get(url)
    html = page.decode("utf-8", errors="replace")

    # sanity: confirm the server echoed back our prog_id (wrong param names
    # like 'progid' are silently ignored and return unrelated results!)
    if prog_id and f"prog_id = {prog_id}" not in html and \
            f"prog_id={prog_id}" not in html.replace(" ", ""):
        log("[query] WARNING: server did not echo prog_id back — "
            "results may be wrong!")

    datasets = []
    for rid, cls, row in re.findall(
            r'<TR id="(\d+)" class="([^"]*)">(.*?)</TR>', html, re.S):
        cells = re.findall(r"<td[^>]*>(.*?)</td>", row, re.S)
        cells = [htmllib.unescape(re.sub(r"<[^>]+>", "", c)).strip()
                 for c in cells]
        m = re.search(r'value="SAF\+([A-Za-z0-9.\-:T]+)"', row)
        if not m:
            continue
        def cell(i):
            return cells[i] if i < len(cells) else ""
        datasets.append({
            "dp_id": m.group(1),
            "access": "public" if cls == "public" else "proprietary",
            "object": cell(3),
            "ra_dec": cell(4),
            "prog_id": cell(5),
            "instrument": cell(6),
            "category": cell(7),
            "type": cell(8),
            "mode": cell(9),
            "release_date": cell(11),
            "tpl_id": cell(12),
            "exptime": cell(14),
            "mjd_obs": cell(18),
        })
    return datasets


# ------------------------------------------------------------- download ----
def make_request(dp_ids):
    """POST dataset ids to the download portal; return request UUID."""
    payload = {"requestedTargets": [{"dpIds": dp_ids}]}
    resp = http_post_json(STORE_URL, payload)
    rid = resp.get("id")
    if not rid:
        raise RuntimeError(f"store API returned no id: {resp}")
    log(f"[portal] download request id: {rid} ({len(dp_ids)} datasets)")
    return rid


def get_links(rid):
    """Return list of (url, accessible_bool, category_name)."""
    resp, _ = http_get(LINKS_URL.format(rid=rid), timeout=120)
    links = json.loads(resp).get("links", [])
    out = []
    for item in links:
        url = item.get("link", "")
        if "/dataPortal/file/" not in url:
            continue  # skip readme/summary pseudo-links
        out.append((url, item.get("accessible", "FALSE") == "TRUE",
                    item.get("filesCategory", {}).get("name", "")))
    return out


def report_size(rid):
    """Best-effort size report from the categories endpoint."""
    try:
        resp, _ = http_get(CATS_URL.format(rid=rid), timeout=60)
        cats = json.loads(resp)
        total = 0.0
        def walk(c, depth=0):
            nonlocal total
            if c.get("selected"):
                total += c.get("sizeMB", 0.0)
            log("  " * (depth + 1) +
                f"- {c['category']}: {c['count']} files, "
                f"{c.get('sizeMB', 0):.1f} MB")
            for a in c.get("auxiliary", []):
                walk(a, depth + 1)
        log("[size] portal estimate:")
        for c in cats.get("productCategories", []) + cats.get("rawCategories", []):
            walk(c)
        log(f"[size] total selected ≈ {total:.1f} MB")
    except Exception as e:
        log(f"[size] could not estimate: {e}")


def download_one(url, outdir, auth=None, retries=3, timeout=300):
    """Download one file with resume-by-size + retries. Returns path.

    Robustness notes (from program 116.28PA.001 error records):
      * the HEAD probe is INSIDE the retry loop — a transient probe
        failure no longer kills the download before it starts;
      * stale `.part` files from an interrupted run are removed when a
        retry starts;
      * a `.fits.Z` sitting next to a missing `.fits` is decompressed
        in place instead of re-downloading (interrupted runs leave the
        archive behind).
    """
    headers = dict(UA)
    if auth:
        headers.update(auth)
    fname = size = None
    tmp = None
    # pre-probe recovery (works even when the portal is unreachable): the
    # archive serves the file named <DP_ID>.fits, and an interrupted run
    # may have left the compressed <DP_ID>.fits.Z behind. Decompress it and
    # return without touching the network.
    url_base = url.rstrip("/").split("/")[-1]
    if not url_base.endswith(".fits"):
        url_base += ".fits"
    guess = os.path.join(outdir, url_base)
    if os.path.exists(guess + ".Z") and not os.path.exists(guess):
        gz = shutil.which("gzip") or shutil.which("uncompress")
        if gz:
            r0 = subprocess.run(
                [gz, "-df", guess + ".Z"] if gz.endswith("gzip")
                else [gz, "-f", guess + ".Z"],
                capture_output=True)
            if r0.returncode == 0 and os.path.exists(guess):
                log(f"  [uncompress] {os.path.basename(guess)}.Z -> .fits (no re-download)")
                return guess
    for attempt in range(1, retries + 1):
        try:
            # probe for size + filename (retryable)
            probe = urllib.request.Request(url, method="HEAD", headers=headers)
            with urllib.request.urlopen(probe, timeout=60) as r:
                size = int(r.headers.get("Content-Length", 0))
                disp = r.headers.get("Content-Disposition", "")
            fm = re.search(r'filename="?([^";]+)"?', disp)
            fname = fm.group(1) if fm else url.rstrip("/").split("/")[-1]
            dest = os.path.join(outdir, fname)
            if os.path.exists(dest) and size and os.path.getsize(dest) == size:
                log(f"  [skip] {fname} (already complete, {size} B)")
                return dest
            # same recovery, but with the server-reported filename
            if os.path.exists(dest + ".Z") and not os.path.exists(dest):
                gz = shutil.which("gzip") or shutil.which("uncompress")
                if gz:
                    r0 = subprocess.run(
                        [gz, "-df", dest + ".Z"] if gz.endswith("gzip")
                        else [gz, "-f", dest + ".Z"],
                        capture_output=True)
                    if r0.returncode == 0 and os.path.exists(dest):
                        log(f"  [uncompress] {fname}.Z -> {fname} (no re-download)")
                        return dest
            if os.path.exists(dest + ".part"):
                os.remove(dest + ".part")
            tmp = dest + ".part"
            req = urllib.request.Request(url, headers=headers)
            with urllib.request.urlopen(req, timeout=timeout) as r, \
                    open(tmp, "wb") as f:
                got = 0
                t0 = time.time()
                while True:
                    chunk = r.read(1 << 18)
                    if not chunk:
                        break
                    f.write(chunk)
                    got += len(chunk)
            if size and os.path.getsize(tmp) != size:
                raise IOError(f"size mismatch: {os.path.getsize(tmp)} != {size}")
            os.replace(tmp, dest)
            dt = max(time.time() - t0, 1e-6)
            log(f"  [done] {fname} ({got/1e6:.1f} MB, {got/dt/1e6:.1f} MB/s)")
            return dest
        except Exception as e:
            log(f"  [retry {attempt}/{retries}] {fname or url}: {e}")
            time.sleep(3 * attempt)
    raise RuntimeError(f"failed to download {url}")


def maybe_decompress(paths):
    """Decompress .fits.Z (Unix LZW) via system gzip/uncompress if available."""
    zs = [p for p in paths if p.endswith(".fits.Z")]
    if not zs:
        return
    tool = shutil.which("gzip") or shutil.which("uncompress")
    if not tool:
        log("[decompress] no gzip/uncompress on PATH; leaving .fits.Z as-is")
        return
    for p in zs:
        if tool.endswith("gzip"):
            r = subprocess.run([tool, "-df", p])
        else:
            r = subprocess.run([tool, "-f", p])
        if r.returncode == 0:
            log(f"  [uncompress] {os.path.basename(p)} -> .fits")
        else:
            log(f"  [uncompress] FAILED for {os.path.basename(p)}")


def main():
    ap = argparse.ArgumentParser(
        description="Query + download ESO archive data (public or proprietary).")
    ap.add_argument("--prog-id", help="ESO program id, e.g. 108.23LY.001")
    ap.add_argument("--dp-id", action="append", default=[],
                    help="download specific dataset id(s); repeatable")
    ap.add_argument("--target", help="target name (query filter)")
    ap.add_argument("--instrument", help="instrument, e.g. XSHOOTER")
    ap.add_argument("--night", help="night, e.g. 2021-12-01")
    ap.add_argument("--category",
                    help="keep only rows of this Category (e.g. SCIENCE, CALIB)")
    ap.add_argument("--top", type=int, default=1000, help="max rows (default 1000)")
    ap.add_argument("--outdir", default="downloads", help="output directory")
    ap.add_argument("--username", help="ESO User Portal username (proprietary)")
    ap.add_argument("--password", help="ESO User Portal password (proprietary)")
    ap.add_argument("--credentials-file",
                    default=os.path.expanduser("~/.eso_credentials"),
                    help="file with 'user=' / 'password=' lines; used when "
                         "--username is not given and the file exists")
    ap.add_argument("--list", action="store_true",
                    help="only list matching datasets, don't download")
    ap.add_argument("--dry-run", action="store_true",
                    help="resolve file links but don't fetch data")
    ap.add_argument("--no-decompress", action="store_true",
                    help="skip decompressing .fits.Z -> .fits")
    args = ap.parse_args()

    if not args.prog_id and not args.dp_id:
        ap.error("give --prog-id or --dp-id")
    if args.username and not args.password:
        ap.error("--username requires --password")
    # fall back to credentials file (never echoed, never in ps output)
    if not args.username and os.path.isfile(args.credentials_file):
        cred = {}
        for line in open(args.credentials_file):
            line = line.strip()
            if "=" in line and not line.startswith("#"):
                k, v = line.split("=", 1)
                cred[k.strip()] = v.strip()
        if cred.get("user") and cred.get("password"):
            args.username, args.password = cred["user"], cred["password"]
            log("[auth] using credentials file")

    # 1) collect dataset ids
    if args.dp_id:
        rows = [{"dp_id": d, "category": "", "access": "?", "object": "",
                 "prog_id": "", "instrument": "", "type": "", "exptime": "",
                 "mjd_obs": ""} for d in args.dp_id]
    else:
        rows = query_archive(prog_id=args.prog_id, target=args.target,
                             instrument=args.instrument, night=args.night,
                             top=args.top)
    if args.category:
        rows = [r for r in rows if r["category"] == args.category.upper()]
    if not rows:
        log("No datasets matched. (Check --prog-id spelling; note the archive "
            "param is prog_id, not progid.)")
        sys.exit(1)

    log(f"\n[datasets] {len(rows)} selected:")
    for r in rows:
        log(f"  {r['dp_id']:<32} {r['category']:<14} {r['type']:<22} "
            f"{r['access']}")

    if args.list:
        return

    # 2) download portal request
    rid = make_request([r["dp_id"] for r in rows])
    report_size(rid)
    links = get_links(rid)
    if not links:
        log("[error] portal returned no file links.")
        sys.exit(2)
    log(f"\n[links] {len(links)} files to fetch")
    blocked = [u for u, ok, _ in links if not ok]
    if blocked:
        log(f"[warn] {len(blocked)} file(s) proprietary/inaccessible"
            f"{' — need --username/--password' if not args.username else ''}")

    if args.dry_run:
        for u, ok, cat in links:
            log(f"  {'OK ' if ok else 'BLK'} {u}  [{cat}]")
        return

    # 3) download
    os.makedirs(args.outdir, exist_ok=True)
    auth = auth_header(args.username, args.password) if args.username else None
    paths, failed = [], []
    for u, ok, cat in links:
        if not ok and not args.username:
            failed.append(u)
            continue
        try:
            paths.append(download_one(u, args.outdir, auth=auth))
        except Exception as e:
            log(f"  [FAILED] {u}: {e}")
            failed.append(u)

    # 4) optional decompression
    if not args.no_decompress:
        maybe_decompress(paths)

    log(f"\n[result] downloaded {len(paths)}/{len(links)} files "
        f"to {os.path.abspath(args.outdir)}")
    if failed:
        log(f"[result] {len(failed)} failed/blocked:")
        for f in failed:
            log(f"  - {f}")
        sys.exit(3)


if __name__ == "__main__":
    main()
