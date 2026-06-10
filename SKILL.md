---
name: xshooter
description: Use this skill when the user asks for "X-Shooter data reduction", "X-Shooter spectra", "flux calibration", "telluric correction", "reduce X-Shooter data", "X-Shooter pipeline", "flux standard reduction", or discusses X-Shooter echelle spectroscopy reduction, ESO X-Shooter instrument, or processing X-Shooter FITS data.
version: 1.0.0
---

# X-Shooter Data Reduction Skill

**Description:** Automated X-Shooter echelle spectroscopy data reduction with flux calibration and telluric correction support.

**Author:** Claude Code
**Version:** 1.0.0
**Package Location:** `/Users/shangguan/Softwares/my_modules/xshooter-skills/`

---

## When to Use This Skill

Use this skill when you need to:
- Reduce X-Shooter spectroscopic data (UVB, VIS, NIR arms)
- Create flux calibration curves from standard stars
- Apply flux calibration to science targets
- Perform telluric correction (VIS and NIR arms)
- Inspect and diagnose X-Shooter frame types
- Visualize X-Shooter 1D spectra
- Process X-Shooter data in NODDING or STARED mode

**Supported X-Shooter Products:**
- Raw FITS files from ESO archives
- Flux standard stars (STD,FLUX)
- Science targets (OBJECT)
- NODDING and STARED observation modes

---

## Quick Reference

### Most Common Workflows

**Complete Reduction Pipeline:**
```bash
# 1. Inspect your data
python scripts/inspect_frames.py raw_filelist.txt

# 2. Reduce flux standard (creates response curves)
python scripts/make_response_sof.py raw_filelist.txt calib_filelist.txt
./red/telluric_molecfit/run_nod_*.sh

# 3. Reduce science data with flux calibration
python scripts/make_full_sof.py raw_filelist.txt calib_filelist.txt
./run_scired.sh

# 4. Plot the final spectrum
python scripts/plot_spectra.py
```

### Individual Scripts

**Frame Diagnostics:**
```bash
python scripts/inspect_frames.py raw_filelist.txt
```

**Flux Standard Reduction:**
```bash
python scripts/make_response_sof.py raw_filelist.txt calib_filelist.txt
```

**Science Target Reduction:**
```bash
python scripts/make_full_sof.py raw_filelist.txt calib_filelist.txt
```

**Telluric Correction Setup:**
```bash
python scripts/make_xsh_molecfit_sof.py --reduction-root . --telluriccorrdir /opt/local/
```

**Spectrum Visualization:**
```bash
# Regular flux-calibrated spectrum
python scripts/plot_spectra.py

# Telluric-corrected spectrum
python scripts/plot_spectra.py --tellcorr
```

---

## Data Requirements

### Input File Lists

Both `raw_filelist.txt` and `calib_filelist.txt` are **tab-separated** with headers:

```
FILE	OBS.TARG.NAME	DPR.TYPE	DPR.TECH	SEQ.ARM	DET.DIT	DET.WIN1.DIT1
raw/XSHOO.2019-06-26T00:27:31.698.fits	EG274 V11.03	STD,FLUX	ECHELLE,SLIT,NODDING	UVB	120.0
proc_calib/M.XSHOOTER.2019-06-26T11:06:21.776.fits	BIAS	IMAGE	UVB
```

### Required Columns

| Column | Description | Example |
|--------|-------------|---------|
| FILE | Path to FITS file | `raw/XSHOO.2019-06-26T00:27:31.698.fits` |
| OBS.TARG.NAME | Target name | `Fairall49`, `EG274 V11.03` |
| DPR.TYPE | Data product type | `OBJECT`, `STD,FLUX`, `BIAS`, `FLAT` |
| DPR.TECH | Observation technique | `ECHELLE,SLIT,NODDING` |
| SEQ.ARM | Arm (UVB/VIS/NIR) | `UVB`, `VIS`, `NIR` |
| DET.DIT | Detector integration time | `120.0`, `89.999996` |

---

## Output Products

### Flux Standard Products
**Location:** `red/response/<ARM>/`
- `FLUX_SLIT_MERGE1D_<ARM>.fits` - 1D flux-calibrated standard spectrum ⭐
- `FLUX_SLIT_MERGE2D_<ARM>.fits` - 2D flux-calibrated spectrum
- `FLUX_SLIT_ORDER1D_<ARM>.fits` - Per-order 1D spectra

### Science Products
**Location:** `red/science/<ARM>/`
- `SCI_SLIT_FLUX_MERGE1D_<ARM>.fits` - 1D flux-calibrated science spectrum ⭐
- `SCI_SLIT_MERGE1D_<ARM>.fits` - Non-flux-calibrated spectrum
- `SCI_SLIT_FLUX_ORDER1D_<ARM>.fits` - Per-order flux-calibrated spectra

### Telluric-Corrected Products
**Location:** `red/telluric_molecfit/<ARM>/`
- `SCIENCE_TELLURIC_CORR_SCI_SLIT_FLUX_MERGE1D_<ARM>.fits` - Telluric-corrected 1D spectrum ⭐

---

## Common Workflows

### Workflow 1: Complete Reduction with Flux Calibration

```bash
# Step 1: Diagnose your data
python scripts/inspect_frames.py raw_filelist.txt

# Step 2: Reduce flux standard
python scripts/make_response_sof.py raw_filelist.txt calib_filelist.txt
./run_nod_EG274_V11.03_2019-06-26_UVB.sh
./run_nod_EG274_V11.03_2019-06-26_VIS.sh
./run_nod_EG274_V11.03_2019-06-26_NIR.sh

# Step 3: Reduce science data
python scripts/make_full_sof.py raw_filelist.txt calib_filelist.txt
./run_scired.sh

# Step 4: Plot spectrum
python scripts/plot_spectra.py
```

### Workflow 2: Telluric Correction (VIS and NIR)

```bash
# Step 1: Generate molecfit SOF files
python scripts/make_xsh_molecfit_sof.py \
  --reduction-root /path/to/xshoo_reduction \
  --telluriccorrdir /opt/local/

# Step 2: Run telluric correction
./red/telluric_molecfit/run_molecfit.sh

# Step 3: Plot telluric-corrected spectrum
python scripts/plot_spectra.py --tellcorr
```

### Workflow 3: Filter by Target Name

```bash
# Reduce only specific flux standard
python scripts/make_response_sof.py raw.txt calib.txt --target-name "EG274"

# Reduce only specific science target
python scripts/make_full_sof.py raw.txt calib.txt --target-name "Fairall49"
```

---

## Command-Line Options

### inspect_frames.py
```bash
python scripts/inspect_frames.py raw_filelist.txt
```
**Purpose:** Identify frame types in your data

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
- `--reduction-root PATH` - Path to xshoo_reduction directory (required)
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
1. Create MASTER_DARK_NIR from available darks
2. For short exposures, NODDING mode may work without dark

### Flux calibration not applied
**Cause:** Response curve files not found or wrong format

**Solution:**
```bash
# Check if response files exist
ls proc_calib/RESPONSE_*

# Copy from flux standard reduction
cp red/response/*/FLUX_SLIT_MERGE1D_*.fits proc_calib/
mv proc_calib/FLUX_SLIT_MERGE1D_UVB.fits proc_calib/RESPONSE_MERGE1D_SLIT_UVB.fits
```

---

## Dependencies

### Required Software
- **X-Shooter pipeline** (esopipe-xshoo) - via MacPorts or ESO
- **Python 3.8+** with standard libraries

### Required Python Packages
```bash
pip install astropy matplotlib numpy
```

### Pipeline Configuration
Edit `STATIC_CALIB_DIR` in scripts to point to your X-Shooter calibration directory:

```python
STATIC_CALIB_DIR = Path("/opt/local/var/macports/software/esopipe-xshoo-datastatic/...")
```

**MacPorts default:**
```python
STATIC_CALIB_DIR = Path("/opt/local/var/macports/software/esopipe-xshoo-datastatic/esopipe-xshoo-datastatic-3.8.3_2.darwin_24.noarch/opt/local/share/esopipes/datastatic/xshoo-3.8.3")
```

---

## File Locations

**Package:**
```
/Users/shangguan/Softwares/my_modules/xshooter-skills/
```

**Scripts:**
```
/Users/shangguan/Softwares/my_modules/xshooter-skills/scripts/
├── inspect_frames.py              # Frame diagnostics
├── make_response_sof.py           # Flux standard reduction
├── make_full_sof.py               # Science target reduction
├── make_xsh_molecfit_sof.py       # Telluric correction setup
└── plot_spectra.py                # Spectrum visualization
```

**Documentation:**
```
/Users/shangguan/Softwares/my_modules/xshooter-skills/README.md
```

---

## DPR.TYPE and DPR.TECH Values

### DPR.TYPE Values
- `STD,FLUX` - Flux standard star
- `OBJECT` - Science target
- `BIAS` - Bias frame
- `FLAT` - Flat field
- `DARK` - Dark frame

### DPR.TECH Values
- `ECHELLE,SLIT,NODDING` - Nodding mode (default)
- `ECHELLE,SLIT,STARED` - Stared mode

---

## Tips for Best Results

1. **Always run `inspect_frames.py` first** to understand your data
2. **Check SOF file contents** before running reduction scripts
3. **Keep raw_filelist.txt and calib_filelist.txt updated** as you add new data
4. **Organize by night**: Process each night separately for easier management
5. **Verify calibration files**: Ensure biases, flats, and waves are available for each night
6. **NODDING mode benefits**: Dark current automatically removed via pair subtraction
7. **Telluric correction**: Only applies to VIS and NIR arms (UVB has no telluric absorption)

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

## Notes

- All scripts handle target names with spaces correctly (tab-separated parsing)
- NODDING mode is the default and recommended observation mode
- Telluric correction soft links are automatically created to `red/science/` directories
- The pipeline creates intermediate products in-place in the current working directory
- Generated run scripts `cd` into each arm directory before calling esorex
