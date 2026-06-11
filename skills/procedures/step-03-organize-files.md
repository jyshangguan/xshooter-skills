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

# Create todo list for workflow tracking
cat > todo.md << 'EOF'
# X-Shooter Data Reduction Workflow Checklist

**Project:** xshoo_target_2019-06-26
**Created:** $(date)
**Status:** In Progress

## Workflow Steps

- [ ] Step 1: Download Files from ESO Archive
- [ ] Step 2: Inspect and Decompress Downloaded Files
- [ ] Step 3: Organize Files in Directory Structure ← **CURRENT**
- [ ] Step 4: Identify Frames and Generate File Lists
- [ ] Step 5: Process Static Calibration Files
- [ ] Step 6A: Reduce Flux Standard (Create Response Curves)
- [ ] Step 6B: Reduce Science Targets with Flux Calibration
- [ ] Step 7: Apply Telluric Correction (Optional)
- [ ] Step 8: Visualize Final Spectra

## Important Notes

**⚠️ CRITICAL:** Check this todo list at the BEGINNING of EVERY step
**⚠️ CRITICAL:** Update this todo list after completing EACH step
**⚠️ CRITICAL:** Keep this procedure for EVERY task

## Progress Tracking

- **Completed:** 2/9 steps (22%)
- **Current:** Step 3 - Organize Files
- **Next:** Step 4 - Identify Frames

EOF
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

## Update Todo List

**⚠️ CRITICAL:** Before proceeding to Step 4, update your todo.md:

```bash
# Mark Step 3 as complete and update current step to 4
sed -i '' 's/\- \[ \] Step 1/\- [x] Step 1/' todo.md
sed -i '' 's/\- \[ \] Step 2/\- [x] Step 2/' todo.md
sed -i '' 's/\- \[ \] Step 3/\- [x] Step 3/' todo.md
sed -i '' 's/Step 3 ← **CURRENT**/Step 4 ← **CURRENT**/' todo.md
sed -i '' 's/Step 3 - Organize Files/Step 4 - Identify Frames/' todo.md
sed -i '' 's/Completed: 2\/9/Completed: 3\/9/' todo.md
```

**⚠️ REMEMBER:** Always update todo.md after completing each step!

---

## Next Step

With files organized, proceed to [Step 4: Identify Frames](step-04-identify-frames.md) to diagnose your data.
