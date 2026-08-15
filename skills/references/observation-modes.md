# X-Shooter Observation Modes Reference

**All X-Shooter observing modes, their pipeline recipes, and current skill support status.**

Strategy: this skill grows mode-by-mode. NODDING is fully implemented; other modes
are documented here with their recipe requirements so they can be added when a
dataset actually needs them.

---

## Mode Matrix

| Configuration | DPR.TECH | Science recipe | Response recipe | Skill support |
|---------------|----------|----------------|-----------------|---------------|
| SLIT + NODDING | `ECHELLE,SLIT,NODDING` | `xsh_scired_slit_nod` | `xsh_respon_slit_nod` | ✅ Full |
| SLIT + STARED | `ECHELLE,SLIT,STARED` | `xsh_scired_slit_stare` | `xsh_respon_slit_stare` | ❌ Not yet |
| SLIT + OFFSET (on/off) | `ECHELLE,SLIT,OFFSET` | `xsh_scired_slit_offset` | `xsh_respon_slit_offset` | ❌ Not yet |
| IFU + STARED | `ECHELLE,IFU,STARED` | `xsh_scired_ifu_stare` (+ `_drl` variant) | — | ❌ Not yet |
| IFU + OFFSET (on/off) | `ECHELLE,IFU,OFFSET` | `xsh_scired_ifu_offset` (+ `_drl` variant) | — | ❌ Not yet |

Auxiliary recipes (mode-independent): `xsh_mbias`, `xsh_mdark`, `xsh_mflat`,
`xsh_wavecal`, `xsh_orderpos`, `xsh_2dmap`, `xsh_predict`, `xsh_flexcomp`,
`xsh_cfg_recover`, `xsh_util_physmod`, `xsh_geom_ifu`, `xsh_lingain`.

Telluric correction (all modes, VIS/NIR): `xsh_molecfit_model` →
`xsh_molecfit_calctrans` → `xsh_molecfit_correct`.

---

## SLIT + NODDING (implemented)

The default and most common mode. Telescope nods between A and B positions;
the pipeline does pair subtraction, so sky and dark current are removed
automatically (MASTER_DARK only required for NIR).

- Science: `xsh_scired_slit_nod`, raw tag `OBJECT_SLIT_NOD_<arm>`, n frames even
- Response: `xsh_respon_slit_nod`, raw tag `OBJECT_SLIT_NOD_<arm>` (standard star
  frames go through the same recipe), n frames even
- Key outputs: `SCI_SLIT_FLUX_MERGE1D_<arm>`, `FLUX_SLIT_MERGE1D_<arm>` (response)

Handled by `make_response_sof.py` and `make_full_sof.py`.

---

## SLIT + STARED (not yet implemented)

Telescope stares at a single position; sky is subtracted from inter-order
background and (optionally) a master dark. Science requires n == 1 or n >= 3 frames.

**`xsh_scired_slit_stare` inputs (from `esorex --man`):**
- Raw science frames, Tag = `OBJECT_SLIT_STARE_<arm>` (n == 1 or >= 3)
- `SPECTRAL_FORMAT_TAB_<arm>` (static)
- `MASTER_BIAS_<arm>` (UVB/VIS)
- `MASTER_DARK_<arm>` (optional)
- `MASTER_FLAT_SLIT_<arm>`, `ORDER_TAB_EDGES_SLIT_<arm>`
- poly mode: `WAVE_TAB_2D_<arm>` (+ optional `DISP_TAB_<arm>`)
- physmod mode: `XSH_MOD_CFG_TAB_<arm>`
- Optional: `SKY_SUB_BKPTS_<arm>`, `BP_MAP_NL_<arm>`, `BP_MAP_RP_<arm>`,
  `SKY_LINE_LIST_<arm>` (required if sky-method=BSPLINE)
- Flux-calibration inputs: `RESPONSE_MERGE1D_SLIT_<arm>`, `ATMOS_EXT_<arm>`
- Products: `SCI_SLIT_STARE_*` (PREFIX = SCI/FLUX/TELL by DPR.TYPE)

**`xsh_respon_slit_stare` inputs (from `esorex --man`):**
- ONE raw standard frame, Tag = `STD_FLUX_SLIT_STARE_<arm>`
- `MASTER_BIAS_<arm>` (UVB/VIS), `MASTER_DARK_<arm>` (required here),
  `MASTER_FLAT_SLIT_<arm>`, `ORDER_TAB_EDGES_<arm>`, `WAVE_TAB_2D_<arm>`
- `FLUX_STD_CATALOG_<arm>` (static: `xsh_star_catalog_<arm>.fits`)
- `RESP_FIT_POINTS_CAT_<arm>` (static: `xsh_response_fit_waves_cat_<arm>.fits`)
- `ATMOS_EXT_<arm>` (static: `xsh_paranal_extinct_model_<arm>.fits`)
- Products: `RESPONSE_ORDER1D_SLIT_<arm>`, `RESPONSE_MERGE1D_SLIT_<arm>`,
  `FLUX_SLIT_*` spectra, `EFFICIENCY_SLIT_<arm>`

When implementing: note the response recipe takes a single raw STD frame per arm
and needs the star catalog + response fit points tables (both in datastatic).

---

## SLIT + OFFSET / on-off (not yet implemented)

Explicit sky frames: each science exposure is paired with a sky exposure taken
at an offset position.

**`xsh_scired_slit_offset` inputs (from `esorex --man`):**
- n science + n sky frames, Tags = `STD_FLUX_SLIT_OFFSET_<arm>` and `SKY_SLIT_<arm>`
- `SPECTRAL_FORMAT_TAB_<arm>`, `MASTER_FLAT_SLIT_<arm>`,
  `ORDER_TABLE_EDGES_SLIT_<arm>`, `WAVE_TAB_2D_<arm>`
- Optional: `DISP_TAB_<arm>` (required if rectify-conserve-flux=TRUE),
  `BP_MAP_NL/RP_<arm>`, `RESPONSE_MERGE1D_SLIT_<arm>`, `ATMOS_EXT_<arm>`,
  `TELL_MASK_<arm>`, `MRESPONSE_MERGE1D_SLIT_<arm>`
- Products: `SCI_SLIT_OFFSET_*` incl. `PREFIX_SKY_*` and sky images

**`xsh_respon_slit_offset`:** same frame pairing; additionally requires
`FLUX_STD_CATALOG_<arm>`, `RESP_FIT_POINTS_CAT_<arm>`, `ATMOS_EXT_<arm>`.

---

## IFU modes (not yet implemented)

Integral-field unit observations build 3D data cubes. Rare for AGN/spectroscopy
programs. Recipes: `xsh_scired_ifu_stare` / `xsh_scired_ifu_offset` (the `_drl`
variants use the ESO DRS framework). Requires `IFU_CFG_TAB_<arm>` (present in
datastatic) and `xsh_geom_ifu` geometry products. Consult the X-Shooter Pipeline
User Manual chapter on IFU reduction before implementing.

---

## How to detect the mode of your dataset

```bash
dfits raw/XSHOO*.fits | fitsort dpr.type dpr.tech seq.arm obs.targ.name \
  | awk -F'\t' '{print $2, $3}' | sort | uniq -c
```

`DPR.TECH` tells you the mode; `DPR.TYPE` tells you the frame purpose.
See [dpr-type-values.md](dpr-type-values.md).

---

## See Also

- [pipeline-recipes.md](pipeline-recipes.md) - recipe details for the implemented flow
- [dpr-type-values.md](dpr-type-values.md) - DPR.TYPE/DPR.TECH codes
