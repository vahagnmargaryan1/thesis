#!/usr/bin/env python3
"""
Run gmx-based analyses on every completed production run under
runs/36_simulation_results/, parse .xvg outputs, and write a master CSV with
36 rows (T x pH x NaCl). Also use MDAnalysis to extract end-to-end distance
and 3D backbone snapshots (saved as PNG per run).

Outputs (under analytics/final_results/):
  per_run/<folder>/                 (raw .xvg, per-run PNGs)
  tables/summary_36.csv             (master 36-row table)
  tables/raw_timeseries.parquet     (concatenated time series, optional)

Usage:
  python analyze_36.py               # process all 36
  GMX=/path/to/gmx python analyze_36.py
  python analyze_36.py --force       # ignore caches and re-run all gmx calls
"""
from __future__ import annotations

import argparse
import csv
import os
import re
import subprocess
import sys
from pathlib import Path
from statistics import mean, pstdev

import numpy as np

ROOT = Path("/Users/vahagnmargaryan/gromacs/thesis")
SIM_ROOT = ROOT / "runs" / "36_simulation_results"
OUT = ROOT / "analytics" / "final_results"
PER_RUN = OUT / "per_run"
TABLES = OUT / "tables"
GMX = os.environ.get("GMX", "gmx")

PER_RUN.mkdir(parents=True, exist_ok=True)
TABLES.mkdir(parents=True, exist_ok=True)


def parse_setup_log(folder: Path) -> dict[str, float | int | str]:
    """Read setup.log to recover T_K, pH_label, NaCl_mM."""
    info: dict[str, float | int | str] = {}
    p = folder / "setup.log"
    if not p.exists():
        m_T = re.search(r"T(\d+)", folder.name)
        m_pH = re.search(r"pH_(\d_\d)", folder.name)
        m_Na = re.search(r"Na(\d+)mM", folder.name)
        info["T_K"] = int(m_T.group(1)) if m_T else -1
        info["pH_label"] = m_pH.group(1).replace("_", ".") if m_pH else "?"
        info["NaCl_mM"] = int(m_Na.group(1)) if m_Na else -1
        return info
    for line in p.read_text().splitlines():
        if "=" in line:
            k, v = line.split("=", 1)
            k, v = k.strip(), v.strip()
            if k == "T_K":
                info["T_K"] = int(v)
            elif k == "pH_label":
                info["pH_label"] = v
            elif k == "NaCl_mM":
                info["NaCl_mM"] = int(v)
    return info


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


def run_gmx(folder: Path, args: list[str], stdin_txt: str | None = None,
            log_name: str | None = None) -> None:
    cmd = [GMX] + args
    log_file = (folder / (log_name or "_gmx_call.log")).open("a") if log_name else subprocess.DEVNULL
    try:
        subprocess.run(
            cmd,
            cwd=folder,
            input=stdin_txt.encode() if stdin_txt else None,
            check=True,
            stdout=log_file if log_name else subprocess.DEVNULL,
            stderr=subprocess.STDOUT if log_name else subprocess.DEVNULL,
        )
    finally:
        if log_name:
            log_file.close()


def analyze_one(folder: Path, force: bool = False) -> dict:
    """Run gmx analyses on one folder; return summary dict."""
    name = folder.name
    info = parse_setup_log(folder)

    # Verify required files
    md_xtc = folder / "md.xtc"
    md_tpr = folder / "md.tpr"
    md_edr = folder / "md.edr"
    if not (md_xtc.exists() and md_tpr.exists() and md_edr.exists()):
        return {"folder": name, "status": "missing_inputs", **info}

    # ---- gmx rms (fit DNA, calc DNA on DNA) ----
    rmsd_xvg = folder / "rmsd_dna.xvg"
    if force or not rmsd_xvg.exists():
        run_gmx(folder, ["rms", "-s", "md.tpr", "-f", "md.xtc", "-o", "rmsd_dna.xvg",
                         "-tu", "ns"], stdin_txt="1\n1\n")

    # ---- gmx gyrate ----
    rg_xvg = folder / "gyrate.xvg"
    if force or not rg_xvg.exists():
        run_gmx(folder, ["gyrate", "-s", "md.tpr", "-f", "md.xtc", "-o", "gyrate.xvg"],
                stdin_txt="1\n")

    # ---- gmx hbond-legacy (DNA-DNA) ----
    hb_xvg = folder / "hbond.xvg"
    if force or not hb_xvg.exists():
        run_gmx(folder, ["hbond-legacy", "-s", "md.tpr", "-f", "md.xtc",
                         "-num", "hbond.xvg", "-tu", "ns"], stdin_txt="1\n1\n")

    # ---- gmx energy: Potential(11), Kinetic(12), Total(13), Temperature(15),
    #                  Pressure(17), Volume(22), Density(23) ----
    en_xvg = folder / "energy_full.xvg"
    if force or not en_xvg.exists():
        run_gmx(folder, ["energy", "-f", "md.edr", "-o", "energy_full.xvg"],
                stdin_txt="11\n12\n13\n15\n17\n22\n23\n0\n")

    # ---- Parse outputs ----
    rmsd = read_xvg(rmsd_xvg)
    rg = read_xvg(rg_xvg)
    hb = read_xvg(hb_xvg)
    en = read_xvg(en_xvg)

    # rmsd: cols [t_ns, rmsd_nm]
    # rg:   cols [t_ps, Rg, Rgx, Rgy, Rgz]
    # hb:   cols [t_ns, n_hbonds, n_pairs_within_0.35]
    # en:   cols [t_ps, Potential, Kinetic, Total, Temp, Pressure, Volume, Density]

    def ms(arr: np.ndarray) -> tuple[float, float]:
        if arr.size == 0:
            return float("nan"), float("nan")
        return float(np.mean(arr)), float(np.std(arr, ddof=0))

    rmsd_m, rmsd_s = ms(rmsd[:, 1]) if rmsd.size else (float("nan"), float("nan"))
    rg_m, rg_s = ms(rg[:, 1]) if rg.size else (float("nan"), float("nan"))
    hb_m, hb_s = ms(hb[:, 1]) if hb.size else (float("nan"), float("nan"))
    if en.size:
        pot_m, pot_s = ms(en[:, 1])
        kin_m, kin_s = ms(en[:, 2])
        tot_m, tot_s = ms(en[:, 3])
        temp_m, temp_s = ms(en[:, 4])
        pres_m, pres_s = ms(en[:, 5])
        vol_m, vol_s = ms(en[:, 6])
        dens_m, dens_s = ms(en[:, 7])
    else:
        pot_m = pot_s = kin_m = kin_s = tot_m = tot_s = float("nan")
        temp_m = temp_s = pres_m = pres_s = vol_m = vol_s = dens_m = dens_s = float("nan")

    return {
        "folder": name,
        "status": "ok",
        "T_K": info.get("T_K", -1),
        "pH_label": info.get("pH_label", "?"),
        "NaCl_mM": info.get("NaCl_mM", -1),
        "rmsd_mean_nm": rmsd_m, "rmsd_std_nm": rmsd_s,
        "rmsd_final_nm": float(rmsd[-1, 1]) if rmsd.size else float("nan"),
        "rg_mean_nm": rg_m, "rg_std_nm": rg_s,
        "hb_mean": hb_m, "hb_std": hb_s,
        "potential_mean_kjmol": pot_m, "potential_std_kjmol": pot_s,
        "kinetic_mean_kjmol": kin_m, "kinetic_std_kjmol": kin_s,
        "total_mean_kjmol": tot_m, "total_std_kjmol": tot_s,
        "temp_mean_K": temp_m, "temp_std_K": temp_s,
        "pressure_mean_bar": pres_m, "pressure_std_bar": pres_s,
        "volume_mean_nm3": vol_m, "volume_std_nm3": vol_s,
        "density_mean_kgm3": dens_m, "density_std_kgm3": dens_s,
    }


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--force", action="store_true",
                    help="Re-run gmx even if cached .xvg exists.")
    ap.add_argument("--only", default=None, help="Substring filter on folder name.")
    args = ap.parse_args()

    folders = sorted([p for p in SIM_ROOT.iterdir() if p.is_dir()])
    if args.only:
        folders = [f for f in folders if args.only in f.name]
    if not folders:
        print(f"No folders under {SIM_ROOT}", file=sys.stderr)
        return 1

    print(f"Found {len(folders)} simulation folders.", flush=True)

    rows: list[dict] = []
    for i, f in enumerate(folders, 1):
        print(f"[{i:2d}/{len(folders)}] {f.name}", flush=True)
        try:
            r = analyze_one(f, force=args.force)
            rows.append(r)
        except subprocess.CalledProcessError as e:
            print(f"  gmx failure on {f.name}: {e}", file=sys.stderr)
            rows.append({"folder": f.name, "status": f"gmx_error: {e}"})

    csv_path = TABLES / "summary_36.csv"
    fields = list({k for r in rows for k in r.keys()})
    fields_ordered = [
        "folder", "status", "T_K", "pH_label", "NaCl_mM",
        "rmsd_mean_nm", "rmsd_std_nm", "rmsd_final_nm",
        "rg_mean_nm", "rg_std_nm",
        "hb_mean", "hb_std",
        "potential_mean_kjmol", "potential_std_kjmol",
        "kinetic_mean_kjmol", "kinetic_std_kjmol",
        "total_mean_kjmol", "total_std_kjmol",
        "temp_mean_K", "temp_std_K",
        "pressure_mean_bar", "pressure_std_bar",
        "volume_mean_nm3", "volume_std_nm3",
        "density_mean_kgm3", "density_std_kgm3",
    ]
    fields_ordered = [f for f in fields_ordered if f in fields] + \
                     [f for f in fields if f not in fields_ordered]
    with csv_path.open("w", newline="") as fp:
        w = csv.DictWriter(fp, fieldnames=fields_ordered)
        w.writeheader()
        for r in rows:
            w.writerow({k: r.get(k, "") for k in fields_ordered})
    print("Wrote", csv_path)
    return 0


if __name__ == "__main__":
    sys.exit(main())
