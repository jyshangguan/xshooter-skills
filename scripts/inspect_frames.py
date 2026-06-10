#!/usr/bin/env python3
"""
Quick diagnostic script to identify X-Shooter frame types in a file list.
Helps verify you have flux standard (STARED) frames before running response curve workflow.
"""
from __future__ import annotations
from collections import Counter, defaultdict
from pathlib import Path
import re
from typing import Dict, List


def parse_table(path: Path) -> List[Dict[str, str]]:
    lines = [ln for ln in path.read_text().splitlines() if ln.strip()]
    # Split by tab to preserve spaces in target names
    header = [h.strip() for h in lines[0].split("\t")]
    rows: List[Dict[str, str]] = []
    for ln in lines[1:]:
        parts = [p.strip() for p in ln.split("\t")]
        if len(parts) < len(header):
            parts += [""] * (len(header) - len(parts))
        elif len(parts) > len(header):
            parts = parts[:len(header)]  # Truncate if too many
        rows.append(dict(zip(header, parts)))
    return rows


def categorize_frames(rows: List[Dict[str, str]]) -> Dict[str, List[Dict[str, str]]]:
    """Categorize frames by type for quick overview."""
    categories = {
        "SCIENCE_NODDING": [],
        "FLUX_STD_STARED": [],
        "FLUX_STD_NODDING": [],  # Some flux standards use NODDING
        "TELLURIC": [],
        "BIAS": [],
        "FLAT": [],
        "DARK": [],
        "WAVECAL": [],
        "OTHER": [],
    }

    for r in rows:
        dpr_type = r.get("DPR.TYPE", "")
        dpr_tech = r.get("DPR.TECH", "")
        arm = r.get("SEQ.ARM", "")
        target = r.get("OBS.TARG.NAME", "")

        # Check for common flux standard names
        is_std = any(name in target for name in ["EG", "Feige", "GD", "BD+", "LTT", "Hz"])
        is_flux_type = dpr_type in ["STD,FLUX", "OBJECT"] and "FLUX" in dpr_type.upper()

        if "BIAS" in dpr_type.upper():
            categories["BIAS"].append(r)
        elif "DARK" in dpr_type.upper():
            categories["DARK"].append(r)
        elif "FLAT" in dpr_type.upper() or "LAMP" in dpr_type.upper():
            categories["FLAT"].append(r)
        elif "WAVE" in dpr_type.upper():
            categories["WAVECAL"].append(r)
        elif is_flux_type:
            if "STARED" in dpr_tech:
                categories["FLUX_STD_STARED"].append(r)
            elif "NODDING" in dpr_tech:
                categories["FLUX_STD_NODDING"].append(r)
            else:
                categories["OTHER"].append(r)
        elif dpr_type == "OBJECT":
            if "NODDING" in dpr_tech:
                categories["SCIENCE_NODDING"].append(r)
            elif "STARED" in dpr_tech:
                # Could be telluric or other stared science
                if "TELL" in target.lower() or any(name in target for name in ["HIP", "HD"] if not is_std):
                    categories["TELLURIC"].append(r)
                else:
                    categories["FLUX_STD_STARED"].append(r)  # Assume flux std
            else:
                categories["OTHER"].append(r)
        else:
            categories["OTHER"].append(r)

    return categories


def write_calib_filelist(categories: Dict[str, List[Dict[str, str]]], output_path: Path) -> None:
    """Write calibration frames to calib_filelist.txt format."""
    calib_frames = []
    for cat in ["BIAS", "FLAT", "DARK", "WAVECAL"]:
        calib_frames.extend(categories.get(cat, []))

    if not calib_frames:
        print("No calibration frames found to write.")
        return

    # Get header from first row
    header = "\t".join([
        "FILE", "OBS.TARG.NAME", "PRO.CATG", "DPR.TYPE", "DPR.TECH",
        "SEQ.ARM", "DET.DIT", "DET.WIN1.DIT1"
    ])

    lines = [header]
    for r in calib_frames:
        line = "\t".join([
            r.get("FILE", ""),
            r.get("OBS.TARG.NAME", ""),
            r.get("PRO.CATG", ""),
            r.get("DPR.TYPE", ""),
            r.get("DPR.TECH", ""),
            r.get("SEQ.ARM", ""),
            r.get("DET.DIT", ""),
            r.get("DET.WIN1.DIT1", ""),
        ])
        lines.append(line)

    output_path.write_text("\n".join(lines) + "\n")
    print(f"Wrote {len(calib_frames)} calibration frames to {output_path}")


def main():
    import argparse
    ap = argparse.ArgumentParser(description="Diagnose X-Shooter frame types")
    ap.add_argument("filelist", type=Path)
    ap.add_argument("--output-calib", type=Path, metavar="PATH",
                    help="Generate calib_filelist.txt from calibration frames")
    args = ap.parse_args()

    rows = parse_table(args.filelist)
    categories = categorize_frames(rows)

    print(f"Analyzing: {args.filelist}")
    print(f"Total frames: {len(rows)}\n")

    # Summary by category
    print("=== Frame Categories ===")
    for cat, frames in categories.items():
        if frames:
            print(f"{cat}: {len(frames)} frames")
            # Show unique targets
            targets = set(r.get("OBS.TARG.NAME", "UNKNOWN") for r in frames)
            if targets:
                print(f"  Targets: {', '.join(sorted(targets))}")

    # Arm breakdown
    print("\n=== Frames by Arm ===")
    arm_counter = Counter(r.get("SEQ.ARM", "UNKNOWN") for r in rows)
    for arm, count in sorted(arm_counter.items()):
        print(f"{arm}: {count} frames")

    # Detail for flux standards
    flux_frames = categories["FLUX_STD_STARED"] + categories["FLUX_STD_NODDING"]
    if flux_frames:
        print(f"\n=== Flux Standard Frames ({len(flux_frames)}) ===")
        # Group by (target, tech, arm)
        grouped = defaultdict(list)
        for r in flux_frames:
            key = (r.get("OBS.TARG.NAME"), r.get("DPR.TECH"), r.get("SEQ.ARM"))
            grouped[key].append(r)

        for (tgt, tech, arm), frames in sorted(grouped.items()):
            print(f"  {tgt} | {arm} | {tech}: {len(frames)} frames")

    # Generate calib filelist if requested
    if args.output_calib:
        write_calib_filelist(categories, args.output_calib)


if __name__ == "__main__":
    main()
