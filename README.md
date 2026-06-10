# X-Shooter Skills

Claude Code skill for automated X-Shooter echelle spectroscopy data reduction with flux calibration and telluric correction support.

## About

X-Shooter Skills provides Python scripts and a Claude Code integration for reducing X-Shooter spectroscopic data from ESO. The toolkit handles:

- **Frame inspection and diagnostics** - Identify frame types in your data
- **Flux standard reduction** - Create response curves from standard stars
- **Science target reduction** - Reduce science targets with flux calibration
- **Telluric correction** - Remove atmospheric absorption (VIS and NIR arms)
- **Spectrum visualization** - Plot flux-calibrated 1D spectra

## Installation

### Clone Repository

```bash
git clone https://github.com/yourusername/xshooter-skills.git
cd xshooter-skills
```

### Install as Claude Code Skill

Create a symlink to enable Claude Code integration:

```bash
ln -s /Users/shangguan/Softwares/my_modules/xshooter-skills/SKILL.md ~/.claude/skills/xshooter
```

### Install Dependencies

```bash
# X-Shooter pipeline (via MacPorts)
sudo port install esopipe-xshoo esopipe-xshoo-datastatic

# Python packages
pip install astropy matplotlib numpy
```

## Usage

### Via Claude Code

Once installed as a skill, you can invoke X-Shooter reduction through Claude Code:

```
/xshooter
```

Claude will guide you through the reduction process based on your data.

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
# 1. Inspect your data
python scripts/inspect_frames.py raw_filelist.txt

# 2. Reduce flux standard (creates response curves)
python scripts/make_response_sof.py raw_filelist.txt calib_filelist.txt
./run_nod_*.sh

# 3. Reduce science data with flux calibration
python scripts/make_full_sof.py raw_filelist.txt calib_filelist.txt
./run_scired.sh

# 4. Plot the final spectrum
python scripts/plot_spectra.py
```

## Scripts

| Script | Purpose |
|--------|---------|
| `inspect_frames.py` | Diagnose frame types in your data |
| `make_response_sof.py` | Create SOF files for flux standard reduction |
| `make_full_sof.py` | Create SOF files for science target reduction |
| `make_xsh_molecfit_sof.py` | Setup telluric correction (molecfit) |
| `plot_spectra.py` | Visualize flux-calibrated spectra |

## Requirements

- **X-Shooter pipeline** (esopipe-xshoo 3.8.3+)
- **Python 3.8+**
- **astropy, matplotlib, numpy**

## Documentation

See [SKILL.md](SKILL.md) for complete documentation including:
- Detailed workflow examples
- Command-line options
- Troubleshooting guide
- Output product descriptions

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
