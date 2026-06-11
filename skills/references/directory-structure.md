# Directory Structure Reference

**Complete working directory layout for X-Shooter data reduction.**

---

## Recommended Layout

```
xshoo_target_2019-06-26/
├── raw/                          # Raw FITS files from ESO
│   ├── UVB/
│   ├── VIS/
│   └── NIR/
├── calibrations/                 # Processed calibration files
│   ├── MASTER_BIAS_UVB.fits
│   ├── MASTER_FLAT_SLIT_UVB.fits
│   ├── DISP_TAB_UVB.fits
│   └── ORDER_TAB_EDGES_SLIT_UVB.fits
├── sof/                          # SOF files for pipeline recipes
│   ├── response/
│   └── byarm/
├── red/                          # Reduced data products
│   ├── response/                 # Flux standard outputs
│   │   ├── UVB/
│   │   ├── VIS/
│   │   └── NIR/
│   ├── science/                  # Science target outputs
│   │   ├── UVB/
│   │   ├── VIS/
│   │   └── NIR/
│   └── telluric_molecfit/       # Telluric correction outputs
│       ├── UVB/
│       ├── VIS/
│       └── NIR/
├── logs/                         # Pipeline log files
│   ├── response/
│   │   ├── UVB/
│   │   ├── VIS/
│   │   └── NIR/
│   └── science/
│       ├── UVB/
│       ├── VIS/
│       └── NIR/
├── raw_filelist.txt             # List of raw science frames
├── calib_filelist.txt           # List of calibration frames
└── run_scired.sh                # Science reduction script
```

---

## Directory Purposes

### raw/
Raw FITS files downloaded from ESO, organized by arm:
- `UVB/` - Ultraviolet-blue arm raw frames
- `VIS/` - Visible arm raw frames
- `NIR/` - Near-infrared arm raw frames

### calibrations/
Processed calibration master frames (auto-generated):
- `MASTER_BIAS_<ARM>.fits` - Master bias frames
- `MASTER_FLAT_SLIT_<ARM>.fits` - Master flat fields
- `DISP_TAB_<ARM>.fits` - Dispersion tables
- `ORDER_TAB_EDGES_SLIT_<ARM>.fits` - Order trace tables

### sof/
SOF (Set Of Files) files for pipeline recipes:
- `response/` - Flux standard reduction SOF files
- `byarm/` - Science target reduction SOF files

### red/
Reduced data products:
- `response/` - Flux standard outputs (response curves)
- `science/` - Science target outputs (final spectra)
- `telluric_molecfit/` - Telluric-corrected spectra

### logs/
Pipeline execution log files for debugging:
- `response/` - Flux standard reduction logs
- `science/` - Science target reduction logs

---

## Key Files in Working Directory

| File | Purpose |
|------|---------|
| `raw_filelist.txt` | Tab-separated list of raw science frames |
| `calib_filelist.txt` | Tab-separated list of calibration frames |
| `run_scired.sh` | Generated script for science reduction |

---

## See Also

- [File Formats Reference](file-formats.md) - Input file list format
- [Step 3: Organize Files](../procedures/step-03-organize-files.md) - How to create this structure
