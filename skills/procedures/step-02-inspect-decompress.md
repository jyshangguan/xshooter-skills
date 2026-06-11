# Step 2: Inspect and Decompress Downloaded Files

**Purpose:** Verify downloaded data and decompress ALL compressed files before organizing.

---

## Prerequisites

**Before proceeding, verify you have completed Step 1:**

```bash
# Check that FITS files exist in your download directory
ls *.fits 2>/dev/null | head -5

# Or check for compressed files
ls *.Z *.gz 2>/dev/null | head -5
```

**Expected output:** List of FITS files (compressed or uncompressed)

**If no files found:** Return to [Step 1: Download Files](step-01-download.md) to retrieve data from ESO archive.

---

## ⚠️ CRITICAL: Decompress ALL Files

**⚠️ CRITICAL:** You MUST decompress ALL files before proceeding. Do NOT skip this step!

**Why this matters:**
- ESO archive downloads raw FITS files in Unix-compressed `.Z` format by default
- The scripts **cannot read compressed files** - they will fail silently or with cryptic errors
- **Missing even a single compressed file will cause incomplete data processing**
- You will lose science data or calibration frames if any files remain compressed

**Common symptoms of incomplete decompression:**
- "No SLIT+NODDING OBJECT frames found" errors
- "Could not open input file" errors
- Missing calibration frames in SOF files
- Incomplete wavelength coverage in final spectra

---

## Understanding ESO File Compression

**ESO file compression format:**
- **Typical format:** `*.Z` (Unix compress format)
- **Alternative format:** `*.gz` (gzip format) - less common
- **ESSO archive default:** Downloads are `.Z` compressed

**About .Z files:**
- `.Z` is the traditional Unix compress format
- Created with the `compress` command (historic Unix utility)
- Decompressed with the `uncompress` command
- Each `.Z` file contains a single compressed FITS file

**Example:**
```
XSHOO.2019-06-26T00:27:31.698.fits.Z  →  uncompress  →  XSHOO.2019-06-26T00:27:31.698.fits
```

---

## Decompress ALL Files

**Step 1: Count your files before decompression:**
```bash
# Count compressed files by type
echo "Compressed files:"
echo "  .Z files: $(ls -1 *.Z 2>/dev/null | wc -l | tr -d ' ')"
echo "  .gz files: $(ls -1 *.gz 2>/dev/null | wc -l | tr -d ' ')"

# Count uncompressed FITS files
echo "Uncompressed FITS files:"
echo "  .fits files: $(ls -1 *.fits 2>/dev/null | wc -l | tr -d ' ')"

# Total expected
echo "Total files: $(ls -1 2>/dev/null | wc -l | tr -d ' ')"
```

**Step 2: Decompress .Z files (TYPICAL for ESO data):**

**The `uncompress` command:**
- Decompresses Unix `.Z` format files
- Replaces `file.fits.Z` with `file.fits`
- Returns exit code 0 on success, non-zero on error

```bash
# Decompress all .Z files (typical ESO format)
for f in *.Z; do
    echo "Decompressing: $f"
    uncompress "$f"
done

# Alternative: single command (if your shell supports it)
uncompress *.Z

# Verify no .Z files remain
ls *.Z 2>/dev/null
# Expected: No output (all .Z files decompressed)
```

**Step 3: Decompress .gz files if present (less common):**
```bash
# Decompress all .gz files
for f in *.gz; do
    echo "Decompressing: $f"
    gunzip "$f"
done

# Verify no .gz files remain
ls *.gz 2>/dev/null
# Expected: No output (all .gz files decompressed)
```

**Step 4: Verify all files are now FITS:**
```bash
# Count FITS files
FITS_COUNT=$(ls -1 *.fits 2>/dev/null | wc -l | tr -d ' ')
echo "FITS files: $FITS_COUNT"

# Verify files are valid FITS format
file *.fits | grep -v "FITS image data" | head -5
# Expected: No output (all files are FITS)
```

**Step 5: Verify file count matches expected:**
```bash
# You should have the same number of .fits files as you had .Z + .gz + .fits before
# If counts don't match, some files may have failed to decompress
```

## Quick Inventory

**⚠️ IMPORTANT:** Take a complete inventory of ALL files to ensure nothing is missing.

```bash
# Inspect all FITS files to see target, type, arm, and exposure info
dfits *.fits | fitsort object obs.targ.name dpr.type dpr.tech seq.arm det.dit det.win1.dit1

# Count total files
echo "Total FITS files: $(ls -1 *.fits 2>/dev/null | wc -l | tr -d ' ')"

# Count by DPR.TYPE
echo ""
echo "Files by DPR.TYPE:"
dfits *.fits | fitsort dpr.type | awk 'NR>1 {print $4}' | sort | uniq -c

# Count by arm
echo ""
echo "Files by arm:"
dfits *.fits | fitsort seq.arm | awk 'NR>1 {print $5}' | sort | uniq -c
```

**This helps you:**
- ✅ Verify you have ALL required frame types
- ✅ Identify missing calibration frames BEFORE processing
- ✅ Understand your data coverage before organizing
- ✅ Catch any missing files early (before they cause problems downstream)

**⚠️ WARNING:** If any frame type is missing or file count seems low, return to ESO archive to download missing data. DO NOT proceed with incomplete data!

## Required Frame Types

**⚠️ CRITICAL:** Verify you have ALL required frame types before proceeding.

**Essential for science reduction:**
- ✅ **BIAS** - Bias frames (for all arms: UVB, VIS)
- ✅ **FLAT, LAMP** - Flat field frames (for all arms: UVB, VIS, NIR)
- ✅ **WAVE, ORDER** - Wavelength calibration frames (for all arms: UVB, VIS, NIR)
- ✅ **DARK** - Dark frames (NIR arm only - NIR uses DARK instead of BIAS)
- ✅ **STD,FLUX** - Flux standard star frames (required for flux calibration)
- ✅ **OBJECT** - Science target frames (your primary data)

**⚠️ What happens if frames are missing:**
- **Missing BIAS/FLAT/WAVE:** Calibration SOF files will be incomplete, pipeline will fail
- **Missing STD,FLUX:** No response curve → no flux calibration → science data in arbitrary units
- **Missing OBJECT:** No science data to reduce!
- **Missing DARK (NIR):** Dark current not subtracted → NIR spectra may have baseline issues

**Check for missing frames:**
```bash
# Quick check for required frame types
echo "Checking for required frame types..."
dfits *.fits | fitsort dpr.type | awk 'NR>1 {print $4}' | sort -u
# Expected output should include: STD,FLUX, OBJECT, BIAS, FLAT,LAMP, WAVE,ORDER
```

**If calibrations are missing:**
- Return to the ESO archive (http://archive.eso.org/)
- Download the missing calibration frames for the same night(s)
- Re-run this step to verify completeness

**⚠️ DO NOT skip this verification!** Missing frames will cause failures downstream that are difficult to diagnose.

---

## Verify Completion

**⚠️ CRITICAL:** Before proceeding to Step 3, verify ALL files are decompressed:

```bash
# Check for ANY remaining compressed files
echo "Checking for compressed files..."
COMPRESSED_Z=$(ls -1 *.Z 2>/dev/null | wc -l | tr -d ' ')
COMPRESSED_GZ=$(ls -1 *.gz 2>/dev/null | wc -l | tr -d ' ')
TOTAL_COMPRESSED=$((COMPRESSED_Z + COMPRESSED_GZ))

if [ "$TOTAL_COMPRESSED" -gt 0 ]; then
    echo "❌ ERROR: $TOTAL_COMPRESSED compressed file(s) still present!"
    echo "   .Z files: $COMPRESSED_Z"
    echo "   .gz files: $COMPRESSED_GZ"
    echo ""
    echo "You MUST decompress ALL files before proceeding!"
    exit 1
else
    echo "✅ No compressed files found"
fi

# Verify FITS files are present
FITS_COUNT=$(ls -1 *.fits 2>/dev/null | wc -l | tr -d ' ')
if [ "$FITS_COUNT" -eq 0 ]; then
    echo "❌ ERROR: No FITS files found!"
    exit 1
fi
echo "✅ Found $FITS_COUNT FITS files"

# Verify sample FITS file is valid
SAMPLE_FILE=$(ls *.fits | head -1)
FILE_TYPE=$(file "$SAMPLE_FILE" | head -1)
if echo "$FILE_TYPE" | grep -q "FITS"; then
    echo "✅ Files are valid FITS format"
else
    echo "❌ ERROR: Files are not valid FITS format!"
    echo "   Sample: $FILE_TYPE"
    exit 1
fi

echo ""
echo "✅ All checks passed - ready for Step 3"
```

**✅ Ready for Step 3 when:**
- No .Z or .gz files remain
- All files are .fits format
- Files are valid FITS (not corrupted)
- File count matches expected total

**⚠️ DO NOT proceed if:**
- Any compressed files remain
- File count is lower than expected
- Any files show corruption errors

---

## Next Step

Once all files are decompressed and verified, proceed to [Step 3: Organize Files](step-03-organize-files.md)
