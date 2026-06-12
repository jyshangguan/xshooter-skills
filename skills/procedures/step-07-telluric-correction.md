# Step 7: Apply Telluric Correction (Recommended)

**Purpose:** Remove atmospheric absorption lines from VIS and NIR arm spectra.

**⚠️ IMPORTANT:** Telluric correction is strongly recommended for VIS and NIR data to:
- Remove atmospheric absorption features (O₂, H₂O, CO₂, etc.)
- Improve flux calibration accuracy
- Enable accurate continuum fitting and line analysis
- Produce publication-quality spectra

**Skip only if:**
- Molecfit is not installed (check in Step 0)
- Working with UVB-only data (telluric effects minimal)
- Specifically instructed to skip by your science advisor

---

## Prerequisites

## ⚠️ Check Todo List First

**⚠️ CRITICAL:** Before starting ANY work, check your todo.md:

```bash
# Verify todo list exists
test -f todo.md || echo "ERROR: todo.md not found. Return to Step 3 to create it."

# Check current step
grep "← \*\*CURRENT\*\*" todo.md
# Expected: Should show "Step 7 ← **CURRENT**"

# If it shows a different step, you're on the wrong step!
# If skipping telluric correction, update todo to Step 8 first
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

**Before proceeding, verify you have completed Step 6:**

```bash
# Science spectra exist
ls red/science/*/SCI_SLIT_FLUX_MERGE1D_*.fits
# Expected: SCI_SLIT_FLUX_MERGE1D files for UVB, VIS, NIR

# VIS and NIR spectra exist (required for telluric correction)
test -f red/science/VIS/SCI_SLIT_FLUX_MERGE1D_VIS.fits
test -f red/science/NIR/SCI_SLIT_FLUX_MERGE1D_NIR.fits
# Expected: Both files exist

# Pipeline configuration is set
echo $TELLURICCORRDIR
# Expected: Path to telluric correction directory (not empty)
```

**If science spectra don't exist:** Return to [Step 6: Science Targets](step-06-science-targets.md)

**If TELLURICCORRDIR is not set:** See [dependencies.md](../dependencies.md) for configuration

---

## Understanding Telluric Correction

**What it does:**
- Removes atmospheric absorption features (telluric lines)
- Uses molecfit to model atmospheric transmission
- Applies correction to science spectra

**When needed:**
- **VIS arm:** For precise atmospheric line removal
- **NIR arm:** Strongly recommended (heavy telluric absorption)
- **UVB arm:** Not needed (minimal telluric absorption)

**Optional but recommended** for VIS and NIR data.

---

## Generate Molecfit SOF Files

```bash
# Make sure you've sourced your config.local first
source config.local

python scripts/make_xsh_molecfit_sof.py \
  --reduction-root $(pwd)
```

**Options:**
- `--reduction-root PATH` - Path to reduction directory (required)
- `--arms ARM1 ARM2` - Arms to run: VIS NIR (default: VIS NIR)
- `--telluriccorrdir PATH` - Set TELLURICCORRDIR (optional, uses $TELLURICCORRDIR if not set)
- `--wave-include-vis WAVES` - WAVE_INCLUDE boundaries for VIS (microns)
- `--wave-include-nir WAVES` - WAVE_INCLUDE boundaries for NIR (microns)

---

## Run Telluric Correction

```bash
./red/telluric_molecfit/run_molecfit.sh
```

This runs the molecfit pipeline in three stages:
1. `xsh_molecfit_model` - Generate telluric model
2. `xsh_molecfit_calctrans` - Calculate transmission table
3. `xsh_molecfit_correct` - Apply correction to science spectra

---

## Output Products

**Location:** `red/telluric_molecfit/<ARM>/`

**Key file:**
- `SCIENCE_TELLURIC_CORR_SCI_SLIT_FLUX_MERGE1D_<ARM>.fits` - Telluric-corrected 1D spectrum ⭐

**Soft links:** Automatically created to `red/science/<ARM>/` for convenience.

---

## Configuration

**Telluric correction requires:**
- Molecfit installation (via esopipe-xshoo)
- LBLRTM data files
- Correct TELLURICCORRDIR setting

See [dependencies.md](../dependencies.md) for setup details.

---

## Troubleshooting

**"TELLURICCORRDIR not set"**
- Source your configuration: `source config.local`
- Or export: `export TELLURICCORRDIR="/path/to/pipeline"`

**Molecfit fails**
- Verify molecfit is installed: `which molecfit`
- Check LBLRTM data files are present

---

## Verify Completion

**Before proceeding to Step 8, confirm:**

```bash
# Telluric-corrected spectra exist for VIS and NIR
ls red/telluric_molecfit/VIS/SCIENCE_TELLURIC_CORR_*.fits
ls red/telluric_molecfit/NIR/SCIENCE_TELLURIC_CORR_*.fits
# Expected: Telluric-corrected files for VIS and NIR

# Soft links were created to science directory
ls -la red/science/VIS/SCIENCE_TELLURIC_CORR_*.fits
ls -la red/science/NIR/SCIENCE_TELLURIC_CORR_*.fits
# Expected: Soft links to telluric_molecfit files

# Telluric files are valid FITS
file red/telluric_molecfit/*/SCIENCE_TELLURIC_CORR_*.fits
# Expected: "FITS image data" or similar
```

**✅ Ready for Step 8 when:** Telluric-corrected spectra exist for VIS and NIR arms.

**⏭️ If molecfit was not available:**
- Proceed to [Step 8: Visualize Spectra](step-08-visualize-spectra.md) with flux-calibrated spectra
- Note in your results report that telluric correction was not applied
- Your spectra will contain atmospheric absorption features

---

## Update Todo List

**⚠️ CRITICAL:** Before proceeding to Step 8, update your todo.md:

```bash
# Mark Step 7 as complete and update current step to 8
sed -i '' 's/\- \[ \] Step 7/\- [x] Step 7/' todo.md
sed -i '' 's/Step 7 ← **CURRENT**/Step 8 ← **CURRENT**/' todo.md
sed -i '' 's/Step 7 - Telluric Correction/Step 8 - Visualize Spectra/' todo.md
sed -i '' 's/Next: Step 7/Next: Step 8/' todo.md
sed -i '' 's/Completed: 7\/8/Completed: 8\/8/' todo.md

# Verify the update
grep "← \*\*CURRENT\*\*" todo.md
# Should show: "Step 8 ← **CURRENT**"

# ⏭️ If you skipped telluric correction, mark it as skipped:
# sed -i '' 's/\- \[ \] Step 7/\- [~~SKIPPED~~] Step 7/' todo.md
```

**⚠️ REMEMBER:** Always update todo.md after completing each step!

---

## Next Step

With telluric correction complete, proceed to [Step 8: Visualize Spectra](step-08-visualize-spectra.md) to plot your results.

**If you skipped telluric correction** (molecfit not available), proceed directly to Step 8 with your flux-calibrated spectra. Note in your results report that telluric correction was not applied.
