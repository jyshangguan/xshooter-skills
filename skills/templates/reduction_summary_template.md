# X-Shooter Data Reduction Summary Report

**Target:** [Target Name]  
**Observation Date:** [YYYY-MM-DD]  
**Observation Mode:** [NODDING/STARED]  
**Reduction Date:** [YYYY-MM-DD]  
**Pipeline Version:** X-shooter [version]  

---

## Dataset Overview

### Science Frames ([N] frames)
- **UVB:** [N] OBJECT_SLIT_[NODDING/STARED] frames
- **VIS:** [N] OBJECT_SLIT_[NODDING/STARED] frames  
- **NIR:** [N] OBJECT_SLIT_[NODDING/STARED] frames

### Calibration Frames Used
- **BIAS frames:** [N] (across all arms)
- **FLAT frames:** [N] (across all arms)
- **DARK frames:** [N] (NIR only)
- **WAVE calibration:** Available for all arms
- **ORDERDEF tables:** Available for all arms
- **Response curves:** [Self-generated/ESO-provided/Calibration file] for all arms

### Telluric Correction
- **Telluric standard stars observed:** [N] frames ([N] VIS, [N] NIR)
- **Telluric correction method:** [ESO molecfit/Standard star division/Not applied]
- **Status:** [✅ Applied to VIS and NIR arms / ⏭️ Skipped - reason]
- **Processing:** [Atmospheric absorption removed using molecfit modeling / Not applicable]

---

## Reduction Workflow Completed

### Step 0: Setup ✅
- Configured XSHOOTER_STATIC_CALIB_DIR and TELLURICCORRDIR
- Verified esorex and pipeline installation
- Checked molecfit availability

### Step 1: File Organization ✅
- Created `raw/` and `unrelated/` directories
- Organized [N] FITS files into `raw/`
- Moved [N] auxiliary files to `unrelated/`

### Step 2: Frame Identification ✅
- Generated `raw_filelist.txt` ([N] science frames)
- Generated `calib_filelist.txt` ([N] calibration frames)
- Diagnosed frame types using `inspect_frames.py`
- Identified: [Summary of frame types]

### Step 3: Flux Standard Reduction [✅ / ⏭️ SKIPPED]
- **Status:** [Completed / Skipped - reason]
- **Response curves:** [Self-generated from flux standards / ESO-provided / Calibration database]
- **Flux standard stars:** [List of standards used]
- **Files:** FLUX_SLIT_MERGE1D for UVB, VIS, NIR
- **Quality:** [Comments on response curve quality]

### Step 4: Science Target Reduction ✅
- Created SOF files for all three arms (UVB, VIS, NIR)
- Executed `xsh_scired_slit_[nod/stared]` recipe for each arm
- **Processing time:** ~[X] seconds per arm
- **Warnings:** [N] warnings per arm (typical for X-Shooter pipeline)

### Step 5: Telluric Correction [✅ / ⏭️ SKIPPED]
- **Status:** [Completed / Skipped - molecfit unavailable / Skipped - UVB-only / Other reason]
- Created SOF files for telluric correction using `make_xsh_molecfit_sof.py`
- Executed `xsh_molecfit_model` and `xsh_molecfit_correct` recipes
- **Arms processed:** VIS and NIR (UVB doesn't require telluric correction)
- **Method:** ESO molecfit with LBLRTM atmospheric modeling
- **Output:** Telluric-corrected spectra for VIS and NIR arms

### Step 6: Visualization ✅
- Generated flux-calibrated spectrum plot
- Generated telluric-corrected spectrum plot (if applicable)
- **Coverage:** Complete X-Shooter range (300-2480 nm)
- **Format:** PNG plots with combined and individual arm spectra

---

## Final Products

### Primary Science Products ⭐
| Arm | File | Size | Wavelength Range | Data Points | Correction |
|-----|------|------|------------------|-------------|-------------|
| UVB | `red/science/UVB/SCI_SLIT_FLUX_MERGE1D_UVB.fits` | [size] | 299-556 nm | ~12,000 | Flux-calibrated |
| VIS | `red/science/VIS/[SCI_SLIT_FLUX_MERGE1D_VIS.fits / SCIENCE_TELLURIC_CORR_SCI_SLIT_FLUX_MERGE1D_VIS.fits]` | [size] | 534-1020 nm | ~24,000 | [Flux-calibrated / Telluric-corrected ⭐] |
| NIR | `red/science/NIR/[SCI_SLIT_FLUX_MERGE1D_NIR.fits / SCIENCE_TELLURIC_CORR_SCI_SLIT_FLUX_MERGE1D_NIR.fits]` | [size] | 994-2480 nm | ~24,000 | [Flux-calibrated / Telluric-corrected ⭐] |

### Secondary Products (Available in each arm directory)
- `SCI_SLIT_ORDER1D_*.fits` - Order-by-order 1D extracted spectra
- `SCI_SLIT_ORDER2D_*.fits` - Order-by-order 2D rectified spectra
- `SCI_SLIT_MERGE1D_*.fits` - Merged 1D spectra (without flux calibration)
- `SCI_SLIT_MERGE2D_*.fits` - Merged 2D spectra
- `SCI_SLIT_WAVE_MAP_*.fits` - Wavelength calibration maps
- `SCI_SLIT_FLUX_ORDER1D_*.fits` - Flux-calibrated order-by-order 1D spectra
- `SCI_SLIT_FLUX_ORDER2D_*.fits` - Flux-calibrated order-by-order 2D spectra

### Visualization

#### Flux-Calibrated Spectrum
![Flux-Calibrated Spectrum](spectra_[TARGET].png)

*Figure 1: Flux-calibrated X-Shooter spectrum of [TARGET] covering 300-2480 nm. Top panel shows combined spectrum from all three arms (UVB, VIS, NIR). Bottom panels show individual arm spectra.*

#### Telluric-Corrected Spectrum (Final) ⭐
![Telluric-Corrected Spectrum](spectra_[TARGET]_telluric_corrected.png)

*Figure 2: Telluric-corrected X-Shooter spectrum of [TARGET]. VIS and NIR arms have been corrected for atmospheric absorption using ESO's molecfit tool. UVB arm shows flux-calibrated spectrum (no telluric correction needed). This is the recommended spectrum for scientific analysis.*

#### Technical Details
- **Coverage:** Complete X-Shooter range (300-2480 nm)
- **Flux units:** erg/cm²/s/A
- **Telluric correction:** [Applied to VIS (534-1020 nm) and NIR (994-2480 nm) arms / Not applied]
- **Atmospheric features removed:** H₂O, CO₂, CH₄, O₂ absorption bands (if applicable)

---

## Data Quality Assessment

### Pipeline Warnings
- **[N] warnings per arm** during reduction (typical for X-Shooter)
- **[No critical / Some] errors** encountered
- **All products created successfully**

### Spectral Coverage
- **UVB arm:** 299-556 nm ([complete / partial] coverage)
- **VIS arm:** 534-1020 nm ([complete / partial] coverage, overlap with UVB/NIR)
- **NIR arm:** 994-2480 nm ([complete / partial] coverage, overlap with VIS)

### Flux Calibration
- **Applied:** Yes ([using self-generated response curves / using ESO response curves])
- **Quality:** [Response curves from same night / Response curves from different night]
- **Status:** [Optimal / Good / Fair] - [comments on calibration quality]

---

## File Locations

### Input Files
- **Raw science data:** `raw/XSHOO*.fits` ([N] files)
- **Calibration data:** `raw/M.XSHOOTER*.fits` ([N] files)
- **File lists:** `raw_filelist.txt`, `calib_filelist.txt`

### Reduction Products
- **Primary spectra:** `red/science/{UVB,VIS,NIR}/SCI_SLIT_FLUX_MERGE1D_*.fits` (flux-calibrated)
- **Telluric-corrected:** `red/science/{VIS,NIR}/SCIENCE_TELLURIC_CORR_*.fits` (recommended for analysis, if applicable)
- **All products:** `red/science/{UVB,VIS,NIR}/` (30+ files per arm)

### Auxiliary Files
- **SOF files:** `sof/byarm/scired_*.sof` ([N] files)
- **Reduction script:** `run_scired.sh`
- **Plots:** `spectra_[TARGET].png`

---

## Recommendations for Next Steps

### Immediate Analysis
1. **Inspect spectrum quality** using the generated plot
2. **Check specific spectral features** of interest
3. **Extract line fluxes** or continuum measurements

### Optional Enhancements
1. [✅ / ⏭️] **Telluric Correction:** [COMPLETED - Applied to VIS and NIR using molecfit / SKIPPED - reason]
2. **Custom Extraction:** Re-extract with different apertures if needed
3. **Barycentric Correction:** Apply radial velocity corrections if needed

### Scientific Use
- **Continuum fitting:** For emission/absorption line analysis
- **Line identification:** Use spectral line databases
- **Redshift measurements:** If target has cosmological or kinematic redshift
- **Spectral synthesis:** Compare with stellar population models

---

## Reduction Validation

### Validation Checks ✅
- [x] All science frames processed
- [x] Flux calibration applied
- [x] All three arms (UVB, VIS, NIR) reduced
- [x] Output products created successfully
- [x] Spectral coverage complete
- [x] Wavelength calibration verified
- [x] [No critical / Some manageable] errors

### Quality Metrics
- **Processing efficiency:** ~[X] MB/sec per arm
- **Data integrity:** All frames processed without loss
- **Calibration quality:** [Same-night / Different-night] calibration used
- **Spectral continuity:** [Good / Fair] overlap between arms

---

## Technical Details

### Software Environment
- **ESO Recipe Execution Tool:** esorex [version]
- **X-Shooter Pipeline:** version [version]
- **Python Scripts:** xshooter-skills [version]
- **Telluric correction:** [molecfit available / Not available]

### Observation Details
- **Instrument:** VLT X-Shooter
- **Mode:** SLIT, [NODDING/STARED]
- **Slit widths:** UVB [X]"x[Y]", VIS [X]"x[Y]", NIR [X]"x[Y]"
- **Integration times:** UVB/VIS [varied/fixed], NIR [X] sec

### Processing Method
- **Frame pairing:** Automatic (NODDING mode) / Not applicable (STARED mode)
- **Background subtraction:** [Pair subtraction (A-B, B-A) / Other method]
- **Extraction:** Optimal extraction
- **Wavelength calibration:** Using calibration frames
- **Flux calibration:** Using [self-generated / ESO] response curves

---

## Telluric Correction Impact

### What Was Corrected (if applicable)

**VIS Arm (534-1020 nm):**
- Removed O₂ A-band (~760 nm)
- Removed H₂O absorption bands throughout
- Cleaner continuum for stellar feature analysis

**NIR Arm (994-2480 nm):**
- Removed strong H₂O absorption bands:
  - ~1.4 μm water band
  - ~1.9 μm water band  
  - ~2.7 μm water band (partial coverage)
- Removed CO₂ absorption features
- Removed CH₄ absorption features
- Much improved signal-to-noise in atmospheric windows

**UVB Arm (299-556 nm):**
- No telluric correction needed (minimal atmospheric absorption)

### Before vs After Telluric Correction (if applicable)

| Aspect | Before | After | Improvement |
|--------|--------|-------|-------------|
| VIS atmospheric bands | Present | Removed | ✅ Clean continuum |
| NIR water bands | Deep absorption | Removed | ✅ Recovered continuum |
| Scientific utility | Limited | Full | ✅ Publication-ready |
| Line measurements | Contaminated | Reliable | ✅ Accurate fluxes |

### Method Used (if applicable)
- **Tool:** ESO molecfit (Line-by-Line Radiative Transfer Model)
- **Atmospheric model:** LBLRTM with local atmospheric parameters
- **Molecular species:** H₂O, CO₂, CH₄, O₂, N₂O, CO, O₃
- **Resolution:** Gaussian fitting with instrument profile
- **Quality:** High-fidelity atmospheric transmission model

---

## Summary

**✅ Reduction Status: [COMPLETE WITH TELLURIC CORRECTION / COMPLETE WITHOUT TELLURIC CORRECTION / PARTIAL - issues]**

Your X-Shooter data for **[TARGET NAME]** has been [successfully / partially] reduced from raw frames to final [telluric-corrected / flux-calibrated] 1D spectra. All three arms (UVB, VIS, NIR) have been processed, yielding [complete / partial] spectral coverage from 300-2480 nm. [Atmospheric absorption has been removed from VIS and NIR arms using ESO's molecfit tool / Telluric correction was not applied].

**Best Products for Scientific Analysis:**
- UVB: `red/science/UVB/SCI_SLIT_FLUX_MERGE1D_UVB.fits` (flux-calibrated)
- VIS: `red/science/VIS/[SCI_SLIT_FLUX_MERGE1D_VIS.fits / SCIENCE_TELLURIC_CORR_SCI_SLIT_FLUX_MERGE1D_VIS.fits]` ([flux-calibrated / telluric-corrected ⭐])
- NIR: `red/science/NIR/[SCI_SLIT_FLUX_MERGE1D_NIR.fits / SCIENCE_TELLURIC_CORR_SCI_SLIT_FLUX_MERGE1D_NIR.fits]` ([flux-calibrated / telluric-corrected ⭐])

**Visualizations:**
- Flux-calibrated: `spectra_[TARGET].png`
- Telluric-corrected (if applicable): `spectra_[TARGET]_telluric_corrected.png` ⭐

**Quality:** [EXCELLENT / GOOD / FAIR] - [Comments on overall data quality: same-night flux calibration, telluric correction applied, no critical errors, complete spectral coverage, etc.]

**Data Ready For:** [Publication-quality analysis / Line measurements / Continuum fitting / Spectral synthesis / Other applications]

---
*Report generated: [YYYY-MM-DD]*
*X-Shooter Data Reduction Workflow*
