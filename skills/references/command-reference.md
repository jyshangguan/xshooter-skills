# Command Reference

**Complete command-line options for X-Shooter reduction scripts.**

---

## Generating File Lists (Recommended: dfits + fitsort)

**Generate raw_filelist.txt:**
```bash
dfits raw/XSHOO*fits | fitsort object obs.targ.name dpr.type dpr.tech seq.arm det.dit det.win1.dit1 > raw_filelist.txt
```

**Generate calib_filelist.txt:**
```bash
dfits raw/M.X*fits | fitsort pro.catg seq.arm det.dit det.win1.dit1 > calib_filelist.txt
```

**Alternative: Python scripts (for compatibility):**
```bash
# Generate raw_filelist.txt (alternative method)
python scripts/make_raw_filelist.py raw/

# Generate calib_filelist.txt (alternative method, simplified)
python scripts/make_calib_filelist.py -r raw/
```

**Note:** The dfits/fitsort method is recommended as it's simpler and more direct. The Python scripts are maintained for backward compatibility.

---

## inspect_frames.py

Diagnose frame types in existing file lists.

```bash
python scripts/inspect_frames.py raw_filelist.txt
```

**Options:**
- `filelist` - Input file list (required)

**Examples:**
```bash
# Diagnose frame types
python scripts/inspect_frames.py raw_filelist.txt

# Diagnose calibration file list
python scripts/inspect_frames.py calib_filelist.txt
```

---

## make_response_sof.py

Create SOF files for flux standard reduction.

```bash
python scripts/make_response_sof.py raw_filelist.txt calib_filelist.txt [OPTIONS]
```

**Options:**
- `--outdir SOF_DIR` - Output directory for SOF files (default: `sof/response`)
- `--prefix PREFIX` - Prefix for SOF files (default: `response`)
- `--target-name NAME` - Filter by specific target name

**Examples:**
```bash
# Basic usage
python scripts/make_response_sof.py raw_filelist.txt calib_filelist.txt

# Custom output directory
python scripts/make_response_sof.py raw_filelist.txt calib_filelist.txt --outdir sof/my_response

# Filter by target
python scripts/make_response_sof.py raw_filelist.txt calib_filelist.txt --target-name "EG274"
```

---

## make_full_sof.py

Create SOF files for science target reduction.

```bash
python scripts/make_full_sof.py raw_filelist.txt calib_filelist.txt [OPTIONS]
```

**Options:**
- `--outdir SOF_DIR` - Output directory for SOF files (default: `sof/byarm`)
- `--prefix PREFIX` - Prefix for SOF files (default: `scired`)
- `--script-name NAME` - Name of generated script (default: `run_scired.sh`)

**Examples:**
```bash
# Basic usage
python scripts/make_full_sof.py raw_filelist.txt calib_filelist.txt

# Custom script name
python scripts/make_full_sof.py raw_filelist.txt calib_filelist.txt --script-name run_my_science.sh
```

---

## make_xsh_molecfit_sof.py

Generate SOF files for telluric correction.

```bash
python scripts/make_xsh_molecfit_sof.py --reduction-root PATH [OPTIONS]
```

**Options:**
- `--reduction-root PATH` - Path to reduction directory (required)
- `--arms ARM1 ARM2` - Arms to run: VIS NIR (default: VIS NIR)
- `--telluriccorrdir PATH` - Set TELLURICCORRDIR (pipeline install root)
- `--wave-include-vis WAVES` - WAVE_INCLUDE boundaries for VIS (microns)
- `--wave-include-nir WAVES` - WAVE_INCLUDE boundaries for NIR (microns)

**Examples:**
```bash
# Basic usage
python scripts/make_xsh_molecfit_sof.py --reduction-root $(pwd) --telluriccorrdir /opt/local/

# Custom wavelength ranges
python scripts/make_xsh_molecfit_sof.py \
  --reduction-root $(pwd) \
  --telluriccorrdir /opt/local/ \
  --wave-include-vis "0.5,1.0" \
  --wave-include-nir "1.0,2.5"
```

---

## plot_spectra.py

Plot reduced X-Shooter spectra.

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

**Examples:**
```bash
# Basic plot
python scripts/plot_spectra.py

# Telluric-corrected spectrum
python scripts/plot_spectra.py --tellcorr

# Custom wavelength range
python scripts/plot_spectra.py --wavelength-min 400 --wavelength-max 2000

# Publication-quality PDF
python scripts/plot_spectra.py --format pdf --dpi 300 --output spectrum.pdf

# Custom flux range
python scripts/plot_spectra.py --flux-min 1e-17 --flux-max 1e-13
```

---

## find_xshoo_paths.py

Auto-detect X-Shooter pipeline installation paths.

```bash
python scripts/find_xshoo_paths.py
```

**Output:**
- `esorex` executable location
- Static calibration directory path
- Molecfit/LBLRTM installation directory
- Export commands ready to copy to configuration

---

## See Also

- [Step 4: Identify Frames](../procedures/step-04-identify-frames.md) - Using inspect_frames.py
- [Step 6A: Flux Standard](../procedures/step-06-reduce-science/step-06a-flux-standard.md) - Using make_response_sof.py
- [Step 6B: Science Targets](../procedures/step-06-reduce-science/step-06b-science-targets.md) - Using make_full_sof.py
- [Step 7: Telluric Correction](../procedures/step-07-telluric-correction.md) - Using make_xsh_molecfit_sof.py
- [Step 8: Visualize Spectra](../procedures/step-08-visualize-spectra.md) - Using plot_spectra.py
