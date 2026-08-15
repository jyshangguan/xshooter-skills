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
- `FLUX_SLIT_MERGE1D_<ARM>.fits` - Instrument response curve (used for science calibration)

**What it does:**
1. Applies bias, flat, and wavelength calibration
2. Performs pair subtraction (NODDING mode)
3. Extracts 1D and 2D spectra
4. Computes instrument response curve using flux standard reference

### xsh_respon_slit_stare
**Purpose:** Reduce flux standard star observations (STARED mode)

**Status: ❌ NOT yet implemented in this skill.** The recipe exists in the
pipeline (`esorex --man xsh_respon_slit_stare`), but `make_response_sof.py`
does not generate SOFs for it. Note it differs from the nod variant: it takes
a single raw STD frame per arm (Tag = `STD_FLUX_SLIT_STARE_<arm>`), requires
`MASTER_DARK` for all arms, and needs `FLUX_STD_CATALOG`, `RESP_FIT_POINTS_CAT`
and `WAVE_TAB_2D` inputs. See [observation-modes.md](observation-modes.md)
for the full input list before extending the skill.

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

**Status: ❌ NOT yet implemented in this skill.** `make_full_sof.py` only
handles NODDING. See [observation-modes.md](observation-modes.md) for the
`xsh_scired_slit_stare` input requirements (raw Tag = `OBJECT_SLIT_STARE_<arm>`,
n == 1 or >= 3 frames) before extending the skill.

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

- [Step 5: Flux Standard Reduction](../procedures/step-05-flux-standard.md)
- [Step 6: Science Target Reduction](../procedures/step-06-science-targets.md)
- [Step 7: Telluric Correction](../procedures/step-07-telluric-correction.md)
