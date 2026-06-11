# File Formats Reference

**Input file formats for X-Shooter data reduction.**

---

## Input File List Format

Both `raw_filelist.txt` and `calib_filelist.txt` use **tab-separated** format with headers.

---

## Format Specification

**Header row:**
```
FILE	OBS.TARG.NAME	PRO.CATG	DPR.TYPE	DPR.TECH	SEQ.ARM	DET.DIT	DET.WIN1.DIT1
```

**Example rows:**
```
FILE	OBS.TARG.NAME	PRO.CATG	DPR.TYPE	DPR.TECH	SEQ.ARM	DET.DIT	DET.WIN1.DIT1
raw/XSHOO.2019-06-26T00:27:31.698.fits	EG274 V11.03		STD,FLUX	ECHELLE,SLIT,NODDING	UVB	120.0
raw/M.XSHOOTER.2019-06-26T11:06:21.776.fits	MASTER_BIAS_UVB	BIAS	IMAGE	UVB
```

---

## Column Descriptions

| Column | Description | Example | Required |
|--------|-------------|---------|----------|
| FILE | Path to FITS file | `raw/XSHOO.2019-06-26T00:27:31.698.fits` | Yes |
| OBS.TARG.NAME | Target name | `Fairall49`, `EG274 V11.03` | Yes (science) |
| PRO.CATG | Product category | `MASTER_BIAS_UVB`, `BIAS` | No |
| DPR.TYPE | Data product type | `OBJECT`, `STD,FLUX`, `BIAS` | Yes |
| DPR.TECH | Observation technique | `ECHELLE,SLIT,NODDING` | Yes |
| SEQ.ARM | Arm (UVB/VIS/NIR) | `UVB`, `VIS`, `NIR` | Yes |
| DET.DIT | Detector integration time | `120.0`, `89.999996` | No |
| DET.WIN1.DIT1 | Window integration time | Various | No |

---

## Important Notes

**Tab-separated:** Use TAB characters, not spaces or commas.

**Target names with spaces:** The tab-separated format handles spaces in target names correctly.

**Column order:** Must match the header exactly. Scripts parse by column position.

**Empty columns:** Some columns may be empty (like PRO.CATG for raw files).

**Header keywords vs FITS keywords:** The column headers (e.g., `DPR.TYPE`, `SEQ.ARM`) are file list column names. The actual FITS header keywords use `ESO` prefix (e.g., `ESO DPR TYPE`, `ESO SEQ ARM`, `HIERARCH ESO PRO CATG`). The scripts handle this translation automatically.

---

## File List Types

### raw_filelist.txt
Contains science observation frames:
- STD,FLUX frames (flux standards)
- OBJECT frames (science targets)

### calib_filelist.txt
Contains calibration frames:
- BIAS frames
- FLAT/LAMP frames
- WAVE/ORDER frames
- DARK frames (optional)

---

## Generating File Lists

**Recommended method (dfits + fitsort):**
```bash
# Generate raw file list (science frames)
dfits raw/XSHOO*fits | fitsort object obs.targ.name dpr.type dpr.tech seq.arm det.dit det.win1.dit1 > raw_filelist.txt

# Generate calibration file list
dfits raw/M.X*fits | fitsort pro.catg seq.arm det.dit det.win1.dit1 > calib_filelist.txt

# Optional: Diagnose existing file lists
python scripts/inspect_frames.py raw_filelist.txt
```

**Alternative method (Python scripts):**
```bash
# Generate raw file list (alternative)
python scripts/make_raw_filelist.py raw/

# Generate calibration file list (alternative)
python scripts/make_calib_filelist.py -r raw/
```

---

## See Also

- [Step 4: Identify Frames](../procedures/step-04-identify-frames.md) - How to create file lists
- [DPR.TYPE Values Reference](dpr-type-values.md) - Data product type codes
