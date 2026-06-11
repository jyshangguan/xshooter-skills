# Step 3: Organize Your Downloaded Files

**Purpose:** Create the working directory structure and organize files by arm and type.

---

## Prerequisites

**Before proceeding, verify you have completed Step 2:**

```bash
# Verify all FITS files are decompressed
ls *.Z *.gz 2>/dev/null
# Expected: No output (no compressed files remaining)

# Verify FITS files exist
ls *.fits | head -5
# Expected: List of FITS files
```

**If files are still compressed:** Return to [Step 2: Inspect & Decompress](step-02-inspect-decompress.md)

---

## Create Directory Structure

**Main directory name format:** `xshoo_<target>_<date>`

```bash
# Create main directory
mkdir xshoo_target_2019-06-26
cd xshoo_target_2019-06-26

# Create subdirectories
mkdir raw calibrations response science telluric
mkdir raw/UVB raw/VIS raw/NIR
```

---

## Organize Files

**Group files by:**
1. **Observation Block (OB)** - Primary grouping
2. **Night** - Within each OB
3. **Arm** - UVB, VIS, NIR

**Placement rules:**
- Raw frames → `raw/<ARM>/`
- Processed calibrations → `calibrations/` (auto-generated)
- Response curves → `response/<ARM>/` (auto-generated)
- Science spectra → `science/<ARM>/` (auto-generated)
- Telluric-corrected → `telluric/<ARM>/` (auto-generated)

---

## Tips

- **Keep original filenames:** Don't rename FITS files
- **Organize by OB:** Makes tracking easier
- **Separate by arm:** Prevents confusion between UVB/VIS/NIR data

---

## Directory Structure Overview

See [directory-structure.md](../references/directory-structure.md) for the complete layout.

---

## Verify Completion

**Before proceeding to Step 4, confirm:**

```bash
# Directory structure exists
ls -ld raw raw/UVB raw/VIS raw/NIR calibrations response science telluric
# Expected: All directories listed

# Files are organized by arm
ls raw/UVB/ | head -3
ls raw/VIS/ | head -3
ls raw/NIR/ | head -3
# Expected: FITS files in each arm directory

# You're in the working directory
pwd | grep xshoo
# Expected: Path contains "xshoo"
```

**✅ Ready for Step 4 when:** Directory structure exists and files are organized by arm.

---

## Next Step

With files organized, proceed to [Step 4: Identify Frames](step-04-identify-frames.md) to diagnose your data.
