#!/usr/bin/env python3
"""
Supplementary analyses for the 36-condition matrix:
  - Per-residue RMSF (gmx rmsf -res) for the DNA
  - Guanine-only H-bond count (Hoogsteen tetrad-specific)
    via gmx hbond-legacy with a custom index group restricted to all DG residues.

Outputs (per simulation folder):
  rmsf_res.xvg, hbond_GG.xvg
Aggregates:
  tables/rmsf_36.csv         (one row per (folder, residue) with mean fluctuation in nm)
  tables/hbond_GG_36.csv     (one row per folder with mean / std of guanine-only H-bonds)
"""
from __future__ import annotations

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
TABLES = OUT / "tables"
TABLES.mkdir(parents=True, exist_ok=True)
GMX = os.environ.get("GMX", "gmx")


def parse_setup_log(folder: Path) -> dict:
    info = {"T_K": -1, "pH_label": "?", "NaCl_mM": -1}
    p = folder / "setup.log"
    if p.exists():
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


def run_gmx(folder: Path, args: list[str], stdin_txt: str | None = None) -> None:
    subprocess.run(
        [GMX] + args,
        cwd=folder,
        input=stdin_txt.encode() if stdin_txt else None,
        check=True,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )


def make_guanine_ndx(folder: Path) -> None:
    """Build an index file with a 'DNA_G' group containing all DG residues."""
    ndx = folder / "guanines.ndx"
    if ndx.exists():
        return
    # Use 'r DG' to select all DG residues, then save as DNA_G
    run_gmx(
        folder,
        ["make_ndx", "-f", "md.gro", "-o", "guanines.ndx"],
        stdin_txt="r DG\nname 9 DNA_G\nq\n",
    )


def analyze_one(folder: Path, force: bool = False) -> dict:
    info = parse_setup_log(folder)
    info["folder"] = folder.name
    if not (folder / "md.tpr").exists():
        info["status"] = "missing_inputs"
        return info

    # ---- per-residue RMSF (DNA group = 1) ----
    rmsf_xvg = folder / "rmsf_res.xvg"
    if force or not rmsf_xvg.exists():
        run_gmx(
            folder,
            ["rmsf", "-s", "md.tpr", "-f", "md.xtc", "-o", "rmsf_res.xvg",
             "-res"],
            stdin_txt="1\n",  # group 1 = DNA
        )

    # ---- Guanine-only H-bonds (tetrad Hoogsteen) ----
    make_guanine_ndx(folder)
    hb_xvg = folder / "hbond_GG.xvg"
    if force or not hb_xvg.exists():
        # The custom group 'DNA_G' becomes index 9 (after make_ndx adds it).
        # When we call gmx hbond -n guanines.ndx, the listing typically shows
        # DNA_G as the last group; safer to pick by name.
        run_gmx(
            folder,
            ["hbond-legacy", "-s", "md.tpr", "-f", "md.xtc",
             "-n", "guanines.ndx",
             "-num", "hbond_GG.xvg", "-tu", "ns"],
            stdin_txt="DNA_G\nDNA_G\n",
        )

    # ---- Parse outputs ----
    rmsf = read_xvg(rmsf_xvg)
    hb = read_xvg(hb_xvg)

    info["status"] = "ok"
    info["rmsf_residues"] = list(rmsf[:, 0].astype(int)) if rmsf.size else []
    info["rmsf_values"] = list(rmsf[:, 1]) if rmsf.size else []
    if hb.size:
        info["hb_GG_mean"] = float(np.mean(hb[:, 1]))
        info["hb_GG_std"] = float(np.std(hb[:, 1]))
        info["hb_GG_min"] = float(np.min(hb[:, 1]))
        info["hb_GG_max"] = float(np.max(hb[:, 1]))
    else:
        info["hb_GG_mean"] = info["hb_GG_std"] = info["hb_GG_min"] = info["hb_GG_max"] = float("nan")
    return info


def main() -> int:
    folders = sorted([p for p in SIM_ROOT.iterdir() if p.is_dir()])
    print(f"Found {len(folders)} folders.", flush=True)

    rmsf_rows: list[dict] = []
    hb_rows: list[dict] = []

    for i, f in enumerate(folders, 1):
        print(f"[{i:2d}/{len(folders)}] {f.name}", flush=True)
        try:
            r = analyze_one(f)
        except subprocess.CalledProcessError as e:
            print(f"  gmx failure on {f.name}: {e}", file=sys.stderr)
            continue

        # Long table for RMSF
        for resid, val in zip(r.get("rmsf_residues", []), r.get("rmsf_values", [])):
            rmsf_rows.append({
                "folder": r["folder"],
                "T_K": r["T_K"], "pH_label": r["pH_label"], "NaCl_mM": r["NaCl_mM"],
                "resid": resid, "rmsf_nm": val,
            })

        hb_rows.append({
            "folder": r["folder"],
            "T_K": r["T_K"], "pH_label": r["pH_label"], "NaCl_mM": r["NaCl_mM"],
            "hb_GG_mean": r.get("hb_GG_mean"),
            "hb_GG_std": r.get("hb_GG_std"),
            "hb_GG_min": r.get("hb_GG_min"),
            "hb_GG_max": r.get("hb_GG_max"),
        })

    rmsf_csv = TABLES / "rmsf_36.csv"
    with rmsf_csv.open("w", newline="") as fp:
        w = csv.DictWriter(fp, fieldnames=["folder", "T_K", "pH_label", "NaCl_mM",
                                            "resid", "rmsf_nm"])
        w.writeheader()
        w.writerows(rmsf_rows)
    print("Wrote", rmsf_csv, f"({len(rmsf_rows)} rows)")

    hb_csv = TABLES / "hbond_GG_36.csv"
    with hb_csv.open("w", newline="") as fp:
        w = csv.DictWriter(fp, fieldnames=["folder", "T_K", "pH_label", "NaCl_mM",
                                            "hb_GG_mean", "hb_GG_std",
                                            "hb_GG_min", "hb_GG_max"])
        w.writeheader()
        w.writerows(hb_rows)
    print("Wrote", hb_csv, f"({len(hb_rows)} rows)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
