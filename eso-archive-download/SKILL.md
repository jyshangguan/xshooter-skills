---
name: eso-archive-download
description: "Download ESO archive data by program ID via wdb API."
---

# ESO Archive Programmatic Download

Download raw data from the ESO Science Archive (archive.eso.org) by program ID,
instrument, or dataset ID — without a browser. Verified working 2026-08-15
(VLT/X-Shooter program 108.23LY.001, 22/22 files, 105 MB).

## The 4-step pipeline (all endpoints verified)

### 1. QUERY — list datasets
```
GET https://archive.eso.org/wdb/wdb/eso/eso_archive_main/query?prog_id=<PROGRAM_ID>&top=1000&wdbo=html
```
**⚠️ The parameter is `prog_id`, NOT `progid`.** `progid` (and other wrong
names) are silently ignored and the server returns a DEFAULT result set from an
unrelated program — the page still looks valid! Sanity-check: the response page
echoes back `prog_id = <your value>` in the "input parameters" list.

Response is HTML. Parse rows with:
```python
re.findall(r'<TR id="(\d+)" class="([^"]*)">(.*?)</TR>', html, re.S)
```
- `class="public"` → downloadable anonymously; `proprietary` → needs ESO login
- dataset ID (dp_id) is in the checkbox: `value="SAF+XSHOO.2021-12-01T07:08:12.396"`
- `<td>` cells in order: [mark, more, hdr-link, OBJECT, target-ra-dec, prog_id,
  instrument, CATEGORY, TYPE, MODE, dp_id, release_date, TPL_ID, TPL_START,
  exptime, exposure, filter_min, filter_max, MJD-OBS, airmass, seeing]
- Categories for X-Shooter: SCIENCE, CALIB, ACQUISITION

Other useful query params: `target=<name>`, `instrument=XSHOOTER`,
`night=2021-12-01`, `dp_id=<dataset>` (single dataset), `top=N`.

### 2. STORE — create a download portal request
```
POST https://archive.eso.org/downloadportalapi/store
Content-Type: application/json
{"requestedTargets":[{"dpIds":["XSHOO.2021-12-01T07:08:12.396", ...]}]}
→ {"id":"c6eaebd1-ec61-46a9-bbb1-7175fd5d45a5"}
```

### 3. LINKS — get direct file URLs (+ size estimate)
```
GET https://archive.eso.org/downloadportalapi/links/<request-id>
→ {"links":[{"link":"https://dataportal.eso.org/dataPortal/file/<dp_id>",
             "accessible":"TRUE", "filesCategory":{"name":"..."}}]}
```
Size estimate: `GET /downloadportalapi/categories/<request-id>` returns JSON
with `count` and `sizeMB` per category. Use this to warn the user about big
downloads BEFORE fetching.

Also available: `/downloadportalapi/script/<id>` (bash downloader using
anonymous or netrc auth), `/downloadportalapi/proprietary/<id>`.

### 4. FETCH — download each file
```
GET https://dataportal.eso.org/dataPortal/file/<dp_id>
```
- Public data: no auth needed (the generated script uses `username=anonymous`).
- Proprietary data: HTTP Basic auth with ESO User Portal credentials.
- Filename comes from `Content-Disposition: attachment; filename="XSHOO...fits.Z"`
- Files are **Unix-compress (.fits.Z, LZW)** — decompress with `gzip -df`
  (gzip handles .Z) or `uncompress -f`.

## Working script
Copy `scripts/eso_download.py` (attached to this skill) into the task folder.
Python stdlib only — no pip installs needed.

```bash
python3 eso_download.py --prog-id 108.23LY.001 --list                     # list only
python3 eso_download.py --prog-id 108.23LY.001 --outdir data/raw          # everything
python3 eso_download.py --prog-id 108.23LY.001 --category SCIENCE --outdir data/sci
python3 eso_download.py --dp-id XSHOO.2021-12-01T07:08:12.396 --outdir data
python3 eso_download.py --prog-id <ID> --username *** --password ***      # proprietary
```
Script features: retries with backoff, Content-Length verification, skip
already-complete files, automatic .fits.Z → .fits decompression, size report
before download.

## Pitfalls
1. **`progid` vs `prog_id`** — the #1 trap. Wrong param name ⇒ silent wrong results. Always verify the echoed parameter block.
2. The download portal page (`/downloadportal/<id>`) is an Angular SPA — do not try to scrape it; use the `/downloadportalapi/*` JSON endpoints instead.
3. `.fits.Z` is LZW compress, not gzip. `gzip -df` decompresses it, but `python gzip` module cannot.
4. Transient partial transfers happen (observed: size mismatch mid-batch); the script retries and re-validates Content-Length.
5. For large programs, query with `top=1000` (default page size is small) and check `categories` size before downloading hundreds of MB.
6. X-Shooter science exposures come in triplets (UVB+VIS+NIR taken simultaneously) — 12 SCIENCE rows = 4 exposures.

## Verification after download
Check a FITS header contains the right target/program:
```bash
head -c 50000 data/raw/XSHOO.*.fits | grep -aE "OBS TARG NAME|OBS PROG ID"
```
Expect: `HIERARCH ESO OBS TARG NAME = '<target>'` and
`HIERARCH ESO OBS PROG ID = '<program>'`. (Headers span many 2880-byte blocks —
read generously, e.g. first 50 KB.)
