# X-Shooter Skills

Claude Code skill for complete X-Shooter echelle spectroscopy data reduction workflow from ESO archive downloads to final flux-calibrated and telluric-corrected spectra.

## About

X-Shooter Skills provides Python scripts and a Claude Code integration for the complete X-Shooter data reduction pipeline. The toolkit covers the entire workflow:

- **File organization** - Structure downloaded files from ESO archive
- **Frame inspection** - Diagnose and categorize frame types
- **Flux standard reduction** - Create response curves from standard stars
- **Science target reduction** - Reduce science targets with flux calibration
- **Telluric correction** - Remove atmospheric absorption (VIS and NIR arms)
- **Spectrum visualization** - Plot flux-calibrated 1D spectra

## Complete Workflow

The skills guide you through the entire reduction process:

1. **Download files** from ESO archive
2. **Organize files** into proper directory structure
3. **Define frames** needed for reduction
4. **Process calibrations** (biases, flats, waves)
5. **Reduce science data** with flux calibration
6. **Apply telluric correction** (optional)
7. **Visualize spectra**

## Installation

### Clone Repository

```bash
git clone https://github.com/yourusername/xshooter-skills.git
cd xshooter-skills
```

### Install as Claude Code Skill

Create a symlink to enable Claude Code integration:

```bash
ln -s $(pwd)/SKILL.md ~/.claude/skills/xshooter
```

### Install Dependencies

```bash
# X-Shooter pipeline (via MacPorts)
sudo port install esopipe-xshoo esopipe-xshoo-datastatic

# Python packages
pip install astropy matplotlib numpy
```

### Configure Installation Paths

The scripts need to know where your X-Shooter pipeline is installed. Set up your personal configuration:

```bash
# Auto-detect your installation paths (macOS and Linux)
python scripts/find_xshoo_paths.py

# Copy the example configuration
cp config.example config.local

# Edit config.local with the auto-detected paths
# - XSHOOTER_STATIC_CALIB_DIR: X-Shooter static calibration files
# - TELLURICCORRDIR: Molecfit/LBLRTM installation

# Source the configuration before running scripts
source config.local
```

The `find_xshoo_paths.py` script automatically:
- Finds the `esorex` executable in your PATH
- Locates static calibration directories
- Finds molecfit/LBLRTM installation

Works on both macOS (MacPorts, homebrew, ESO) and Linux (ESO, custom installations).

## Usage

### Via Claude Code

Once installed as a skill, invoke X-Shooter reduction through Claude Code:

```
/xshooter
```

Claude will guide you through each step of the reduction process.

### Direct Script Usage

All scripts can be run directly from the command line:

```bash
# From the xshooter-skills directory
python scripts/inspect_frames.py raw_filelist.txt

# From any location (with full path)
python /path/to/xshooter-skills/scripts/make_response_sof.py raw_filelist.txt calib_filelist.txt
```

## Quick Start

```bash
# 1. Inspect your data and generate calibration file list
python scripts/inspect_frames.py raw_filelist.txt --output-calib calib_filelist.txt

# 2. Reduce flux standard (creates response curves)
python scripts/make_response_sof.py raw_filelist.txt calib_filelist.txt
./sof/response/run_nod_*.sh

# 3. Reduce science data with flux calibration
python scripts/make_full_sof.py raw_filelist.txt calib_filelist.txt
./run_scired.sh

# 4. Optional: Apply telluric correction
python scripts/make_xsh_molecfit_sof.py --reduction-root $(pwd) --telluriccorrdir /opt/local/
./red/telluric_molecfit/run_molecfit.sh

# 5. Plot the final spectrum
python scripts/plot_spectra.py
```

## Scripts

| Script | Purpose |
|--------|---------|
| `inspect_frames.py` | Diagnose frame types and generate calibration file lists |
| `make_response_sof.py` | Create SOF files for flux standard reduction |
| `make_full_sof.py` | Create SOF files for science target reduction |
| `make_xsh_molecfit_sof.py` | Setup telluric correction (molecfit) |
| `plot_spectra.py` | Visualize flux-calibrated spectra |

## Directory Structure

The recommended working directory layout:

```
xshoo_target_2019-06-26/
├── raw/                    # Raw FITS files from ESO
├── calibrations/          # Processed calibration files
├── sof/                   # SOF files for pipeline recipes
├── red/                   # Reduced data products
│   ├── response/         # Flux standard outputs
│   ├── science/          # Science target outputs
│   └── telluric_molecfit/ # Telluric correction outputs
├── logs/                  # Pipeline log files
├── raw_filelist.txt      # List of raw science frames
└── calib_filelist.txt    # List of calibration frames
```

## Requirements

- **X-Shooter pipeline** (esopipe-xshoo 3.8.3+)
- **Python 3.8+**
- **astropy, matplotlib, numpy**

## Documentation

See [SKILL.md](SKILL.md) for complete documentation including:
- Step-by-step workflow from file download to final spectra
- Command-line options for each script
- Troubleshooting guide
- Output product descriptions
- Pipeline recipe reference

## Workflow Steps

1. **Download from ESO Archive** - Retrieve raw data and calibrations
2. **Organize Files** - Create directory structure and sort by OB/night
3. **Define Frames** - Identify required calibration and science frames
4. **Process Calibrations** - Prepare bias, flat, and wave calibrations
5. **Reduce Flux Standards** - Create response curves for flux calibration
6. **Reduce Science Data** - Apply calibrations and flux correction to science targets
7. **Telluric Correction** - Remove atmospheric absorption (optional, VIS/NIR only)
8. **Visualize Spectra** - Generate publication-quality plots

## License

See [LICENSE](LICENSE) file.

## Citation

If you use this software for publications, please cite the X-Shooter pipeline:

> Modigliani et al., 2010, "The ESO X-Shooter pipeline," Proc. SPIE 7744, 774429

## Contributing

Contributions are welcome! Please feel free to submit pull requests or open issues on GitHub.

## Acknowledgments

- ESO X-Shooter team
- X-Shooter pipeline developers
- Claude Code community
