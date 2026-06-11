# Step 5: Reduce Flux Standard (Create Response Curves)

**Purpose:** Reduce flux standard star observations to create response curves for flux calibration.

---

## Prerequisites

## ⚠️ Check Todo List First

**⚠️ CRITICAL:** Before starting ANY work, check your todo.md:

```bash
# Verify todo list exists
test -f todo.md || echo "ERROR: todo.md not found. Return to Step 3 to create it."

# Check current step
grep "← \*\*CURRENT\*\*" todo.md
# Expected: Should show "Step 5 ← **CURRENT**"

# If it shows a different step, you're on the wrong step!
```

**⚠️ REMEMBER:** Always check todo list at the BEGINNING of EVERY step!

---

## ⚠️ Document Problems

**If you encounter any issues during this step, document them in problem_note.md:**

```bash
# Example problem entry:
cat >> problem_note.md << 'EOF'

## Problem [N]: [Brief Title]

### What happened
[Describe the issue]

### Fix applied
[How you resolved it]

### Status
- [x] Resolved

EOF
```

---

## Verify Previous Step Completion

**Before proceeding, verify you have completed Step 4:**

```bash
# Calibration file list exists (from Step 4)
test -f calib_filelist.txt
# Expected: File exists

# Raw file list contains flux standard frames
grep "STD,FLUX" raw_filelist.txt | head -3
# Expected: Flux standard frames listed

# All calibration types available
grep -E "BIAS|FLAT|WAVE" calib_filelist.txt | cut -f4 | sort -u
# Expected: BIAS, FLAT, WAVE types
```

**If calibration frames are missing:** Return to [Step 4: Identify Frames](step-04-identify-frames.md)

**If no flux standard frames found:** Check [Step 4 troubleshooting](step-04-identify-frames.md)

**Note:** Output directories (`red/`, `sof/`, etc.) will be created automatically by the Python scripts.

---

## Why Flux Standards First?

Flux standards (like EG274) must be reduced BEFORE science targets because:
1. Response curves are needed to flux-calibrate science data
2. The same response curves apply to all science targets observed with the same instrument setup
3. Processing standards first verifies your calibration setup works

---

## Create SOF Files

Generate SOF files and reduction scripts for flux standard:

```bash
python scripts/make_response_sof.py raw_filelist.txt calib_filelist.txt
```

**This creates:**
- SOF files in `sof/response/`
- Bash reduction scripts in your working directory (named `run_nod_<TARGET>_<DATE>_<ARM>.sh`)

**Note:** The generated bash scripts will automatically create `red/response/` and `logs/response/` directories when you run them.

---

## Run Reduction

Execute the reduction scripts for each arm (from your working directory):

```bash
./run_nod_<TARGET>_<DATE>_UVB.sh
./run_nod_<TARGET>_<DATE>_VIS.sh
./run_nod_<TARGET>_<DATE>_NIR.sh
```

**Example:**
```bash
./run_nod_EG274_V11.03_2019-06-26_UVB.sh
./run_nod_EG274_V11.03_2019-06-26_VIS.sh
./run_nod_EG274_V11.03_2019-06-26_NIR.sh
```

**Note:** These scripts are created in your working directory by `make_response_sof.py`. When you run them, they automatically create the `red/response/` and `logs/response/` directories.

---

## Output Products

**Location:** `red/response/<ARM>/`

**Key files:**
- `FLUX_SLIT_MERGE1D_<ARM>.fits` - 1D flux-calibrated standard spectrum ⭐
- `FLUX_SLIT_MERGE2D_<ARM>.fits` - 2D flux-calibrated spectrum
- `FLUX_SLIT_ORDER1D_<ARM>.fits` - Per-order 1D flux-calibrated spectra

These response curves are automatically used in Step 6 for flux calibration.

---

## What the Recipe Does

The `xsh_respon_slit_nod` recipe:
1. Applies bias, flat, and wavelength calibration
2. Performs pair subtraction (NODDING mode)
3. Extracts 1D and 2D spectra
4. Computes instrument response curve using flux standard reference

---

## Troubleshooting

**"No flux standard frames found"**
- Verify DPR.TYPE = "STD,FLUX" in raw_filelist.txt
- Check target name matches

**Response curve quality issues**
- Verify standard star is appropriate for your observation date
- Check that all calibrations are present

---

## Verify Completion

**Before proceeding to Step 6, confirm:**

```bash
# Response curve products exist for all arms
ls red/response/*/FLUX_SLIT_MERGE1D_*.fits
# Expected: FLUX_SLIT_MERGE1D files for UVB, VIS, NIR

# Response files are valid FITS
file red/response/*/FLUX_SLIT_MERGE1D_*.fits
# Expected: "FITS image data" or similar

# Check response files are not empty
ls -lh red/response/*/FLUX_SLIT_MERGE1D_*.fits
# Expected: File sizes > 0
```

**✅ Ready for Step 6 when:** Response curve files exist for all three arms.

---

## Flux Calibration Frame Tags

**⚠️ Important note on frame tags vs filenames:**

The X-Shooter pipeline uses automatic discovery for response curves. Key points:

- **Output filename:** `FLUX_SLIT_MERGE1D_<ARM>.fits` (what you see in the directory)
- **Frame tag used by pipeline:** Automatically discovered from filename
- **How Step 6 uses response curves:** The `xsh_scired_slit_nod` recipe automatically finds and applies `FLUX_SLIT_MERGE1D_*.fits` files

**Verification of flux calibration in Step 6:**
```bash
# After Step 6 completes, check if flux calibration was applied:
ls red/science/*/SCI_SLIT_FLUX_MERGE1D_*.fits
# Expected: SCI_SLIT_FLUX_MERGE1D files exist (flux-calibrated)

# Compare with non-flux-calibrated version:
ls red/science/*/SCI_SLIT_MERGE1D_*.fits
# Expected: SCI_SLIT_MERGE1D files exist (without flux calibration)
```

**⚠️ Important: Frame tag vs filename distinction:**

The X-Shooter pipeline uses a specific frame tag for response curves:

- **Output filename:** `FLUX_SLIT_MERGE1D_<ARM>.fits` (in `red/response/`)
- **SOF file tag:** `RESPONSE_MERGE1D_SLIT_<ARM>` (required for pipeline to recognize response curves)

**How it works:**
- Step 5 creates response curves named `FLUX_SLIT_MERGE1D_<ARM>.fits`
- Step 6's SOF files must tag these files as `RESPONSE_MERGE1D_SLIT_<ARM>`
- The pipeline then applies flux calibration using the tagged response curves

**Verification:**
```bash
# Check SOF files contain RESPONSE_MERGE1D_SLIT tags
grep "RESPONSE_MERGE1D_SLIT" sof/byarm/scired_*.sof

# Verify response files exist
ls red/response/*/FLUX_SLIT_MERGE1D_*.fits
```

---

## Update Todo List

**⚠️ CRITICAL:** Before proceeding to Step 6, update your todo.md:

```bash
# Mark Step 5 as complete and update current step to 6
sed -i '' 's/\- \[ \] Step 5/\- [x] Step 5/' todo.md
sed -i '' 's/Step 5 ← **CURRENT**/Step 6 ← **CURRENT**/' todo.md
sed -i '' 's/Step 5 - Flux Standard Reduction/Step 6 - Science Target Reduction/' todo.md
sed -i '' 's/Next: Step 5/Next: Step 6/' todo.md
sed -i '' 's/Completed: 5\/8/Completed: 6\/8/' todo.md

# Verify the update
grep "← \*\*CURRENT\*\*" todo.md
# Should show: "Step 6 ← **CURRENT**"
```

**⚠️ REMEMBER:** Always update todo.md after completing each step!

---

## Next Step

With response curves created, proceed to [Step 6: Reduce Science Targets](step-06-science-targets.md) to process your science data.
