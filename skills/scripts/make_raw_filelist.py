#!/usr/bin/env python3
"""
Generate raw_filelist.txt from FITS files in raw/ directories.

This script scans raw/UVB, raw/VIS, raw/NIR directories for FITS files,
reads their headers using ESO keyword format, and creates a tab-separated
file list for the X-Shooter reduction workflow.

Usage:
    python scripts/make_raw_filelist.py [raw_directory]

Defaults to scanning 'raw/' in current directory.
"""
from __future__ import annotations
import argparse
import sys
from pathlib import Path
from typing import Dict, List, Optional, Tuple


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


def categorize_frame(header: Dict[str, str]) -> Tuple[str, List[str]]:
    """Categorize frame and return (type, messages)."""
    dpr_type = header.get('ESO DPR TYPE', '')
    dpr_tech = header.get('ESO DPR TECH', '')
    target = header.get('ESO OBS TARG NAME', '')
    arm = header.get('ESO SEQ ARM', '')

    messages = []

    # Flux standard detection
    flux_std_names = ['EG', 'Feige', 'GD', 'BD+', 'LTT', 'Hz']
    is_std_name = any(name in target for name in flux_std_names)
    is_flux_type = 'FLUX' in dpr_type.upper()

    if is_flux_type or (is_std_name and dpr_type == 'OBJECT'):
        if 'NODDING' in dpr_tech:
            return 'FLUX_STD_NODDING', messages
        elif 'STARED' in dpr_tech:
            return 'FLUX_STD_STARED', messages
        else:
            messages.append(f"Unknown tech for flux std: {dpr_tech}")
            return 'FLUX_STD', messages

    # Science target
    if dpr_type == 'OBJECT':
        if 'NODDING' in dpr_tech:
            return 'SCIENCE_NODDING', messages
        elif 'STARED' in dpr_tech:
            return 'SCIENCE_STARED', messages
        else:
            messages.append(f"Unknown tech for OBJECT: {dpr_tech}")
            return 'SCIENCE', messages

    # Calibration frames (for completeness, though these go in calib_filelist)
    if 'BIAS' in dpr_type.upper():
        return 'BIAS', messages
    if 'DARK' in dpr_type.upper():
        return 'DARK', messages
    if 'FLAT' in dpr_type.upper() or 'LAMP' in dpr_type.upper():
        return 'FLAT', messages
    if 'WAVE' in dpr_type.upper():
        return 'WAVE', messages

    messages.append(f"Unknown DPR.TYPE: {dpr_type}")
    return 'OTHER', messages


def scan_raw_directory(raw_dir: Path) -> List[Dict[str, str]]:
    """Scan raw directory for FITS files and extract metadata."""
    frames = []
    warnings = []

    # Check if arm subdirectories exist (new structure)
    arms = ['UVB', 'VIS', 'NIR']
    arm_dirs = [raw_dir / arm for arm in arms]
    has_arm_structure = any(d.exists() for d in arm_dirs)

    if has_arm_structure:
        # New structure: raw/UVB/, raw/VIS/, raw/NIR/
        print("Using arm subdirectories (raw/UVB, raw/VIS, raw/NIR)")
        for arm in arms:
            arm_dir = raw_dir / arm
            if not arm_dir.exists():
                warnings.append(f"Directory not found: {arm_dir}/")
                continue

            fits_files = list(arm_dir.glob('*.fits'))
            if not fits_files:
                warnings.append(f"No FITS files found in {arm_dir}/")
                continue

            print(f"Scanning {arm_dir}/... ({len(fits_files)} files)")

            for fits_file in fits_files:
                frames.extend(process_fits_file(fits_file, warnings))
    else:
        # Old structure: all files in raw/
        print("Using flat structure (all files in raw/)")
        fits_files = list(raw_dir.glob('*.fits'))
        if not fits_files:
            warnings.append(f"No FITS files found in {raw_dir}/")
        else:
            print(f"Scanning {raw_dir}/... ({len(fits_files)} files)")
            for fits_file in fits_files:
                frames.extend(process_fits_file(fits_file, warnings))

    # Print warnings
    if warnings:
        print("\nWarnings:")
        for w in set(warnings):
            print(f"  {w}")

    return frames


def process_fits_file(fits_file: Path, warnings: List[str]) -> List[Dict[str, str]]:
    """Process a single FITS file and return frame data(s)."""
    header = read_fits_header(fits_file)
    if not header:
        return []

    frame_type, messages = categorize_frame(header)
    for msg in messages:
        warnings.append(f"{fits_file.name}: {msg}")

    # Skip calibration frames (they go in calib_filelist)
    if frame_type in ['BIAS', 'DARK', 'FLAT', 'WAVE']:
        return []

    exptime = get_exptime(header)
    return [{
        'FILE': str(fits_file),
        'OBS.TARG.NAME': header.get('ESO OBS TARG NAME', ''),
        'PRO.CATG': header.get('HIERARCH ESO PRO CATG', ''),
        'DPR.TYPE': header.get('ESO DPR TYPE', ''),
        'DPR.TECH': header.get('ESO DPR TECH', ''),
        'SEQ.ARM': header.get('ESO SEQ ARM', ''),
        'DET.DIT': header.get('ESO DET DIT', ''),
        'DET.WIN1.DIT1': header.get('ESO DET WIN1 DIT1', ''),
        'TYPE': frame_type,
    }]


def validate_frames(frames: List[Dict[str, str]]) -> List[str]:
    """Validate that required frame types are present."""
    missing = []

    # Check for flux standard
    flux_frames = [f for f in frames if 'FLUX' in f['TYPE']]
    if not flux_frames:
        missing.append("Flux standard frames (STD,FLUX) - required for response curve creation")

    # Check for science targets
    science_frames = [f for f in frames if 'SCIENCE' in f['TYPE']]
    if not science_frames:
        missing.append("Science target frames (OBJECT)")

    # Check that we have data for all arms
    arms_present = set(f['SEQ.ARM'] for f in frames if f['SEQ.ARM'])
    for arm in ['UVB', 'VIS', 'NIR']:
        if arm not in arms_present:
            missing.append(f"Data for {arm} arm")

    return missing


def write_filelist(frames: List[Dict[str, str]], output_path: Path) -> None:
    """Write frames to tab-separated file list."""
    # Sort by filename for consistency
    frames = sorted(frames, key=lambda f: f['FILE'])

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
    """Print summary of found frames."""
    from collections import Counter

    print(f"\n=== Summary ===")
    print(f"Total frames: {len(frames)}")

    # By type
    type_counts = Counter(f['TYPE'] for f in frames)
    print(f"\nBy Type:")
    for ftype, count in sorted(type_counts.items()):
        print(f"  {ftype}: {count}")

    # By arm
    arm_counts = Counter(f['SEQ.ARM'] for f in frames if f['SEQ.ARM'])
    print(f"\nBy Arm:")
    for arm, count in sorted(arm_counts.items()):
        print(f"  {arm}: {count}")

    # By target
    targets = {}
    for f in frames:
        target = f['OBS.TARG.NAME']
        if target not in targets:
            targets[target] = {'types': set(), 'count': 0}
        targets[target]['types'].add(f['TYPE'])
        targets[target]['count'] += 1

    print(f"\nBy Target:")
    for target, info in sorted(targets.items()):
        types_str = ', '.join(sorted(info['types']))
        print(f"  {target}: {info['count']} frames ({types_str})")


def main():
    ap = argparse.ArgumentParser(
        description="Generate raw_filelist.txt from FITS files in raw/ directories"
    )
    ap.add_argument(
        "raw_dir",
        type=Path,
        nargs='?',
        default=Path("raw"),
        help="Raw data directory (default: raw/)"
    )
    ap.add_argument(
        "-o", "--output",
        type=Path,
        default=Path("raw_filelist.txt"),
        help="Output file list (default: raw_filelist.txt)"
    )

    args = ap.parse_args()

    if not args.raw_dir.exists():
        print(f"Error: Directory not found: {args.raw_dir}")
        print("Please organize your FITS files in raw/UVB/, raw/VIS/, raw/NIR/ subdirectories")
        sys.exit(1)

    print(f"Scanning {args.raw_dir}/ for FITS files...")
    frames = scan_raw_directory(args.raw_dir)

    if not frames:
        print("No science frames found!")
        sys.exit(1)

    print_summary(frames)

    # Validate
    missing = validate_frames(frames)
    if missing:
        print(f"\n⚠️  Missing or incomplete:")
        for item in missing:
            print(f"  - {item}")

    # Write file list
    write_filelist(frames, args.output)
    print(f"\n✅ Wrote {len(frames)} frames to {args.output}")

    if missing:
        print("\nTip: Missing flux standards? Download from ESO archive with 'STD,FLUX' DPR.TYPE")


if __name__ == "__main__":
    main()
