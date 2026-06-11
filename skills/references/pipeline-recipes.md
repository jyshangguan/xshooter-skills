# Pipeline Recipe Reference

**X-Shooter pipeline recipes used in data reduction.**

---

## Recipe Overview

The X-Shooter pipeline uses different recipes for different reduction steps.

---

## Flux Standard Reduction

### xsh_respon_slit_nod
**Purpose:** Reduce flux standard star observations (NODDING mode)

**Input:**
- Standard star frames (STD,FLUX)
- Calibration frames (BIAS, FLAT, WAVE)

**Output:**
- `FLUX_SLIT_MERGE1D_<ARM>.fits` - 1D flux-calibrated standard spectrum
- `FLUX_SLIT_MERGE2D_<ARM>.fits` - 2D flux-calibrated spectrum
- `FLUX_SLIT_ORDER1D_<ARM>.fits` - Per-order 1D spectra
- `RESPONSE_MERGE1D_SLIT_<ARM>.fits` - Instrument response curve (used for science calibration)

**What it does:**
1. Applies bias, flat, and wavelength calibration
2. Performs pair subtraction (NODDING mode)
3. Extracts 1D and 2D spectra
4. Computes instrument response curve using flux standard reference

### xsh_respon_slit_stare
**Purpose:** Reduce flux standard star observations (STARED mode)

Same as `xsh_respon_slit_nod` but for STARED mode observations.

---

## Science Target Reduction

### xsh_scired_slit_nod
**Purpose:** Reduce science target observations (NODDING mode)

**Input:**
- Science frames (OBJECT)
- Calibration frames (BIAS, FLAT, WAVE)
- Response curves (from flux standard reduction)

**Output:**
- `SCI_SLIT_FLUX_MERGE1D_<ARM>.fits` - 1D flux-calibrated science spectrum
- `SCI_SLIT_MERGE1D_<ARM>.fits` - Non-flux-calibrated spectrum
- `SCI_SLIT_FLUX_ORDER1D_<ARM>.fits` - Per-order flux-calibrated spectra

**What it does:**
1. Applies bias, flat, and wavelength calibration
2. Performs pair subtraction (NODDING mode)
3. Extracts 1D and 2D spectra
4. Applies response curves for flux calibration

### xsh_scired_slit_stare
**Purpose:** Reduce science target observations (STARED mode)

Same as `xsh_scired_slit_nod` but for STARED mode observations.

---

## Telluric Correction

### xsh_molecfit_model
**Purpose:** Generate telluric model using molecfit

**Input:**
- Science spectrum
- Atmospheric parameters (auto-detected from header)

**Output:**
- Model parameters for telluric transmission

### xsh_molecfit_calctrans
**Purpose:** Calculate telluric transmission table

**Input:**
- Model parameters from `xsh_molecfit_model`

**Output:**
- Transmission table for telluric correction

### xsh_molecfit_correct
**Purpose:** Apply telluric correction to science spectrum

**Input:**
- Science spectrum
- Transmission table

**Output:**
- `SCIENCE_TELLURIC_CORR_SCI_SLIT_FLUX_MERGE1D_<ARM>.fits` - Telluric-corrected spectrum

---

## Recipe Selection

The scripts automatically select the appropriate recipe based on:
- DPR.TECH (NODDING vs STARED)
- Data type (flux standard vs science target)
- Telluric correction stage

No manual recipe selection is typically required.

---

## Recipe Documentation

For complete recipe documentation, see:
- ESO X-Shooter Pipeline User Guide
- Recipe documentation: `esorex --help xsh_scired_slit_nod`

---

## See Also

- [Step 6A: Flux Standard Reduction](../procedures/step-06-reduce-science/step-06a-flux-standard.md)
- [Step 6B: Science Target Reduction](../procedures/step-06-reduce-science/step-06b-science-targets.md)
- [Step 7: Telluric Correction](../procedures/step-07-telluric-correction.md)
