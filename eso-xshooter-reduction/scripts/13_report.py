#!/usr/bin/env python3
"""
13_report.py — 4-page reduction report PDF (A4 landscape).

  Page 1: original spectra before flux calibration (all arms, ADU)
  Page 2: flux calibration (std star spectra / response / fluxed target)
  Page 3: molecfit model fit, before/after, transmission (VIS+NIR)
  Page 4: telluric-corrected spectra (same format as page 1)

Target name and program id are read from target.txt / raw headers.

Usage: python3 13_report.py --workdir /path/to/work [--out results/report.pdf]
"""
import argparse
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import xslib  # noqa: E402
import numpy as np
from astropy.io import fits
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages

COLORS = {"UVB": "#3b6fd4", "VIS": "#2a9d4e", "NIR": "#c94f3d"}


def load_img(path, ext=0):
    with fits.open(path) as h:
        d = h[ext].data.astype(float)
        hdr = h[ext].header
    n = len(d)
    wl = hdr["CRVAL1"] + hdr["CDELT1"] * np.arange(n)
    return wl, d, hdr


def load_model(path):
    with fits.open(path) as h:
        t = h[1].data
    return (t["lambda"].astype(float) * 1000.0,
            t["flux"].astype(float), t["mflux"].astype(float))


def load_transmission(path):
    with fits.open(path) as h:
        d = h[1].data.astype(float)
        hdr = h[1].header
    wl = hdr["CRVAL1"] + hdr["CDELT1"] * np.arange(len(d))
    return wl, d


def smooth(y, w=5):
    return np.convolve(y, np.ones(w) / w, mode="same")


def page_header(fig, title, subtitle):
    fig.text(0.05, 0.965, title, fontsize=14, fontweight="bold")
    fig.text(0.05, 0.935, subtitle, fontsize=9, color="#555555")


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--workdir", required=True)
    ap.add_argument("--out", default=None)
    args = ap.parse_args()
    d = xslib.layout(args.workdir)
    out = args.out or os.path.join(d["results"], "reduction_report.pdf")

    # target + program from files/headers
    tgt = "TARGET"
    tpath = os.path.join(d["root"], "target.txt")
    if os.path.exists(tpath):
        tgt = open(tpath).read().strip().split("\n")[0]
    prog = ""
    sci0 = sorted(os.listdir(d["raw_science"]))[0]
    with fits.open(os.path.join(d["raw_science"], sci0)) as h:
        prog = str(h[0].header.get("ESO OBS PROG ID", ""))
    std = "?"
    spath = os.path.join(d["root"], "std_star.txt")
    if os.path.exists(spath):
        std = open(spath).read().strip()

    # ---- load all products ----
    raw, fluxed, std_fluxed, resp, tc, model, trans = {}, {}, {}, {}, {}, {}, {}
    for arm in xslib.ARMS:
        raw[arm] = load_img(os.path.join(d["science"], arm,
                                         f"SCI_SLIT_MERGE1D_{arm}.fits"))
        fluxed[arm] = load_img(os.path.join(d["science"], arm,
                                            f"SCI_SLIT_FLUX_MERGE1D_{arm}.fits"))
        resp[arm] = None
        rf = os.path.join(d["response"], arm, f"RESPONSE_MERGE1D_SLIT_{arm}.fits")
        with fits.open(rf) as h:
            t = h[1].data
        resp[arm] = (t["LAMBDA"].astype(float), t["RESPONSE"].astype(float))
        # std star fluxed spectrum: the FLUX_SLIT_MERGE1D product of response
        sf = os.path.join(d["response"], arm, f"FLUX_SLIT_MERGE1D_{arm}.fits")
        if os.path.exists(sf):
            std_fluxed[arm] = load_img(sf)
        else:
            std_fluxed[arm] = None
    for arm in ("VIS", "NIR"):
        td = os.path.join(d["telluric"], arm)
        tc[arm] = load_img(os.path.join(
            td, f"SCIENCE_TELLURIC_CORR_SCI_SLIT_FLUX_MERGE1D_{arm}.fits"))
        model[arm] = load_model(os.path.join(td, f"BEST_FIT_MODEL_SCI_{arm}.fits"))
        trans[arm] = load_transmission(os.path.join(td, f"TELLURIC_CORR_{arm}.fits"))

    with PdfPages(out) as pdf:
        # ============ PAGE 1: raw spectra ============
        fig = plt.figure(figsize=(11.7, 8.3))
        page_header(fig, f"{tgt} — X-Shooter spectra before flux calibration",
                    f"ESO program {prog} | counts in ADU (bias/dark subtracted, "
                    f"flat-fielded, wavelength-calibrated, sky-subtracted)")
        gs = fig.add_gridspec(3, 1, left=0.07, right=0.97, top=0.90,
                              bottom=0.09, hspace=0.35)
        axes = []
        for i, arm in enumerate(xslib.ARMS):
            ax = fig.add_subplot(gs[i])
            axes.append(ax)
            wl, data, _ = raw[arm]
            ax.plot(wl, data, lw=0.35, color=COLORS[arm], alpha=0.9)
            ax.set_ylabel("Flux [ADU]")
            ax.set_xlim(wl[0], wl[-1])
            lo, hi = np.nanpercentile(data, [0.2, 99.8])
            ax.set_ylim(lo - 0.05 * (hi - lo), hi * 1.12)
            ax.text(0.01, 0.88, f"{arm}  ({wl[0]:.0f}–{wl[-1]:.0f} nm)",
                    transform=ax.transAxes, fontsize=10, color=COLORS[arm],
                    fontweight="bold")
        axes[2].set_xlabel("Wavelength [nm]")
        pdf.savefig(fig)
        plt.close(fig)

        # ============ PAGE 2: flux calibration ============
        fig = plt.figure(figsize=(11.7, 8.3))
        page_header(fig, f"{tgt} — flux calibration with standard star {std}",
                    "Top: std star spectra. Middle: instrument response. "
                    "Bottom: flux-calibrated target spectra.")
        gs = fig.add_gridspec(3, 3, left=0.07, right=0.97, top=0.89,
                              bottom=0.09, hspace=0.5, wspace=0.25)

        def ylimits(data):
            lo, hi = np.nanpercentile(data, [0.5, 99.7])
            return (lo - 0.06 * (hi - lo), hi * 1.12)

        for i, arm in enumerate(xslib.ARMS):
            ax = fig.add_subplot(gs[0, i])
            if std_fluxed.get(arm):
                wl, data, _ = std_fluxed[arm]
                ax.plot(wl, data, lw=0.4, color=COLORS[arm])
                ax.set_ylim(*ylimits(data))
            ax.set_title(f"{std} — {arm}", fontsize=9)
            ax.set_ylabel("Counts [ADU]", fontsize=8)
            ax.tick_params(labelsize=7)
            ax = fig.add_subplot(gs[1, i])
            wl_r, r = resp[arm]
            ax.plot(wl_r, r, lw=0.5, color=COLORS[arm])
            ax.set_title(f"Response — {arm}", fontsize=9)
            ax.set_ylabel("Response [rel.]", fontsize=8)
            ax.set_ylim(*ylimits(r))
            ax.tick_params(labelsize=7)
            ax = fig.add_subplot(gs[2, i])
            wl, data, _ = fluxed[arm]
            ax.plot(wl, data, lw=0.35, color=COLORS[arm])
            ax.set_title(f"{tgt} flux-calibrated — {arm}", fontsize=9)
            ax.set_xlabel("Wavelength [nm]", fontsize=8)
            ax.set_ylabel("erg s$^{-1}$ cm$^{-2}$ Å$^{-1}$", fontsize=8)
            ax.set_ylim(*ylimits(data))
            ax.tick_params(labelsize=7)
        pdf.savefig(fig)
        plt.close(fig)

        # ============ PAGE 3: molecfit ============
        fig = plt.figure(figsize=(11.7, 8.3))
        page_header(fig, f"{tgt} — molecfit telluric correction (VIS & NIR)",
                    "Top: observed vs model (fit windows). Middle: before/after. "
                    "Bottom: fitted transmission.")
        gs = fig.add_gridspec(3, 2, left=0.07, right=0.97, top=0.89,
                              bottom=0.09, hspace=0.5, wspace=0.2)
        for i, arm in enumerate(("VIS", "NIR")):
            wl_f, d_f, _ = fluxed[arm]
            wl_m, f_obs, f_mod = model[arm]
            wl_c, d_c, _ = tc[arm]
            wl_t, tr = trans[arm]
            env = smooth(d_f, 201)
            lo, hi = np.nanpercentile(env, [1.0, 99.0])
            pad = 0.08 * (hi - lo)
            ylim = (max(lo - pad, np.nanmin(env) * 0.9), hi * 1.12)
            ax = fig.add_subplot(gs[0, i])
            ax.plot(wl_f, d_f, lw=0.35, color=COLORS[arm], alpha=0.55,
                    label="observed")
            inw = f_mod > 0
            fmod_plot = np.where(inw, f_mod, np.nan)
            ax.plot(wl_m, fmod_plot, lw=0.7, color="k", alpha=0.85,
                    label="molecfit model (fit windows)")
            ax.set_title(f"Model fit — {arm}", fontsize=9)
            ax.set_ylabel("erg s$^{-1}$ cm$^{-2}$ Å$^{-1}$", fontsize=8)
            ax.legend(fontsize=7, loc="upper right")
            ax.tick_params(labelsize=7)
            ax.set_ylim(*ylim)
            ax = fig.add_subplot(gs[1, i])
            ax.plot(wl_f, d_f, lw=0.35, color="gray", alpha=0.75, label="before")
            ax.plot(wl_c, d_c, lw=0.4, color=COLORS[arm],
                    label="telluric corrected")
            ax.set_title(f"Before / after — {arm}", fontsize=9)
            ax.set_ylabel("erg s$^{-1}$ cm$^{-2}$ Å$^{-1}$", fontsize=8)
            ax.legend(fontsize=7, loc="upper right")
            ax.tick_params(labelsize=7)
            ax.set_ylim(*ylim)
            ax = fig.add_subplot(gs[2, i])
            ax.plot(wl_t, tr, lw=0.4, color=COLORS[arm])
            ax.set_title(f"Fitted transmission — {arm}", fontsize=9)
            ax.set_xlabel("Wavelength [nm]", fontsize=8)
            ax.set_ylabel("Transmission", fontsize=8)
            ax.set_ylim(0, 1.08)
            ax.tick_params(labelsize=7)
        pdf.savefig(fig)
        plt.close(fig)

        # ============ PAGE 4: corrected spectra (page-1 format) ============
        fig = plt.figure(figsize=(11.7, 8.3))
        page_header(fig, f"{tgt} — telluric-corrected spectra",
                    "VIS & NIR: corrected with molecfit. UVB: flux-calibrated, "
                    "uncorrected (no significant telluric absorption).")
        gs = fig.add_gridspec(3, 1, left=0.07, right=0.97, top=0.90,
                              bottom=0.09, hspace=0.35)
        axes = []
        for i, arm in enumerate(xslib.ARMS):
            ax = fig.add_subplot(gs[i])
            axes.append(ax)
            if arm == "UVB":
                wl, data, _ = fluxed[arm]
                note = (f"{arm}  ({wl[0]:.0f}–{wl[-1]:.0f} nm, flux-calibrated, "
                        f"no correction needed)")
            else:
                wl, data, _ = tc[arm]
                note = f"{arm}  ({wl[0]:.0f}–{wl[-1]:.0f} nm, molecfit corrected)"
            ax.plot(wl, data, lw=0.35, color=COLORS[arm], alpha=0.9)
            ax.set_ylabel("erg s$^{-1}$ cm$^{-2}$ Å$^{-1}$")
            ax.set_xlim(wl[0], wl[-1])
            lo, hi = np.nanpercentile(data, [0.2, 99.8])
            ax.set_ylim(lo - 0.05 * (hi - lo), hi * 1.12)
            ax.text(0.01, 0.88, note, transform=ax.transAxes, fontsize=10,
                    color=COLORS[arm], fontweight="bold")
        axes[2].set_xlabel("Wavelength [nm]")
        pdf.savefig(fig)
        plt.close(fig)

        info = pdf.infodict()
        info["Title"] = f"{tgt} X-Shooter reduction report"
        info["Author"] = "AstroHermes"
    print(f"wrote {out}")


if __name__ == "__main__":
    main()
