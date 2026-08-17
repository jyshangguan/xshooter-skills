# X-Shooter Nodding-Mode Reduction Pipeline (script suite)

Target-agnostic, header-driven automation of the VLT/X-Shooter slit-nodding
reduction, validated end-to-end on Mrk 1239 (prog 108.23LY.001) against the
ESO official pipeline (≤2% agreement, 0.02 nm wavelength agreement).

## Layout

```
xslib.py                shared library (env, frame selection, SOF, esorex runner)
00_download_science.py  download science frames            -> raw/science/
01_find_calibrations.py discover needed calibrations       -> calib_manifest.json
02_download_calibrations.py download + verify by header    -> raw/calib/
03_mbias.py             xsh_mbias   (UVB, VIS)             -> red/calib/<ARM>/
04_mdark.py             xsh_mdark   (NIR, per-DIT)         -> red/calib/NIR/
05_predict.py           xsh_predict (physical model setup) -> XSH_MOD_CFG_OPT_FMT + ORDER_TAB_GUESS
06_orderpos.py          xsh_orderpos (order tracing)       -> ORDER_TAB_EDGES_SLIT
07_mflat.py             xsh_mflat   (master slit flat)     -> MASTER_FLAT_SLIT
08_wavecal.py           xsh_2dmap   (wavelength solution)  -> WAVE_MAP + DISP_TAB + XSH_MOD_CFG_OPT_2D
09_find_std.py          find + download flux standard      -> raw/std/
10_response.py          xsh_respon_slit_nod (std star)     -> red/response/<ARM>/RESPONSE_MERGE1D_SLIT
11_scired.py            xsh_scired_slit_nod (target)       -> red/science/<ARM>/SCI_SLIT_FLUX_MERGE1D
12_molecfit.py          xsh_molecfit_{model,calctrans,correct} (VIS+NIR)
                                                       -> red/telluric/<ARM>/SCIENCE_TELLURIC_CORR
13_report.py            4-page PDF report                  -> results/reduction_report.pdf
run_all.py              orchestration (--from-stage N to resume)
```

## Workdir convention (raw vs reduced, strictly separated)

```
<workdir>/
  raw/                 UNTOUCHED ESO frames
    science/           target nodding frames
    std/               flux standard frames
    calib/             calibration frames
  red/                 ALL pipeline products
    calib/<ARM>/       master calibrations
    response/<ARM>/    response curves
    science/<ARM>/     flux-calibrated spectra (FINAL PRE-CORRECTION)
    telluric/<ARM>/    molecfit products (FINAL POST-CORRECTION)
    sofs/              generated SOF files
    logs/              esorex logs
    work/              disposable per-recipe workdirs (clean per run)
  results/             deliverables (report PDF, plots, README)
  target.txt, std_star.txt, calib_manifest.json
```

## One-shot usage (new target)

```bash
python3 run_all.py --workdir /path/to/new-target \
  --prog-id 123.45XX.001 [--target "Name"]
```

Resume after a failure: `--from-stage N` (stage numbers = script prefixes).

## Critical implementation notes (all learned from the Mrk1239 run)

1. **Each esorex recipe runs in its own clean workdir.** esorex temp files
   from one arm corrupt later runs in a shared directory.
2. **BP map must match detector binning** (`BP_MAP_RP_UVB_1x1` for 1x1
   science) — mismatch kills mbias/scired with "qual image must have same
   size of data image".
3. **xsh_2dmap requires MULTI-PINHOLE arc frames** (slit arcs fail:
   "fail to find number of pinholes info"). 08_wavecal.py rejects slit arcs.
4. **xsh_2dmap SOF tag for the order table is `ORDER_TAB_EDGES_SLIT_<arm>`**
   (not `ORDER_TAB_EDGES_<arm>`).
5. **xsh_respon_slit_nod requires `RESP_FIT_POINTS_CAT_<arm>`** — without it
   the "response" is just the std spectrum and flux calibration fails
   downstream in xsh_flux_calibrate2D.
6. **NIR needs master darks at every DIT used** (science AND std star DITs
   differ). 04_mdark.py builds all of them.
7. **NIR ON/OFF pairing** (flats, ORDERDEF, FMTCHK, wave arcs) is by
   time order / LAMP6 state, never by filename glob.
8. **molecfit** `WAVE_INCLUDE` defaults follow xshooter-skills; the three
   stages share one workdir and `TELLURICCORRDIR` = the pipeline prefix.

## Environment

The suite uses the source-built pipeline under `eso/pipeline/install`
(esorex 3.13.11, CPL 7.4, xshoo-3.8.3, molecfit-4.4.4). No root needed.
Python deps (astropy/matplotlib) from `eso/venv`.
