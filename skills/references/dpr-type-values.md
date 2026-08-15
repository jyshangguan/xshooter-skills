# DPR.TYPE and DPR.TECH Values Reference

**Data product type and observation technique codes for X-Shooter.**

---

## DPR.TYPE Values

Data product type identifies the purpose of each frame.

### Primary DPR.TYPE Values

| Value | Description | Usage |
|-------|-------------|-------|
| `STD,FLUX` | Flux standard star | Response curve creation |
| `OBJECT` | Science target | Science data reduction |
| `BIAS` | Bias frame | Calibration |
| `FLAT` or `LAMP,FLAT` | Flat field | Calibration |
| `DARK` | Dark frame | Calibration (NIR optional) |
| `WAVE` or `LAMP,WAVE` | Wavelength calibration | Calibration |

### Composite DPR.TYPE Values

Some DPR.TYPE values are comma-separated combinations:
- `STD,FLUX` - Standard star for flux calibration
- `LAMP,FLAT` - Flat field using lamp illumination
- `LAMP,WAVE` - Wavelength calibration using lamp frames

---

## DPR.TECH Values

Observation technique specifies how the data was acquired.

| Value | Description |
|-------|-------------|
| `ECHELLE,SLIT,NODDING` | Nodding mode (default, recommended) |
| `ECHELLE,SLIT,STARED` | Stared mode |

### NODDING vs STARED

**NODDING mode (recommended):**
- Telescope nods between two positions (A and B)
- Automatic pair subtraction removes sky background
- Dark frames optional (pair subtraction handles dark current)
- Most common mode for X-Shooter
- ✅ Fully supported by this skill

**STARED mode:**
- Telescope stares at single position
- Requires separate sky frames or dark frames
- Less commonly used
- ❌ Not yet supported — see [observation-modes.md](observation-modes.md) for recipe requirements

**Other modes (not yet supported):**
- `ECHELLE,SLIT,OFFSET` — on/off mode with explicit sky frames
- `ECHELLE,IFU,STARED` / `ECHELLE,IFU,OFFSET` — integral-field unit, 3D cubes
- See [observation-modes.md](observation-modes.md) for the full mode matrix

---

## Checking DPR Values

Inspect your data to see what DPR.TYPE and DPR.TECH values you have:

```bash
python scripts/inspect_frames.py raw_filelist.txt
```

This reports:
- DPR.TYPE for each frame
- DPR.TECH for each frame
- SEQ.ARM (UVB/VIS/NIR)
- OBS.TARG.NAME (target name)

---

## Common Patterns

### Flux Standard Observation
```
DPR.TYPE: STD,FLUX
DPR.TECH: ECHELLE,SLIT,NODDING
SEQ.ARM: UVB, VIS, NIR
```

### Science Target Observation
```
DPR.TYPE: OBJECT
DPR.TECH: ECHELLE,SLIT,NODDING
SEQ.ARM: UVB, VIS, NIR
```

### Calibration Frame
```
DPR.TYPE: BIAS, FLAT, or WAVE
DPR.TECH: IMAGE (for calibrations)
SEQ.ARM: UVB, VIS, or NIR
```

---

## See Also

- [Step 4: Identify Frames](../procedures/step-04-identify-frames.md) - How to diagnose frame types
- [File Formats Reference](file-formats.md) - Input file list format
