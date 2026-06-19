#!/usr/bin/env python3
"""
Visualize GROMACS trajectories (XTP + TPR) with matplotlib + MDAnalysis.

Examples
--------
  # Default: runs/143d_md/md.{tpr,xtc}
  python visualize_trajectories.py

  python visualize_trajectories.py \\
    --tpr ../runs/automation/pathway1_standard/matrix/pH_5_5/salt_100mM/md.tpr \\
    --xtc ../runs/automation/pathway1_standard/matrix/pH_5_5/salt_100mM/md.xtc \\
    -o ../results/viz_Na100

Outputs (PNG in --output-dir)
  rmsd_time.png           RMSD after superposition (C4′ atoms, or all nucleic)
  rg_time.png             Radius of gyration of nucleic heavy atoms
  end_to_end.png          Distance first↔last phosphate P (nm), if ≥2 P atoms
  backbone_3d_frames.png  C4′ path in 3D for first / middle / last frame

Requires: pip install MDAnalysis matplotlib numpy

Note: GROMACS 2026+ may write TPR (tpx) versions that MDAnalysis cannot parse yet.
      In that case this script falls back to ``md.gro`` (same folder as the XTC) + XTC.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

try:
    import MDAnalysis as mda
    from MDAnalysis.analysis import rms
except ImportError as e:
    print("Install: pip install MDAnalysis matplotlib numpy", file=sys.stderr)
    raise SystemExit(1) from e


def default_paths(repo_root: Path) -> tuple[Path, Path]:
    p = repo_root / "runs" / "143d_md"
    return p / "md.tpr", p / "md.xtc"


def load_universe(tpr: Path, xtc: Path, gro: Path | None) -> mda.Universe:
    """Prefer GRO+XTC if given or if TPR topology fails (e.g. GROMACS 2026 tpx)."""
    if gro is not None and gro.is_file():
        return mda.Universe(str(gro), str(xtc))
    try:
        return mda.Universe(str(tpr), str(xtc))
    except Exception:
        alt = xtc.parent / "md.gro"
        if alt.is_file():
            print("Note: using", alt, "+ XTC (TPR not readable by MDAnalysis).", file=sys.stderr)
            return mda.Universe(str(alt), str(xtc))
        raise


def nucleic_heavy(u: mda.Universe) -> mda.AtomGroup:
    ag = u.select_atoms("nucleic and not name H*")
    if len(ag) == 0:
        ag = u.select_atoms(
            "(resname DA or resname DG or resname DT or resname DC) and not name H*"
        )
    return ag


def c4_atoms(u: mda.Universe) -> mda.AtomGroup:
    ag = u.select_atoms("nucleic and name C4'")
    if len(ag) == 0:
        ag = u.select_atoms("(resname DA DG DT DC) and name C4'")
    return ag


def phosphate_atoms(u: mda.Universe) -> mda.AtomGroup:
    ag = u.select_atoms("nucleic and name P")
    if len(ag) < 2:
        ag = u.select_atoms("(resname DA DG DT DC) and name P")
    return ag


def rmsd_nm_timeseries(u: mda.Universe) -> tuple[np.ndarray, np.ndarray]:
    """Time (ns), RMSD (nm). Uses C4′ superposition if available."""
    sel_str = (
        "nucleic and name C4'"
        if len(c4_atoms(u)) >= 2
        else "nucleic and not name H*"
    )
    R = rms.RMSD(u, select=sel_str, ref_frame=0)
    R.run()
    # columns: frame, time (ps), rmsd (Å in MDAnalysis)
    t_ps = R.results.rmsd[:, 1]
    rmsd_a = R.results.rmsd[:, 2]
    return t_ps / 1000.0, rmsd_a / 10.0


def rg_nm_timeseries(u: mda.Universe, ag: mda.AtomGroup) -> tuple[np.ndarray, np.ndarray]:
    times_ps = []
    rg_nm = []
    for ts in u.trajectory:
        times_ps.append(ts.time)
        rg_nm.append(ag.radius_of_gyration() / 10.0)  # Å -> nm
    return np.asarray(times_ps) / 1000.0, np.asarray(rg_nm)


def end_to_end_p_nm(u: mda.Universe) -> tuple[np.ndarray, np.ndarray] | tuple[np.ndarray, None]:
    p = phosphate_atoms(u)
    if len(p) < 2:
        return np.array([]), None
    order = np.argsort(p.resids)
    p = p[order]
    p0, p1 = p[0], p[-1]
    dists = []
    times = []
    for ts in u.trajectory:
        times.append(ts.time)
        dists.append(np.linalg.norm(p0.position - p1.position) / 10.0)
    return np.asarray(times) / 1000.0, np.asarray(dists)


def plot_backbone_3d(
    u: mda.Universe, c4: mda.AtomGroup, frame_indices: list[int], out: Path
) -> None:
    n = len(u.trajectory)
    frames = [min(max(0, i if i >= 0 else n + i), n - 1) for i in frame_indices]
    fig = plt.figure(figsize=(4 * len(frames), 4))
    for k, fi in enumerate(frames):
        ax = fig.add_subplot(1, len(frames), k + 1, projection="3d")
        u.trajectory[fi]
        pos = c4.positions / 10.0
        ax.plot(pos[:, 0], pos[:, 1], pos[:, 2], lw=1.2, color="C0")
        ax.scatter(pos[:, 0], pos[:, 1], pos[:, 2], s=10, c=np.arange(len(pos)), cmap="viridis")
        ax.set_title(f"Frame {fi}  t={u.trajectory.time:.0f} ps")
        ax.set_xlabel("x (nm)")
        ax.set_ylabel("y (nm)")
        ax.set_zlabel("z (nm)")
    plt.tight_layout()
    plt.savefig(out, dpi=150)
    plt.close()


def main() -> int:
    repo = Path(__file__).resolve().parent.parent
    dtpr, dxtc = default_paths(repo)

    ap = argparse.ArgumentParser(description="Plot trajectory metrics from GROMACS XTC/TPR")
    ap.add_argument("--tpr", type=Path, default=dtpr, help="Topology+params (.tpr); may fail on very new GROMACS")
    ap.add_argument(
        "--gro",
        type=Path,
        default=None,
        help="Structure file (.gro) to use with XTC if TPR is unsupported (default: try md.gro next to XTC)",
    )
    ap.add_argument("--xtc", type=Path, default=dxtc)
    ap.add_argument(
        "-o",
        "--output-dir",
        type=Path,
        default=repo / "analytics" / "results" / "trajectory_viz",
    )
    ap.add_argument("--prefix", default="", help="Prefix for output PNG filenames")
    args = ap.parse_args()

    if not args.tpr.is_file() or not args.xtc.is_file():
        print("Files not found:", args.tpr, args.xtc, file=sys.stderr)
        return 1

    args.output_dir.mkdir(parents=True, exist_ok=True)
    pre = args.prefix

    u = load_universe(args.tpr, args.xtc, args.gro)
    nu = nucleic_heavy(u)
    c4 = c4_atoms(u)

    # RMSD
    t_ns, rmsd_nm = rmsd_nm_timeseries(u)
    fig, ax = plt.subplots(figsize=(8, 4))
    ax.plot(t_ns, rmsd_nm, lw=1.0, color="C0")
    ax.set_xlabel("Time (ns)")
    ax.set_ylabel("RMSD (nm)")
    ax.set_title("RMSD (least-squares fit, C4′ or nucleic)")
    ax.grid(True, alpha=0.3)
    plt.tight_layout()
    plt.savefig(args.output_dir / f"{pre}rmsd_time.png", dpi=150)
    plt.close()

    # Rg
    t_rg, rg = rg_nm_timeseries(u, nu)
    fig, ax = plt.subplots(figsize=(8, 4))
    ax.plot(t_rg, rg, lw=1.0, color="C1")
    ax.set_xlabel("Time (ns)")
    ax.set_ylabel(r"$R_g$ (nm)")
    ax.set_title("Radius of gyration (nucleic, heavy atoms)")
    ax.grid(True, alpha=0.3)
    plt.tight_layout()
    plt.savefig(args.output_dir / f"{pre}rg_time.png", dpi=150)
    plt.close()

    # End-to-end
    t_ee, ee = end_to_end_p_nm(u)
    if ee is not None:
        fig, ax = plt.subplots(figsize=(8, 4))
        ax.plot(t_ee, ee, lw=1.0, color="C2")
        ax.set_xlabel("Time (ns)")
        ax.set_ylabel("Distance (nm)")
        ax.set_title("End-to-end (first ↔ last P)")
        ax.grid(True, alpha=0.3)
        plt.tight_layout()
        plt.savefig(args.output_dir / f"{pre}end_to_end.png", dpi=150)
        plt.close()

    if len(c4) > 0 and len(u.trajectory) > 0:
        nfr = len(u.trajectory)
        plot_backbone_3d(
            u, c4, [0, nfr // 2, nfr - 1], args.output_dir / f"{pre}backbone_3d_frames.png"
        )

    print("Wrote PNGs to", args.output_dir)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
