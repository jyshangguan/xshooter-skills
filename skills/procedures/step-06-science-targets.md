# Step 6: Reduce Science Targets with Flux Calibration

**Purpose:** Reduce science target observations and apply flux calibration using response curves from Step 5.

---

## Prerequisites

## ⚠️ Check Todo List First

**⚠️ CRITICAL:** Before starting ANY work, check your todo.md:

```bash
# Verify todo list exists
test -f todo.md || echo "ERROR: todo.md not found. Return to Step 3 to create it."

# Check current step
grep "← \*\*CURRENT\*\*" todo.md
# Expected: Should show "Step 6 ← **CURRENT**"

# If it shows a different step, you're on the wrong step!
```

**⚠️ REMEMBER:** Always check todo list at the BEGINNING of EVERY step!

---

## Verify Previous Step Completion

**Before proceeding, verify you have completed Step 5:**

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

**If response curves don't exist:** Return to [Step 5: Flux Standard Reduction](step-05-flux-standard.md)

**If no science target frames found:** Check your raw_filelist.txt

---

## Note on Binning Differences

**⚠️ Binning differences are NOT a problem!**

Calibration files may have different binning than your science frames. For example:
- MASTER calibrations from 2019-06-27 with binning 1×2
- Science frames from 2019-06-26 with binning 1×1

**The X-Shooter pipeline handles this automatically** by resampling calibrations to match the science data format. You do not need to find calibrations with matching binning - the pipeline takes care of this.

**Examples that work fine:**
- 1×2 calibrations with 1×1 science data ✅
- Different binning across observation dates ✅
- Any combination of binning values ✅

**Note:** Proceed with reduction even when calibration and science binning differ.

---

## Create SOF Files

Generate SOF files and reduction scripts for science targets:

```bash
python scripts/make_full_sof.py raw_filelist.txt calib_filelist.txt
```

**This creates:**
- SOF files in `sof/byarm/`
- Master reduction script `run_scired.sh` in your working directory

**Note:** When you run `./run_scired.sh`, it will automatically create `red/science/` and `logs/science/` directories.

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

**Automatic flux calibration:** The scripts automatically find and apply the response curves created in Step 5.

**How flux calibration works:**
- Response files: `red/response/FLUX_SLIT_MERGE1D_<ARM>.fits` (created in Step 5)
- SOF file tag: `RESPONSE_MERGE1D_SLIT_<ARM>` (used in generated SOF files)
- The pipeline reads the SOF file, finds the response file by tag, and applies flux calibration
- Output: `red/science/<ARM>/SCI_SLIT_FLUX_MERGE1D_<ARM>.fits` (flux-calibrated spectrum)

**Note:** The make_full_sof.py script automatically handles the tag conversion - it finds the FLUX_SLIT_MERGE1D files and tags them as RESPONSE_MERGE1D_SLIT in the SOF.

---

## Verifying Flux Calibration

Check that flux calibration was applied:

```bash
# Response curves should exist (from Step 5)
ls red/response/*/FLUX_SLIT_MERGE1D_*.fits

# Science files should be flux-calibrated
ls red/science/*/SCI_SLIT_FLUX_MERGE1D_*.fits
```

If `SCI_SLIT_FLUX` files exist, flux calibration was successful.

---

## Troubleshooting

**Flux calibration not applied**
- Verify response files exist: `ls red/response/*/FLUX_SLIT_MERGE1D_*.fits`
- Ensure Step 5 was completed first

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

**⏭️ Only skip telluric correction if:**
- Molecfit is not available (check Step 0 setup)
- Working with UVB-only data
- Specifically advised to skip by your science advisor

**Otherwise, proceed to [Step 7: Telluric Correction](step-07-telluric-correction.md)** to remove atmospheric absorption features.

---

## Create Results Report

**⚠️ CRITICAL:** After completing science reduction, create a comprehensive results report.

A comprehensive results report documents your entire reduction workflow and provides a complete record for future reference and publication purposes.

```bash
# Copy the comprehensive template to your working directory
cp /path/to/xshooter-skills/skills/templates/reduction_summary_template.md reduction_summary.md

# Edit the template with your specific information
vim reduction_summary.md
```

**The comprehensive template includes:**
- Dataset overview (frames, calibrations, telluric correction)
- Detailed workflow completion status for all steps
- Final products with file locations and specifications
- Data quality assessment and validation checks
- Technical details (software, observations, processing method)
- Telluric correction impact analysis (if applicable)
- Recommendations for next steps and scientific analysis
- Summary with best products for scientific use

**Alternatively, create a basic report:**
```bash
# Create a simple results.md with key information
cat > results.md << 'EOF'
# X-Shooter Data Reduction Report

**Target:** [Target Name]
**Observation Date:** [YYYY-MM-DD]
**Observation Mode:** [NODDING/STARED]
**Reduced by:** [Your Name]
**Date Reduced:** $(date +%Y-%m-%d)

---

## Data Summary

| Arm | Science Frames | Output File |
|-----|---------------|-------------|
| UVB | [N] | SCI_SLIT_FLUX_MERGE1D_UVB.fits |
| VIS | [N] | SCI_SLIT_FLUX_MERGE1D_VIS.fits |
| NIR | [N] | SCI_SLIT_FLUX_MERGE1D_NIR.fits |

EOF

echo "✅ Created results.md (basic version)"
echo "💡 Consider using the comprehensive template for publication-quality reporting"
```

**⚠️ REMEMBER:** The reduction summary provides a complete record of your workflow for:
- Future reference and reproducibility
- Publication methods sections
- Collaboration with other researchers
- Quality assessment and validation

---

## Update Todo List

**⚠️ CRITICAL:** Before proceeding to Step 7, update your todo.md:

```bash
# Mark Step 6 as complete and update current step to 7
sed -i '' 's/\- \[ \] Step 6/\- [x] Step 6/' todo.md
sed -i '' 's/Step 6 ← **CURRENT**/Step 7 ← **CURRENT**/' todo.md
sed -i '' 's/Step 6 - Science Target Reduction/Step 7 - Telluric Correction/' todo.md
sed -i '' 's/Next: Step 6/Next: Step 7/' todo.md
sed -i '' 's/Completed: 6\/8/Completed: 7\/8/' todo.md

# Verify the update
grep "← \*\*CURRENT\*\*" todo.md
# Should show: "Step 7 ← **CURRENT**"

# ⏭️ If skipping telluric correction, update to Step 8:
# sed -i '' 's/Step 7 ← **CURRENT**/Step 8 ← **CURRENT**/' todo.md
# sed -i '' 's/Step 7 - Telluric Correction/Step 8 - Visualize Spectra/' todo.md
# sed -i '' 's/Next: Step 7/Next: Step 8/' todo.md
```

**⚠️ REMEMBER:** Always update todo.md after completing each step!

---

## Next Step

With science spectra reduced, proceed to [Step 7: Telluric Correction](step-07-telluric-correction.md) (recommended for VIS/NIR arms to remove atmospheric absorption).
