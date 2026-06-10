#!/usr/bin/env python3
"""
Find X-Shooter pipeline installation paths automatically.

This script searches for:
1. esorex executable location
2. STATIC_CALIB_DIR (static calibration files)
3. TELLURICCORRDIR (molecfit/LBLRTM installation)

Works on both macOS and Linux.
"""
from __future__ import annotations
import os
import shutil
import subprocess
from pathlib import Path
from typing import Optional


def find_esorex() -> Optional[Path]:
    """Find esorex executable using 'which' or 'where' command."""
    try:
        # Try 'which' on Unix-like systems
        result = subprocess.run(['which', 'esorex'], capture_output=True, text=True)
        if result.returncode == 0 and result.stdout.strip():
            return Path(result.stdout.strip())
    except FileNotFoundError:
        pass

    try:
        # Try 'where' on Windows
        result = subprocess.run(['where', 'esorex'], capture_output=True, text=True)
        if result.returncode == 0 and result.stdout.strip():
            return Path(result.stdout.strip().split('\n')[0])
    except FileNotFoundError:
        pass

    return None


def find_static_calib(esorex_path: Optional[Path] = None) -> Optional[Path]:
    """Find X-Shooter static calibration directory."""
    if esorex_path:
        # Search relative to esorex location
        esorex_dir = esorex_path.parent.parent

        # Common relative paths for datastatic
        search_paths = [
            esorex_dir / "share" / "esopipes" / "datastatic",
            Path("/usr") / "share" / "esopipes" / "datastatic",
            Path("/opt") / "local" / "share" / "esopipes" / "datastatic",
            Path("/opt") / "share" / "esopipes" / "datastatic",
        ]

        for base in search_paths:
            if base.exists():
                # Look for xshoo version directories
                xshoo_dirs = [d for d in base.iterdir() if d.name.startswith("xshoo-")]
                if xshoo_dirs:
                    # Use the latest version (sorted by name)
                    latest = sorted(xshoo_dirs, reverse=True)[0]
                    if (latest / "SPECTRAL_FORMAT_TAB_UVB.fits").exists():
                        return latest

    # Fallback: search from root
    for root_dir in [Path("/opt"), Path("/usr"), Path("/usr/local")]:
        try:
            result = subprocess.run(
                ['find', str(root_dir), '-name', 'SPECTRAL_FORMAT_TAB_UVB.fits', '-type', 'f', '2>/dev/null'],
                shell=True,
                capture_output=True,
                text=True
            )
            if result.returncode == 0 and result.stdout.strip():
                fits_path = Path(result.stdout.strip().split('\n')[0])
                return fits_path.parent.parent
        except (FileNotFoundError, subprocess.SubprocessError):
            continue

    return None


def find_telluric_dir(esorex_path: Optional[Path] = None) -> Optional[Path]:
    """Find telluric correction directory (containing lnfl binary)."""
    # First try relative to esorex
    if esorex_path:
        esorex_root = esorex_path.parent.parent.parent

        # Common locations relative to esorex
        search_paths = [
            esorex_root,
            esorex_root / "share",
            Path("/opt/local"),
            Path("/usr/local"),
            Path("/opt"),
        ]

        for base in search_paths:
            if not base.exists():
                continue

            # Search for lnfl binary
            for root, dirs, files in os.walk(base):
                if "lnfl" in files:
                    # Verify it's a file (not directory)
                    lnfl_path = Path(root) / "lnfl"
                    if lnfl_path.is_file():
                        return lnfl_path.parent.parent

    return None


def print_bash_export(static_calib: Optional[Path], telluric_dir: Optional[Path]):
    """Print export commands in bash format."""
    print("# X-Shooter configuration found automatically")
    print("# Add these to your config.local or shell profile:")

    if static_calib:
        print(f"export XSHOOTER_STATIC_CALIB_DIR=\"{static_calib}\"")
    else:
        print("# STATIC_CALIB_DIR not found - search manually")

    if telluric_dir:
        print(f"export TELLURICCORRDIR=\"{telluric_dir}\"")
    else:
        print("# TELLURICCORRDIR not found - search manually")


def main():
    print("=== X-Shooter Pipeline Path Detection ===\n")

    # Find esorex
    esorex_path = find_esorex()
    if esorex_path:
        print(f"✓ Found esorex: {esorex_path}")
    else:
        print("✗ esorex not found in PATH")
        print("  Please install X-Shooter pipeline or add it to PATH")

    print()

    # Find static calibration directory
    static_calib = find_static_calib(esorex_path)
    if static_calib:
        print(f"✓ Found STATIC_CALIB_DIR: {static_calib}")
    else:
        print("✗ STATIC_CALIB_DIR not found")
        print("  Manual search: find / -name 'SPECTRAL_FORMAT_TAB_UVB.fits' 2>/dev/null")

    print()

    # Find telluric directory
    telluric_dir = find_telluric_dir(esorex_path)
    if telluric_dir:
        print(f"✓ Found TELLURICCORRDIR: {telluric_dir}")
    else:
        print("✗ TELLURICCORRDIR not found")
        print("  Manual search: find / -name 'lnfl' -type f 2>/dev/null")

    print()
    print("=" * 50)
    print()

    print_bash_export(static_calib, telluric_dir)

    print()
    print("=" * 50)
    print()
    print("Usage:")
    print("  1. Copy the export commands above to config.local")
    print("  2. Source config.local before running scripts:")
    print("     source config.local")


if __name__ == "__main__":
    main()
