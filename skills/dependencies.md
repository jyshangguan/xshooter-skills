# Dependencies and Configuration

**Software requirements and setup for X-Shooter data reduction.**

---

## Required Software

### X-Shooter Pipeline (esopipe-xshoo)

**Installation via MacPorts (macOS):**
```bash
sudo port install esopipe-xshoo esopipe-xshoo-datastatic
```

**Installation from ESO:**
- Download from: https://www.eso.org/sci/software/pipe_aero.html
- Follow ESO installation instructions

**Verify installation:**
```bash
esorex --version
which esorex
```

### Python Dependencies

**Python 3.8+** with required packages:

```bash
pip install astropy matplotlib numpy
```

**Packages used:**
- `astropy` - FITS file handling
- `matplotlib` - Plotting spectra
- `numpy` - Numerical operations

---

## Pipeline Configuration

The scripts require two path configurations specific to your installation. These should be stored in a separate configuration file (not tracked in git) for security and personalization.

### Auto-detect Installation Paths

**Run the automatic setup** (recommended - see [Step 0: Setup Skills](procedures/step-00-setup-skills.md)):

```bash
python scripts/find_xshoo_paths.py
```

**This script will:**
- Find the `esorex` executable in your PATH
- Locate the static calibration directory automatically
- Find the molecfit/LBLRTM installation directory
- Print export commands ready to copy into your configuration

**Example output:**
```bash
# Auto-detected paths:
export XSHOOTER_STATIC_CALIB_DIR="/opt/local/share/esopipes/datastatic/xshoo-3.8.3"
export TELLURICCORRDIR="/opt/local/lib/esopipes/xshoo-3.8.3"
```

**For detailed setup instructions, see [Step 0: Setup Skills](procedures/step-00-setup-skills.md)**

### Create Your Personal Configuration File

**Copy the example configuration:**
```bash
cp config.example config.local
```

**Edit config.local with the auto-detected values:**
```bash
# X-Shooter static calibration directory
export XSHOOTER_STATIC_CALIB_DIR="/your/path/to/datastatic/xshoo-3.8.3"

# Telluric correction directory
export TELLURICCORRDIR="/your/path/to/xshoo/pipeline"
```

### Using Your Configuration

**Source the configuration before running scripts:**
```bash
source config.local
```

**Or export as environment variables:**
```bash
export XSHOOTER_STATIC_CALIB_DIR="/your/path/to/datastatic/xshoo-3.8.3"
export TELLURICCORRDIR="/your/path/to/xshoo/pipeline"

# Then run telluric correction
python scripts/make_xsh_molecfit_sof.py \
  --reduction-root $(pwd) \
  --telluriccorrdir $TELLURICCORRDIR
```

---

## Cross-Platform Compatibility

**Supported platforms:**
- macOS (MacPorts, Homebrew, ESO installation)
- Linux (ESO installation, custom paths)

**Auto-detection features:**
- Works on macOS and Linux
- Handles different installation locations
- Environment variables override any hardcoded defaults

**Installation paths may vary:**
- MacPorts: `/opt/local/`
- Homebrew: `/usr/local/`
- ESO installation: `/usr/local/` or custom
- Linux: Varies by distribution

---

## Telluric Correction Requirements

Telluric correction requires additional components:

**Molecfit:**
- Installed with esopipe-xshoo
- Used for atmospheric modeling

**LBLRTM data files:**
- Line-by-line radiative transfer model data
- Required for molecfit calculations
- Usually installed with pipeline

**Verify telluric correction setup:**
```bash
# Check molecfit
which molecfit

# Check LBLRTM data
ls $TELLURICCORRDIR/../molecfit/data/

# Test configuration
python scripts/make_xsh_molecfit_sof.py --reduction-root $(pwd) --telluriccorrdir $TELLURICCORRDIR
```

---

## Verification

**Test your installation:**

```bash
# Verify esorex
esorex --version

# Verify Python packages
python -c "import astropy, matplotlib, numpy; print('OK')"

# Verify configuration
source config.local
echo $XSHOOTER_STATIC_CALIB_DIR
echo $TELLURICCORRDIR

# Verify scripts
python scripts/find_xshoo_paths.py
```

---

## Troubleshooting Installation

**"esorex not found"**
- Verify esopipe-xshoo installation
- Add installation directory to PATH
- Try: `export PATH="/opt/local/bin:$PATH"`

**"Python module not found"**
- Install required packages: `pip install astropy matplotlib numpy`
- Verify Python version: `python --version` (must be 3.8+)

**"TELLURICCORRDIR not set"**
- Source configuration: `source config.local`
- Or export manually: `export TELLURICCORRDIR="/path/to/pipeline"`

---

## See Also

- [Step 7: Telluric Correction](procedures/step-07-telluric-correction.md) - Telluric correction usage
- [troubleshooting.md](troubleshooting.md) - Common configuration issues
