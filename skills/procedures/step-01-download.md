# Step 1: Download Files from ESO Archive

**Purpose:** Retrieve X-Shooter raw data and associated calibration files from the ESO archive.

---

## Using the ESO Archive

1. Visit the ESO archive: `http://archive.eso.org/cms.html`
2. Select your observation date range
3. Choose instrument: X-Shooter
4. Download all associated files for your observations

**What to download:**
- Raw science frames (OBJECT, STD,FLUX)
- Associated calibration files for each night:
  - BIAS frames
  - FLAT/LAMP frames
  - WAVE/ORDER frames (wavelength calibration)
  - DARK frames (NIR arm, optional)

**Important:** Always download BOTH science frames AND associated calibrations. Missing calibrations will cause reduction failures.

---

## Tips

- **Download by Observation Block (OB):** Groups related files together
- **Check completeness:** Verify you have calibrations for each night
- **File format:** Files may be compressed (.Z or .gz format)
- **Naming convention:** ESO files follow pattern: `XSHOO.YYYY-MM-DDTHH:MM:SS.fits`

---

## Next Step

Once files are downloaded, proceed to [Step 2: Inspect and Decompress](step-02-inspect-decompress.md)
