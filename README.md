# X-Shooter Skills

A [Claude Code](https://code.claude.com) plugin for complete X-Shooter echelle spectroscopy data reduction — from ESO archive downloads to final flux-calibrated and telluric-corrected spectra.

## Installation

### Via Claude Code Plugin System (Recommended)

```bash
# Add this repo as a marketplace source
claude plugins marketplace add jyshangguan/xshooter-skills

# Install the xshooter skill
claude plugins install xshooter@xshooter-skills
```

That's it! The skill will be available in all your Claude Code sessions.

### Updating the Plugin

```bash
# Update the xshooter skill to the latest version
claude plugins update xshooter@xshooter-skills

# Or update all installed plugins
claude plugins update-all
```

### Direct Clone (Alternative)

```bash
git clone https://github.com/jyshangguan/xshooter-skills.git
cd xshooter-skills

# Load for current session
claude --plugin-dir .
```

**Updating direct clone installation:**
```bash
cd xshooter-skills
git pull
claude --plugin-dir .
```

### Migrating from Manual Symlink

If you previously installed via symlink (`ln -s ... ~/.claude/skills/xshooter`), remove it and use the plugin method:

```bash
rm ~/.claude/skills/xshooter
claude plugins marketplace add jyshangguan/xshooter-skills
claude plugins install xshooter@xshooter-skills
```

## About

X-Shooter Skills provides Python scripts and a Claude Code integration for the complete X-Shooter data reduction pipeline:

- **File organization** — Structure downloaded files from ESO archive
- **Frame inspection** — Diagnose and categorize frame types
- **Flux standard reduction** — Create response curves from standard stars
- **Science target reduction** — Reduce science targets with flux calibration
- **Telluric correction** — Remove atmospheric absorption (VIS and NIR arms)
- **Spectrum visualization** — Plot flux-calibrated 1D spectra

## Usage

### Via Claude Code

Once installed, the skill activates automatically when you discuss X-Shooter data reduction. You can also trigger it explicitly:

```
/xshooter
```

Or simply describe what you need:
- "I need to reduce X-Shooter data"
- "Help me with flux calibration for my X-Shooter spectra"
- "Run telluric correction on my VIS arm data"

### Direct Script Usage

Scripts can also be run from the command line:

```bash
# From the repo root (if cloned directly)
python skills/scripts/make_response_sof.py raw_filelist.txt calib_filelist.txt
python skills/scripts/make_full_sof.py raw_filelist.txt calib_filelist.txt
```

## Quick Start

### Step 0: Inspect and Organize Downloaded Data

After downloading data from the ESO archive, first inspect the FITS headers to understand what you have:

```bash
dfits *.fits | fitsort object obs.targ.name dpr.type dpr.tech seq.arm det.dit det.win1.dit1
```

This shows the target name, data type (science, calib), arm, and exposure info for each frame.

Then organize the downloaded files into `raw` (data to reduce) and `unrelated` (auxiliary files):

```bash
mkdir raw unrelated red sof
mv M.XSH*.fits XSHOO*.fits raw/
mv *.txt *.xml downloadScript*.sh unrelated/
```

### Step 1: Generate File Lists

```bash
# Science frames
dfits raw/XSHOO*fits | fitsort object obs.targ.name dpr.type dpr.tech seq.arm det.dit det.win1.dit1 > raw_filelist.txt

# Calibration frames
dfits raw/M.X*fits | fitsort pro.catg seq.arm det.dit det.win1.dit1 > calib_filelist.txt
```

### Step 2: Reduce Flux Standard (Response Curves)

```bash
python skills/scripts/make_response_sof.py raw_filelist.txt calib_filelist.txt
./sof/response/run_nod_*.sh
```

### Step 3: Reduce Science Data with Flux Calibration

```bash
python skills/scripts/make_full_sof.py raw_filelist.txt calib_filelist.txt
./run_scired.sh
```

### Step 4: Optional — Apply Telluric Correction

```bash
python skills/scripts/make_xsh_molecfit_sof.py --reduction-root $(pwd) --telluriccorrdir /opt/local/
./red/telluric_molecfit/run_molecfit.sh
```

### Step 5: Plot the Final Spectrum

```bash
python skills/scripts/plot_spectra.py
```

## Pipeline Configuration

The scripts require two path configurations specific to your installation.

### Auto-detect your paths

```bash
python skills/scripts/find_xshoo_paths.py
```

This script automatically finds `esorex`, static calibration directories, and molecfit/LBLRTM on both macOS and Linux.

### Create your personal configuration

```bash
# Copy the example configuration (located in the skills directory)
cp skills/config.example config.local

# Edit config.local with the auto-detected paths
source config.local
```

## Scripts

| Script | Purpose |
|--------|---------|
| `make_response_sof.py` | Create SOF files for flux standard reduction |
| `make_full_sof.py` | Create SOF files for science target reduction |
| `make_xsh_molecfit_sof.py` | Setup telluric correction (molecfit) |
| `plot_spectra.py` | Visualize flux-calibrated spectra |
| `find_xshoo_paths.py` | Auto-detect X-Shooter pipeline installation paths |
| `make_raw_filelist.py` | Alternative: generate raw_filelist.txt via Python/astropy |
| `make_calib_filelist.py` | Alternative: generate calib_filelist.txt via Python/astropy |
| `inspect_frames.py` | Diagnose frame types in existing file lists |

## Directory Structure

The recommended working directory layout for a reduction:

```
xshoo_target_2019-06-26/
├── raw/                    # Raw FITS files from ESO (XSHOO*.fits, M.XSH*.fits)
├── unrelated/             # Auxiliary downloaded files (.txt, .xml, scripts)
├── sof/                   # SOF files for pipeline recipes
├── red/                   # Reduced data products
│   ├── response/         # Flux standard outputs
│   ├── science/          # Science target outputs
│   └── telluric_molecfit/ # Telluric correction outputs
├── raw_filelist.txt      # List of raw science frames with properties
└── calib_filelist.txt    # List of calibration frames with properties
```

## Requirements

- **X-Shooter pipeline** (esopipe-xshoo 3.8.3+)
- **Python 3.8+**
- **astropy, matplotlib, numpy**

## License

[MIT](LICENSE)

## Citation

If you use this software for publications, please cite the X-Shooter pipeline:

> Modigliani et al., 2010, "The ESO X-Shooter pipeline," Proc. SPIE 7744, 774429

## Contributing

Contributions are welcome! Please feel free to submit pull requests or open issues on GitHub.
