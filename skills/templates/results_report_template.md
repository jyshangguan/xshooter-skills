# X-Shooter Data Reduction Report

**Target:** [Target Name]
**Observation Date:** [YYYY-MM-DD]
**Observation Mode:** [NODDING/STARED]
**Reduced by:** [Your Name]
**Date Reduced:** [YYYY-MM-DD]

---

## Data Summary

| Arm | Science Frames | Flux Standard | Calibration Frames |
|-----|---------------|---------------|---------------------|
| UVB | [N] | [Y/N] | [List] |
| VIS | [N] | [Y/N] | [List] |
| NIR | [N] | [Y/N] | [List] |

---

## Reduction Steps Completed

- [x] Step 1: Download Files from ESO Archive
- [x] Step 2: Inspect and Decompress Downloaded Files
- [x] Step 3: Organize Files in Directory Structure
- [x] Step 4: Identify Frames and Generate File Lists
- [x] Step 5: Process Static Calibration Files
- [x] Step 6A: Reduce Flux Standard (Create Response Curves)
- [x] Step 6B: Reduce Science Targets with Flux Calibration
- [ ] Step 7: Apply Telluric Correction (Optional)
- [ ] Step 8: Visualize Final Spectra

---

## Output Products

### Flux Calibration (Response Curves)

| Arm | Response File | Quality Notes |
|-----|--------------|---------------|
| UVB | `RESPONSE_MERGE1D_SLIT_UVB.fits` | [Notes] |
| VIS | `RESPONSE_MERGE1D_SLIT_VIS.fits` | [Notes] |
| NIR | `RESPONSE_MERGE1D_SLIT_NIR.fits` | [Notes] |

### Science Reduction

| Arm | Output File | Exposure Time | Binning | Quality Notes |
|-----|-------------|---------------|---------|----------------|
| UVB | `SCI_SLIT_FLUX_MERGE1D_UVB.fits` | [s] | [BINxBINy] | [Notes] |
| VIS | `SCI_SLIT_FLUX_MERGE1D_VIS.fits` | [s] | [BINxBINy] | [Notes] |
| NIR | `SCI_SLIT_FLUX_MERGE1D_NIR.fits` | [s] | [BINxBINy] | [Notes] |

### Telluric Correction (if applied)

| Arm | Output File | Method | Notes |
|-----|-------------|--------|-------|
| VIS | [File] | molecfit | [Notes] |
| NIR | [File] | molecfit | [Notes] |

---

## Quality Assessment

### Signal-to-Noise (estimated)

| Arm | Wavelength Range | S/N | Notes |
|-----|-----------------|-----|-------|
| UVB | [300-550 nm] | [~] | [Notes] |
| VIS | [550-1000 nm] | [~] | [Notes] |
| NIR | [1000-2480 nm] | [~] | [Notes] |

### Reduction Quality

- **UVB:** [Good/Fair/Poor] - [Comments]
- **VIS:** [Good/Fair/Poor] - [Comments]
- **NIR:** [Good/Fair/Poor] - [Comments]

### Known Issues

[List any known problems with the reduction]

---

## Calibration Details

### Static Calibrations
- **Pipeline version:** [esopipe-xshoo version]
- **Static calibrations:** [Path to datastatic directory]

### Processed Calibrations
- **Bias frames:** [Date/Time]
- **Flat frames:** [Date/Time]
- **Wavelength calibration:** [Date/Time]
- **Dark frames:** [Date/Time, NIR only]

### Flux Standard
- **Standard star:** [Name]
- **Observation date:** [YYYY-MM-DD]
- **Response curve quality:** [Good/Fair/Poor]

---

## Files and Locations

**Working directory:** `/path/to/working/directory/`

**Key outputs:**
- `red/science/[ARM]/SCI_SLIT_FLUX_MERGE1D_[ARM].fits`
- `red/response/[ARM]/RESPONSE_MERGE1D_SLIT_[ARM].fits`
- `sof/byarm/scired_*.sof`
- `sof/response/response_*.sof`

---

## Notes

[Any additional observations, special circumstances, or lessons learned]
