# Step 7: Apply Telluric Correction (Optional)

**Purpose:** Remove atmospheric absorption lines from VIS and NIR arm spectra.

---

## Understanding Telluric Correction

**What it does:**
- Removes atmospheric absorption features (telluric lines)
- Uses molecfit to model atmospheric transmission
- Applies correction to science spectra

**When needed:**
- **VIS arm:** For precise atmospheric line removal
- **NIR arm:** Strongly recommended (heavy telluric absorption)
- **UVB arm:** Not needed (minimal telluric absorption)

**Optional but recommended** for VIS and NIR data.

---

## Generate Molecfit SOF Files

```bash
python scripts/make_xsh_molecfit_sof.py \
  --reduction-root $(pwd) \
  --telluriccorrdir /opt/local/
```

**Options:**
- `--reduction-root PATH` - Path to reduction directory (required)
- `--arms ARM1 ARM2` - Arms to run: VIS NIR (default: VIS NIR)
- `--telluriccorrdir PATH` - Set TELLURICCORRDIR (pipeline install root)
- `--wave-include-vis WAVES` - WAVE_INCLUDE boundaries for VIS (microns)
- `--wave-include-nir WAVES` - WAVE_INCLUDE boundaries for NIR (microns)

---

## Run Telluric Correction

```bash
./red/telluric_molecfit/run_molecfit.sh
```

This runs the molecfit pipeline in three stages:
1. `xsh_molecfit_model` - Generate telluric model
2. `xsh_molecfit_calctrans` - Calculate transmission table
3. `xsh_molecfit_correct` - Apply correction to science spectra

---

## Output Products

**Location:** `red/telluric_molecfit/<ARM>/`

**Key file:**
- `SCIENCE_TELLURIC_CORR_SCI_SLIT_FLUX_MERGE1D_<ARM>.fits` - Telluric-corrected 1D spectrum ⭐

**Soft links:** Automatically created to `red/science/<ARM>/` for convenience.

---

## Configuration

**Telluric correction requires:**
- Molecfit installation (via esopipe-xshoo)
- LBLRTM data files
- Correct TELLURICCORRDIR setting

See [dependencies.md](../dependencies.md) for setup details.

---

## Troubleshooting

**"TELLURICCORRDIR not set"**
- Source your configuration: `source config.local`
- Or export: `export TELLURICCORRDIR="/path/to/pipeline"`

**Molecfit fails**
- Verify molecfit is installed: `which molecfit`
- Check LBLRTM data files are present

---

## Next Step

With telluric correction complete (optional), proceed to [Step 8: Visualize Spectra](step-08-visualize-spectra.md) to plot your results.
