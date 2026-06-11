# Step 2: Inspect and Decompress Downloaded Files

**Purpose:** Verify downloaded data and decompress any compressed files before organizing.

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

## Why This Step Matters

**⚠️ CRITICAL:** ESO archive downloads raw FITS files in Unix-compressed `.Z` format by default. The scripts cannot read compressed files.

ESO raw data is often distributed as `.Z` (Unix compress) or `.gz` files. Before organizing files into the directory structure, you should:
1. **Decompress all files** (REQUIRED - scripts will fail on .Z files)
2. Verify file integrity
3. Take inventory of what you downloaded

**Common Issue:** If you see errors like "No SLIT+NODDING OBJECT frames found" or "Could not open input file," check that you've decompressed all .Z files first.

---

## Decompress Files

**Check for compressed files:**
```bash
ls *.Z *.gz 2>/dev/null
```

**Decompress .Z files (common for ESO data):**
```bash
for f in *.Z; do uncompress "$f"; done
```

**Decompress .gz files if present:**
```bash
for f in *.gz; do gunzip "$f"; done
```

**Verify all files are now FITS:**
```bash
file *.fits | head
```

---

## Quick Inventory

Before proceeding, it's helpful to understand what frames you have:

```bash
# Count files by type using FITS headers
for f in *.fits; do
  echo "$(basename $f)  $(fitsheader -k 'ESO DPR TYPE' -k 'ESO SEQ ARM' -k 'ESO OBS TARG NAME' $f 2>/dev/null | tail -3 | awk '{print $NF}')"
done | column -t
```

This helps you:
- Verify you have all required frame types
- Identify missing calibration frames
- Understand your data before organizing

---

## Required Frame Types

Check that you have:
- **BIAS** - Bias frames (for all arms)
- **FLAT, LAMP** - Flat field frames (for all arms)
- **WAVE, ORDER** - Wavelength calibration frames (for all arms)
- **DARK** - Dark frames (NIR arm only, optional for NODDING mode)
- **STD,FLUX** - Flux standard star frames
- **OBJECT** - Science target frames

**Missing calibrations?** Return to the ESO archive to download additional files.

---

## Verify Completion

**Before proceeding to Step 3, confirm:**

```bash
# All files are decompressed
ls *.Z *.gz 2>/dev/null
# Expected: No output (all files decompressed)

# FITS files are present
ls *.fits | wc -l
# Expected: Count > 0

# Sample FITS file is valid
file *.fits | head -1
# Expected: "FITS image data" or similar
```

**✅ Ready for Step 3 when:** All files are decompressed and FITS files are valid.

---

## Next Step

Once all files are decompressed and verified, proceed to [Step 3: Organize Files](step-03-organize-files.md)
