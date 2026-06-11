# Step 5: Process Static Calibration Files

**Purpose:** Set up calibration file list and prepare static calibration data for reduction.

---

## Prerequisites

## ⚠️ Check Todo List First

**⚠️ CRITICAL:** Before starting ANY work, check your todo.md:

```bash
# Verify todo list exists
test -f todo.md || echo "ERROR: todo.md not found. Return to Step 3 to create it."

# Check current step
grep "← \*\*CURRENT\*\*" todo.md
# Expected: Should show "Step 5 ← **CURRENT**"

# If it shows a different step, you're on the wrong step!
```

**⚠️ REMEMBER:** Always check todo list at the BEGINNING of EVERY step!

---

## ⚠️ Document Problems

**If you encounter any issues during this step, document them in problem_note.md:**

```bash
# Example problem entry:
cat >> problem_note.md << 'EOF'

## Problem [N]: [Brief Title]

### What happened
[Describe the issue]

### Fix applied
[How you resolved it]

### Status
- [x] Resolved

EOF
```

---

## Verify Previous Step Completion

**Before proceeding, verify you have completed Step 4:**

```bash
# File lists exist
test -f raw_filelist.txt && test -f calib_filelist.txt
# Expected: Both files exist

# Calibration file list contains frames
grep "BIAS" calib_filelist.txt | head -3
# Expected: BIAS frames listed

grep "FLAT" calib_filelist.txt | head -3
# Expected: FLAT frames listed

grep "WAVE" calib_filelist.txt | head -3
# Expected: WAVE frames listed
```

**If file lists don't exist or are empty:** Return to [Step 4: Identify Frames](step-04-identify-frames.md)

---

## Understanding Static Calibrations

**Static calibration files** are master calibration frames provided by ESO:
- Master biases
- Master flat fields
- Wavelength solution tables
- Order trace tables

These are automatically located by the scripts based on header information.

---

## Calibration File List

You should have already generated `calib_filelist.txt` in Step 4:

```bash
python scripts/make_calib_filelist.py -r raw/ -p proc_calib/
```

**What it contains:**
- BIAS frames
- FLAT/LAMP frames
- WAVE/ORDER frames
- DARK frames (optional, NIR only)
- Processed calibrations from proc_calib/ (if available)

---

## Using ESO Static Calibrations

For static calibration files, you can use the calibrations provided by ESO. The scripts will automatically:
1. Read calibration file dates from science headers
2. Locate matching master calibration files
3. Apply the correct calibrations based on observation date

**No manual action required** - just ensure your file lists are correct.

---

## Verification

Check your calibration file list:

```bash
cat calib_filelist.txt
```

Ensure you have:
- BIAS frames for each arm (UVB, VIS, NIR)
- FLAT/LAMP frames for each arm
- WAVE/ORDER frames for each arm

---

## Verify Completion

**Before proceeding to Step 6A, confirm:**

```bash
# Calibration file list exists and is valid
test -f calib_filelist.txt && wc -l calib_filelist.txt
# Expected: Line count > 1 (header + calibration frames)

# All required calibration types are present
grep -E "BIAS|FLAT|WAVE" calib_filelist.txt | cut -f4 | sort -u
# Expected: BIAS, FLAT, WAVE types listed

# Pipeline configuration is set (if telluric correction planned)
echo $TELLURICCORRDIR
# Expected: Path to telluric correction directory (may be empty if skipping telluric)
```

**✅ Ready for Step 6A when:** Calibration file list contains all required frame types.

---

## Update Todo List

**⚠️ CRITICAL:** Before proceeding to Step 6A, update your todo.md:

```bash
# Mark Step 5 as complete and update current step to 6A
sed -i '' 's/\- \[ \] Step 5/\- [x] Step 5/' todo.md
sed -i '' 's/Step 5 ← **CURRENT**/Step 6A ← **CURRENT**/' todo.md
sed -i '' 's/Step 5 - Process Calibrations/Step 6A - Flux Standard Reduction/' todo.md
sed -i '' 's/Next: Step 5/Next: Step 6A/' todo.md
sed -i '' 's/Completed: 4\/9/Completed: 5\/9/' todo.md

# Verify the update
grep "← \*\*CURRENT\*\*" todo.md
# Should show: "Step 6A ← **CURRENT**"
```

**⚠️ REMEMBER:** Always update todo.md after completing each step!

---

## Next Step

With calibrations prepared, proceed to [Step 6A: Reduce Flux Standard](step-06-reduce-science/step-06a-flux-standard.md) to create response curves.
