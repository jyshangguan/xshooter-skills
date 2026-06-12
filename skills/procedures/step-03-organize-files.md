# Step 3: Organize Your Downloaded Files

**Purpose:** Create simple directories and organize downloaded files into `raw/` and `unrelated/`.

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

## Create Basic Directories

Create only the essential directories for file organization:

```bash
# Create basic directories
mkdir -p raw unrelated phase3_data

echo "✅ Created basic directories: raw/, unrelated/, phase3_data/"
```

**What these directories are for:**
- **raw/** — All FITS data files to be reduced
- **unrelated/** — Auxiliary files (download scripts, text files, etc.)
- **phase3_data/** — ESO pipeline products (if present)

**Note:** Other directories (`red/`, `sof/`, etc.) will be created automatically by Python scripts in later steps.

---

## Create Tracking Files

Create todo list and problem note for workflow tracking:

```bash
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
- [ ] Step 5: Reduce Flux Standard (Create Response Curves)
- [ ] Step 6: Reduce Science Targets with Flux Calibration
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

# Create problem_note.md for issue tracking
cat > problem_note.md << 'EOF'
# Problem Notes: X-Shooter Data Reduction Workflow Issues

**Date:** $(date +%Y-%m-%d)
**Dataset:** [Target Name], [Date], [Mode]
**Working directory:** `$(pwd)`

---

## Problems Encountered

*Document any problems encountered during the reduction workflow here.*

---

## Problem Template

Copy this template for each new problem:

## Problem [N]: [Brief Title]

### What happened
[Describe the issue]

### Root cause
[If known, explain why this happened]

### Fix applied
[Describe the solution]

### Status
- [ ] Open
- [x] Resolved
- [ ] Workaround applied

---

## Summary

### Issues Found
- Total problems: 0
- Resolved: 0
- Open: 0
- Workarounds: 0

EOF

echo "✅ Created todo.md and problem_note.md"
```

---

## Separate ESO Pipeline Products

**⚠️ CRITICAL:** This workflow reduces data from RAW files only.

ESO provides both raw files and pipeline-reduced products. We work with raw data only.

**Files to identify and move:**
- `ADP.*` files — ESO pipeline-reduced products
- Move these to `phase3_data/` directory
- We do NOT use these in our reduction workflow

```bash
# Check for ESO pipeline products
ls ADP.* 2>/dev/null | head -5

# Move all ADP.* files to phase3_data
if ls ADP.* 2>/dev/null >&/dev/null; then
    echo "Moving ESO pipeline products to phase3_data/..."
    mv ADP.* phase3_data/
    echo "✅ Moved $(ls phase3_data/ | wc -l | tr -d ' ') ADP files to phase3_data/"
else
    echo "No ADP files found - continuing with raw data"
fi
```

---

## Organize Files

Move downloaded files into `raw/` and `unrelated/`:

```bash
# Move raw FITS data files to raw/
mv XSHOO*.fits M.XSH*.fits raw/

# Move auxiliary files to unrelated/
mv *.txt *.xml downloadScript*.sh unrelated/ 2>/dev/null || true

echo "✅ Moved FITS files to raw/ and auxiliary files to unrelated/"
```

**What goes where:**
- **raw/** — All FITS files (`XSHOO*.fits` science frames, `M.XSH*.fits` calibration frames)
- **unrelated/** — Auxiliary files (`.txt`, `.xml`, download scripts, etc.)
- **phase3_data/** — ESO pipeline products (`ADP.*`) if present

---

## Verify Completion

**Before proceeding to Step 4, confirm:**

```bash
# Basic directories exist
ls -ld raw unrelated phase3_data
# Expected: All three directories listed

# Raw FITS files are in raw/
ls raw/*.fits | head -3
# Expected: FITS files in raw/

# No FITS files in working directory (all moved to raw/)
ls *.fits 2>/dev/null
# Expected: No output (all FITS files moved)

# todo.md and problem_note.md exist
test -f todo.md && test -f problem_note.md
# Expected: No error (files exist)
```

**✅ Ready for Step 4 when:**
- Directories `raw/`, `unrelated/`, and `phase3_data/` exist
- All FITS files are in `raw/`
- Auxiliary files are in `unrelated/`
- todo.md and problem_note.md created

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
sed -i '' 's/Completed: 2\/8/Completed: 3\/8/' todo.md
```

**⚠️ REMEMBER:** Always update todo.md after completing each step!

---

## Next Step

With files organized, proceed to [Step 4: Identify Frames](step-04-identify-frames.md) to diagnose your data.
