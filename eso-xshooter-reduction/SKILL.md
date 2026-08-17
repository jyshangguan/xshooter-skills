---
name: eso-xshooter-reduction
description: "Reduce ESO X-Shooter data end-to-end on no-root Linux."
---

# ESO X-Shooter Reduction (no-root Linux, esorex from source)

Verified working 2026-08-15 on Mrk 1239 (prog 108.23LY.001): raw data →
master calibrations → response curves → flux-calibrated spectra → molecfit
telluric correction. Companion skill: `eso-archive-download` (data retrieval).

## When to Use
User asks to reduce X-Shooter spectra, run xsh_recipes/esorex, or do telluric
correction with molecfit on a Linux box without root.

## ⭐ Primary workflow: the script suite (target-agnostic)
`eso-xshooter-reduction/scripts/` — one Python script per esorex recipe,
validated end-to-end on Mrk 1239 (`data-reduction/xshooter-test/`,
point-by-point ratio 1.000±0.003 vs the manual reduction):
```
xslib.py + 00_download_science.py … 13_report.py + run_all.py
python3 run_all.py --workdir <new-target-dir> --prog-id <ID> [--target NAME]
python3 run_all.py --workdir <dir> --from-stage N   # resume after a fix
```
Workdir layout keeps raw vs reduced strictly separated:
`raw/{science,std,calib}/` (untouched) vs `red/{calib,response,science,
telluric,sofs,logs,work}/<ARM>/` (products) vs `results/` (deliverables).
Script → recipe map: 03 xsh_mbias · 04 xsh_mdark · 05 xsh_predict ·
06 xsh_orderpos · 07 xsh_mflat · 08 xsh_2dmap · 09 std discovery ·
10 xsh_respon_slit_nod · 11 xsh_scired_slit_nod · 12 xsh_molecfit_* ·
13 report. All header-driven frame selection (astropy) — no globs.
Additional pitfalls found in the validation run:
- Daytime pinhole calibrations (FMTCHK/ORDERDEF/WAVE) sit ~0.8 d BEFORE
  night science → search window must be ≥1.5 d, pick the cluster closest
  in time (not the largest).
- Pinhole template name is `...ArcsMultiplePinhole` (not "MultiPinhole").
- esorex recipe params (`--WAVE_INCLUDE=…`) go AFTER the recipe name.
- `ORDER_TAB_EDGES_SLIT_<arm>` comes out of xsh_mflat, not xsh_orderpos.
- Std star frames have DPR.TYPE=`STD,FLUX`; the archive row's Object column
  shows the type, so select by `STD,FLUX` + NODDING mode, then read the star
  name from the downloaded header (`ESO OBS NAME`).
Sections 0–9 below document the environment build and manual recipe details
the scripts implement.

## 0. Environment Layout (reusable across instruments)
```
eso/
├── bin/              dfits, fitsort (compile from granttremblay/eso_fits_tools)
├── toolchain/        no-root gcc/gfortran (extracted .debs)
├── venv/             uv venv with astropy matplotlib numpy
├── pipeline/
│   ├── src/          install_pipelinekit + kits
│   ├── install/      esorex, xshoo-3.8.3, molecfit-4.4.4, LBLRTM data
│   └── build.sh      (see below)
└── data-reduction/<target>/
    ├── data/{raw,std,calib}/   downloaded FITS
    ├── sof/calib/              master-calib SOFs
    ├── red/{calib,response,science,telluric_molecfit}/<ARM>/
    └── select_frames.py, problem_note.md, results.md
```
env.sh must export PATH (install/bin), LD_LIBRARY_PATH (install/lib),
CPL_PLUGINS (install/lib/esopipes-plugins).

## 1. No-root toolchain (critical trick)
```bash
apt-get download gcc-12 cpp-12 gfortran-12 libgcc-12-dev libgfortran-12-dev \
  zlib1g-dev libcurl4-openssl-dev liblapack-dev libblas-dev
dpkg-deb -x <each>.deb eso/toolchain/
# Symlink shared-lib stubs (avoid static-archive link errors):
cd toolchain/usr/lib/gcc/x86_64-linux-gnu/12
ln -sf /usr/lib/x86_64-linux-gnu/{libgomp.so.1,libquadmath.so.0,libitm.so.1,libatomic.so.1,libgcc_s.so.1,libgfortran.so.5} .
# build.sh must export:
#   PATH=toolchain/usr/bin:$PATH  CC=gcc FC=gfortran F77=gfortran
#   CPATH=.../include:.../include/x86_64-linux-gnu
#   LIBRARY_PATH/LD_LIBRARY_PATH=.../lib/x86_64-linux-gnu:.../lib
#   PKG_CONFIG_PATH=.../lib/x86_64-linux-gnu/pkgconfig
# Patch libcurl.pc prefix to the toolchain path.
```

## 2. Install pipelines (esorex-only, no Reflex)
```bash
cd eso/pipeline/src
curl -o install_pipelinekit https://ftp.eso.org/pub/dfs/pipelines/repositories/stable/kit/reflex_cfg/install_pipelinekit_stable
# download xshoo-kit-*.tar.gz and molecfit-kit-*.tar.gz into same dir
# verify with `cksum` against <kit>.tar.gz.cksum (CRC32 format!)
bash install_pipelinekit -ignore_gasgano -makeopts=-j16 $INSTALL_DIR $INSTALL_DIR \
     xshoo-kit-*.tar.gz molecfit-kit-*.tar.gz   # TWO dir args: prefix + calibdir
```
Installer dies if `$INSTALL_DIR/calib` already exists — start from a fresh dir.
Both kits share identical deps (cpl 7.4 etc.) → one prefix, one build.

## 3. Download data
Use `eso_download.py` (eso-archive-download skill). Per-night calib selection:
query `night=<YYYY-MM-DD>&instrument=XSHOOTER` — note ESO "night" blocks run
~12:00 UT to next day ~12:00 UT; a science exposure at 07:00 UT Dec 1 belongs
to night=2021-11-30. The portal's auto-associated-calibrations API
(`/downloadportalapi/calselector/*`) needs an OIDC login token (Basic auth is
NOT enough) — do manual selection by header instead.

## 4. Frame selection — ALWAYS filter by FITS header, never globs
Use astropy; keys (astropy strips the HIERARCH prefix):
`ESO SEQ ARM`, `ESO DPR TYPE`, `ESO DPR TECH`, `ESO TPL ID`,
`ESO DET WIN1 BINX/BINY`, `ESO DET DIT` (NIR) / `ESO DET WIN1 DIT1` (UVB/VIS),
`ESO INS LAMP6 ST` (NIR flat ON/OFF — boolean True/None), `EXPTIME`.
Rules:
- UVB/VIS biases/flats must match SCIENCE binning (1x1) → pick the right
  static BP map: `BP_MAP_RP_{arm}_1x1.fits` (1x2/2x2 variants exist!).
- NIR dark DIT must match the frame being reduced (science 300s, std 200s →
  build TWO master darks).
- NIR flats/arcs come in ON/OFF pairs: classify by LAMP6 ST or by order
  (1st of pair = ON).
- UVB flat needs BOTH lamps: `FLAT_D2_SLIT_UVB` + `FLAT_QTH_SLIT_UVB`.

## 5. Master calibration chain (per arm)
```
UVB/VIS: xsh_mbias → xsh_predict(FMTCHK) → xsh_orderpos → xsh_mflat → xsh_2dmap
NIR:     xsh_mdark → xsh_predict(ON/OFF) → xsh_orderpos(ON/OFF) → xsh_mflat(ON/OFF) → xsh_2dmap(ON/OFF)
```
**Pitfalls (all hit in practice):**
1. `xsh_2dmap` needs **pinhole** arc frames: `DPR.TECH='ECHELLE,MULTI-PINHOLE'`
   (daytime template `XSHOOTER_slt_cal_*ArcsMultiplePinhole`). Night-time arcs
   are `ECHELLE,SLIT` and will fail with "fail to find number of pinholes".
   FMTCHK frames use the SinglePinhole template.
2. xsh_2dmap SOF must include `SPECTRAL_FORMAT_TAB_{arm}` (not documented as
   required, but the recipe crashes without it) and tag
   `ORDER_TAB_EDGES_SLIT_{arm}` (not `ORDER_TAB_EDGES_{arm}`).
3. Mode is auto-detected: include `XSH_MOD_CFG_TAB_{arm}` (static
   `XS_GMCT_110710A_{arm}.fits`) → physical model; predict then outputs
   `XSH_MOD_CFG_OPT_FMT_{arm}` consumed by 2dmap → `XSH_MOD_CFG_OPT_2D_{arm}`.
4. Run each recipe in its OWN clean directory — esorex temp files left in the
   CWD corrupt the next run (symptom: "Image sizes don't match" with another
   arm's dimensions).
5. Static calibs live in `install/share/esopipes/datastatic/xshoo-3.8.3/`
   (63 files: SPECTRAL_FORMAT_TAB, XS_GMCT_*, ThAr/penray line lists,
   BP_MAP_RP_*, star catalogs, response-fit-points, extinction models).

## 6. Flux standard (xsh_respon_slit_nod)
SOF = std frames (`OBJECT_SLIT_NOD_{arm}`) + static tables (SPECTRAL_FORMAT_TAB,
ATMOS_EXT, FLUX_STD_CATALOG=xsh_star_catalog_{arm}) + master cals +
**`RESP_FIT_POINTS_CAT_{arm}` (xsh_response_fit_waves_cat_{arm}.fits)**.
⚠️ Without RESP_FIT_POINTS_CAT the recipe silently skips response computation
("response will not be computed") — xshooter-skills' make_response_sof.py
omits it; add it manually.
Output: `RESPONSE_MERGE1D_SLIT_{arm}.fits` = TABLE (LAMBDA, RESPONSE, OBS,
REF, REF_DIV_OBS). `FLUX_SLIT_MERGE1D_*` is the fluxed star image, NOT the
response function.

## 7. Science (xsh_scired_slit_nod)
SOF tag `RESPONSE_MERGE1D_SLIT_{arm}` MUST point at the response TABLE from
step 6 (pointing it at FLUX_SLIT_MERGE1D fails at cpl_table_overload_window).
Also needs: XSH_MOD_CFG_OPT_2D, DISP_TAB, MASTER_FLAT_SLIT,
ORDER_TAB_EDGES_SLIT, MASTER_BIAS (UVB/VIS) / MASTER_DARK (NIR), ATMOS_EXT.
Outputs: `SCI_SLIT_FLUX_MERGE1D_{arm}.fits` (CRVAL1/CDELT1 nm), ORDER1D/2D,
WAVE_MAP, SLIT_MAP.

## 8. Telluric correction (molecfit, VIS+NIR only)
Use xshooter-skills `make_xsh_molecfit_sof.py --reduction-root <dir>
--telluriccorrdir <install prefix>`; run the generated `run_molecfit.sh` from
an env where esorex + LD_LIBRARY_PATH are set. LBLRTM data ships in
`install/share/molecfit/data/hitran/aer_v_3.8.1.2`. Recipes:
xsh_molecfit_model (fit WAVE_INCLUDE windows) → xsh_molecfit_calctrans →
xsh_molecfit_correct → `SCIENCE_TELLURIC_CORR_SCI_SLIT_FLUX_MERGE1D_{arm}.fits`.

## 9. QA checklist
- Continuum flux level plausible (AGN ~1e-15 erg/s/cm²/Å @ 500nm at z~0.02)
- Arm overlap ratios 0.8–1.1 (UVB/VIS @540-550nm, VIS/NIR @1000-1010nm)
- Negative pixels ≤~1% (nodding residuals)
- Telluric plot: O₂ 760nm & H₂O 1.4/1.9µm bands filled in after correction
- Emission lines present at expected wavelengths (Mrk1239: Hβ, [OIII] 4959/5007,
  Hα, HeI 10830, Paγ, Paβ, Brγ...)

## Reporting convention (per xshooter-skills)
Every reduction writes `problem_note.md` (issues+fixes) and `results.md`
(products+QA) in the working dir.

## Final deliverable: 4-page PDF report (required at end of every reduction)
Generate `<target>_reduction_report.pdf` with exactly these pages
(script template: `make_report_pdf.py` in the Mrk1239 task dir):
1. **Original spectra** (pre-flux-calibration, ADU) — all three arms stacked,
   y-limits from percentiles (0.2/99.8) so lines + continuum both show.
2. **Flux calibration** — 3×3 grid: row 1 = std star fluxed spectra (ADU),
   row 2 = response curves, row 3 = flux-calibrated target spectra.
3. **Telluric correction** (VIS+NIR) — 3×2 grid: row 1 = observed vs
   molecfit model (mflux from BEST_FIT_MODEL_SCI_<arm>.fits, lambda col in
   µm → nm; mask with NaN outside fit windows so separate windows aren't
   line-connected), row 2 = before/after, row 3 = fitted transmission
   (TELLURIC_CORR_<arm>.fits ext 1). Use continuum-scale y-limits
   (percentiles of a wide boxcar-smooth, e.g. 201 px) so the continuum-level
   model isn't squashed by bright emission lines.
4. **Telluric-corrected spectra** — SAME format as page 1 (one full-width
   panel per arm). UVB panel = flux-calibrated (no correction needed);
   VIS/NIR panels = molecfit-corrected spectra.
Files needed: `red/science/<ARM>/SCI_SLIT_MERGE1D_<ARM>.fits` (raw),
`SCI_SLIT_FLUX_MERGE1D_<ARM>.fits` (fluxed),
`red/response/<ARM>/{FLUX_SLIT_MERGE1D,RESPONSE_MERGE1D_SLIT}_<ARM>.fits`,
`red/telluric_molecfit/<ARM>/{BEST_FIT_MODEL_SCI,TELLURIC_CORR,
SCIENCE_TELLURIC_CORR_SCI_SLIT_FLUX_MERGE1D}_<ARM>.fits`.

**Include the same content in the Feishu progress doc**: render PDF pages to
PNG (`pdftoppm -png -r 90`) and insert them after the text blocks. Feishu
image insertion requires a TWO-STEP flow (batch-create with token fails):
1. `POST /docx/v1/documents/{doc}/blocks/{doc}/children` with
   `{"children": [{"block_type": 27, "image": {}}], "index": N}` → get block_id.
2. `POST /drive/v1/medias/upload_all` multipart with
   `parent_type=docx_image, parent_node=<block_id>`.
(`image.align` only accepts 1/2/3.) Upload the PDF itself to the
AstroHermes/ESO drive folder via `/drive/v1/files/upload_all`
(`parent_type=explorer`) and link it in the doc.
