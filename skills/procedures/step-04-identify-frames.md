# Step 4: Define Which Frames You Need

**Purpose:** Diagnose frame types in your data and generate file lists for reduction.

---

## Prerequisites

## ⚠️ Check Todo List First

**⚠️ CRITICAL:** Before starting ANY work, check your todo.md:

```bash
# Verify todo list exists
test -f todo.md || echo "ERROR: todo.md not found. Return to Step 3 to create it."

# Check current step
grep "← \*\*CURRENT\*\*" todo.md
# Expected: Should show "Step 4 ← **CURRENT**"

# If it shows a different step, you're on the wrong step!
# If todo.md doesn't exist, return to Step 3 to create it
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

**Before proceeding, verify you have completed Step 3:**

```bash
# Working directory structure exists
ls -d raw/*/ calibrations/ 2>/dev/null
# Expected: Directories exist

# FITS files are organized by arm
find raw/ -name "*.fits" | head -5
# Expected: List of FITS files in raw subdirectories

# Create raw_filelist.txt if not exists
test -f raw_filelist.txt || echo "Need to create raw_filelist.txt"
```

**If directories don't exist:** Return to [Step 3: Organize Files](step-03-organize-files.md)

**If raw_filelist.txt doesn't exist:** Create it manually (see [file-formats.md](../references/file-formats.md))

---

## Generate File Lists

Generate both file lists from your FITS files:

```bash
# Generate raw_filelist.txt (science frames: flux standards, science targets)
python scripts/make_raw_filelist.py raw/

# Generate calib_filelist.txt (calibration frames: BIAS, FLAT, WAVE, DARK)
python scripts/make_calib_filelist.py -r raw/ -p proc_calib/

# Optional: Scan for additional processed calibrations in other directories
python scripts/make_calib_filelist.py -r raw/ -p proc_calib/ -p calib/
```

**What these scripts do:**
- Scan raw/ directories for FITS files (supports both flat and arm-subdirectory structures)
- Read FITS headers using ESO keyword format
- Categorize frames by type (SCIENCE, FLUX_STD, BIAS, FLAT, etc.)
- Report missing or incomplete frame types
- Generate tab-separated file lists

---

## Inspect Your Frames (Optional)

Use `inspect_frames.py` to analyze existing file lists:

```bash
python scripts/inspect_frames.py raw_filelist.txt
```

This analyzes and reports:
- Frame types (DPR.TYPE)
- Observation technique (DPR.TECH)
- Arm (SEQ.ARM)
- Target names (OBS.TARG.NAME)

---

## File List Format

Both `raw_filelist.txt` and `calib_filelist.txt` are **tab-separated** with these columns:

```
FILE	OBS.TARG.NAME	PRO.CATG	DPR.TYPE	DPR.TECH	SEQ.ARM	DET.DIT	DET.WIN1.DIT1
```

**Example:**
```
FILE	OBS.TARG.NAME	PRO.CATG	DPR.TYPE	DPR.TECH	SEQ.ARM	DET.DIT	DET.WIN1.DIT1
raw/XSHOO.2019-06-26T00:27:31.698.fits	EG274 V11.03		STD,FLUX	ECHELLE,SLIT,NODDING	UVB	120.0
proc_calib/M.XSHOOTER.2019-06-26T11:06:21.776.fits	MASTER_BIAS_UVB	BIAS	IMAGE	UVB
```

See [file-formats.md](../references/file-formats.md) for detailed column descriptions.

---

## Required Frame Types

| Type | Description | Usage |
|------|-------------|-------|
| `STD,FLUX` | Flux standard star | Response curve creation |
| `OBJECT` | Science target | Science data reduction |
| `BIAS` | Bias frame | Calibration |
| `FLAT` or `LAMP,FLAT` | Flat field | Calibration |
| `DARK` | Dark frame | Calibration (NIR optional) |
| `WAVE` or `LAMP,WAVE` | Wavelength calibration | Calibration |

See [dpr-type-values.md](../references/dpr-type-values.md) for complete reference.

---

## Troubleshooting

**"No flux standard frames found"**
- Check DPR.TYPE values: `python scripts/inspect_frames.py raw_filelist.txt`
- Verify you have frames with DPR.TYPE = "STD,FLUX"

**Missing calibration frames**
- Return to ESO archive to download missing calibrations
- Each night requires associated BIAS, FLAT, and WAVE calibrations

---

## Verify Completion

**Before proceeding to Step 5, confirm:**

```bash
# File lists exist
test -f raw_filelist.txt && test -f calib_filelist.txt
# Expected: Both files exist

# File lists are not empty
wc -l raw_filelist.txt calib_filelist.txt
# Expected: Line counts > 1 (header + data)

# File lists have correct format
head -1 raw_filelist.txt
# Expected: "FILE	OBS.TARG.NAME	PRO.CATG	DPR.TYPE..."

# Calibrations were found
grep -c "BIAS" calib_filelist.txt
# Expected: Count > 0
```

**✅ Ready for Step 5 when:** Both file lists exist and contain calibration frames.

---

## Update Todo List

**⚠️ CRITICAL:** Before proceeding to Step 5, update your todo.md:

```bash
# Mark Step 4 as complete and update current step to 5
sed -i '' 's/\- \[ \] Step 4/\- [x] Step 4/' todo.md
sed -i '' 's/Step 4 ← **CURRENT**/Step 5 ← **CURRENT**/' todo.md
sed -i '' 's/Step 4 - Identify Frames/Step 5 - Process Calibrations/' todo.md
sed -i '' 's/Next: Step 4/Next: Step 5/' todo.md
sed -i '' 's/Completed: 3\/9/Completed: 4\/9/' todo.md

# Verify the update
grep "← \*\*CURRENT\*\*" todo.md
# Should show: "Step 5 ← **CURRENT**"
```

**⚠️ REMEMBER:** Always update todo.md after completing each step!

---

## Next Step

With file lists generated, proceed to [Step 5: Process Static Calibration Files](step-05-process-calibrations.md)
