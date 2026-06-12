# Step 8: Visualize Final Spectra

**Purpose:** Plot and analyze your reduced X-Shooter spectra.

---

## Prerequisites

## ⚠️ Check Todo List First

**⚠️ CRITICAL:** Before starting ANY work, check your todo.md:

```bash
# Verify todo list exists
test -f todo.md || echo "ERROR: todo.md not found. Return to Step 3 to create it."

# Check current step
grep "← \*\*CURRENT\*\*" todo.md
# Expected: Should show "Step 8 ← **CURRENT**"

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

**Before proceeding, verify you have completed Step 6 (or Step 7 if telluric correction was applied):**

```bash
# Science spectra exist (flux-calibrated)
ls red/science/*/SCI_SLIT_FLUX_MERGE1D_*.fits
# Expected: SCI_SLIT_FLUX_MERGE1D files for UVB, VIS, NIR

# If telluric correction was applied, check those exist too
ls red/science/*/SCIENCE_TELLURIC_CORR_*.fits 2>/dev/null
# Expected: Telluric-corrected files (if Step 7 was completed)

# Python packages are available
python -c "import matplotlib, astropy, numpy"
# Expected: No import errors
```

**If science spectra don't exist:** Return to [Step 6: Science Targets](step-06-science-targets.md)

**If Python packages missing:** Install with `pip install matplotlib astropy numpy`

---

## Basic Spectrum Plot

Generate a quick plot of your flux-calibrated spectrum:

```bash
python scripts/plot_spectra.py
```

This creates a plot showing all three arms (UVB, VIS, NIR) combined.

---

## Telluric-Corrected Spectrum

If you applied telluric correction in Step 7:

```bash
python scripts/plot_spectra.py --tellcorr
```

This plots the telluric-corrected spectra for VIS and NIR arms.

---

## Custom Wavelength/Flux Ranges

Specify custom ranges for your plot:

```bash
python scripts/plot_spectra.py \
  --wavelength-min 400 \
  --wavelength-max 2000 \
  --flux-min 1e-17 \
  --flux-max 1e-13
```

---

## High-Resolution Publication Figure

Create a high-resolution figure for publication:

```bash
python scripts/plot_spectra.py \
  --format pdf \
  --dpi 300 \
  --output spectrum.pdf
```

---

## Command Options

**Basic options:**
- `--data-dir DIR` - Science data directory (default: `red/science`)
- `--tellcorr` - Use telluric-corrected spectra (VIS/NIR only)
- `--target-name NAME` - Target name for plot title (default: auto-detect)

**Output options:**
- `--output FILE` - Output plot filename (default: `spectra_<target>.png`)
- `--format FORMAT` - Plot format: `png`, `pdf`, or `svg` (default: `png`)
- `--dpi DPI` - Figure DPI (default: `150`)

**Display options:**
- `--figsize W H` - Figure size in inches (default: `12 10`)
- `--wavelength-min/max` - Custom wavelength range
- `--flux-min/max` - Custom flux range

---

## Output Files

**Default:** `spectra_<target>.png`
**Custom:** Use `--output` to specify filename

Supported formats:
- PNG (default) - Quick viewing
- PDF - Publication quality
- SVG - Vector graphics for editing

---

## Verify Completion

**Confirm your visualization was successful:**

```bash
# Plot file was created
ls spectra_*.png
# Expected: Plot file exists

# Plot file is valid image
file spectra_*.png
# Expected: "PNG image data" or similar

# Check file size (should be non-zero)
ls -lh spectra_*.png
# Expected: File size > 0
```

**✅ Workflow complete when:** Plot file exists and displays correctly.

---

## Update Todo List - Mark Workflow Complete

**⚠️ CRITICAL:** After completing Step 8, mark your workflow as complete:

```bash
# Mark Step 8 as complete
sed -i '' 's/\- \[ \] Step 8/\- [x] Step 8/' todo.md
sed -i '' 's/Step 8 ← **CURRENT**/Step 8 ← **COMPLETED**/' todo.md
sed -i '' 's/Completed: 8\/8/Completed: 8\/8 ✅/' todo.md
sed -i '' 's/Status: In Progress/Status: COMPLETED ✅/' todo.md
sed -i '' 's/$(date)/$(date)/' todo.md

# Add completion date
echo "" >> todo.md
echo "**Completed:** $(date)" >> todo.md
echo "**Final Products:**" >> todo.md
echo "- SCI_SLIT_FLUX_MERGE1D_UVB.fits" >> todo.md
echo "- SCI_SLIT_FLUX_MERGE1D_VIS.fits" >> todo.md
echo "- SCI_SLIT_FLUX_MERGE1D_NIR.fits" >> todo.md
echo "- spectra_*.png (visualization)" >> todo.md

# Verify the completion
cat todo.md | tail -15
```

**⚠️ CONGRATULATIONS!** You've completed the X-Shooter data reduction workflow!

**⚠️ IMPORTANT:** Keep this todo.md file as a record of your completed work.

---

## Next Steps

Congratulations! You've completed the X-Shooter data reduction workflow:

1. ✅ Downloaded files from ESO
2. ✅ Inspected and decompressed files
3. ✅ Organized directory structure
4. ✅ Identified frame types
5. ✅ Processed calibrations
6. ✅ Reduced flux standards
7. ✅ Reduced science targets
8. ✅ Applied telluric correction (recommended, skipped if molecfit unavailable)
9. ✅ Visualized final spectra

**Your final spectrum:** `SCI_SLIT_FLUX_MERGE1D_<ARM>.fits` in `red/science/<ARM>/`

For additional analysis, see [command-reference.md](../references/command-reference.md) for all available commands.
