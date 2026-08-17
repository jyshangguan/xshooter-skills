# ESO Pipeline Skills

Complete workflow for ESO X-Shooter spectroscopic data reduction, from archive query to final science spectra.

## Overview

This repository contains a modular set of skills for X-Shooter data processing. Each folder represents a self-contained task or capability. Skills are symlinked into `~/.hermes/skills/research/` for use with Hermes Agent.

## Structure

### 1. `skills/` — Main X-Shooter Reduction Skill

The comprehensive X-Shooter data reduction workflow, covering:
- Step-by-step procedures for manual and automated reduction
- Reference documentation (DPR types, observation modes, file formats)
- Templates for reporting and problem notes
- Helper scripts for SOF file generation and frame inspection

**Key files:**
- `SKILL.md`: Main skill definition and workflow overview
- `procedures/step-*.md`: Detailed instructions for each reduction stage
- `scripts/`: Utilities for file organization and SOF creation

### 2. `eso-archive-download/` — ESO Archive Query & Download

Utilities for querying the ESO archive and downloading raw data:
- `scripts/eso_download.py`: Main downloader with retry logic, resume support, and decompression
- `scripts/eso_fits_tools/`: C-based FITS inspection tools (dfits, fitsort)
- Query templates for targeting specific programs, dates, and objects

**Use when:** You need to download raw X-Shooter frames from the ESO archive.

### 3. `eso-xshooter-reduction/` — Complete X-Shooter Reduction

Full X-Shooter data reduction pipeline with multi-night orchestration:

**Pipeline scripts** (`eso-xshooter-reduction/scripts/`):
- `00_download_science.py` → `01_find_calibrations.py` → ... → `13_report.py`
- `xslib.py`: Shared library (frame selection, SOF building, ESO archive queries)
- `run_all.py`: Sequential execution of all stages

**Design philosophy:**
- Each stage is idempotent (safe to re-run)
- Stage outputs are cached in `red/calib/` and `red/science/`
- Failed stages can be resumed with `--from-stage N`
- Shared calibration pools avoid redundant downloads across targets

**Orchestration features:**
- Background job management and progress tracking
- Night-by-night orchestration
- Error recovery and re-run strategies
- Integration with Feishu monitoring docs

**Use when:** Processing single or multiple nights of X-Shooter data.

### 4. `feishu-monitor-doc/` — Progress Tracking via Feishu

Lightweight helper for writing progress messages to a Feishu document:
- `monitor_doc.py`: Roll-over log (keeps last N messages, newest first)
- Creates document on first use, updates in place
- Used by `eso-xshooter-reduction/` to display live progress

**Use when:** You want to display task progress in Feishu without cluttering the chat.

## Installation

All skills are symlinked into `~/.hermes/skills/research/` for Hermes Agent:

```bash
cd ~/.hermes/skills/research
ln -s /home/shangguan/Works/hermes/eso/skills/xshooter-skills/skills xshooter
ln -s /home/shangguan/Works/hermes/eso/skills/xshooter-skills/eso-archive-download .
ln -s /home/shangguan/Works/hermes/eso/skills/xshooter-skills/eso-xshooter-reduction .
ln -s /home/shangguan/Works/hermes/eso/skills/xshooter-skills/feishu-monitor-doc .
```

## Dependencies

- **ESO pipeline (esorex)**: Must be installed and in PATH
- **Python 3.8+** with `astropy`, `numpy`, `matplotlib`, `requests`
- **Feishu API credentials**: Stored in `~/.hermes/.env` (FEISHU_APP_ID, FEISHU_APP_SECRET)

## Author

Shangguan Jinyi — [GitHub](https://github.com/jyshangguan)

## License

MIT
