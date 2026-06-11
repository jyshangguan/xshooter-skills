# Step 8: Visualize Final Spectra

**Purpose:** Plot and analyze your reduced X-Shooter spectra.

---

## Prerequisites

**Before proceeding, verify you have completed Step 6B:**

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

**If science spectra don't exist:** Return to [Step 6B: Science Targets](step-06-reduce-science/step-06b-science-targets.md)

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

## Next Steps

Congratulations! You've completed the X-Shooter data reduction workflow:

1. ✅ Downloaded files from ESO
2. ✅ Inspected and decompressed files
3. ✅ Organized directory structure
4. ✅ Identified frame types
5. ✅ Processed calibrations
6. ✅ Reduced flux standards
7. ✅ Reduced science targets
8. ✅ Applied telluric correction (optional)
9. ✅ Visualized final spectra

**Your final spectrum:** `SCI_SLIT_FLUX_MERGE1D_<ARM>.fits` in `red/science/<ARM>/`

For additional analysis, see [command-reference.md](../references/command-reference.md) for all available commands.
