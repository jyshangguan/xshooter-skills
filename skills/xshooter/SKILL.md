---
name: xshooter
description: Use this skill when the user asks for "X-Shooter data reduction", "X-Shooter spectra", "flux calibration", "telluric correction", "reduce X-Shooter data", "X-Shooter pipeline", "flux standard reduction", or discusses X-Shooter echelle spectroscopy reduction, ESO X-Shooter instrument, processing X-Shooter FITS data, or organizing X-Shooter files from ESO archive.
version: 1.0.0
---

# X-Shooter Data Reduction Skill

**Description:** Complete X-Shooter echelle spectroscopy data reduction workflow from downloaded ESO files to final flux-calibrated and telluric-corrected spectra.

**Author:** Shangguan Jinyi
**Version:** 1.0.0

---

## When to Use This Skill

Use this skill when you need to:
- Organize X-Shooter files downloaded from ESO archive
- Process static calibration files (biases, flats, waves)
- Reduce X-Shooter spectroscopic data (UVB, VIS, NIR arms)
- Create flux calibration curves from standard stars
- Apply flux calibration to science targets
- Perform telluric correction (VIS and NIR arms)
- Inspect and diagnose X-Shooter frame types
- Visualize X-Shooter 1D spectra

**Complete Workflow Coverage:**
- File organization and directory structure
- Calibration frame processing
- Science target reduction
- Flux calibration
- Telluric correction (optional)

---

## Complete Reduction Workflow

### Step 1: Download Files from ESO Archive

Use the ESO archive to retrieve your X-Shooter data:
1. Visit `http://archive.eso.org/cms.html`
2. Select your observation date range and instrument (X-Shooter)
3. Download all associated files (raw data + calibrations)

### Step 2: Inspect and Decompress Downloaded Files

Before organizing files into the directory structure, inspect the downloaded data and decompress any compressed files.

**ESO raw data is often distributed as `.Z` (Unix compress) or `.gz` files.** Check and decompress them first:

```bash
# Check for compressed files
ls *.Z *.gz 2>/dev/null

# Decompress .Z files (common for ESO data)
for f in *.Z; do uncompress "$f"; done

# Or decompress .gz files if present
for f in *.gz; do gunzip "$f"; done

# Verify all files are now FITS
file *.fits | head
```

**Quick inventory of what you downloaded:**

```bash
# Count files by type using FITS headers
for f in *.fits; do
  echo "$(basename $f)  $(fitsheader -k DPR.TYPE -k SEQ.ARM -k OBS.TARG.NAME $f 2>/dev/null | tail -3 | awk '{print $NF}')"
done | column -t
```

This helps you understand what frames you have before committing to a directory structure. You may discover you're missing calibration frames and need to download more from ESO before proceeding.

### Step 3: Organize Your Downloaded Files

Create the working directory structure:

```bash
# Main directory name format: xshoo_<target>_<date>
mkdir xshoo_target_2019-06-26
cd xshoo_target_2019-06-26

# Create subdirectories
mkdir raw calibrations response science telluric
mkdir raw/UVB raw/VIS raw/NIR
```

**Organize files by Observation Block (OB) and night:**
- Group files by their OB (observation block)
- Within each OB, organize by night
- Keep raw frames in `raw/` subdirectory
- Process calibrations go to `calibrations/`

### Step 4: Define Which Frames You Need

Understand your frame types:

```bash
# Use inspect_frames to diagnose your data
python scripts/inspect_frames.py raw_filelist.txt

# Generate calibration file list
python scripts/inspect_frames.py raw_filelist.txt --output-calib calib_filelist.txt
```

**Required Frame Types:**
- **BIAS** - Bias frames (for all arms)
- **FLAT, LAMP** - Flat field frames (for all arms)
- **WAVE, ORDER** - Wavelength calibration frames (for all arms)
- **DARK** - Dark frames (NIR arm only, optional for NODDING mode)
- **STD,FLUX** - Flux standard star frames
- **OBJECT** - Science target frames

### Step 5: Process Static Calibration Files

Create the calibration file list and process calibrations:

```bash
# First, list your raw files in tab-separated format
# Format: FILE<TAB>OBS.TARG.NAME<TAB>PRO.CATG<TAB>DPR.TYPE<TAB>DPR.TECH<TAB>SEQ.ARM<TAB>DET.DIT<TAB>DET.WIN1.DIT1

# Generate calibration file list
python scripts/inspect_frames.py raw_filelist.txt --output-calib calib_filelist.txt

# The calibration file list should include:
# - BIAS frames
# - FLAT/LAMP frames  
# - WAVECAL frames
# - DARK frames (optional, NIR only)
```

**Important:** For static calibration files, you can use the provided calibrations from ESO. The scripts will automatically locate them based on the header information.

### Step 6: Reduce Science Data

#### 5A: Reduce Flux Standard (Create Response Curves)

```bash
# Create SOF files for flux standard reduction
python scripts/make_response_sof.py raw_filelist.txt calib_filelist.txt

# Run the reduction scripts for each arm
./sof/response/run_nod_EG274_V11.03_2019-06-26_UVB.sh
./sof/response/run_nod_EG274_V11.03_2019-06-26_VIS.sh
./sof/response/run_nod_EG274_V11.03_2019-06-26_NIR.sh
```

**Output:** Response curves in `red/response/<ARM>/`
- `FLUX_SLIT_MERGE1D_<ARM>.fits` - 1D flux-calibrated standard spectrum
- `FLUX_SLIT_MERGE2D_<ARM>.fits` - 2D flux-calibrated spectrum

#### 5B: Reduce Science Targets with Flux Calibration

```bash
# Create SOF files for science reduction
python scripts/make_full_sof.py raw_filelist.txt calib_filelist.txt

# Run the science reduction
./run_scired.sh
```

**Output:** Science spectra in `red/science/<ARM>/`
- `SCI_SLIT_FLUX_MERGE1D_<ARM>.fits` - 1D flux-calibrated science spectrum ⭐
- `SCI_SLIT_FLUX_MERGE1D_<ARM>.fits` - Non-flux-calibrated spectrum

### Step 7: Apply Telluric Correction (Optional)

Telluric correction removes atmospheric absorption lines (VIS and NIR only):

```bash
# Generate molecfit SOF files
python scripts/make_xsh_molecfit_sof.py \
  --reduction-root $(pwd) \
  --telluriccorrdir /opt/local/

# Run telluric correction
./red/telluric_molecfit/run_molecfit.sh
```

**Output:** Telluric-corrected spectra
- `red/telluric_molecfit/<ARM>/SCIENCE_TELLURIC_CORR_SCI_SLIT_FLUX_MERGE1D_<ARM>.fits`
- Soft links automatically created to `red/science/<ARM>/`

### Step 8: Visualize Final Spectra

```bash
# Plot flux-calibrated spectrum
python scripts/plot_spectra.py

# Plot telluric-corrected spectrum
python scripts/plot_spectra.py --tellcorr

# Custom wavelength/flux ranges
python scripts/plot_spectra.py --wavelength-min 400 --wavelength-max 2000

# High-resolution publication figure
python scripts/plot_spectra.py --format pdf --dpi 300 --output spectrum.pdf
```

---

## Directory Structure

### Recommended Working Directory Layout

```
xshoo_target_2019-06-26/
├── raw/                          # Raw FITS files from ESO
│   ├── UVB/
│   ├── VIS/
│   └── NIR/
├── calibrations/                 # Processed calibration files
│   ├── MASTER_BIAS_UVB.fits
│   ├── MASTER_FLAT_SLIT_UVB.fits
│   ├── DISP_TAB_UVB.fits
│   └── ORDER_TAB_EDGES_SLIT_UVB.fits
├── sof/                          # SOF files for pipeline recipes
│   ├── response/
│   └── byarm/
├── red/                          # Reduced data products
│   ├── response/                 # Flux standard outputs
│   │   ├── UVB/
│   │   ├── VIS/
│   │   └── NIR/
│   ├── science/                  # Science target outputs
│   │   ├── UVB/
│   │   ├── VIS/
│   │   └── NIR/
│   └── telluric_molecfit/       # Telluric correction outputs
│       ├── UVB/
│       ├── VIS/
│       └── NIR/
├── logs/                         # Pipeline log files
│   ├── response/
│   │   ├── UVB/
│   │   ├── VIS/
│   │   └── NIR/
│   └── science/
│       ├── UVB/
│       ├── VIS/
│       └── NIR/
├── raw_filelist.txt             # List of raw science frames
├── calib_filelist.txt           # List of calibration frames
└── run_scired.sh                # Science reduction script
```

---

## Input File Format

Both `raw_filelist.txt` and `calib_filelist.txt` are **tab-separated** with headers:

```
FILE	OBS.TARG.NAME	PRO.CATG	DPR.TYPE	DPR.TECH	SEQ.ARM	DET.DIT	DET.WIN1.DIT1
raw/XSHOO.2019-06-26T00:27:31.698.fits	EG274 V11.03		STD,FLUX	ECHELLE,SLIT,NODDING	UVB	120.0
proc_calib/M.XSHOOTER.2019-06-26T11:06:21.776.fits	MASTER_BIAS_UVB	BIAS	IMAGE	UVB
```

### Column Descriptions

| Column | Description | Example |
|--------|-------------|---------|
| FILE | Path to FITS file | `raw/XSHOO.2019-06-26T00:27:31.698.fits` |
| OBS.TARG.NAME | Target name | `Fairall49`, `EG274 V11.03` |
| PRO.CATG | Product category | `MASTER_BIAS_UVB`, `BIAS` |
| DPR.TYPE | Data product type | `OBJECT`, `STD,FLUX`, `BIAS`, `FLAT` |
| DPR.TECH | Observation technique | `ECHELLE,SLIT,NODDING` |
| SEQ.ARM | Arm (UVB/VIS/NIR) | `UVB`, `VIS`, `NIR` |
| DET.DIT | Detector integration time | `120.0`, `89.999996` |

---

## Output Products

### Flux Standard Products (`FLUX_SLIT_*`)
**Location:** `red/response/<ARM>/`
- `FLUX_SLIT_MERGE1D_<ARM>.fits` - 1D flux-calibrated standard spectrum ⭐
- `FLUX_SLIT_MERGE2D_<ARM>.fits` - 2D flux-calibrated spectrum
- `FLUX_SLIT_ORDER1D_<ARM>.fits` - Per-order 1D flux-calibrated spectra

### Science Products (`SCI_SLIT_*`)
**Location:** `red/science/<ARM>/`
- `SCI_SLIT_FLUX_MERGE1D_<ARM>.fits` - 1D flux-calibrated science spectrum ⭐
- `SCI_SLIT_MERGE1D_<ARM>.fits` - Non-flux-calibrated spectrum
- `SCI_SLIT_FLUX_ORDER1D_<ARM>.fits` - Per-order flux-calibrated spectra

### Telluric-Corrected Products
**Location:** `red/telluric_molecfit/<ARM>/`
- `SCIENCE_TELLURIC_CORR_SCI_SLIT_FLUX_MERGE1D_<ARM>.fits` - Telluric-corrected 1D spectrum ⭐

---

## Quick Reference Commands

### Frame Inspection and File List Generation

```bash
# Diagnose frame types in your data
python scripts/inspect_frames.py raw_filelist.txt

# Generate calibration file list
python scripts/inspect_frames.py raw_filelist.txt --output-calib calib_filelist.txt
```

### Flux Standard Reduction

```bash
# Create SOF files and reduction scripts
python scripts/make_response_sof.py raw_filelist.txt calib_filelist.txt

# Run reduction (one script per arm)
./sof/response/run_nod_<TARGET>_<DATE>_UVB.sh
./sof/response/run_nod_<TARGET>_<DATE>_VIS.sh
./sof/response/run_nod_<TARGET>_<DATE>_NIR.sh
```

### Science Target Reduction

```bash
# Create SOF files and reduction scripts
python scripts/make_full_sof.py raw_filelist.txt calib_filelist.txt

# Run all arms
./run_scired.sh
```

### Telluric Correction

```bash
# Setup molecfit
python scripts/make_xsh_molecfit_sof.py \
  --reduction-root $(pwd) \
  --telluriccorrdir /opt/local/

# Run telluric correction
./red/telluric_molecfit/run_molecfit.sh
```

### Spectrum Visualization

```bash
# Basic spectrum plot
python scripts/plot_spectra.py

# Telluric-corrected spectrum
python scripts/plot_spectra.py --tellcorr

# Custom options
python scripts/plot_spectra.py \
  --wavelength-min 400 \
  --wavelength-max 2000 \
  --flux-min 1e-17 \
  --flux-max 1e-13 \
  --format pdf \
  --dpi 300
```

---

## Command-Line Options

### inspect_frames.py

```bash
python scripts/inspect_frames.py raw_filelist.txt [--output-calib calib_filelist.txt]
```

**Options:**
- `filelist` - Input file list (required)
- `--output-calib PATH` - Generate calib_filelist.txt from calibration frames

### make_response_sof.py

```bash
python scripts/make_response_sof.py raw_filelist.txt calib_filelist.txt [OPTIONS]
```

**Options:**
- `--outdir SOF_DIR` - Output directory for SOF files (default: `sof/response`)
- `--prefix PREFIX` - Prefix for SOF files (default: `response`)
- `--target-name NAME` - Filter by specific target name

### make_full_sof.py

```bash
python scripts/make_full_sof.py raw_filelist.txt calib_filelist.txt [OPTIONS]
```

**Options:**
- `--outdir SOF_DIR` - Output directory for SOF files (default: `sof/byarm`)
- `--prefix PREFIX` - Prefix for SOF files (default: `scired`)
- `--script-name NAME` - Name of generated script (default: `run_scired.sh`)

### make_xsh_molecfit_sof.py

```bash
python scripts/make_xsh_molecfit_sof.py --reduction-root PATH [OPTIONS]
```

**Options:**
- `--reduction-root PATH` - Path to reduction directory (required)
- `--arms ARM1 ARM2` - Arms to run: VIS NIR (default: VIS NIR)
- `--telluriccorrdir PATH` - Set TELLURICCORRDIR (pipeline install root)
- `--wave-include-vis WAVES` - WAVE_INCLUDE boundaries for VIS (microns)
- `--wave-include-nir WAVES` - WAVE_INCLUDE boundaries for NIR (microns)

### plot_spectra.py

```bash
python scripts/plot_spectra.py [OPTIONS]
```

**Options:**
- `--data-dir DIR` - Science data directory (default: `red/science`)
- `--tellcorr` - Use telluric-corrected spectra (VIS/NIR only)
- `--target-name NAME` - Target name for plot title (default: auto-detect)
- `--output FILE` - Output plot filename (default: `spectra_<target>.png`)
- `--wavelength-min/min` - Custom wavelength range
- `--flux-min/max` - Custom flux range
- `--figsize W H` - Figure size in inches (default: `12 10`)
- `--dpi DPI` - Figure DPI (default: `150`)
- `--format FORMAT` - Plot format: `png`, `pdf`, or `svg` (default: `png`)

---

## DPR.TYPE and DPR.TECH Values

### DPR.TYPE Values

| Value | Description | Usage |
|-------|-------------|-------|
| `STD,FLUX` | Flux standard star | Response curve creation |
| `OBJECT` | Science target | Science data reduction |
| `BIAS` | Bias frame | Calibration |
| `FLAT` or `LAMP,FLAT` | Flat field | Calibration |
| `DARK` | Dark frame | Calibration (NIR optional) |
| `WAVE` or `LAMP,WAVE` | Wavelength calibration | Calibration |

### DPR.TECH Values

| Value | Description |
|-------|-------------|
| `ECHELLE,SLIT,NODDING` | Nodding mode (default, recommended) |
| `ECHELLE,SLIT,STARED` | Stared mode |

---

## Troubleshooting

### "No flux standard frames found"

**Cause:** DPR.TYPE is not "STD,FLUX" or target name not recognized

**Solution:**
```bash
# Check what DPR.TYPE values you have
python scripts/inspect_frames.py raw_filelist.txt

# Manually verify flux standard frames
grep "STD,FLUX" raw_filelist.txt
```

### "Unrecognized frame tag"

**Cause:** Pipeline expects specific frame tag format

**Solution:** Scripts auto-generate correct tags. Check SOF file:
```bash
cat sof/response/response_*.sof
```

### "Missing MASTER_DARK_NIR"

**Cause:** No dark frame with matching exposure time

**Solutions:**
1. For NODDING mode, dark frames are optional (pair subtraction removes dark current)
2. Create MASTER_DARK_NIR from available darks if needed

### Flux calibration not applied

**Cause:** Response curve files not found or wrong format

**Solution:**
```bash
# Check if response files exist
ls red/response/*/FLUX_SLIT_MERGE1D_*.fits

# The scripts automatically find these files
# If using manual workflow, copy to proc_calib/:
cp red/response/*/FLUX_SLIT_MERGE1D_*.fits proc_calib/
```

### "Image sizes don't match"

**Cause:** Calibration file has different binning than science data

**Solution:** Ensure calibration files match science data binning (1x1, 1x2, 2x2)

---

## Dependencies

### Required Software

**X-Shooter Pipeline (esopipe-xshoo):**
```bash
# Via MacPorts (macOS)
sudo port install esopipe-xshoo esopipe-xshoo-datastatic

# Or from ESO
# Download from: https://www.eso.org/sci/software/pipe_aero.html
```

**Python 3.8+** with packages:
```bash
pip install astropy matplotlib numpy
```

### Pipeline Configuration

The scripts require two path configurations that are specific to your installation. These should be stored in a separate configuration file (not tracked in git) for security and personalization.

**Auto-detect your installation paths:**

```bash
# Run the path detection script (works on macOS and Linux)
python scripts/find_xshoo_paths.py
```

This script will:
- Find the `esorex` executable in your PATH
- Locate the static calibration directory automatically
- Find the molecfit/LBLRTM installation directory
- Print export commands ready to copy into your configuration

**Create your personal configuration file:**

```bash
# Copy the example configuration
cp config.example config.local

# The detection script will show you the correct paths
# Edit config.local with the auto-detected values
```

**Using your configuration:**

```bash
# Source the configuration before running scripts
source config.local

# Or export as environment variables
export XSHOOTER_STATIC_CALIB_DIR="/your/path/to/datastatic/xshoo-3.8.3"
export TELLURICCORRDIR="/your/path/to/xshoo/pipeline"

# Then run telluric correction
python scripts/make_xsh_molecfit_sof.py \
  --reduction-root $(pwd) \
  --telluriccorrdir $TELLURICCORRDIR
```

**Cross-platform compatibility:**
- Works on macOS (MacPorts, homebrew, ESO installation)
- Works on Linux (ESO installation, custom paths)
- Auto-detection handles different installation locations
- Environment variables override any hardcoded defaults

---

## Pipeline Recipe Reference

| Recipe | Purpose | Input | Output |
|--------|---------|-------|--------|
| `xsh_respon_slit_nod` | Reduce flux standard (NODDING) | Std frames + calibrations | FLUX_SLIT products |
| `xsh_respon_slit_stare` | Reduce flux standard (STARED) | Std frames + calibrations | FLUX_SLIT products |
| `xsh_scired_slit_nod` | Reduce science (NODDING) | Science frames + calibrations | SCI_SLIT products |
| `xsh_scired_slit_stare` | Reduce science (STARED) | Science frames + calibrations | SCI_SLIT products |
| `xsh_molecfit_model` | Generate telluric model | Science spectrum | Model parameters |
| `xsh_molecfit_calctrans` | Calculate telluric transmission | Model parameters | Transmission table |
| `xsh_molecfit_correct` | Apply telluric correction | Science spectrum + transmission | Telluric-corrected spectrum |

---

## Tips for Best Results

1. **Download complete datasets**: Always download both science frames AND associated calibrations from ESO
2. **Organize by OB**: Keep files organized by Observation Block for easier tracking
3. **Check frame types first**: Use `inspect_frames.py` before starting reduction
4. **Process flux standards first**: Create response curves before reducing science targets
5. **Verify calibrations**: Ensure you have bias, flat, and wave calibrations for each night
6. **NODDING mode preferred**: Automatic pair subtraction removes dark current
7. **Telluric correction optional**: Only needed for VIS and NIR arms (UVB has no telluric absorption)
8. **Check SOF files**: Verify SOF file contents before running pipeline recipes

---

## Notes

- All scripts handle target names with spaces correctly (tab-separated parsing)
- NODDING mode is the default and recommended observation mode
- Telluric correction soft links are automatically created to `red/science/` directories
- The pipeline creates intermediate products in-place in the current working directory
- Generated run scripts `cd` into each arm directory before calling esorex
- Static calibration files are automatically located by the scripts
