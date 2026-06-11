# Step 3: Organize Your Downloaded Files

**Purpose:** Create the working directory structure and organize files by arm and type.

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

## Next Step

With files organized, proceed to [Step 4: Identify Frames](step-04-identify-frames.md) to diagnose your data.
