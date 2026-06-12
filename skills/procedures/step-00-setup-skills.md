# Step 0: Setup X-Shooter Skills

**Purpose:** Configure your X-Shooter pipeline paths and verify your installation before starting data reduction.

---

## Why This Step?

The X-Shooter pipeline requires two critical directory paths:

1. **`XSHOOTER_STATIC_CALIB_DIR`** - Static calibration files (spectral format tables, extinction models, sky maps)
2. **`TELLURICCORRDIR`** - Telluric correction tools (molecfit/LBLRTM)

These paths vary by installation method (MacPorts, ESO, custom) and must be configured **before** running any reduction scripts.

---

## Automatic Setup

**Run the automatic setup script** (recommended):

```bash
python scripts/find_xshoo_paths.py
```

This script will:
- ✓ Find the `esorex` executable in your PATH
- ✓ Locate the static calibration directory automatically
- ✓ Find the molecfit/LBLRTM installation directory
- ✓ Print export commands ready to use

**Example output:**
```bash
=== X-Shooter Pipeline Path Detection ===

✓ Found esorex: /opt/local/bin/esorex

✓ Found STATIC_CALIB_DIR: /opt/local/share/esopipes/datastatic/xshoo-3.8.3

✓ Found TELLURICCORRDIR: /opt/local/lib/esopipes/xshoo-3.8.3

==================================================

# X-Shooter configuration found automatically
# Add these to your config.local or shell profile:
export XSHOOTER_STATIC_CALIB_DIR="/opt/local/share/esopipes/datastatic/xshoo-3.8.3"
export TELLURICCORRDIR="/opt/local/lib/esopipes/xshoo-3.8.3"
```

---

## Create Your Configuration File

If the automatic setup succeeded, copy the export commands to your configuration file:

```bash
# Create config.local from the example
cp config.example config.local

# Edit config.local and paste the export commands
vim config.local
```

**Your `config.local` should look like:**
```bash
#!/usr/bin/env bash
# X-Shooter Skills Configuration
# Source this file before running scripts: source config.local

# Static calibration directory (from find_xshoo_paths.py output)
export XSHOOTER_STATIC_CALIB_DIR="/opt/local/share/esopipes/datastatic/xshoo-3.8.3"

# Telluric correction directory (from find_xshoo_paths.py output)
export TELLURICCORRDIR="/opt/local/lib/esopipes/xshoo-3.8.3"
```

---

## Verify Your Configuration

**Source your configuration and verify:**

```bash
# Load the configuration
source config.local

# Verify the paths are set
echo "Static calibration: $XSHOOTER_STATIC_CALIB_DIR"
echo "Telluric directory: $TELLURICCORRDIR"

# Verify required files exist
ls "$XSHOOTER_STATIC_CALIB_DIR/SPECTRAL_FORMAT_TAB_UVB.fits"
ls "$TELLURICCORRDIR/../molecfit/data/"
```

**⚠️ IMPORTANT: Check molecfit availability**

Telluric correction is **strongly recommended** for VIS and NIR arms to remove atmospheric absorption lines. Verify molecfit is installed:

```bash
# Check if molecfit recipe exists
esorex --man xsh_molecfit_model 2>/dev/null && echo "✓ Molecfit available" || echo "✗ Molecfit NOT available"

# Verify lnfl binary exists
ls "$TELLURICCORRDIR/../molecfit/bin/lnfl" 2>/dev/null && echo "✓ LBLRTM available" || echo "✗ LBLRTM NOT available"
```

**If molecfit is NOT available:**
- Telluric correction (Step 7) will be skipped
- Your VIS/NIR spectra will contain atmospheric absorption features
- Consider installing molecfit: `sudo port install esopipe-xshoo` (macOS) or install from ESO

**If both static calibrations and molecfit are available**, your setup is complete! Proceed to [Step 1: Download Files](step-01-download.md).

---

## Manual Path Finding (If Automatic Setup Failed)

If `find_xshoo_paths.py` couldn't find your installation, search manually:

### Find STATIC_CALIB_DIR

Search for the spectral format table file:
```bash
find / -name 'SPECTRAL_FORMAT_TAB_UVB.fits' 2>/dev/null
```

**Example output:** `/usr/share/esopipes/datastatic/xshoo-3.8.3/SPECTRAL_FORMAT_TAB_UVB.fits`

Set the path to the **parent directory**:
```bash
export XSHOOTER_STATIC_CALIB_DIR="/usr/share/esopipes/datastatic/xshoo-3.8.3"
```

### Find TELLURICCORRDIR

Search for the `lnfl` binary (LBLRTM line-by-line radiative transfer code):
```bash
find / -name 'lnfl' -type f 2>/dev/null
```

**Example output:** `/opt/local/lib/esopipes/xshoo-3.8.3/molecfit/bin/lnfl`

Set the path **two levels up** from the `molecfit` directory:
```bash
export TELLURICCORRDIR="/opt/local/lib/esopipes/xshoo-3.8.3"
```

---

## Common Installation Paths

### macOS (MacPorts)
```bash
XSHOOTER_STATIC_CALIB_DIR="/opt/local/share/esopipes/datastatic/xshoo-3.8.3"
TELLURICCORRDIR="/opt/local/lib/esopipes/xshoo-3.8.3"
```

### Linux (ESO installation)
```bash
XSHOOTER_STATIC_CALIB_DIR="/usr/share/esopipes/datastatic/xshoo-3.8.3"
TELLURICCORRDIR="/usr/lib/esopipes/xshoo-3.8.3"
```

### Custom installations
Paths will vary - use the manual search method above.

---

## Troubleshooting

### "esorex: command not found"

**Problem:** X-Shooter pipeline is not installed or not in your PATH.

**Solution:**
1. Install the pipeline (see [Dependencies](../dependencies.md))
2. Add esorex to your PATH:
   ```bash
   export PATH="/opt/local/bin:$PATH"  # macOS MacPorts
   export PATH="/usr/bin:$PATH"         # Linux ESO
   ```

### "SPECTRAL_FORMAT_TAB_UVB.fits not found"

**Problem:** `XSHOOTER_STATIC_CALIB_DIR` is set incorrectly.

**Solution:**
1. Verify the path points to the xshoo version directory (e.g., `xshoo-3.8.3`)
2. Ensure the path contains `SPECTRAL_FORMAT_TAB_UVB.fits`
3. Re-run `find_xshoo_paths.py` to get the correct path

### "lnfl not found"

**Problem:** `TELLURICCORRDIR` is set incorrectly or molecfit is not installed.

**Solution:**
1. Verify the path is correct:
   ```bash
   ls "$TELLURICCORRDIR/molecfit/bin/lnfl"
   ```
2. Search manually if the automatic search failed:
   ```bash
   find / -name 'lnfl' -type f 2>/dev/null
   ```

### "config.local not found"

**Problem:** Configuration file doesn't exist.

**Solution:**
```bash
cp config.example config.local
# Then edit config.local with your paths
```

### "molecfit not available"

**Problem:** Telluric correction recipes (xsh_molecfit_*) are not installed.

**Impact:**
- Step 7 (Telluric Correction) will be skipped
- VIS and NIR spectra will contain atmospheric absorption features
- Flux calibration may be less accurate in affected wavelength regions

**Solution (macOS):**
```bash
# Install molecfit via MacPorts
sudo port install esopipe-xshoo

# Verify installation
esorex --man xsh_molecfit_model
```

**Solution (Linux):**
```bash
# Install molecfit from ESO
# Download from: https://www.eso.org/sci/software/pipe_aero.html

# Or check if already installed
esorex --man xsh_molecfit_model
```

**If molecfit cannot be installed:**
- Proceed with data reduction - Step 7 will be skipped automatically
- Note in your results report that telluric correction was not applied
- Consider alternative telluric correction methods (e.g., standard star division)

---

## Next Steps

Once your setup is verified:

1. ✓ Source your configuration: `source config.local`
2. ✓ Verify paths are set correctly
3. → Proceed to [Step 1: Download Files](step-01-download.md)

**Remember:** Always `source config.local` before running reduction scripts, or add it to your shell profile (`~/.bashrc`, `~/.zshrc`) for automatic loading.
