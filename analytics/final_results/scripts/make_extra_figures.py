#!/usr/bin/env python3
"""
Figures for the supplementary RMSF + tetrad-H-bond analyses.

Output:
  figures/rmsf_per_residue.png
  figures/rmsf_heatmap_T.png
  figures/tetrad_hbonds_vs_T.png
  figures/tetrad_hbonds_heatmap.png
  figures/loop_vs_core_rmsf.png
"""
from __future__ import annotations
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns

ROOT = Path("/Users/vahagnmargaryan/gromacs/thesis")
OUT = ROOT / "analytics" / "final_results"
TABLES = OUT / "tables"
FIGURES = OUT / "figures"
HEATMAPS = OUT / "heatmaps"

sns.set_theme(context="paper", style="whitegrid", font_scale=1.05)
matplotlib.rcParams["font.family"] = "DejaVu Sans"
matplotlib.rcParams["mathtext.default"] = "regular"

# Sequence: A1 G2 G3 G4 T5 T6 A7 G8 G9 G10 T11 T12 A13 G14 G15 G16 T17 T18 A19 G20 G21 G22
SEQUENCE = list("AGGGTTAGGGTTAGGGTTAGGG")
RESIDUE_TYPE = {i + 1: nt for i, nt in enumerate(SEQUENCE)}
G_TETRAD_RES = [r for r, t in RESIDUE_TYPE.items() if t == "G"]
LOOP_RES = [r for r, t in RESIDUE_TYPE.items() if t in ("T", "A") and r not in (1,)]
T_COLORS = {290: "#2c7bb6", 300: "#fdae61", 330: "#d7191c"}
NA_COLORS = {50: "#1b9e77", 100: "#d95f02", 200: "#7570b3", 400: "#e7298a"}
PH_COLORS = {"5.5": "#5e3c99", "6.5": "#fdb863", "7.0": "#1a9641"}


def fig_rmsf_per_residue(rmsf: pd.DataFrame) -> None:
    """Bar plot: per-residue RMSF averaged across (pH, NaCl), one panel per T."""
    Ts = [290, 300, 330]
    fig, axes = plt.subplots(len(Ts), 1, figsize=(10, 7), sharex=True, sharey=True)
    for ax, T in zip(axes, Ts):
        sub = rmsf[rmsf["T_K"] == T].groupby("resid")["rmsf_nm"].agg(["mean", "std"])
        residues = sub.index
        bar_colors = ["#1a9641" if RESIDUE_TYPE.get(r) == "G" else
                      "#fdae61" if RESIDUE_TYPE.get(r) in ("T",) else
                      "#7570b3" if RESIDUE_TYPE.get(r) == "A" else "gray"
                      for r in residues]
        ax.bar(residues, sub["mean"], yerr=sub["std"], color=bar_colors,
               edgecolor="black", linewidth=0.4, capsize=2.5)
        ax.set_title(f"T = {T} K")
        ax.set_ylabel("Mean RMSF (nm)")
        ax.set_xticks(list(residues))
        labels = [f"{RESIDUE_TYPE.get(r, '?')}{r}" for r in residues]
        ax.set_xticklabels(labels, rotation=45, fontsize=9)
        ax.grid(True, alpha=0.3, axis="y")
    axes[-1].set_xlabel("Residue")
    # Legend
    from matplotlib.patches import Patch
    legend_elements = [
        Patch(facecolor="#1a9641", edgecolor="black", label="G (tetrad core)"),
        Patch(facecolor="#fdae61", edgecolor="black", label="T (loop)"),
        Patch(facecolor="#7570b3", edgecolor="black", label="A (5'/loop)"),
    ]
    fig.legend(handles=legend_elements, loc="upper center", ncol=3,
               bbox_to_anchor=(0.5, 1.0), frameon=False)
    fig.suptitle("Per-residue RMSF — averaged over pH and [NaCl] at each T",
                 y=1.05, fontsize=13, fontweight="bold")
    fig.tight_layout()
    fig.savefig(FIGURES / "rmsf_per_residue.png", dpi=200, bbox_inches="tight")
    plt.close(fig)


def fig_rmsf_heatmap(rmsf: pd.DataFrame) -> None:
    """Residue × T heatmap of RMSF, averaged over pH and NaCl."""
    pivoted = (rmsf.groupby(["resid", "T_K"])["rmsf_nm"].mean().reset_index()
                   .pivot(index="resid", columns="T_K", values="rmsf_nm"))
    fig, ax = plt.subplots(figsize=(5.5, 8))
    sns.heatmap(pivoted, annot=True, fmt=".3f", cmap="rocket_r",
                cbar_kws={"label": "Mean RMSF (nm)"}, ax=ax,
                linewidths=0.5, linecolor="white")
    ax.set_xlabel("Temperature (K)")
    ax.set_ylabel("Residue")
    ylabels = [f"{RESIDUE_TYPE.get(int(t.get_text()), '?')}{t.get_text()}"
               for t in ax.get_yticklabels()]
    ax.set_yticklabels(ylabels, rotation=0)
    fig.suptitle("Per-residue RMSF (averaged over pH × [NaCl])", y=0.98,
                 fontsize=12, fontweight="bold")
    fig.tight_layout()
    fig.savefig(FIGURES / "rmsf_heatmap_T.png", dpi=200, bbox_inches="tight")
    plt.close(fig)


def fig_loop_vs_core_rmsf(rmsf: pd.DataFrame) -> None:
    """Two-line plot: average RMSF of G-tetrad residues vs loop residues, vs T."""
    rmsf = rmsf.copy()
    rmsf["region"] = rmsf["resid"].apply(
        lambda r: "G-tetrad core" if RESIDUE_TYPE.get(r) == "G" else
                  ("Loop / 5'") if RESIDUE_TYPE.get(r) in ("A", "T") else "?")
    g = rmsf.groupby(["region", "T_K"])["rmsf_nm"].agg(["mean", "std"]).reset_index()
    fig, ax = plt.subplots(figsize=(7, 4.4))
    for region, color in (("G-tetrad core", "#1a9641"), ("Loop / 5'", "#d95f02")):
        s = g[g["region"] == region].sort_values("T_K")
        ax.errorbar(s["T_K"], s["mean"], yerr=s["std"], marker="o", capsize=4,
                    lw=2, color=color, label=region)
    ax.set_xlabel("T (K)")
    ax.set_ylabel("Mean RMSF over residue group (nm)")
    ax.set_xticks([290, 300, 330])
    ax.set_title("Loop residues are 2-3x more flexible than G-tetrad cores")
    ax.legend(frameon=True)
    ax.grid(True, alpha=0.3)
    fig.tight_layout()
    fig.savefig(FIGURES / "loop_vs_core_rmsf.png", dpi=200, bbox_inches="tight")
    plt.close(fig)


def fig_tetrad_hbonds_vs_T(hb: pd.DataFrame) -> None:
    """For each pH, plot mean tetrad H-bonds vs T, color by [NaCl]."""
    pHs = ["5.5", "6.5", "7.0"]
    fig, axes = plt.subplots(1, 3, figsize=(13, 4.2), sharey=True)
    for ax, pH in zip(axes, pHs):
        sub = hb[hb["pH_label"].astype(str) == pH]
        for Na in (50, 100, 200, 400):
            s = sub[sub["NaCl_mM"] == Na].sort_values("T_K")
            ax.errorbar(s["T_K"], s["hb_GG_mean"], yerr=s["hb_GG_std"],
                        marker="o", capsize=3, lw=1.4,
                        color=NA_COLORS[Na], label=f"{Na} mM")
        ax.axhline(24, color="black", ls="--", lw=0.8, alpha=0.4,
                   label="24 (3 tetrads × 8)")
        ax.set_title(f"pH = {pH}")
        ax.set_xlabel("T (K)")
        ax.set_xticks([290, 300, 330])
        ax.grid(True, alpha=0.3)
    axes[0].set_ylabel("Tetrad-specific G–G H-bonds")
    handles, labels = axes[-1].get_legend_handles_labels()
    fig.legend(handles, labels, loc="upper center", ncol=5,
               bbox_to_anchor=(0.5, 1.02), frameon=False)
    fig.suptitle("Tetrad-specific (guanine–guanine) H-bonds vs temperature",
                 y=1.07, fontsize=13, fontweight="bold")
    fig.tight_layout()
    fig.savefig(FIGURES / "tetrad_hbonds_vs_T.png", dpi=200,
                bbox_inches="tight")
    plt.close(fig)


def fig_tetrad_hbonds_heatmap(hb: pd.DataFrame) -> None:
    """Per-T heatmap of mean G-G H-bonds across pH × [NaCl]."""
    Ts = [290, 300, 330]
    pHs = ["5.5", "6.5", "7.0"]
    Nas = [50, 100, 200, 400]
    fig, axes = plt.subplots(1, len(Ts), figsize=(13, 4.5))
    vmin, vmax = hb["hb_GG_mean"].min(), hb["hb_GG_mean"].max()
    for ax, T in zip(axes, Ts):
        sub = hb[hb["T_K"] == T].copy()
        sub["pH_label"] = sub["pH_label"].astype(str)
        piv = (sub.pivot_table(index="pH_label", columns="NaCl_mM",
                                values="hb_GG_mean")
                  .reindex(index=pHs, columns=Nas))
        sns.heatmap(piv, annot=True, fmt=".1f", cmap="viridis_r", ax=ax,
                    vmin=vmin, vmax=vmax,
                    cbar=(T == Ts[-1]),
                    cbar_kws={"label": "Tetrad H-bonds (G-G)"} if T == Ts[-1] else None,
                    linewidths=0.5, linecolor="white")
        ax.set_title(f"T = {T} K")
        ax.set_xlabel("[NaCl] (mM)")
        ax.set_ylabel("pH" if T == 290 else "")
    fig.suptitle("Tetrad-specific G-G H-bonds (mean over 1 ns)",
                 y=1.02, fontsize=13, fontweight="bold")
    fig.tight_layout()
    fig.savefig(HEATMAPS / "tetrad_hbonds.png", dpi=200, bbox_inches="tight")
    plt.close(fig)


def main() -> int:
    rmsf = pd.read_csv(TABLES / "rmsf_36.csv")
    hb = pd.read_csv(TABLES / "hbond_GG_36.csv")
    rmsf["pH_label"] = rmsf["pH_label"].astype(str)
    hb["pH_label"] = hb["pH_label"].astype(str)

    print(f"Loaded RMSF: {len(rmsf)} rows. tetrad H-bonds: {len(hb)} rows.")

    fig_rmsf_per_residue(rmsf)
    fig_rmsf_heatmap(rmsf)
    fig_loop_vs_core_rmsf(rmsf)
    fig_tetrad_hbonds_vs_T(hb)
    fig_tetrad_hbonds_heatmap(hb)
    print("Wrote figures to", FIGURES)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
