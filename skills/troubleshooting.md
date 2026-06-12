# Troubleshooting Guide

**Common issues and solutions for X-Shooter data reduction.**

---

## "No flux standard frames found"

**Cause:** DPR.TYPE is not "STD,FLUX" or target name not recognized

**Solution:**
```bash
# Check what DPR.TYPE values you have
python scripts/inspect_frames.py raw_filelist.txt

# Manually verify flux standard frames
grep "STD,FLUX" raw_filelist.txt

# Verify target name matches
grep "EG274" raw_filelist.txt
```

---

## "Unrecognized frame tag"

**Cause:** Pipeline expects specific frame tag format

**Solution:** Scripts auto-generate correct tags. Check SOF file:
```bash
cat sof/response/response_*.sof
```

Verify frame tags follow pattern: `Arm_DPR.TYPE_ProdCatg`

---

## "Missing MASTER_DARK_NIR"

**Cause:** No dark frame with matching exposure time

**Solutions:**
1. For NODDING mode, dark frames are optional (pair subtraction removes dark current)
2. Create MASTER_DARK_NIR from available darks if needed
3. Verify if darks are actually required for your observation mode

---

## Flux calibration not applied

**Cause:** Response curve files not found or wrong format

**Solution:**
```bash
# Check if response files exist
ls red/response/*/FLUX_SLIT_MERGE1D_*.fits
```

**Verify Step 5 completed:**
- Response files should exist in `red/response/<ARM>/`
- File names: `FLUX_SLIT_MERGE1D_<ARM>.fits`

The xsh_scired_slit_nod recipe automatically finds and applies these response files during science reduction.

---

## Science reduction fails or flux calibration not working

**If science reduction fails or flux calibration doesn't work:**

**Check if calib_filelist.txt contains existing response curves:**
```bash
grep "RESPONSE_MERGE1D_SLIT" calib_filelist.txt
```

**If found, use these existing response curves:**
```bash
# Regenerate SOF files (they will use existing response curves)
python scripts/make_full_sof.py raw_filelist.txt calib_filelist.txt

# Run science reduction
./run_scired.sh
```

**Why this works:**
- `make_full_sof.py` automatically finds RESPONSE_MERGE1D_SLIT files in `calib_filelist.txt`
- These ESO-provided response curves are processed Phase 3 products
- The script prioritizes newly created `red/response/` files but falls back to `calib_filelist.txt`

**Common scenarios where this helps:**
- Flux standard reduction failed (Step 5)
- Flux standard frames not available in your dataset
- Quick testing with existing calibrations

---

## "Image sizes don't match"

**⚠️ This is usually NOT a problem!**

**Cause:** Calibration file has different binning than science data

**Solution:**
- **Proceed with reduction** - The X-Shooter pipeline automatically handles binning differences
- The pipeline resamples calibrations to match science data format
- No manual intervention needed

**Examples that work fine:**
- 1×2 calibrations with 1×1 science data ✅
- Different binning across observation dates ✅
- MASTER calibrations from different nights than science frames ✅

**Check binning (for reference only):**
```bash
# Check binning in headers (ESO format)
fitsheader -k 'HIERARCH ESO DET WIN1 BINX' raw/your_file.fits
fitsheader -k 'HIERARCH ESO DET WIN1 BINY' raw/your_file.fits
```

**Note:** Binning information is provided for reference only. The pipeline handles all necessary resampling automatically.

---

## "TELLURICCORRDIR not set"

**Cause:** Telluric correction environment variable not configured

**Solution:**
```bash
# Source your configuration
source config.local

# Verify
echo $TELLURICCORRDIR
```

For detailed setup instructions, see [Step 0: Setup Skills](procedures/step-00-setup-skills.md)
or [dependencies.md](dependencies.md).

---

## Molecfit fails

**Cause:** Molecfit not installed or LBLRTM data missing

**Solution:**
```bash
# Verify molecfit installation
which molecfit

# Check LBLRTM data files
ls $TELLURICCORRDIR/../molecfit/data/

# Reinstall if needed
sudo port install esopipe-xshoo
```

---

## SOF file errors

**Cause:** Missing files in SOF or incorrect paths

**Solution:**
```bash
# Inspect SOF file contents
cat sof/response/response_*.sof

# Verify all files exist
while read file tag; do
  if [ ! -f "$file" ]; then
    echo "Missing: $file"
  fi
done < sof/response/response_*.sof
```

---

## Pipeline recipe fails

**Cause:** Various issues - check logs for details

**Solution:**
```bash
# Check log files
cat logs/response/UVB/xsh_respon_slit_nod.log
cat logs/science/UVB/xsh_scired_slit_nod.log

# Look for error messages near the end
tail -50 logs/science/UVB/xsh_scired_slit_nod.log
```

---

## Wrong target name in output

**Cause:** Target name mismatch between file list and headers

**Solution:**
```bash
# Check target names in headers
fitsheader -k OBS.TARG.NAME raw/*.fits | sort -u

# Update file list with correct names
# Target names must match exactly (including spaces)
```

---

## Getting Help

If issues persist:
1. Check pipeline logs in `logs/` directories
2. Verify file formats in [file-formats.md](references/file-formats.md)
3. Review [dependencies.md](dependencies.md) for setup requirements
4. Consult ESO X-Shooter Pipeline documentation

---

## See Also

- [Step 4: Identify Frames](procedures/step-04-identify-frames.md) - Diagnosing frame types
- [Step 5: Flux Standard](procedures/step-05-flux-standard.md) - Common flux standard issues
- [Step 6: Science Targets](procedures/step-06-science-targets.md) - Common science reduction issues
