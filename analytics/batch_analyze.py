#!/usr/bin/env python3
"""
Run gmx rms, gyrate, hbond, energy on every completed production run under
runs/automation/pathway1_standard/matrix, parse .xvg outputs, and write CSV + plots.

Usage:
  python batch_analyze.py
  GMX=/path/to/gmx python batch_analyze.py
"""

from __future__ import annotations

import csv
import os
import re
import subprocess
import sys
from pathlib import Path
from statistics import mean, pstdev

# Project paths
ANALYTICS = Path(__file__).resolve().parent
ROOT = ANALYTICS.parent
MATRIX = ROOT / "runs" / "automation" / "pathway1_standard" / "matrix"
RESULTS = ANALYTICS / "results"
GMX = os.environ.get("GMX", "gmx")


def find_runs() -> list[Path]:
    return sorted(MATRIX.glob("pH_*/salt_*mM"))


def parse_condition(run_dir: Path) -> tuple[str, int]:
    """Return (pH_tag, salt_mm) e.g. ('5.5', 50)."""
    m_ph = re.search(r"pH_([\d_]+)", str(run_dir))
    m_salt = re.search(r"salt_(\d+)mM", str(run_dir))
    ph = m_ph.group(1).replace("_", ".") if m_ph else "?"
    salt = int(m_salt.group(1)) if m_salt else -1
    return ph, salt


def read_xvg_data(path: Path) -> list[list[float]]:
    rows: list[list[float]] = []
    with path.open() as f:
        for line in f:
            line = line.strip()
            if not line or line[0] in "#@":
                continue
            rows.append([float(x) for x in line.split()])
    return rows


def run_gmx(run_dir: Path, args: list[str], input_text: str | None = None) -> None:
    cmd = [GMX] + args
    subprocess.run(
        cmd,
        cwd=run_dir,
        input=input_text.encode() if input_text else None,
        check=True,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )


def analyze_run(run_dir: Path) -> dict[str, float]:
    """Produce rmsd/gyrate/hbond/energy xvg via gmx and return summary stats."""
    if not (run_dir / "md.tpr").is_file():
        raise FileNotFoundError(run_dir / "md.tpr")

    # RMSD: fit DNA, calc DNA
    run_gmx(
        run_dir,
        ["rms", "-s", "md.tpr", "-f", "md.xtc", "-o", "rmsd_dna.xvg", "-tu", "ns"],
        "1\n1\n",
    )
    # Rg
    run_gmx(run_dir, ["gyrate", "-s", "md.tpr", "-f", "md.xtc", "-o", "gyrate.xvg"], "1\n")
    # H-bonds (DNA-DNA)
    run_gmx(
        run_dir,
        ["hbond", "-s", "md.tpr", "-f", "md.xtc", "-num", "hbond.xvg"],
        "1\n1\n",
    )
    # Potential + Temperature from edr
    run_gmx(
        run_dir,
        ["energy", "-f", "md.edr", "-o", "energy_pot_temp.xvg"],
        "11\n15\n0\n",
    )

    rmsd = read_xvg_data(run_dir / "rmsd_dna.xvg")
    gy = read_xvg_data(run_dir / "gyrate.xvg")
    hb = read_xvg_data(run_dir / "hbond.xvg")
    en = read_xvg_data(run_dir / "energy_pot_temp.xvg")

    rmsd_y = [r[1] for r in rmsd]
    rg_y = [r[1] for r in gy]
    hb_y = [r[1] for r in hb]
    pot_y = [r[1] for r in en]
    temp_y = [r[2] for r in en]

    def ms(y: list[float]) -> tuple[float, float]:
        if not y:
            return float("nan"), float("nan")
        m = mean(y)
        s = pstdev(y) if len(y) > 1 else 0.0
        return m, s

    pot_m, pot_s = ms(pot_y)
    t_m, t_s = ms(temp_y)

    return {
        "rmsd_mean_nm": ms(rmsd_y)[0],
        "rmsd_std_nm": ms(rmsd_y)[1],
        "rg_mean_nm": ms(rg_y)[0],
        "rg_std_nm": ms(rg_y)[1],
        "hb_mean": ms(hb_y)[0],
        "hb_std": ms(hb_y)[1],
        "potential_mean_kjmol": pot_m,
        "potential_std_kjmol": pot_s,
        "temp_mean_K": t_m,
        "temp_std_K": t_s,
    }


def main() -> int:
    RESULTS.mkdir(parents=True, exist_ok=True)
    runs = [d for d in find_runs() if (d / "md.tpr").is_file()]
    if not runs:
        print("No runs with md.tpr found under", MATRIX, file=sys.stderr)
        return 1

    rows_out: list[dict] = []
    for run_dir in runs:
        ph, salt_mm = parse_condition(run_dir)
        print("Analyzing", run_dir.relative_to(ROOT), flush=True)
        try:
            stats = analyze_run(run_dir)
        except subprocess.CalledProcessError as e:
            print("gmx failed:", e, file=sys.stderr)
            return 1
        rows_out.append(
            {
                "pH_label": ph,
                "NaCl_mM": salt_mm,
                "folder": str(run_dir.relative_to(ROOT)),
                **stats,
            }
        )

    csv_path = RESULTS / "summary_all_runs.csv"
    fieldnames = [
        "pH_label",
        "NaCl_mM",
        "folder",
        "rmsd_mean_nm",
        "rmsd_std_nm",
        "rg_mean_nm",
        "rg_std_nm",
        "hb_mean",
        "hb_std",
        "potential_mean_kjmol",
        "potential_std_kjmol",
        "temp_mean_K",
        "temp_std_K",
    ]
    with csv_path.open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fieldnames)
        w.writeheader()
        for row in rows_out:
            w.writerow(row)

    print("Wrote", csv_path)

    # Simple matplotlib plots if available
    try:
        import matplotlib

        matplotlib.use("Agg")
        import matplotlib.pyplot as plt

        fig_dir = RESULTS / "figures"
        fig_dir.mkdir(exist_ok=True)

        # Group by pH: plot vs salt
        for ph in sorted({r["pH_label"] for r in rows_out}):
            sub = [r for r in rows_out if r["pH_label"] == ph]
            sub.sort(key=lambda x: x["NaCl_mM"])
            x = [r["NaCl_mM"] for r in sub]
            plt.figure(figsize=(7, 4))
            plt.errorbar(
                x,
                [r["rmsd_mean_nm"] for r in sub],
                yerr=[r["rmsd_std_nm"] for r in sub],
                marker="o",
                capsize=3,
            )
            plt.xlabel("NaCl (mM)")
            plt.ylabel("RMSD mean ± std (nm)")
            plt.title(f"DNA RMSD vs ionic strength (pH folder {ph})")
            plt.grid(True, alpha=0.3)
            plt.tight_layout()
            plt.savefig(fig_dir / f"rmsd_vs_salt_pH_{ph.replace('.', '_')}.png", dpi=150)
            plt.close()

            plt.figure(figsize=(7, 4))
            plt.errorbar(
                x,
                [r["rg_mean_nm"] for r in sub],
                yerr=[r["rg_std_nm"] for r in sub],
                marker="s",
                color="C1",
                capsize=3,
            )
            plt.xlabel("NaCl (mM)")
            plt.ylabel(r"$R_g$ mean ± std (nm)")
            plt.title(f"Radius of gyration vs ionic strength (pH folder {ph})")
            plt.grid(True, alpha=0.3)
            plt.tight_layout()
            plt.savefig(fig_dir / f"rg_vs_salt_pH_{ph.replace('.', '_')}.png", dpi=150)
            plt.close()

        print("Wrote figures to", fig_dir)
    except ImportError:
        print("(matplotlib not installed; skipped plots. pip install matplotlib)")

    return 0


if __name__ == "__main__":
    sys.exit(main())
