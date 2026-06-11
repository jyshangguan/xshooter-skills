# Step 5: Process Static Calibration Files

**Purpose:** Set up calibration file list and prepare static calibration data for reduction.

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
python scripts/inspect_frames.py raw_filelist.txt --output-calib calib_filelist.txt
```

**What it contains:**
- BIAS frames
- FLAT/LAMP frames
- WAVE/ORDER frames
- DARK frames (optional, NIR only)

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

## Next Step

With calibrations prepared, proceed to [Step 6A: Reduce Flux Standard](step-06-reduce-science/step-06a-flux-standard.md) to create response curves.
