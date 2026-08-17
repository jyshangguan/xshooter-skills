# ESO Pipeline Skills

Skills for Hermes Agent to process ESO X-Shooter spectroscopic data — from raw archive files to flux-calibrated, telluric-corrected science spectra.

## What Are These Skills?

These are procedural modules that teach Hermes Agent how to perform specific ESO data reduction tasks. Each folder contains a `SKILL.md` (instructions for the agent) plus supporting scripts and references. When loaded, Hermes can execute the full reduction workflow automatically.

## Modules

### `eso-xshooter-reduction/` — Full Reduction Pipeline

**Purpose**: End-to-end X-Shooter data reduction (raw FITS → science spectra)

**Scripts** (`eso-xshooter-reduction/scripts/`):
- Stage 0-2: Data download and calibration discovery
- Stage 3-8: Master calibration construction (bias, dark, flat, order positions)
- Stage 9-11: Flux calibration (standard star response, science reduction)
- Stage 12-13: Telluric correction (molecfit) and final report generation

**Usage**:
```python
# From Hermes, invoke the skill directly
# Hermes will call run_all.py with appropriate parameters
```

**Key features**:
- Idempotent stages (safe to re-run)
- Resume from failed stage: `run_all.py --from-stage N`
- Shared calibration pools for multi-target nights
- Automatic binning detection and calibration matching

### `eso-archive-download/` — ESO Archive Data Retrieval

**Purpose**: Query and download raw X-Shooter data from the ESO archive

**Scripts**:
- `scripts/eso_download.py`: Main downloader with retry/resume/decompression
- `scripts/eso_fits_tools/`: C utilities for FITS header inspection

**Usage**:
```python
# Hermes uses this to download data before reduction
# Supports: program ID, night range, target name, DP.ID queries
```

**Key features**:
- Resumable downloads (partial files handled)
- Automatic decompression (.fits.Z → .fits)
- Multi-pass retry on transient failures
- Header-based frame selection

### `feishu-monitor-doc/` — Progress Tracking

**Purpose**: Create and update a rolling progress document in Feishu

**Script**: `monitor_doc.py`

**Usage**:
```bash
# From command line
python3 monitor_doc.py "Stage 3 completed: 15 nights done"

# From Python
import monitor_doc
monitor_doc.log("Night 2026-02-08: NGC5995 reduction complete")
```

**Key features**:
- Rolling window (keeps last 20 messages, newest first)
- Auto-creates doc on first use
- Used by `eso-xshooter-reduction/` to display live progress

### `task-group/` — Feishu Group Messaging

**Purpose**: Send messages to a Feishu group chat with optional @mention notifications

**Script**: `task_group.py`

**Usage**:
```bash
# Normal message (no notification)
python3 task_group.py "Processing night 2026-02-08..."

# Important message (with @mention, breaks through mute)
python3 task_group.py --mention "Need confirmation: flat field synthesis OK?"

# Create/rename group
python3 task_group.py --title "116.28PA.001 Reduction" "Task started"
```

**Key features**:
- Auto-creates group on first use
- `--mention` flag triggers @user notification (breaks through group mute)
- Timestamped messages
- No rolling window needed (Feishu handles history)

### `skills/` — Original X-Shooter Knowledge Base

**Purpose**: Reference documentation and procedures for X-Shooter reduction

**Contents**:
- `SKILL.md`: Overview of the X-Shooter reduction workflow
- `procedures/`: Step-by-step guides for each stage
- `references/`: DPR types, observation modes, file formats
- `scripts/`: Helper utilities (SOF builders, frame inspectors)

**Note**: This is the original skill from which `eso-xshooter-reduction/` was developed. It contains more detailed documentation but less automation.

## Installation

Symlink each skill folder into Hermes Agent's skill directory:

```bash
cd ~/.hermes/skills/research/
ln -s /path/to/xshooter-skills/eso-xshooter-reduction .
ln -s /path/to/xshooter-skills/eso-archive-download .
ln -s /path/to/xshooter-skills/feishu-monitor-doc .
ln -s /path/to/xshooter-skills/task-group .
ln -s /path/to/xshooter-skills/skills xshooter
```

The `xshooter` symlink name is required for backward compatibility.

## Dependencies

**System**:
- ESO pipeline (esorex) in PATH
- Python 3.8+ with `astropy`, `numpy`, `matplotlib`, `requests`
- `molecfit` for telluric correction (stage 12)

**Credentials** (for Feishu integration):
```bash
# ~/.hermes/.env
FEISHU_APP_ID=cli_xxx
FEISHU_APP_SECRET=xxx
```

## Typical Workflow

1. **Download data**: Use `eso-archive-download/` to fetch raw FITS
2. **Run reduction**: Invoke `eso-xshooter-reduction/` skill
   - Hermes calls `run_all.py` with appropriate parameters
   - Progress displayed via `feishu-monitor-doc/` or `task-group/`
3. **Review results**: Check final spectra in `red/science/` and report PDF

## Author

Shangguan Jinyi — [GitHub](https://github.com/jyshangguan)

## License

MIT
