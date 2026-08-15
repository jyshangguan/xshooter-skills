---
name: xshooter
description: Use this skill when the user asks for "X-Shooter data reduction", "X-Shooter spectra", "flux calibration", "telluric correction", "reduce X-Shooter data", "X-Shooter pipeline", "flux standard reduction", or discusses X-Shooter echelle spectroscopy reduction, ESO X-Shooter instrument, processing X-Shooter FITS data, or organizing X-Shooter files from ESO archive.
---

# X-Shooter Data Reduction Skill

**Description:** Complete X-Shooter echelle spectroscopy data reduction workflow from downloaded ESO files to final flux-calibrated and telluric-corrected spectra.

**Author:** Shangguan Jinyi

---

## Quick Start

This skill guides you through the complete X-Shooter data reduction workflow in 9 steps:

0. **Setup Skills** - Configure X-Shooter pipeline paths (REQUIRED FIRST STEP)
1. **Download Files** - Retrieve data from ESO archive
2. **Inspect & Decompress** - Verify and decompress downloaded files
3. **Organize Files** - Set up directory structure
4. **Identify Frames** - Diagnose frame types with `inspect_frames.py`
5. **Process Calibrations** - Create calibration file list
6. **Reduce Science Data** - Flux standards → Science targets
7. **Telluric Correction** - Remove atmospheric absorption (recommended for VIS/NIR)
8. **Visualize Spectra** - Plot final results

**Where to start:**
- **⚠️ FIRST TIME USERS?** Start with [Step 0](procedures/step-00-setup-skills.md) - REQUIRED setup
- **Starting from scratch?** Begin with [Step 0](procedures/step-00-setup-skills.md), then [Step 1](procedures/step-01-download.md)
- **Already have FITS files?** Start at [Step 2](procedures/step-02-inspect-decompress.md) or [Step 3](procedures/step-03-organize-files.md)
- **Need to diagnose frame types?** Go to [Step 4](procedures/step-04-identify-frames.md)
- **Troubleshooting issues?** See [troubleshooting.md](troubleshooting.md)
- **Setting up dependencies?** See [dependencies.md](dependencies.md)

**⚠️ Before you begin - IMPORTANT:**
- Call Python scripts **directly** from the xshooter-skills package
- **DO NOT copy** scripts to your working directory
- Use full path to scripts: `python /path/to/xshooter-skills/skills/scripts/make_*.py`
- Or add scripts to your PATH: `export PATH="$PATH:/path/to/xshooter-skills/skills/scripts"`

---

## ⚠️ CRITICAL: Always Use Python Scripts

**⚠️ DO NOT write SOF files or run reductions manually!**

This skill provides Python scripts that automatically:
- **Create SOF files** with correct format and ordering
- **Generate reduction scripts** for each arm and observation mode
- **Handle directory creation** and file organization
- **Validate inputs** before pipeline execution

**Why you MUST use the provided scripts:**
- SOF files require specific format and frame ordering
- Manual SOF creation leads to reduction failures
- Scripts handle complex cases (NODDING vs STARED, different arms)
- Automatic validation prevents common errors
- Consistent workflow across all datasets

**Correct approach:**
```bash
# ✅ Use Python scripts to create SOF files
python scripts/make_response_sof.py raw_filelist.txt calib_filelist.txt
python scripts/make_full_sof.py raw_filelist.txt calib_filelist.txt

# ✅ Run the generated reduction scripts
./run_nod_<TARGET>_<DATE>_UVB.sh
./run_scired.sh
```

**Incorrect approach:**
```bash
# ❌ DO NOT write SOF files manually
# ❌ DO NOT run xsh_* recipes directly without scripts
# ❌ DO NOT guess at frame ordering or format
# ❌ DO NOT copy scripts to your working directory - call them directly
```

**⚠️ IMPORTANT: Call scripts directly from the skills package:**
```bash
# ✅ CORRECT - Call scripts directly from skills package
python /path/to/xshooter-skills/skills/scripts/make_response_sof.py raw_filelist.txt calib_filelist.txt

# ❌ WRONG - Do NOT copy scripts to working directory
cp /path/to/xshooter-skills/skills/scripts/*.py .
python make_response_sof.py raw_filelist.txt calib_filelist.txt
```

**Available Python scripts:**
- `scripts/make_raw_filelist.py` - Generate science frame list
- `scripts/make_calib_filelist.py` - Generate calibration frame list
- `scripts/inspect_frames.py` - Diagnose frame types
- `scripts/make_response_sof.py` - Create flux standard SOF files
- `scripts/make_full_sof.py` - Create science target SOF files
- `scripts/plot_spectra.py` - Visualize final spectra

---

## ⚠️ esorex Manual Caveats

**⚠️ The esorex --man documentation may be misleading!**

When you run `esorex --man xsh_scired_slit_nod` (or other X-Shooter recipes), the manual may show frame tags and file formats that don't match the actual file naming conventions used by this workflow.

**Important distinction - Filename vs SOF Tag:**
- **Output filename:** `FLUX_SLIT_MERGE1D_<ARM>.fits` (actual file created by pipeline)
- **SOF file tag:** `RESPONSE_MERGE1D_SLIT_<ARM>` (tag used in SOF files)

**Common confusion:**
- esorex --man shows: `RESPONSE_MERGE1D_SLIT_arm` as expected frame tag ✅ This is CORRECT!
- Files are named: `FLUX_SLIT_MERGE1D_<ARM>.fits` ✅ This is also CORRECT!
- The Python scripts handle the conversion automatically

**Why this distinction matters:**
- The pipeline requires specific frame tags in SOF files to recognize file types
- make_full_sof.py automatically tags response files as `RESPONSE_MERGE1D_SLIT_<ARM>`
- This allows the pipeline to find and apply response curves correctly

**What to do:**
- **Use the Python scripts** to create SOF files (they handle tags correctly)
- **Don't manually create SOF files** unless you understand the tag system
- Follow the provided verification steps to confirm flux calibration worked
- Check that SOF files contain `RESPONSE_MERGE1D_SLIT_<ARM>` tags for response files

**Bottom line:** The skills documentation has been tested with real data. Follow the procedures here rather than trying to interpret esorex man pages.

---

## Complete Workflow Overview

```mermaid
flowchart LR
    A[Step 1: Download] --> B[Step 2: Inspect]
    B --> C[Step 3: Organize]
    C --> D[Step 4: Identify Frames]
    D --> E[Step 5: Flux Standard]
    E --> F[Step 6: Science Targets]
    F --> G[Step 7: Telluric Correction]
    G --> H[Step 8: Visualize]
    
    style E fill:#e1f5ff
    style F fill:#fff4e1
```

**Key outputs:**
- `FLUX_SLIT_MERGE1D_<ARM>.fits` - Flux-calibrated standard spectrum
- `SCI_SLIT_FLUX_MERGE1D_<ARM>.fits` - Flux-calibrated science spectrum ⭐
- `SCIENCE_TELLURIC_CORR_SCI_SLIT_FLUX_MERGE1D_<ARM>.fits` - Telluric-corrected spectrum

---

## ⚡ Quick Check: Skip Flux Standard if Response Curves Exist

**After Step 4, check if you already have response curves:**

```bash
# Check if RESPONSE_MERGE1D_SLIT files exist in raw/
grep "RESPONSE_MERGE1D_SLIT" calib_filelist.txt
```

**If RESPONSE_MERGE1D_SLIT files are listed:**
- ✅ You can **skip Step 5** (Flux Standard Reduction)
- ✅ Proceed directly to [Step 6: Science Targets](procedures/step-06-science-targets.md)
- ✅ The script will automatically use these existing response curves

**Why this works:**
- ESO provides Phase 3 processed calibration products including response curves
- `make_full_sof.py` automatically finds and uses RESPONSE_MERGE1D_SLIT files from `calib_filelist.txt`
- These files serve the same purpose as newly created response curves

**When to still reduce flux standards:**
- You want response curves specific to your observation date
- Existing response curves are from different instrument configurations
- You need to verify the calibration process works

---

## Detailed Procedures

| Step | Procedure | Description |
|------|-----------|-------------|
| 1 | [Download Files](procedures/step-01-download.md) | Retrieve X-Shooter data from ESO archive |
| 2 | [Inspect & Decompress](procedures/step-02-inspect-decompress.md) | Verify and decompress downloaded files |
| 3 | [Organize Files](procedures/step-03-organize-files.md) | Create directory structure and organize files |
| 4 | [Identify Frames](procedures/step-04-identify-frames.md) | Diagnose frame types and generate file lists |
| 5 | [Flux Standard Reduction](procedures/step-05-flux-standard.md) | Create response curves from flux standards |
| 6 | [Science Target Reduction](procedures/step-06-science-targets.md) | Reduce science targets with flux calibration |
| 7 | [Telluric Correction](procedures/step-07-telluric-correction.md) | Remove atmospheric absorption (VIS/NIR) |
| 8 | [Visualize Spectra](procedures/step-08-visualize-spectra.md) | Plot and analyze final spectra |

---

## Reference Material

| Topic | Reference |
|-------|-----------|
| Directory structure | [directory-structure.md](references/directory-structure.md) |
| File formats | [file-formats.md](references/file-formats.md) |
| DPR.TYPE values | [dpr-type-values.md](references/dpr-type-values.md) |
| Observation modes | [observation-modes.md](references/observation-modes.md) |
| Pipeline recipes | [pipeline-recipes.md](references/pipeline-recipes.md) |
| Command reference | [command-reference.md](references/command-reference.md) |

---

## Common Tasks

**Generate file lists:**
```bash
# Science frames (flux standards + science targets)
dfits raw/XSHOO*fits | fitsort object obs.targ.name dpr.type dpr.tech seq.arm det.dit det.win1.dit1 > raw_filelist.txt

# Calibration frames
dfits raw/M.X*fits | fitsort pro.catg seq.arm det.dit det.win1.dit1 > calib_filelist.txt

# Optional: Diagnose existing file lists
python scripts/inspect_frames.py raw_filelist.txt
```

**Reduce flux standard:**
```bash
python scripts/make_response_sof.py raw_filelist.txt calib_filelist.txt
./run_nod_<TARGET>_<DATE>_UVB.sh
```

**Reduce science target:**
```bash
python scripts/make_full_sof.py raw_filelist.txt calib_filelist.txt
./run_scired.sh
```

**Plot spectrum:**
```bash
python scripts/plot_spectra.py
```

---

## Troubleshooting & Setup

- **Common issues:** [troubleshooting.md](troubleshooting.md)
- **Dependencies & configuration:** [dependencies.md](dependencies.md)

---

## Quick Tips

1. **⚠️ ALWAYS use Python scripts** to create SOF files and reduction scripts
2. Download complete datasets (science + calibrations)
3. Organize files: FITS files to `raw/`, auxiliary files to `unrelated/`
4. Check frame types with `inspect_frames.py` before reducing
5. Process flux standards BEFORE science targets
6. NODDING mode is preferred (automatic pair subtraction)
7. Telluric correction is optional (VIS/NIR only)
8. **Only SLIT+NODDING is implemented** — for STARED/OFFSET/IFU data, see [observation-modes.md](references/observation-modes.md) and extend the scripts as needed (strategy: add modes on demand)

---

## Workflow Validation

**Each step includes validation checkpoints to ensure proper completion:**

- **Prerequisites:** Each step verifies the previous step was completed successfully
- **Completion checks:** Each step confirms outputs are ready for the next step
- **Clear guidance:** If validation fails, you'll know exactly which step to revisit

**Example validation flow:**
```bash
# Before Step 3: Verify files are decompressed (from Step 2)
ls *.Z *.gz 2>/dev/null  # Should return no output

# Before Step 4: Verify directory structure exists (from Step 3)
ls -d raw/*/ calibrations/  # Should list directories

# Before Step 5: Verify file lists contain calibration frames
grep "BIAS" calib_filelist.txt  # Should show BIAS frames
```

**Benefits:**
- Catch errors early before they propagate
- Clear feedback when something is missing
- Step-by-step confidence that your reduction is on track

---

## ⚠️ Todo List System (CRITICAL)

**⚠️ IMPORTANT:** This workflow uses a todo list system for progress tracking.

**How it works:**
1. **Step 3** creates `todo.md` in your working directory
2. **Every step** begins by checking the todo list
3. **Every step** updates the todo list after completion
4. **Final step** marks the workflow as complete

**⚠️ CRITICAL RULES:**
- **⚠️ Check todo list at the BEGINNING of EVERY step**
- **⚠️ Update todo list after completing EACH step**
- **⚠️ Keep this procedure for EVERY task**

**Example todo.md structure:**
```markdown
# X-Shooter Data Reduction Workflow Checklist

## Workflow Steps

- [x] Step 1: Download Files from ESO Archive
- [x] Step 2: Inspect and Decompress Downloaded Files
- [x] Step 3: Organize Files in Directory Structure
- [ ] Step 4: Identify Frames and Generate File Lists ← **CURRENT**
- [ ] Step 5: Reduce Flux Standard (Create Response Curves)
- [ ] Step 6: Reduce Science Targets with Flux Calibration
- [ ] Step 7: Apply Telluric Correction (Recommended)
- [ ] Step 8: Visualize Final Spectra

## Progress Tracking

- **Completed:** 3/9 steps (33%)
- **Current:** Step 4 - Identify Frames
- **Next:** Step 5 - Reduce Flux Standard
```

**Benefits:**
- Persistent progress tracking in your working directory
- Clear visual indication of current step
- Prevents skipping steps or losing track
- Provides a completion record for your work

---

## ⚠️ Dual-Report System (CRITICAL)

**⚠️ IMPORTANT:** Every reduction workflow MUST produce two reports:

1. **problem_note.md** - Record of problems encountered and solutions applied
2. **results.md** - Summary of reduction results and data products

**⚠️ CRITICAL RULES:**
- **⚠️ Create problem_note.md at the START of the workflow**
- **⚠️ Update problem_note.md WHENEVER a problem is encountered or solved**
- **⚠️ Create results.md at the END of Step 6 (after science reduction)**
- **⚠️ Use the provided templates to ensure consistent report format**

**Report templates are available in `skills/templates/`:**
- `problem_note_template.md` - Template for problem tracking during workflow
- `reduction_summary_template.md` - Comprehensive template for final reduction summary (recommended)
- `results_report_template.md` - Basic template for final results summary

**Why this matters:**
- **problem_note.md** captures what went wrong and how you fixed it — essential for reproducibility
- **results.md** documents the final data products — essential for future use and publication
- Together, they provide a complete record of your reduction workflow

**Example problem_note.md structure:**
```markdown
# Problem Notes: X-Shooter Data Reduction Workflow Issues

**Date:** 2025-06-11
**Dataset:** Fairall49, 2019-06-25/26, NODDING mode
**Working directory:** `/path/to/working/directory/`

---

## Problem 1: FITS Header Keyword Format

### What happened
The actual FITS header keywords use `ESO` prefix format instead of standard keywords.

### Root cause
ESO X-Shooter files use `ESO SEQ ARM` instead of `SEQ.ARM`.

### Fix applied
Updated scripts to use correct ESO keyword format.

### Status
- [x] Resolved
```

**Example results.md structure:**
```markdown
# X-Shooter Data Reduction Report

**Target:** Fairall49
**Observation Date:** 2019-06-26
**Observation Mode:** NODDING

---

## Data Summary

| Arm | Science Frames | Output File |
|-----|---------------|-------------|
| UVB | 2 | SCI_SLIT_FLUX_MERGE1D_UVB.fits |
| VIS | 2 | SCI_SLIT_FLUX_MERGE1D_VIS.fits |
| NIR | 2 | SCI_SLIT_FLUX_MERGE1D_NIR.fits |

---

## Output Products

### Flux Calibration
- UVB: FLUX_SLIT_MERGE1D_UVB.fits ✅
- VIS: FLUX_SLIT_MERGE1D_VIS.fits ✅
- NIR: FLUX_SLIT_MERGE1D_NIR.fits ✅
```

---

## Next Steps

Choose your starting point:
- **New to X-Shooter reduction?** Start with [dependencies.md](dependencies.md) to set up your environment
- **Ready to process data?** Go to [Step 1: Download Files](procedures/step-01-download.md)
- **Have raw files already?** Jump to [Step 3: Organize Files](procedures/step-03-organize-files.md)
