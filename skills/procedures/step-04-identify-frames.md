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
# Basic directories exist from Step 3
ls -d raw unrelated phase3_data 2>/dev/null
# Expected: Directories exist

# FITS files are in raw/
ls raw/*.fits | head -5
# Expected: List of FITS files in raw/

# todo.md exists (created in Step 3)
test -f todo.md
# Expected: No error (todo.md exists)
```

**If directories don't exist:** Return to [Step 3: Organize Files](step-03-organize-files.md)

**Note:** Output directories (`red/`, `sof/`, etc.) will be created automatically by Python scripts in later steps.

---

## Generate File Lists

Generate both file lists from your FITS files using `dfits` and `fitsort`:

```bash
# Generate raw_filelist.txt (science frames: flux standards, science targets)
dfits raw/XSHOO*fits | fitsort object obs.targ.name dpr.type dpr.tech seq.arm det.dit det.win1.dit1 det.read.clock > raw_filelist.txt

# Generate calib_filelist.txt (calibration frames: BIAS, FLAT, WAVE, DARK)
dfits raw/M.X*fits | fitsort pro.catg seq.arm det.dit det.win1.dit1 det.read.clock > calib_filelist.txt
```

**What these commands do:**
- `dfits` extracts FITS header information from files matching the pattern
- `fitsort` formats the output as tab-separated text with specified keywords
- Keywords are specified in short form (e.g., `dpr.type` → `ESO DPR TYPE`)
- Output includes: filename, target, type, technique, arm, exposure times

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
raw/M.XSHOOTER.2019-06-26T11:06:21.776.fits	MASTER_BIAS_UVB	BIAS	IMAGE	UVB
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
- Check if calibration files exist: `ls raw/M.XSH*.fits`
- If missing, return to ESO archive to download missing calibrations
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
sed -i '' 's/Step 4 - Identify Frames/Step 5 - Reduce Flux Standard/' todo.md
sed -i '' 's/Next: Step 4/Next: Step 5/' todo.md
sed -i '' 's/Completed: 3\/8/Completed: 4\/8/' todo.md

# Verify the update
grep "← \*\*CURRENT\*\*" todo.md
# Should show: "Step 5 ← **CURRENT**"
```

**⚠️ REMEMBER:** Always update todo.md after completing each step!

---

## Next Step

With file lists generated, proceed to [Step 5: Reduce Flux Standard (Create Response Curves)](step-05-flux-standard.md)
