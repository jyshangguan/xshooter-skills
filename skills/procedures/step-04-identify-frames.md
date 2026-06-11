# Step 4: Define Which Frames You Need

**Purpose:** Diagnose frame types in your data and generate file lists for reduction.

---

## Inspect Your Frames

Use `inspect_frames.py` to diagnose your data:

```bash
python scripts/inspect_frames.py raw_filelist.txt
```

This analyzes FITS headers and reports:
- Frame types (DPR.TYPE)
- Observation technique (DPR.TECH)
- Arm (SEQ.ARM)
- Target names (OBS.TARG.NAME)

---

## Generate Calibration File List

Create a separate list for calibration frames:

```bash
python scripts/inspect_frames.py raw_filelist.txt --output-calib calib_filelist.txt
```

This automatically identifies:
- BIAS frames
- FLAT/LAMP frames
- WAVE/ORDER frames
- DARK frames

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

## Next Step

With file lists generated, proceed to [Step 5: Process Static Calibration Files](step-05-process-calibrations.md)
