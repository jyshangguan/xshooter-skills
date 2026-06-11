#!/usr/bin/env python3
"""
Generate calib_filelist.txt from calibration FITS files.

This script scans raw/ directories for calibration frames (BIAS, FLAT, DARK, WAVE)
and proc_calib/ for processed calibration products, then creates a tab-separated
file list for the X-Shooter reduction workflow.

Usage:
    python scripts/make_calib_filelist.py [raw_directory] [proc_calib_directory]

Defaults to scanning 'raw/' and 'proc_calib/' in current directory.
"""
from __future__ import annotations
import argparse
import sys
from pathlib import Path
from typing import Dict, List, Tuple
from collections import defaultdict, Counter


def read_fits_header(filepath: Path) -> Dict[str, str]:
    """Read FITS header keywords using ESO format."""
    try:
        from astropy.io import fits
        with fits.open(filepath) as hdul:
            hdr = hdul[0].header
            return {
                'ESO DPR TYPE': hdr.get('ESO DPR TYPE', ''),
                'ESO DPR TECH': hdr.get('ESO DPR TECH', ''),
                'ESO SEQ ARM': hdr.get('ESO SEQ ARM', ''),
                'ESO OBS TARG NAME': hdr.get('ESO OBS TARG NAME', ''),
                'ESO DET WIN1 DIT1': str(hdr.get('ESO DET WIN1 DIT1', '')),
                'ESO DET DIT': str(hdr.get('ESO DET DIT', '')),
                'HIERARCH ESO PRO CATG': hdr.get('HIERARCH ESO PRO CATG', ''),
                'ESO DET WIN1 BINX': str(hdr.get('ESO DET WIN1 BINX', '1')),
                'ESO DET WIN1 BINY': str(hdr.get('ESO DET WIN1 BINY', '1')),
            }
    except Exception as e:
        print(f"Warning: Could not read {filepath}: {e}", file=sys.stderr)
        return {}


def get_exptime(header: Dict[str, str]) -> str:
    """Get exposure time based on arm (UVB/VIS use DET.WIN1.DIT1, NIR uses DET.DIT)."""
    arm = header.get('ESO SEQ ARM', '')
    if arm == 'NIR':
        return header.get('ESO DET DIT', '')
    return header.get('ESO DET WIN1 DIT1', '')


def categorize_calib(header: Dict[str, str]) -> Tuple[str, str]:
    """Categorize calibration frame and return (category, procatg)."""
    dpr_type = header.get('ESO DPR TYPE', '')
    procatg = header.get('HIERARCH ESO PRO CATG', '')
    arm = header.get('ESO SEQ ARM', '')

    # If it's a processed calibration, use PRO.CATG to determine type
    if procatg:
        if 'BIAS' in procatg.upper():
            return 'BIAS', procatg
        elif 'FLAT' in procatg.upper():
            return 'FLAT', procatg
        elif 'DARK' in procatg.upper():
            return 'DARK', procatg
        elif 'DISP' in procatg.upper() or 'WAVE' in procatg.upper():
            return 'WAVE', procatg
        elif 'ORDER' in procatg.upper() or 'EDGE' in procatg.upper():
            return 'WAVE', procatg
        elif 'CONFIG' in procatg.upper() or 'MOD' in procatg.upper():
            return 'CONFIG', procatg
        return 'PROCESSED', procatg

    # Raw calibration frames
    if 'BIAS' in dpr_type.upper():
        return 'BIAS', 'BIAS'
    if 'DARK' in dpr_type.upper():
        return 'DARK', 'DARK'
    if 'FLAT' in dpr_type.upper() or 'LAMP' in dpr_type.upper():
        return 'FLAT', 'FLAT,LAMP'
    if 'WAVE' in dpr_type.upper():
        return 'WAVE', 'WAVE,LAMP'

    return 'OTHER', ''


def scan_raw_calibrations(raw_dir: Path) -> List[Dict[str, str]]:
    """Scan raw directory for calibration frames."""
    frames = []

    # Check if arm subdirectories exist (new structure)
    arms = ['UVB', 'VIS', 'NIR']
    arm_dirs = [raw_dir / arm for arm in arms]
    has_arm_structure = any(d.exists() for d in arm_dirs)

    if has_arm_structure:
        # New structure: raw/UVB/, raw/VIS/, raw/NIR/
        for arm in arms:
            arm_dir = raw_dir / arm
            if not arm_dir.exists():
                continue

            fits_files = list(arm_dir.glob('*.fits'))
            for fits_file in fits_files:
                result = process_calib_file(fits_file)
                if result:
                    frames.append(result)
    else:
        # Old structure: all files in raw/
        fits_files = list(raw_dir.glob('*.fits'))
        for fits_file in fits_files:
            result = process_calib_file(fits_file)
            if result:
                frames.append(result)

    return frames


def process_calib_file(fits_file: Path) -> Optional[Dict[str, str]]:
    """Process a single calibration FITS file."""
    header = read_fits_header(fits_file)
    if not header:
        return None

    category, procatg = categorize_calib(header)

    # Skip non-calibration frames
    if category == 'OTHER':
        return None
    if category in ['CONFIG', 'PROCESSED']:
        # These come from pipeline, not raw
        return None

    exptime = get_exptime(header)
    return {
        'FILE': str(fits_file),
        'OBS.TARG.NAME': header.get('ESO OBS TARG NAME', ''),
        'PRO.CATG': procatg,
        'DPR.TYPE': header.get('ESO DPR TYPE', ''),
        'DPR.TECH': header.get('ESO DPR TECH', ''),
        'SEQ.ARM': header.get('ESO SEQ ARM', ''),
        'DET.DIT': header.get('ESO DET DIT', ''),
        'DET.WIN1.DIT1': header.get('ESO DET WIN1 DIT1', ''),
        'CATEGORY': category,
        'BINX': header.get('ESO DET WIN1 BINX', '1'),
        'BINY': header.get('ESO DET WIN1 BINY', '1'),
    }


def scan_processed_calibrations(proc_calib_dir: Path) -> List[Dict[str, str]]:
    """Scan proc_calib directory for processed calibration products."""
    frames = []

    if not proc_calib_dir.exists():
        return frames

    fits_files = list(proc_calib_dir.glob('*.fits'))
    if not fits_files:
        return frames

    print(f"Scanning {proc_calib_dir}/... ({len(fits_files)} files)")

    for fits_file in fits_files:
        header = read_fits_header(fits_file)
        if not header:
            continue

        category, procatg = categorize_calib(header)

        if category == 'OTHER':
            continue

        frames.append({
            'FILE': str(fits_file),
            'OBS.TARG.NAME': header.get('ESO OBS TARG NAME', ''),
            'PRO.CATG': procatg,
            'DPR.TYPE': header.get('ESO DPR TYPE', ''),
            'DPR.TECH': header.get('ESO DPR TECH', ''),
            'SEQ.ARM': header.get('ESO SEQ ARM', ''),
            'DET.DIT': header.get('ESO DET DIT', ''),
            'DET.WIN1.DIT1': header.get('ESO DET WIN1 DIT1', ''),
            'CATEGORY': category,
            'BINX': header.get('ESO DET WIN1 BINX', '1'),
            'BINY': header.get('ESO DET WIN1 BINY', '1'),
        })

    return frames


def validate_calibrations(frames: List[Dict[str, str]]) -> List[str]:
    """Validate that required calibration types are present for each arm."""
    missing = []

    # Group by arm and category
    by_arm = defaultdict(lambda: defaultdict(list))
    for f in frames:
        arm = f['SEQ.ARM']
        if arm:
            by_arm[arm][f['CATEGORY']].append(f)

    # Check each arm
    required = {
        'UVB': ['BIAS', 'FLAT', 'WAVE'],
        'VIS': ['BIAS', 'FLAT', 'WAVE'],
        'NIR': ['FLAT', 'WAVE'],  # NIR doesn't require BIAS (uses DARK)
    }

    for arm, categories in required.items():
        if arm not in by_arm:
            missing.append(f"{arm} arm: No calibration frames found")
            continue

        for cat in categories:
            if cat not in by_arm[arm] or not by_arm[arm][cat]:
                if cat == 'BIAS' and arm == 'NIR':
                    continue  # NIR uses DARK, not BIAS
                missing.append(f"{arm} arm: No {cat} frames")

    return missing


def write_filelist(frames: List[Dict[str, str]], output_path: Path) -> None:
    """Write frames to tab-separated file list."""
    # Sort by category, then arm, then filename
    frames = sorted(frames, key=lambda f: (f['CATEGORY'], f['SEQ.ARM'], f['FILE']))

    # Header
    header = "\t".join([
        "FILE", "OBS.TARG.NAME", "PRO.CATG", "DPR.TYPE",
        "DPR.TECH", "SEQ.ARM", "DET.DIT", "DET.WIN1.DIT1"
    ])

    lines = [header]
    for f in frames:
        line = "\t".join([
            f['FILE'],
            f['OBS.TARG.NAME'],
            f['PRO.CATG'],
            f['DPR.TYPE'],
            f['DPR.TECH'],
            f['SEQ.ARM'],
            f['DET.DIT'],
            f['DET.WIN1.DIT1'],
        ])
        lines.append(line)

    output_path.write_text("\n".join(lines) + "\n")


def print_summary(frames: List[Dict[str, str]]) -> None:
    """Print summary of found calibration frames."""
    from collections import Counter

    print(f"\n=== Calibration Summary ===")
    print(f"Total frames: {len(frames)}")

    # By category
    cat_counts = Counter(f['CATEGORY'] for f in frames)
    print(f"\nBy Category:")
    for cat, count in sorted(cat_counts.items()):
        print(f"  {cat}: {count}")

    # By arm
    arm_counts = Counter(f['SEQ.ARM'] for f in frames if f['SEQ.ARM'])
    print(f"\nBy Arm:")
    for arm, count in sorted(arm_counts.items()):
        print(f"  {arm}: {count}")

    # By arm and category
    by_arm = defaultdict(lambda: defaultdict(int))
    for f in frames:
        arm = f['SEQ.ARM']
        if arm:
            by_arm[arm][f['CATEGORY']] += 1

    print(f"\nBy Arm and Category:")
    for arm in sorted(by_arm.keys()):
        print(f"  {arm}:")
        for cat, count in sorted(by_arm[arm].items()):
            print(f"    {cat}: {count}")


def main():
    ap = argparse.ArgumentParser(
        description="Generate calib_filelist.txt from calibration FITS files"
    )
    ap.add_argument(
        "-r", "--raw-dir",
        type=Path,
        default=Path("raw"),
        help="Raw data directory (default: raw/)"
    )
    ap.add_argument(
        "-p", "--proc-calib",
        type=Path,
        default=Path("proc_calib"),
        help="Processed calibration directory (default: proc_calib/)"
    )
    ap.add_argument(
        "-o", "--output",
        type=Path,
        default=Path("calib_filelist.txt"),
        help="Output file list (default: calib_filelist.txt)"
    )

    args = ap.parse_args()

    frames = []

    # Scan raw calibrations
    if args.raw_dir.exists():
        print(f"Scanning {args.raw_dir}/ for calibration frames...")
        raw_frames = scan_raw_calibrations(args.raw_dir)
        frames.extend(raw_frames)
    else:
        print(f"Warning: Raw directory not found: {args.raw_dir}")

    # Scan processed calibrations
    if args.proc_calib.exists():
        proc_frames = scan_processed_calibrations(args.proc_calib)
        frames.extend(proc_frames)

    if not frames:
        print("No calibration frames found!")
        print("\nTip: Ensure you have calibration frames in raw/ or proc_calib/ directories")
        print("Required: BIAS, FLAT, WAVE frames for each arm")
        sys.exit(1)

    print_summary(frames)

    # Validate
    missing = validate_calibrations(frames)
    if missing:
        print(f"\n⚠️  Missing calibrations:")
        for item in missing:
            print(f"  - {item}")
        print("\nTip: Download missing calibration frames from ESO archive")
        print("Or create processed calibrations using xsh_mbias, xsh_mflat, xsh_wave_calib recipes")

    # Write file list
    write_filelist(frames, args.output)
    print(f"\n✅ Wrote {len(frames)} calibration frames to {args.output}")


if __name__ == "__main__":
    main()
