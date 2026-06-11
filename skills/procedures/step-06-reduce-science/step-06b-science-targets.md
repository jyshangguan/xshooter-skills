# Step 6B: Reduce Science Targets with Flux Calibration

**Purpose:** Reduce science target observations and apply flux calibration using response curves from Step 6A.

---

## Prerequisites

**Before proceeding, verify you have completed Step 6A:**

```bash
# Response curves exist (required for flux calibration)
ls red/response/*/FLUX_SLIT_MERGE1D_*.fits
# Expected: FLUX_SLIT_MERGE1D files for UVB, VIS, NIR

# Response files are valid
test -f red/response/UVB/FLUX_SLIT_MERGE1D_UVB.fits
test -f red/response/VIS/FLUX_SLIT_MERGE1D_VIS.fits
test -f red/response/NIR/FLUX_SLIT_MERGE1D_NIR.fits
# Expected: All files exist

# Raw file list contains science target frames
grep "OBJECT" raw_filelist.txt | head -3
# Expected: Science target frames listed
```

**If response curves don't exist:** Return to [Step 6A: Flux Standard Reduction](step-06a-flux-standard.md)

**If no science target frames found:** Check your raw_filelist.txt

---

## Create SOF Files

Generate SOF files and reduction scripts for science targets:

```bash
python scripts/make_full_sof.py raw_filelist.txt calib_filelist.txt
```

**This creates:**
- SOF files in `sof/byarm/`
- Master reduction script: `run_scired.sh`

---

## Run Reduction

Execute the science reduction:

```bash
./run_scired.sh
```

This script runs all arms sequentially.

---

## Output Products

**Location:** `red/science/<ARM>/`

**Key files:**
- `SCI_SLIT_FLUX_MERGE1D_<ARM>.fits` - 1D flux-calibrated science spectrum ⭐
- `SCI_SLIT_MERGE1D_<ARM>.fits` - Non-flux-calibrated spectrum
- `SCI_SLIT_FLUX_ORDER1D_<ARM>.fits` - Per-order flux-calibrated spectra

The `SCI_SLIT_FLUX_MERGE1D` file is your final, flux-calibrated spectrum.

---

## What the Recipe Does

The `xsh_scired_slit_nod` recipe:
1. Applies bias, flat, and wavelength calibration
2. Performs pair subtraction (NODDING mode)
3. Extracts 1D and 2D spectra
4. **Automatically applies response curves** from `red/response/` for flux calibration

**Automatic flux calibration:** The scripts automatically find and apply the response curves created in Step 6A.

---

## Verifying Flux Calibration

Check that flux calibration was applied:

```bash
# Response files should exist
ls red/response/*/FLUX_SLIT_MERGE1D_*.fits

# Science files should be flux-calibrated
ls red/science/*/SCI_SLIT_FLUX_MERGE1D_*.fits
```

If `SCI_SLIT_FLUX` files exist, flux calibration was successful.

---

## Troubleshooting

**Flux calibration not applied**
- Verify response files exist: `ls red/response/*/FLUX_SLIT_MERGE1D_*.fits`
- Ensure Step 6A was completed first

**"Image sizes don't match"**
- Calibration file has different binning than science data
- Ensure calibration files match science data binning (1x1, 1x2, 2x2)

---

## Verify Completion

**Before proceeding to Step 7, confirm:**

```bash
# Flux-calibrated science spectra exist
ls red/science/*/SCI_SLIT_FLUX_MERGE1D_*.fits
# Expected: SCI_SLIT_FLUX_MERGE1D files for UVB, VIS, NIR

# Science files are valid FITS
file red/science/*/SCI_SLIT_FLUX_MERGE1D_*.fits
# Expected: "FITS image data" or similar

# Verify flux calibration was applied (vs non-flux-calibrated)
ls red/science/*/SCI_SLIT_FLUX_MERGE1D_*.fits
ls red/science/*/SCI_SLIT_MERGE1D_*.fits
# Expected: Both types exist (flux-calibrated and non-flux-calibrated)
```

**✅ Ready for Step 7 when:** Flux-calibrated science spectra exist for all arms.

**⏭️ Skipping telluric correction?** Proceed directly to [Step 8: Visualize Spectra](../step-08-visualize-spectra.md)

---

## Next Step

With science spectra reduced, proceed to [Step 7: Telluric Correction](../step-07-telluric-correction.md) (optional for VIS/NIR arms).
