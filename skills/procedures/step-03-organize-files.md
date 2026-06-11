# Step 3: Organize Your Downloaded Files

**Purpose:** Create the working directory structure and organize downloaded files into `raw/` and `unrelated/`.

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

**Standard procedure:** Create reduction subdirectories in your working directory.

```bash
# Your working directory is typically named like:
# xshoo_<target>_<date>
# Example: xshoo_Fairall49_2019-06-25

# Create simplified reduction subdirectories
mkdir -p raw unrelated red sof
mkdir -p sof/response sof/byarm
mkdir -p red/response/{UVB,VIS,NIR}
mkdir -p red/science/{UVB,VIS,NIR}
mkdir -p red/telluric_molecfit/{UVB,VIS,NIR}
mkdir -p logs/response/{UVB,VIS,NIR}
mkdir -p logs/science/{UVB,VIS,NIR}

# Create directory for ESO pipeline products (we don't use these)
mkdir -p phase3_data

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

## ⚠️ Separate ESO Pipeline Products

**⚠️ CRITICAL:** This workflow reduces data from RAW files only.

ESO provides both raw files and pipeline-reduced products. The X-Shooter skills are designed to work with raw data only.

**Files to identify and move:**
- `ADP.*` files - ESO pipeline-reduced science products
- These should be moved to `phase3_data/` directory
- We do NOT use these in our reduction workflow

**⚠️ Why we reduce from raw data:**
- Raw data gives you full control over the reduction process
- You can apply the latest calibration methods
- Pipeline products may use outdated calibrations or settings
- Custom reduction allows better quality control and troubleshooting

**Move pipeline products out of the way:**
```bash
# Check for ESO pipeline products
ls ADP.* 2>/dev/null | head -5

# Create phase3_data directory for ESO pipeline products
mkdir -p phase3_data

# Move all ADP.* files to phase3_data
if ls ADP.* 2>/dev/null >&/dev/null; then
    echo "Moving ESO pipeline products to phase3_data/..."
    mv ADP.* phase3_data/
    echo "✅ Moved $(ls phase3_data/ | wc -l | tr -d ' ') ADP files to phase3_data/"
else
    echo "No ADP files found - continuing with raw data"
fi
```

**Note:** The `phase3_data/` directory contains ESO's pipeline-reduced products. These are kept for reference but are NOT used in our reduction workflow.

---

## Organize Files

Move downloaded files into `raw/` and `unrelated/`:

```bash
# Move raw FITS data files to raw/
mv XSHOO*.fits M.XSH*.fits raw/

# Move auxiliary files to unrelated/
mv *.txt *.xml downloadScript*.sh unrelated/ 2>/dev/null || true
```

**What goes where:**
- **raw/** — All FITS files to be reduced (`XSHOO*.fits` science frames, `M.XSH*.fits` calibration frames)
- **unrelated/** — Auxiliary files (`.txt`, `.xml`, download scripts, etc.)
- **phase3_data/** — ESO pipeline products (`ADP.*`) if present

## Tips

- **⚠️ Work from RAW data only:** The X-Shooter skills reduce data from raw XSHOO files, not ESO pipeline products
- **Keep original filenames:** Don't rename FITS files
- **Move ADP files out:** Pipeline products (ADP.*) go to phase3_data/ and are not used
- **Organize by arm:** Prevents confusion between UVB/VIS/NIR data
- **Document your data:** Use todo.md and problem_note.md to track progress

---

## Directory Structure Overview

See [directory-structure.md](../references/directory-structure.md) for the complete layout.

---

## Verify Completion

**Before proceeding to Step 4, confirm:**

```bash
# Directory structure exists
ls -ld raw unrelated red sof phase3_data
# Expected: All directories listed

# Raw FITS files are in raw/
ls raw/*.fits | head -3
# Expected: FITS files in raw/

# No FITS files in working directory (all moved to raw/)
ls *.fits 2>/dev/null
# Expected: No output (all FITS files moved)

# Auxiliary files moved to unrelated/
ls unrelated/ | head -3
# Expected: .txt, .xml, or script files

# No ADP files in working directory (they should be in phase3_data)
ls ADP.* 2>/dev/null
# Expected: No output (ADP files moved to phase3_data)

# You're in the working directory
pwd
# Expected: Your working directory path
```

**✅ Ready for Step 4 when:**
- Directory structure exists (`raw`, `unrelated`, `red`, `sof`)
- All FITS files are in `raw/`
- Auxiliary files are in `unrelated/`
- No ADP files in working directory (moved to phase3_data if present)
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
sed -i '' 's/Completed: 2\/9/Completed: 3\/9/' todo.md
```

**⚠️ REMEMBER:** Always update todo.md after completing each step!

---

## Next Step

With files organized, proceed to [Step 4: Identify Frames](step-04-identify-frames.md) to diagnose your data.
