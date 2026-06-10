#!/usr/bin/env python3
"""
Plot X-Shooter flux-calibrated and/or telluric-corrected 1D spectra.

Creates a figure with:
- Top panel: Combined spectrum from all three arms (UVB, VIS, NIR)
- Bottom panels: Individual arm spectra

Telluric Correction:
    --tellcorr flag uses telluric-corrected spectra for VIS and NIR arms
    UVB arm uses flux-calibrated spectrum (no telluric correction available)

Usage:
    python plot_spectra.py [OPTIONS]

Options:
    --data-dir DIR       Science data directory (default: red/science)
    --tellcorr           Use telluric-corrected spectra (VIS/NIR only)
    --target-name NAME   Target name for plot title (default: auto-detect)
    --output FILE        Output plot filename (default: spectra_<target>.png)
    --wavelength-min MIN Minimum wavelength for plot (default: auto)
    --wavelength-max MAX Maximum wavelength for plot (default: auto)
    --flux-min MIN       Minimum flux for plot (default: auto)
    --flux-max MAX       Maximum flux for plot (default: auto)
    --figsize W H        Figure size in inches (default: 12 10)
    --dpi DPI            Figure DPI (default: 150)
    --format FORMAT      Plot format (png, pdf, svg) (default: png)
"""
from __future__ import annotations
from pathlib import Path
from typing import Dict, Optional, Tuple
import argparse
import sys

try:
    import astropy.io.fits as fits
    import matplotlib.pyplot as plt
    import matplotlib.gridspec as gridspec
    import numpy as np
except ImportError as e:
    print(f"Error: Required package not found: {e}")
    print("Install required packages:")
    print("  pip install astropy matplotlib numpy")
    sys.exit(1)


ARMS = ("UVB", "VIS", "NIR")
ARM_WAVELENGTH_RANGES = {
    "UVB": (300, 560),
    "VIS": (560, 1020),
    "NIR": (1020, 2500),
}
ARM_COLORS = {
    "UVB": "#1f77b4",  # blue
    "VIS": "#ff7f0e",  # orange
    "NIR": "#d62728",  # red
}


def read_spectrum(file_path: Path) -> Tuple[np.ndarray, np.ndarray, Optional[Dict]]:
    """
    Read 1D spectrum from FITS file.

    Returns:
        wavelength: 1D array of wavelengths (Angstrom)
        flux: 1D array of flux values
        header: FITS header (or None if not available)
    """
    try:
        with fits.open(file_path) as hdul:
            # Try different extensions for 1D spectra
            data = None
            header = None

            # Try extension 1 first (usually where spectra are)
            if len(hdul) > 1:
                data = hdul[0].data
                header = hdul[0].header

            # If no data in ext 1, try ext 0
            if data is None and len(hdul) > 0:
                data = hdul[0].data
                header = hdul[0].header

            if data is None:
                raise ValueError(f"No data found in {file_path}")

            # Get wavelength and flux
            # X-Shooter spectra typically have WAVELENGTH and FLUX columns
            if hasattr(data, 'columns'):
                # Table format
                wave_col = None
                flux_col = None
                for col in data.columns.names:
                    if 'wave' in col.lower() or 'lam' in col.lower():
                        wave_col = col
                    if 'flux' in col.lower() or 'f_lam' in col.lower() or 'intens' in col.lower():
                        flux_col = col

                if wave_col is None or flux_col is None:
                    # Try first two columns
                    if len(data.columns) >= 2:
                        wave_col = data.columns.names[0]
                        flux_col = data.columns.names[1]
                    else:
                        raise ValueError(f"Cannot identify wavelength/flux columns in {file_path}")

                wavelength = data[wave_col]
                flux = data[flux_col]
            else:
                # Simple array format
                if data.ndim == 2:
                    wavelength = data[:, 0]
                    flux = data[:, 1]
                elif data.ndim == 1:
                    # Just flux, need to create wavelength from header
                    if header and 'CRVAL1' in header:
                        crval1 = header['CRVAL1']
                        cdelt1 = header.get('CDELT1', 1.0)
                        naxis1 = header.get('NAXIS1', len(data))
                        wavelength = crval1 + cdelt1 * np.arange(naxis1)
                        flux = data
                    else:
                        raise ValueError(f"Cannot create wavelength array for {file_path}")
                else:
                    raise ValueError(f"Unexpected data shape in {file_path}")

            # Remove NaN values
            mask = ~np.isnan(wavelength) & ~np.isnan(flux)
            wavelength = wavelength[mask]
            flux = flux[mask]

            # Remove zeros or negative fluxes (usually invalid)
            mask = flux > 0
            wavelength = wavelength[mask]
            flux = flux[mask]

            return wavelength, flux, header

    except Exception as e:
        print(f"Error reading {file_path}: {e}")
        return np.array([]), np.array([]), None


def find_spectra(data_dir: Path, use_telluric: bool = False) -> Dict[str, Path]:
    """
    Find 1D spectra for all arms (flux-calibrated and/or telluric-corrected).

    Args:
        data_dir: Base directory containing science data
        use_telluric: If True, prefer telluric-corrected spectra (VIS/NIR only)

    Returns:
        Dictionary mapping arm to file path
    """
    spectra = {}

    for arm in ARMS:
        arm_dir = data_dir / arm
        if not arm_dir.exists():
            print(f"Warning: Directory not found: {arm_dir}")
            continue

        # Determine which spectra to look for
        if use_telluric and arm in ["VIS", "NIR"]:
            # Telluric correction only applies to VIS and NIR
            patterns = [
                "SCIENCE_TELLURIC_CORR_SCI_SLIT_FLUX_MERGE1D_*.fits",  # Full product with errors
                "SPECTRUM_TELLURIC_CORR_SCI_SLIT_FLUX_MERGE1D_*.fits",  # Simplified product
            ]
        else:
            patterns = [
                "SCI_SLIT_FLUX_MERGE1D_*.fits",  # Flux-calibrated
                "SCI_SLIT_MERGE1D_*.fits",  # Non-flux-calibrated fallback
            ]

        matches = []
        for pattern in patterns:
            found = list(arm_dir.glob(pattern))
            if found:
                matches.extend(found)
                break  # Use first successful pattern

        if matches:
            # Use the first match (prefer telluric if available)
            spectra[arm] = matches[0]
        else:
            print(f"Warning: No spectrum found for {arm} in {arm_dir}")

    # Special handling: If using telluric mode but UVB is not found,
    # try to get UVB from regular science directory
    if use_telluric and "UVB" not in spectra:
        print("UVB not found in telluric directory, checking regular science directory...")
        science_dir = data_dir.parent / "science"
        uvb_dir = science_dir / "UVB"
        if uvb_dir.exists():
            patterns = [
                "SCI_SLIT_FLUX_MERGE1D_*.fits",
                "SCI_SLIT_MERGE1D_*.fits",
            ]
            for pattern in patterns:
                found = list(uvb_dir.glob(pattern))
                if found:
                    spectra["UVB"] = found[0]

    # For telluric mode, also check if VIS/NIR telluric files exist in science directory
    # This handles the case where soft links were created from telluric_molecfit to science
    if use_telluric:
        science_dir = data_dir.parent / "science"
        for arm in ["VIS", "NIR"]:
            if arm not in spectra:
                arm_dir = science_dir / arm
                if arm_dir.exists():
                    patterns = [
                        "SCIENCE_TELLURIC_CORR_SCI_SLIT_FLUX_MERGE1D_*.fits",
                        "SPECTRUM_TELLURIC_CORR_SCI_SLIT_FLUX_MERGE1D_*.fits",
                    ]
                    for pattern in patterns:
                        found = list(arm_dir.glob(pattern))
                        if found:
                            spectra[arm] = found[0]
                            print(f"Found telluric-corrected {arm} spectrum in science directory")
                            break
                    print(f"  Found UVB in science directory: {found[0].name}")
                    break

    return spectra


def detect_target_name(spectra_files: Dict[str, Path]) -> str:
    """
    Detect target name from spectrum headers.

    Returns:
        Target name or default "Unknown_Target"
    """
    for arm, file_path in spectra_files.items():
        try:
            with fits.open(file_path) as hdul:
                header = hdul[0].header
                if 'OBJECT' in header:
                    return header['OBJECT']
                if 'TARGNAME' in header:
                    return header['TARGNAME']
        except:
            continue

    return "Unknown_Target"


def combine_spectra(spectra_data: Dict[str, Tuple[np.ndarray, np.ndarray]]) -> Tuple[np.ndarray, np.ndarray]:
    """
    Combine spectra from all arms into a single spectrum.

    Handles overlap regions by averaging.

    Args:
        spectra_data: Dictionary mapping arm to (wavelength, flux) tuples

    Returns:
        Combined wavelength and flux arrays
    """
    all_wavelengths = []
    all_fluxes = []

    for arm in ARMS:
        if arm not in spectra_data:
            continue
        wave, flux = spectra_data[arm]
        if len(wave) > 0 and len(flux) > 0:
            all_wavelengths.append(wave)
            all_fluxes.append(flux)

    if not all_wavelengths:
        return np.array([]), np.array([])

    # Concatenate all arrays
    combined_wave = np.concatenate(all_wavelengths)
    combined_flux = np.concatenate(all_fluxes)

    # Sort by wavelength
    sort_idx = np.argsort(combined_wave)
    combined_wave = combined_wave[sort_idx]
    combined_flux = combined_flux[sort_idx]

    # Optionally: Average overlapping regions
    # For now, just return sorted data
    # A more sophisticated approach would bin the data

    return combined_wave, combined_flux


def plot_spectra(
    spectra_data: Dict[str, Tuple[np.ndarray, np.ndarray]],
    target_name: str,
    output_file: Optional[Path] = None,
    wave_range: Optional[Tuple[float, float]] = None,
    flux_range: Optional[Tuple[float, float]] = None,
    figsize: Tuple[int, int] = (12, 12),
    dpi: int = 150,
    format: str = "png",
    telluric: bool = False,
):
    """
    Create a multi-panel plot of X-Shooter spectra.

    Layout (4 panels in a column):
        - Panel 1 (top): Combined spectrum with log scale x-axis
        - Panel 2: UVB arm with linear scale
        - Panel 3: VIS arm with linear scale
        - Panel 4 (bottom): NIR arm with linear scale

    Args:
        telluric: If True, indicate telluric correction in title
    """
    # Prepare figure with GridSpec - 4 rows, 1 column
    fig = plt.figure(figsize=figsize)
    axo = fig.add_subplot(111, frameon=False) # The out axis
    axo.tick_params(axis='y', which='both', left=False, labelleft=False)
    axo.tick_params(axis='x', which='both', bottom=False, labelbottom=False)
    axo.set_xlabel('Wavelength (Å)', fontsize=13, labelpad=20)
    axo.set_ylabel('Flux (erg s$^{-1}$ cm$^{-2}$ Å$^{-1}$)', fontsize=20, labelpad=30)
    gs = gridspec.GridSpec(4, 1, figure=fig, hspace=0.35, wspace=0.3)

    # Panel 1: Combined spectrum with log scale x-axis
    ax_combined = fig.add_subplot(gs[0])

    # Panels 2-4: Individual arms with linear scale
    ax_arms = {
        "UVB": fig.add_subplot(gs[1]),
        "VIS": fig.add_subplot(gs[2]),
        "NIR": fig.add_subplot(gs[3]),
    }

    # Determine wavelength range from data if not specified
    if wave_range is None:
        all_waves = []
        for arm in ARMS:
            if arm in spectra_data:
                wave, _ = spectra_data[arm]
                if len(wave) > 0:
                    all_waves.extend(wave)
        if all_waves:
            wave_range = (min(all_waves), max(all_waves))
        else:
            wave_range = (300, 2500)

    # Determine flux range from data if not specified
    if flux_range is None:
        all_fluxes = []
        all_fluxes_clean = []

        for arm in ARMS:
            if arm not in spectra_data:
                continue
            _, flux = spectra_data[arm]
            if len(flux) > 0:
                all_fluxes.extend(flux)
                # Use less noisy region for statistics (exclude extreme outliers)
                flux_clean = flux[(flux > np.percentile(flux, 5)) & (flux < np.percentile(flux, 99.5))]
                all_fluxes_clean.extend(flux_clean)

        if all_fluxes_clean:
            all_fluxes_clean = np.array(all_fluxes_clean)

            # Calculate statistics from cleaner data
            median_flux = np.median(all_fluxes_clean)
            std_flux = np.std(all_fluxes_clean)

            # Lower limit: use median minus a few std below baseline
            # This shows the noise floor without too much empty space
            flux_min = max(0, median_flux - 3 * std_flux)

            # Upper limit: use peak signal with some headroom
            # Look at the actual signal peaks (not the noisy outliers)
            flux_99 = np.percentile(all_fluxes_clean, 99.5)
            peak_flux = flux_99  # Use 99th percentile as reference for real peaks

            # Add headroom for the highest peaks
            flux_max = peak_flux * 2.0

            # Ensure we have meaningful range
            if flux_max <= flux_min:
                flux_max = flux_99 * 1.2
                if flux_max <= flux_min:
                    flux_max = np.max(all_fluxes) * 1.1

            flux_range = (flux_min, flux_max)
        elif all_fluxes:
            # Fallback to simple range
            flux_range = (min(all_fluxes) * 0.9, max(all_fluxes) * 2.0)
        else:
            flux_range = (0, 1)

    # Plot combined spectrum with LOG SCALE x-axis
    combined_wave, combined_flux = combine_spectra(spectra_data)

    if len(combined_wave) > 0 and len(combined_flux) > 0:
        # Plot combined spectrum in color segments
        for arm in ARMS:
            if arm not in spectra_data:
                continue
            wave, flux = spectra_data[arm]
            if len(wave) == 0 or len(flux) == 0:
                continue

            # Find which part of combined spectrum corresponds to this arm
            arm_min, arm_max = ARM_WAVELENGTH_RANGES[arm]

            # Create a mask for this arm's wavelength range
            mask = (combined_wave >= arm_min) & (combined_wave <= arm_max)

            if np.any(mask):
                ax_combined.plot(
                    combined_wave[mask],
                    combined_flux[mask],
                    color=ARM_COLORS[arm],
                    linewidth=1.5,
                    label=arm,
                    alpha=0.8,
                )

        # Set log scale for x-axis
        ax_combined.set_xscale('log')

        # Set title with telluric correction info
        title = f"{target_name} - Combined Spectrum (log scale)"
        if telluric:
            title += " [Telluric-corrected VIS & NIR]"
        ax_combined.set_title(title, fontsize=12, fontweight="bold")
        ax_combined.legend(loc="upper right", fontsize=10)
        ax_combined.grid(True, alpha=0.3)
        ax_combined.set_xlim(wave_range)
        ax_combined.set_ylim(flux_range)
    else:
        ax_combined.text(0.5, 0.5, "No data available", ha="center", va="center")
        ax_combined.set_xlim(wave_range)

    # Plot individual arm spectra
    for arm in ARMS:
        ax = ax_arms[arm]

        if arm not in spectra_data:
            ax.text(0.5, 0.5, f"No {arm} data", ha="center", va="center")
            ax.set_xlim(wave_range)
            ax.set_ylim(flux_range)
            continue

        wave, flux = spectra_data[arm]

        if len(wave) == 0 or len(flux) == 0:
            ax.text(0.5, 0.5, f"No {arm} data", ha="center", va="center")
            ax.set_xlim(wave_range)
            ax.set_ylim(flux_range)
            continue

        ax.plot(wave, flux, color=ARM_COLORS[arm], linewidth=1.5)

        # Set wavelength range for this arm
        arm_min, arm_max = ARM_WAVELENGTH_RANGES[arm]
        ax.set_xlim(arm_min, arm_max)

        # Use same flux range for all arms for comparison
        ax.set_ylim(flux_range)

        # Add arm name in upper left corner inside panel
        ax.text(0.02, 0.95, arm, transform=ax.transAxes,
                fontsize=12, fontweight='bold', color=ARM_COLORS[arm],
                verticalalignment='top', bbox=dict(boxstyle="round,pad=0.3",
                facecolor="white", edgecolor=ARM_COLORS[arm], alpha=0.8))

        ax.grid(True, alpha=0.3)

        # Add arm-specific wavelength range as text
        ax.text(0.95, 0.95, f"{arm_min}-{arm_max} Å",
                transform=ax.transAxes, ha="right", va="top",
                bbox=dict(boxstyle="round", facecolor="white", alpha=0.8))

    plt.suptitle(f"X-Shooter Spectrum: {target_name}", fontsize=14, fontweight="bold", y=0.98)

    # Save or show
    if output_file:
        output_file = Path(output_file)
        output_file.parent.mkdir(parents=True, exist_ok=True)
        plt.savefig(output_file, dpi=dpi, bbox_inches="tight")
        print(f"Plot saved to: {output_file}")
    else:
        plt.show()

    plt.close()


def main():
    parser = argparse.ArgumentParser(
        description="Plot X-Shooter flux-calibrated 1D spectra",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=__doc__,
    )
    parser.add_argument(
        "--data-dir",
        type=Path,
        default=Path("red/science"),
        help="Science data directory (default: red/science)",
    )
    parser.add_argument(
        "--target-name",
        type=str,
        default=None,
        help="Target name for plot title (default: auto-detect from headers)",
    )
    parser.add_argument(
        "--output",
        type=str,
        default=None,
        help="Output plot filename (default: spectra_<target>.png)",
    )
    parser.add_argument(
        "--wavelength-min",
        type=float,
        default=None,
        help="Minimum wavelength for plot (default: auto)",
    )
    parser.add_argument(
        "--wavelength-max",
        type=float,
        default=None,
        help="Maximum wavelength for plot (default: auto)",
    )
    parser.add_argument(
        "--flux-min",
        type=float,
        default=None,
        help="Minimum flux for plot (default: auto)",
    )
    parser.add_argument(
        "--flux-max",
        type=float,
        default=None,
        help="Maximum flux for plot (default: auto)",
    )
    parser.add_argument(
        "--figsize",
        type=int,
        nargs=2,
        default=[12, 10],
        metavar=("WIDTH", "HEIGHT"),
        help="Figure size in inches (default: 12 10)",
    )
    parser.add_argument(
        "--dpi",
        type=int,
        default=150,
        help="Figure DPI (default: 150)",
    )
    parser.add_argument(
        "--format",
        type=str,
        default="png",
        choices=["png", "pdf", "svg"],
        help="Plot format (default: png)",
    )
    parser.add_argument(
        "--tellcorr",
        action="store_true",
        help="Use telluric-corrected spectra (VIS and NIR only, UVB uses flux-calibrated)",
    )

    args = parser.parse_args()

    # Check if data directory exists
    if not args.data_dir.exists():
        print(f"Error: Data directory not found: {args.data_dir}")
        sys.exit(1)

    # Find spectra for all arms
    print("Looking for spectra in:", args.data_dir)
    if args.tellcorr:
        print("Using telluric-corrected spectra (VIS & NIR) + flux-calibrated (UVB)")
    spectra_files = find_spectra(args.data_dir, use_telluric=args.tellcorr)

    if not spectra_files:
        print("Error: No spectra found!")
        print("Searched for patterns:")
        if args.tellcorr:
            print(f"  - SCIENCE_TELLURIC_CORR_SCI_SLIT_FLUX_MERGE1D_*.fits (VIS/NIR)")
            print(f"  - SPECTRUM_TELLURIC_CORR_SCI_SLIT_FLUX_MERGE1D_*.fits (VIS/NIR)")
            print(f"  - SCI_SLIT_FLUX_MERGE1D_*.fits (UVB)")
        else:
            print(f"  - SCI_SLIT_FLUX_MERGE1D_*.fits")
            print(f"  - SCI_SLIT_MERGE1D_*.fits")
        sys.exit(1)

    print(f"Found spectra for {len(spectra_files)} arm(s):")
    for arm, file_path in spectra_files.items():
        print(f"  {arm}: {file_path}")

    # Read all spectra
    spectra_data = {}
    for arm, file_path in spectra_files.items():
        print(f"Reading {arm} spectrum from {file_path}...")
        wave, flux, header = read_spectrum(file_path)
        if len(wave) > 0:
            spectra_data[arm] = (wave, flux)
            print(f"  Read {len(wave)} data points")
            print(f"  Wavelength range: {wave.min():.1f} - {wave.max():.1f} Å")
            print(f"  Flux range: {flux.min():.2e} - {flux.max():.2e}")
        else:
            print(f"  Warning: No valid data found")

    if not spectra_data:
        print("Error: No valid spectra data found!")
        sys.exit(1)

    # Detect target name if not provided
    if args.target_name is None:
        args.target_name = detect_target_name(spectra_files)
        print(f"Auto-detected target name: {args.target_name}")

    # Set default output filename
    if args.output is None:
        safe_name = args.target_name.replace(" ", "_").replace("/", "_")
        if args.tellcorr:
            args.output = f"spectra_{safe_name}_telluric.{args.format}"
        else:
            args.output = f"spectra_{safe_name}.{args.format}"

    # Set wavelength range
    wave_range = None
    if args.wavelength_min is not None and args.wavelength_max is not None:
        wave_range = (args.wavelength_min, args.wavelength_max)

    # Set flux range
    flux_range = None
    if args.flux_min is not None and args.flux_max is not None:
        flux_range = (args.flux_min, args.flux_max)

    # Create plot
    print("\nCreating plot...")
    plot_spectra(
        spectra_data=spectra_data,
        target_name=args.target_name,
        output_file=args.output,
        wave_range=wave_range,
        flux_range=flux_range,
        figsize=tuple(args.figsize),
        dpi=args.dpi,
        format=args.format,
        telluric=args.tellcorr,
    )

    print("\nDone!")


if __name__ == "__main__":
    main()
