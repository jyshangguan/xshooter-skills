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

# The scripts automatically find these files
# If using manual workflow, copy to proc_calib/:
cp red/response/*/FLUX_SLIT_MERGE1D_*.fits proc_calib/
```

**Verify Step 6A completed:**
- Response files should exist in `red/response/<ARM>/`
- File names: `FLUX_SLIT_MERGE1D_<ARM>.fits`

---

## "Image sizes don't match"

**Cause:** Calibration file has different binning than science data

**Solution:**
- Ensure calibration files match science data binning (1x1, 1x2, 2x2)
- Check header for binning information
- Use calibrations from the same night or matching binning

**Check binning:**
```bash
# Check binning in headers (ESO format)
fitsheader -k 'HIERARCH ESO DET WIN1 BINX' raw/your_file.fits
fitsheader -k 'HIERARCH ESO DET WIN1 BINY' raw/your_file.fits
```

---

## "TELLURICCORRDIR not set"

**Cause:** Telluric correction environment variable not configured

**Solution:**
```bash
# Source your configuration
source config.local

# Or export manually
export TELLURICCORRDIR="/path/to/xshoo/pipeline"

# Verify
echo $TELLURICCORRDIR
```

See [dependencies.md](dependencies.md) for setup details.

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
- [Step 6A: Flux Standard](procedures/step-06-reduce-science/step-06a-flux-standard.md) - Common flux standard issues
- [Step 6B: Science Targets](procedures/step-06-reduce-science/step-06b-science-targets.md) - Common science reduction issues
