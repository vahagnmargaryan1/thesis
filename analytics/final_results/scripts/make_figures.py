#!/usr/bin/env python3
"""
Build the full thesis-ready figure suite for the 36-condition simulation matrix
(T x pH x NaCl). Reads:
  - tables/summary_36.csv         (per-condition means/stds)
  - per_run xvg files placed by analyze_36.py inside each runs/.../<folder>/
  - md.gro + md.xtc (via MDAnalysis) for end-to-end and 3D backbone snapshots

Produces:
  per_run/<folder>/rmsd_time.png, rg_time.png, hbond_time.png, energy_time.png,
                    end_to_end.png, backbone_3d_frames.png
  overlays/...     (varying one axis at fixed two others, multipanel grids)
  heatmaps/...     (per-T heatmaps in (pH, [Na+]) plane for each observable)
  figures/...      (selected highlight figures used directly in the thesis)
"""
from __future__ import annotations

import argparse
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns

ROOT = Path("/Users/vahagnmargaryan/gromacs/thesis")
SIM_ROOT = ROOT / "runs" / "36_simulation_results"
OUT = ROOT / "analytics" / "final_results"
PER_RUN = OUT / "per_run"
OVERLAYS = OUT / "overlays"
HEATMAPS = OUT / "heatmaps"
FIGURES = OUT / "figures"
TABLES = OUT / "tables"

for d in (PER_RUN, OVERLAYS, HEATMAPS, FIGURES):
    d.mkdir(parents=True, exist_ok=True)

sns.set_theme(context="paper", style="whitegrid", font_scale=1.05)
matplotlib.rcParams["font.family"] = "DejaVu Sans"
matplotlib.rcParams["mathtext.default"] = "regular"
T_COLORS = {290: "#2c7bb6", 300: "#fdae61", 330: "#d7191c"}
NA_COLORS = {50: "#1b9e77", 100: "#d95f02", 200: "#7570b3", 400: "#e7298a"}
PH_COLORS = {"5.5": "#5e3c99", "6.5": "#fdb863", "7.0": "#1a9641"}
PH_MARKERS = {"5.5": "o", "6.5": "s", "7.0": "^"}


def read_xvg(path: Path) -> np.ndarray:
    rows = []
    with path.open() as f:
        for line in f:
            line = line.strip()
            if not line or line[0] in "#@":
                continue
            try:
                rows.append([float(x) for x in line.split()])
            except ValueError:
                continue
    return np.array(rows, dtype=float) if rows else np.empty((0, 0))


def folder_for(T: int, pH: str, Na: int) -> Path:
    pH_tag = pH.replace(".", "_")
    return SIM_ROOT / f"T{T}_pH_{pH_tag}_Na{Na:03d}mM"


# ------------------- per-run figures -------------------------------------- #

def plot_per_run(T: int, pH: str, Na: int) -> None:
    folder = folder_for(T, pH, Na)
    out_dir = PER_RUN / folder.name
    out_dir.mkdir(parents=True, exist_ok=True)

    label = f"T={T} K, pH={pH}, [NaCl]={Na} mM"

    # --- RMSD ---
    rmsd = read_xvg(folder / "rmsd_dna.xvg")
    if rmsd.size:
        fig, ax = plt.subplots(figsize=(6, 3.4))
        ax.plot(rmsd[:, 0], rmsd[:, 1], color="C0", lw=1.1)
        ax.set_xlabel("Time (ns)")
        ax.set_ylabel("RMSD (nm)")
        ax.set_title(f"DNA heavy-atom RMSD — {label}")
        ax.grid(True, alpha=0.3)
        fig.tight_layout()
        fig.savefig(out_dir / "rmsd_time.png", dpi=180)
        plt.close(fig)

    # --- Rg ---
    rg = read_xvg(folder / "gyrate.xvg")
    if rg.size:
        t_ns = rg[:, 0] / 1000.0  # ps -> ns
        fig, ax = plt.subplots(figsize=(6, 3.4))
        ax.plot(t_ns, rg[:, 1], color="C1", lw=1.1)
        ax.set_xlabel("Time (ns)")
        ax.set_ylabel(r"$R_g$ (nm)")
        ax.set_title(f"Radius of gyration — {label}")
        ax.grid(True, alpha=0.3)
        fig.tight_layout()
        fig.savefig(out_dir / "rg_time.png", dpi=180)
        plt.close(fig)

    # --- H-bonds ---
    hb = read_xvg(folder / "hbond.xvg")
    if hb.size:
        fig, ax = plt.subplots(figsize=(6, 3.4))
        ax.plot(hb[:, 0], hb[:, 1], color="C2", lw=1.1)
        ax.set_xlabel("Time (ns)")
        ax.set_ylabel("Intramolecular H-bond count")
        ax.set_title(f"DNA-DNA H-bonds — {label}")
        ax.grid(True, alpha=0.3)
        fig.tight_layout()
        fig.savefig(out_dir / "hbond_time.png", dpi=180)
        plt.close(fig)

    # --- Energy / T / P ---
    en = read_xvg(folder / "energy_full.xvg")
    if en.size and en.shape[1] >= 6:
        t_ns = en[:, 0] / 1000.0
        fig, axes = plt.subplots(3, 1, figsize=(7, 6.5), sharex=True)
        axes[0].plot(t_ns, en[:, 1], color="C3", lw=0.9)
        axes[0].set_ylabel("Potential (kJ/mol)")
        axes[1].plot(t_ns, en[:, 4], color="C4", lw=0.9)
        axes[1].set_ylabel("Temperature (K)")
        axes[1].axhline(T, color="k", ls="--", lw=0.7, alpha=0.5)
        axes[2].plot(t_ns, en[:, 5], color="C5", lw=0.6)
        axes[2].set_ylabel("Pressure (bar)")
        axes[2].axhline(1.013, color="k", ls="--", lw=0.7, alpha=0.5)
        axes[2].set_xlabel("Time (ns)")
        for a in axes:
            a.grid(True, alpha=0.3)
        axes[0].set_title(f"Thermodynamic traces — {label}")
        fig.tight_layout()
        fig.savefig(out_dir / "energy_time.png", dpi=180)
        plt.close(fig)


# ------------------- MDAnalysis-based figures ----------------------------- #

def plot_mda_per_run(T: int, pH: str, Na: int) -> None:
    folder = folder_for(T, pH, Na)
    gro = folder / "md.gro"
    xtc = folder / "md.xtc"
    if not (gro.exists() and xtc.exists()):
        return
    out_dir = PER_RUN / folder.name
    out_dir.mkdir(parents=True, exist_ok=True)
    label = f"T={T} K, pH={pH}, [NaCl]={Na} mM"

    try:
        import MDAnalysis as mda
    except ImportError:
        return
    try:
        u = mda.Universe(str(gro), str(xtc))
    except Exception as e:
        print(f"  MDAnalysis load failed for {folder.name}: {e}")
        return

    p = u.select_atoms("nucleic and name P")
    if len(p) < 2:
        p = u.select_atoms("(resname DA DG DT DC) and name P")
    if len(p) >= 2:
        order = np.argsort(p.resids)
        p = p[order]
        t_ns, ee = [], []
        for ts in u.trajectory:
            t_ns.append(ts.time / 1000.0)
            ee.append(np.linalg.norm(p[0].position - p[-1].position) / 10.0)
        fig, ax = plt.subplots(figsize=(6, 3.4))
        ax.plot(t_ns, ee, color="C6", lw=1.1)
        ax.set_xlabel("Time (ns)")
        ax.set_ylabel("End-to-end P–P distance (nm)")
        ax.set_title(f"End-to-end distance — {label}")
        ax.grid(True, alpha=0.3)
        fig.tight_layout()
        fig.savefig(out_dir / "end_to_end.png", dpi=180)
        plt.close(fig)

    c4 = u.select_atoms("nucleic and name C4'")
    if len(c4) == 0:
        c4 = u.select_atoms("(resname DA DG DT DC) and name C4'")
    if len(c4) > 1 and len(u.trajectory) >= 3:
        nfr = len(u.trajectory)
        idx = [0, nfr // 2, nfr - 1]
        fig = plt.figure(figsize=(11, 3.6))
        for k, fi in enumerate(idx):
            ax = fig.add_subplot(1, 3, k + 1, projection="3d")
            u.trajectory[fi]
            pos = c4.positions / 10.0
            ax.plot(pos[:, 0], pos[:, 1], pos[:, 2], color="C0", lw=1.4)
            ax.scatter(pos[:, 0], pos[:, 1], pos[:, 2], s=22,
                       c=np.arange(len(pos)), cmap="viridis")
            ax.set_title(f"frame {fi}, t={u.trajectory.time/1000:.2f} ns")
            ax.set_xlabel("x (nm)", fontsize=8)
            ax.set_ylabel("y (nm)", fontsize=8)
            ax.set_zlabel("z (nm)", fontsize=8)
            for lab in (ax.get_xticklabels() + ax.get_yticklabels() + ax.get_zticklabels()):
                lab.set_fontsize(7)
        fig.suptitle(f"C4′ backbone path — {label}", y=1.02)
        fig.tight_layout()
        fig.savefig(out_dir / "backbone_3d_frames.png", dpi=180,
                    bbox_inches="tight")
        plt.close(fig)


# ------------------- overlay grids ---------------------------------------- #

def overlay_T_axis(observable_xvg: str, col: int, ylabel: str, title: str,
                   filename: str, time_col_ps: bool = False) -> None:
    """For each (pH, NaCl), overlay T=290/300/330 traces on one panel.
    Output: a 4 (NaCl) x 3 (pH) grid."""
    pHs = ["5.5", "6.5", "7.0"]
    Nas = [50, 100, 200, 400]
    fig, axes = plt.subplots(len(Nas), len(pHs), figsize=(12, 11),
                             sharex=True, sharey=True)
    for i, Na in enumerate(Nas):
        for j, pH in enumerate(pHs):
            ax = axes[i, j]
            for T in (290, 300, 330):
                f = folder_for(T, pH, Na) / observable_xvg
                if not f.exists():
                    continue
                arr = read_xvg(f)
                if arr.size == 0:
                    continue
                t = arr[:, 0] / (1000.0 if time_col_ps else 1.0)
                ax.plot(t, arr[:, col], color=T_COLORS[T], lw=0.9,
                        label=f"{T} K")
            ax.grid(True, alpha=0.3)
            if i == 0:
                ax.set_title(f"pH = {pH}")
            if j == 0:
                ax.set_ylabel(f"[Na+] = {Na} mM\n{ylabel}")
            if i == len(Nas) - 1:
                ax.set_xlabel("Time (ns)")
    handles, labels = axes[0, 0].get_legend_handles_labels()
    if handles:
        fig.legend(handles, labels, loc="upper center", ncol=3,
                   bbox_to_anchor=(0.5, 1.005), frameon=False)
    fig.suptitle(title, y=1.03, fontsize=13, fontweight="bold")
    fig.tight_layout()
    fig.savefig(OVERLAYS / filename, dpi=180, bbox_inches="tight")
    plt.close(fig)


def overlay_Na_axis(observable_xvg: str, col: int, ylabel: str, title: str,
                    filename: str, time_col_ps: bool = False) -> None:
    """For each (T, pH), overlay all 4 NaCl traces. 3 (T) x 3 (pH) grid."""
    Ts = [290, 300, 330]
    pHs = ["5.5", "6.5", "7.0"]
    fig, axes = plt.subplots(len(Ts), len(pHs), figsize=(12, 9),
                             sharex=True, sharey=True)
    for i, T in enumerate(Ts):
        for j, pH in enumerate(pHs):
            ax = axes[i, j]
            for Na in (50, 100, 200, 400):
                f = folder_for(T, pH, Na) / observable_xvg
                if not f.exists():
                    continue
                arr = read_xvg(f)
                if arr.size == 0:
                    continue
                t = arr[:, 0] / (1000.0 if time_col_ps else 1.0)
                ax.plot(t, arr[:, col], color=NA_COLORS[Na], lw=0.9,
                        label=f"{Na} mM")
            ax.grid(True, alpha=0.3)
            if i == 0:
                ax.set_title(f"pH = {pH}")
            if j == 0:
                ax.set_ylabel(f"T = {T} K\n{ylabel}")
            if i == len(Ts) - 1:
                ax.set_xlabel("Time (ns)")
    handles, labels = axes[0, 0].get_legend_handles_labels()
    if handles:
        fig.legend(handles, labels, loc="upper center", ncol=4,
                   bbox_to_anchor=(0.5, 1.005), frameon=False)
    fig.suptitle(title, y=1.03, fontsize=13, fontweight="bold")
    fig.tight_layout()
    fig.savefig(OVERLAYS / filename, dpi=180, bbox_inches="tight")
    plt.close(fig)


# ------------------- summary heatmaps ------------------------------------- #

def heatmap_per_T(df: pd.DataFrame, value_col: str, cmap: str, label: str,
                  filename: str, fmt: str = ".3f") -> None:
    Ts = [290, 300, 330]
    pHs = ["5.5", "6.5", "7.0"]
    Nas = [50, 100, 200, 400]
    fig, axes = plt.subplots(1, len(Ts), figsize=(13, 4.5))
    vmin = df[value_col].min()
    vmax = df[value_col].max()
    for ax, T in zip(axes, Ts):
        sub = df[df["T_K"] == T].copy()
        if sub.empty:
            ax.set_visible(False)
            continue
        sub["pH_label"] = pd.Categorical(sub["pH_label"], pHs, ordered=True)
        sub["NaCl_mM"] = pd.Categorical(sub["NaCl_mM"], Nas, ordered=True)
        piv = (sub.pivot_table(index="pH_label", columns="NaCl_mM",
                               values=value_col, observed=True)
                  .reindex(index=pHs, columns=Nas))
        sns.heatmap(piv, annot=True, fmt=fmt, cmap=cmap, ax=ax,
                    vmin=vmin, vmax=vmax, cbar=(T == Ts[-1]),
                    cbar_kws={"label": label} if T == Ts[-1] else None,
                    linewidths=0.5, linecolor="white")
        ax.set_title(f"T = {T} K")
        ax.set_xlabel("[NaCl] (mM)")
        if T == 290:
            ax.set_ylabel("pH")
        else:
            ax.set_ylabel("")
    fig.suptitle(label, y=1.02, fontsize=13, fontweight="bold")
    fig.tight_layout()
    fig.savefig(HEATMAPS / filename, dpi=180, bbox_inches="tight")
    plt.close(fig)


# ------------------- summary trend lines ---------------------------------- #

def trend_vs_T(df: pd.DataFrame, value_col: str, std_col: str | None,
               ylabel: str, title: str, filename: str) -> None:
    """For each pH, plot mean ± std vs T, color-coded by [NaCl]."""
    pHs = ["5.5", "6.5", "7.0"]
    fig, axes = plt.subplots(1, 3, figsize=(13, 4.2), sharey=True)
    for ax, pH in zip(axes, pHs):
        sub = df[df["pH_label"] == pH].copy()
        for Na in (50, 100, 200, 400):
            s = sub[sub["NaCl_mM"] == Na].sort_values("T_K")
            if std_col and std_col in s.columns:
                ax.errorbar(s["T_K"], s[value_col], yerr=s[std_col],
                            marker="o", capsize=3, lw=1.2,
                            color=NA_COLORS[Na], label=f"{Na} mM")
            else:
                ax.plot(s["T_K"], s[value_col], marker="o",
                        color=NA_COLORS[Na], label=f"{Na} mM")
        ax.set_title(f"pH = {pH}")
        ax.set_xlabel("T (K)")
        ax.set_xticks([290, 300, 330])
        ax.grid(True, alpha=0.3)
    axes[0].set_ylabel(ylabel)
    handles, labels = axes[-1].get_legend_handles_labels()
    fig.legend(handles, labels, loc="upper center", ncol=4,
               bbox_to_anchor=(0.5, 1.02), frameon=False)
    fig.suptitle(title, y=1.07, fontsize=13, fontweight="bold")
    fig.tight_layout()
    fig.savefig(FIGURES / filename, dpi=180, bbox_inches="tight")
    plt.close(fig)


def trend_vs_Na_for_each_T(df: pd.DataFrame, value_col: str, std_col: str | None,
                            ylabel: str, title: str, filename: str) -> None:
    """For each T, plot ⟨observable⟩ vs [Na+] (log axis), 3 traces (one per pH)."""
    Ts = [290, 300, 330]
    fig, axes = plt.subplots(1, 3, figsize=(13, 4.2), sharey=True)
    for ax, T in zip(axes, Ts):
        sub = df[df["T_K"] == T].copy()
        for pH in ("5.5", "6.5", "7.0"):
            s = sub[sub["pH_label"] == pH].sort_values("NaCl_mM")
            if std_col and std_col in s.columns:
                ax.errorbar(s["NaCl_mM"], s[value_col], yerr=s[std_col],
                            marker=PH_MARKERS[pH], capsize=3, lw=1.2,
                            color=PH_COLORS[pH], label=f"pH {pH}")
            else:
                ax.plot(s["NaCl_mM"], s[value_col], marker=PH_MARKERS[pH],
                        color=PH_COLORS[pH], label=f"pH {pH}")
        ax.set_title(f"T = {T} K")
        ax.set_xlabel("[NaCl] (mM)")
        ax.set_xscale("log")
        ax.set_xticks([50, 100, 200, 400])
        ax.set_xticklabels([50, 100, 200, 400])
        ax.grid(True, alpha=0.3, which="both")
    axes[0].set_ylabel(ylabel)
    handles, labels = axes[-1].get_legend_handles_labels()
    fig.legend(handles, labels, loc="upper center", ncol=3,
               bbox_to_anchor=(0.5, 1.02), frameon=False)
    fig.suptitle(title, y=1.07, fontsize=13, fontweight="bold")
    fig.tight_layout()
    fig.savefig(FIGURES / filename, dpi=180, bbox_inches="tight")
    plt.close(fig)


# ------------------- highlight figure: stability map ---------------------- #

def stability_map(df: pd.DataFrame) -> None:
    """One figure summarising thermal robustness:
    panel A — ⟨RMSD⟩(T, [Na+]) at fixed pH 7.0
    panel B — ⟨H-bonds⟩(T, [Na+]) at fixed pH 7.0
    panel C — ⟨Rg⟩(T, [Na+]) at fixed pH 7.0
    panel D — ⟨RMSD⟩ vs T averaged over (pH, [Na+])."""
    fig, axes = plt.subplots(1, 4, figsize=(16, 4))
    pH = "7.0"
    Ts = [290, 300, 330]
    Nas = [50, 100, 200, 400]
    for ax, key, ylab, title in zip(
        axes[:3],
        ["rmsd_mean_nm", "hb_mean", "rg_mean_nm"],
        ["Mean RMSD (nm)", "Mean H-bonds", r"Mean $R_g$ (nm)"],
        ["A. RMSD vs T (pH 7.0)", "B. H-bonds vs T (pH 7.0)",
         "C. $R_g$ vs T (pH 7.0)"],
    ):
        sub = df[df["pH_label"] == pH]
        for Na in Nas:
            s = sub[sub["NaCl_mM"] == Na].sort_values("T_K")
            ax.plot(s["T_K"], s[key], marker="o", lw=1.4,
                    color=NA_COLORS[Na], label=f"{Na} mM")
        ax.set_title(title)
        ax.set_xlabel("T (K)")
        ax.set_xticks(Ts)
        ax.set_ylabel(ylab)
        ax.grid(True, alpha=0.3)

    # Panel D: average over pH and Na
    grouped = df.groupby("T_K").agg(
        rmsd_mean=("rmsd_mean_nm", "mean"),
        rmsd_std=("rmsd_mean_nm", "std"),
        hb_mean=("hb_mean", "mean"),
        hb_std=("hb_mean", "std"),
    ).reset_index()
    ax = axes[3]
    ax2 = ax.twinx()
    ax.errorbar(grouped["T_K"], grouped["rmsd_mean"], yerr=grouped["rmsd_std"],
                color="C0", marker="o", lw=1.5, capsize=4, label="Mean RMSD")
    ax2.errorbar(grouped["T_K"], grouped["hb_mean"], yerr=grouped["hb_std"],
                 color="C2", marker="s", lw=1.5, capsize=4, label="Mean H-bonds")
    ax.set_xlabel("T (K)")
    ax.set_ylabel("Mean RMSD (nm)", color="C0")
    ax2.set_ylabel("Mean H-bonds", color="C2")
    ax.tick_params(axis="y", labelcolor="C0")
    ax2.tick_params(axis="y", labelcolor="C2")
    ax.set_title("D. Grand mean over (pH, [Na+])")
    ax.set_xticks(Ts)
    ax.grid(True, alpha=0.3)

    handles, labels = axes[0].get_legend_handles_labels()
    fig.legend(handles, labels, loc="upper center", ncol=4,
               bbox_to_anchor=(0.42, 1.04), frameon=False)
    fig.suptitle(
        "Thermal stability of the antiparallel basket G-quadruplex (PDB 143D) — 36-condition matrix",
        y=1.10, fontsize=13, fontweight="bold")
    fig.tight_layout()
    fig.savefig(FIGURES / "stability_map.png", dpi=200, bbox_inches="tight")
    plt.close(fig)


# ------------------- distribution figure ---------------------------------- #

def rmsd_distribution(df: pd.DataFrame) -> None:
    """Boxplot/violin of per-condition mean RMSD grouped by T."""
    fig, axes = plt.subplots(1, 2, figsize=(11, 4.2))

    df_sorted = df.copy()
    df_sorted["T_K"] = df_sorted["T_K"].astype(int)

    sns.boxplot(data=df_sorted, x="T_K", y="rmsd_mean_nm",
                hue="pH_label", ax=axes[0],
                palette={k: PH_COLORS[k] for k in ["5.5", "6.5", "7.0"]})
    axes[0].set_xlabel("Temperature (K)")
    axes[0].set_ylabel("Mean RMSD per condition (nm)")
    axes[0].set_title("A. RMSD distribution by T (color = pH)")
    axes[0].legend(title="pH", loc="upper left")

    sns.boxplot(data=df_sorted, x="T_K", y="hb_mean",
                hue="NaCl_mM", ax=axes[1],
                palette={k: NA_COLORS[k] for k in [50, 100, 200, 400]})
    axes[1].set_xlabel("Temperature (K)")
    axes[1].set_ylabel("Mean H-bonds per condition")
    axes[1].set_title("B. H-bonds distribution by T (color = [NaCl])")
    axes[1].legend(title="[NaCl] (mM)", loc="upper right", ncol=2)

    fig.tight_layout()
    fig.savefig(FIGURES / "distributions_by_T.png", dpi=200,
                bbox_inches="tight")
    plt.close(fig)


# ------------------- main ------------------------------------------------- #

def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--no-per-run", action="store_true",
                    help="Skip per-run plots (faster).")
    ap.add_argument("--no-mda", action="store_true",
                    help="Skip MDAnalysis-based plots (3D, end-to-end).")
    ap.add_argument("--no-overlays", action="store_true")
    ap.add_argument("--no-heatmaps", action="store_true")
    args = ap.parse_args()

    df = pd.read_csv(TABLES / "summary_36.csv")
    df = df[df["status"] == "ok"].copy()
    df["pH_label"] = df["pH_label"].astype(str)
    df["NaCl_mM"] = df["NaCl_mM"].astype(int)
    df["T_K"] = df["T_K"].astype(int)

    print(f"Loaded {len(df)} ok rows from summary_36.csv")

    if not args.no_per_run:
        print("Generating per-run figures (gmx-derived)...")
        for _, r in df.iterrows():
            plot_per_run(int(r["T_K"]), str(r["pH_label"]), int(r["NaCl_mM"]))

        if not args.no_mda:
            print("Generating per-run figures (MDAnalysis-derived)...")
            for _, r in df.iterrows():
                plot_mda_per_run(int(r["T_K"]), str(r["pH_label"]),
                                 int(r["NaCl_mM"]))

    if not args.no_overlays:
        print("Generating overlay grids...")
        # (col 1 of rmsd_dna.xvg is RMSD; time col is in ns by -tu ns)
        overlay_T_axis("rmsd_dna.xvg", 1, "RMSD (nm)",
                       "DNA RMSD vs time — overlay over T at each (pH, [Na+])",
                       "rmsd_overlay_T.png", time_col_ps=False)
        overlay_T_axis("gyrate.xvg", 1, r"$R_g$ (nm)",
                       "Radius of gyration vs time — overlay over T at each (pH, [Na+])",
                       "rg_overlay_T.png", time_col_ps=True)
        overlay_T_axis("hbond.xvg", 1, "H-bonds",
                       "DNA-DNA H-bonds vs time — overlay over T at each (pH, [Na+])",
                       "hbond_overlay_T.png", time_col_ps=False)
        overlay_Na_axis("rmsd_dna.xvg", 1, "RMSD (nm)",
                        "DNA RMSD vs time — overlay over [Na+] at each (T, pH)",
                        "rmsd_overlay_Na.png", time_col_ps=False)
        overlay_Na_axis("gyrate.xvg", 1, r"$R_g$ (nm)",
                        "Radius of gyration vs time — overlay over [Na+] at each (T, pH)",
                        "rg_overlay_Na.png", time_col_ps=True)
        overlay_Na_axis("hbond.xvg", 1, "H-bonds",
                        "DNA-DNA H-bonds vs time — overlay over [Na+] at each (T, pH)",
                        "hbond_overlay_Na.png", time_col_ps=False)

    if not args.no_heatmaps:
        print("Generating summary heatmaps...")
        heatmap_per_T(df, "rmsd_mean_nm", "viridis",
                      "Mean RMSD (nm)", "heatmap_rmsd.png", fmt=".3f")
        heatmap_per_T(df, "rg_mean_nm", "magma",
                      r"Mean $R_g$ (nm)", "heatmap_rg.png", fmt=".3f")
        heatmap_per_T(df, "hb_mean", "viridis_r",
                      "Mean intramolecular H-bonds", "heatmap_hbonds.png",
                      fmt=".1f")
        heatmap_per_T(df, "potential_mean_kjmol", "RdBu_r",
                      "Mean potential energy (kJ/mol)",
                      "heatmap_potential.png", fmt=".0f")
        heatmap_per_T(df, "density_mean_kgm3", "viridis",
                      "Mean density (kg/m³)", "heatmap_density.png",
                      fmt=".1f")

    print("Generating summary trend / highlight figures...")
    trend_vs_T(df, "rmsd_mean_nm", "rmsd_std_nm", "Mean RMSD (nm)",
               "Mean DNA RMSD vs temperature, per pH (colour = [NaCl])",
               "trend_rmsd_vs_T.png")
    trend_vs_T(df, "hb_mean", "hb_std", "Mean H-bonds",
               "Mean intramolecular H-bonds vs temperature",
               "trend_hbonds_vs_T.png")
    trend_vs_T(df, "rg_mean_nm", "rg_std_nm", r"Mean $R_g$ (nm)",
               "Mean radius of gyration vs temperature",
               "trend_rg_vs_T.png")
    trend_vs_Na_for_each_T(df, "rmsd_mean_nm", "rmsd_std_nm",
                            "Mean RMSD (nm)",
                            "Mean DNA RMSD vs [NaCl], per temperature",
                            "trend_rmsd_vs_Na.png")
    trend_vs_Na_for_each_T(df, "hb_mean", "hb_std",
                            "Mean H-bonds",
                            "Mean intramolecular H-bonds vs [NaCl], per temperature",
                            "trend_hbonds_vs_Na.png")
    stability_map(df)
    rmsd_distribution(df)
    print("All figures written under", OUT)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
