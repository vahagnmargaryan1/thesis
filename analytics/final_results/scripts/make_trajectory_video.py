#!/usr/bin/env python3
"""
Render a trajectory animation for the master's thesis defense.

Produces:
  analytics/final_results/animations/trajectory_T300_pH7_Na100.gif
  analytics/final_results/animations/trajectory_T300_pH7_Na100.mp4
  analytics/final_results/animations/trajectory_T290_vs_T330_side_by_side.gif
  analytics/final_results/animations/trajectory_T290_vs_T330_side_by_side.mp4

The single-condition animation shows the C4' backbone path of the antiparallel
basket G-quadruplex with G-tetrad guanines coloured green and TTA loop
residues coloured orange. Frames are aligned to the starting structure so the
fold doesn't drift across the screen.

The side-by-side animation contrasts the 290 K trajectory (left) with the
330 K trajectory (right) at the same (pH, [NaCl]) condition.
"""
from __future__ import annotations

import shutil
import subprocess
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import MDAnalysis as mda
from MDAnalysis.analysis import align
from PIL import Image

ROOT = Path("/Users/vahagnmargaryan/gromacs/thesis")
SIM_ROOT = ROOT / "runs" / "36_simulation_results"
OUT = ROOT / "analytics" / "final_results" / "animations"
OUT.mkdir(parents=True, exist_ok=True)

SEQUENCE = "AGGGTTAGGGTTAGGGTTAGGG"
G_RES = [i + 1 for i, nt in enumerate(SEQUENCE) if nt == "G"]
T_RES = [i + 1 for i, nt in enumerate(SEQUENCE) if nt == "T"]
A_RES = [i + 1 for i, nt in enumerate(SEQUENCE) if nt == "A"]

G_COLOR = "#1a9641"
T_COLOR = "#d95f02"
A_COLOR = "#7570b3"
BG_COLOR = "#0F1F3D"
TEXT_COLOR = "#F3F3F3"
ACCENT = "#24CBE5"


def load_aligned(folder: Path) -> mda.Universe:
    """Load trajectory, align all frames to frame 0 on DNA heavy atoms."""
    gro = folder / "md.gro"
    xtc = folder / "md.xtc"
    u = mda.Universe(str(gro), str(xtc))
    # Reference is the first frame
    u.trajectory[0]
    ref = mda.Universe(str(gro), str(xtc))
    ref.trajectory[0]
    # In-memory alignment so the structure doesn't drift on screen
    align.AlignTraj(u, ref, select="nucleic and not name H*",
                    in_memory=True).run()
    return u


def render_frame_single(u: mda.Universe, frame_idx: int, ax, title_text: str,
                         show_legend: bool = True) -> None:
    """Render one frame of the trajectory into a 3D axis."""
    u.trajectory[frame_idx]
    c4 = u.select_atoms("nucleic and name C4'")
    if len(c4) == 0:
        c4 = u.select_atoms("(resname DA DG DT DC) and name C4'")
    order = np.argsort(c4.resids)
    c4 = c4[order]
    pos = c4.positions / 10.0  # Å -> nm

    ax.clear()
    ax.set_facecolor(BG_COLOR)
    # Backbone line in faint white
    ax.plot(pos[:, 0], pos[:, 1], pos[:, 2], color=TEXT_COLOR,
            lw=1.3, alpha=0.6)
    # Per-residue coloured scatter
    colors = []
    for r in c4.resids:
        nt = SEQUENCE[r - 1] if 1 <= r <= 22 else "?"
        if nt == "G":
            colors.append(G_COLOR)
        elif nt == "T":
            colors.append(T_COLOR)
        else:
            colors.append(A_COLOR)
    ax.scatter(pos[:, 0], pos[:, 1], pos[:, 2], c=colors, s=80,
               edgecolors=TEXT_COLOR, linewidth=0.5, depthshade=True)

    # Fixed view, same for every frame
    ax.view_init(elev=22, azim=45)
    # Fixed bounds (computed once across all frames before calling)
    ax.set_xlim(ax._x_bounds)
    ax.set_ylim(ax._y_bounds)
    ax.set_zlim(ax._z_bounds)
    ax.set_xlabel("x (nm)", color=TEXT_COLOR, fontsize=9)
    ax.set_ylabel("y (nm)", color=TEXT_COLOR, fontsize=9)
    ax.set_zlabel("z (nm)", color=TEXT_COLOR, fontsize=9)
    ax.tick_params(colors=TEXT_COLOR, labelsize=8)
    for axis in (ax.xaxis, ax.yaxis, ax.zaxis):
        axis.pane.set_facecolor(BG_COLOR)
        axis.pane.set_alpha(0.2)
        axis.pane.set_edgecolor(ACCENT)
    ax.grid(False)
    ax.set_title(title_text, color=TEXT_COLOR, fontsize=11,
                 fontweight="bold", pad=8)

    if show_legend:
        from matplotlib.lines import Line2D
        legend_elements = [
            Line2D([0], [0], marker="o", color="w",
                   markerfacecolor=G_COLOR, markersize=9,
                   label="G-tetrad (12)"),
            Line2D([0], [0], marker="o", color="w",
                   markerfacecolor=T_COLOR, markersize=9,
                   label="TTA loop T (6)"),
            Line2D([0], [0], marker="o", color="w",
                   markerfacecolor=A_COLOR, markersize=9,
                   label="A1 / loop A (4)"),
        ]
        leg = ax.legend(handles=legend_elements, loc="upper left",
                         facecolor=BG_COLOR, edgecolor=ACCENT,
                         fontsize=8, framealpha=0.85)
        for text in leg.get_texts():
            text.set_color(TEXT_COLOR)


def fixed_bounds(u: mda.Universe) -> tuple[tuple[float, float],
                                            tuple[float, float],
                                            tuple[float, float]]:
    """Compute global xyz bounds across all frames so the view doesn't jump."""
    c4 = u.select_atoms("nucleic and name C4'")
    if len(c4) == 0:
        c4 = u.select_atoms("(resname DA DG DT DC) and name C4'")
    mins = np.array([np.inf, np.inf, np.inf])
    maxs = np.array([-np.inf, -np.inf, -np.inf])
    for ts in u.trajectory:
        pos = c4.positions / 10.0
        mins = np.minimum(mins, pos.min(axis=0))
        maxs = np.maximum(maxs, pos.max(axis=0))
    pad = 0.2
    return ((mins[0] - pad, maxs[0] + pad),
            (mins[1] - pad, maxs[1] + pad),
            (mins[2] - pad, maxs[2] + pad))


def render_single_animation(folder_name: str, label: str,
                             out_stem: str, fps: int = 12,
                             step: int = 2, figsize: tuple = (7, 6)) -> None:
    folder = SIM_ROOT / folder_name
    print(f"Loading and aligning {folder_name}...", flush=True)
    u = load_aligned(folder)
    bounds_xyz = fixed_bounds(u)

    frames_dir = OUT / f"_frames_{out_stem}"
    if frames_dir.exists():
        shutil.rmtree(frames_dir)
    frames_dir.mkdir(parents=True)

    fig = plt.figure(figsize=figsize, facecolor=BG_COLOR)
    ax = fig.add_subplot(111, projection="3d")
    ax._x_bounds, ax._y_bounds, ax._z_bounds = bounds_xyz

    n_frames = len(u.trajectory)
    selected = list(range(0, n_frames, step))
    print(f"  rendering {len(selected)} frames (every {step}st of {n_frames})...",
          flush=True)
    image_paths: list[Path] = []
    for i, fi in enumerate(selected):
        t_ps = fi * 10.0   # md output every 10 ps
        title = f"{label}    |    t = {t_ps:>4.0f} ps    |    frame {fi+1}/{n_frames}"
        render_frame_single(u, fi, ax, title, show_legend=True)
        fig.tight_layout()
        fp = frames_dir / f"frame_{i:04d}.png"
        fig.savefig(fp, facecolor=BG_COLOR, dpi=110)
        image_paths.append(fp)

    plt.close(fig)

    # Build GIF with PIL
    print("  encoding GIF...", flush=True)
    frames_pil = [Image.open(p) for p in image_paths]
    gif_path = OUT / f"{out_stem}.gif"
    frames_pil[0].save(
        gif_path,
        save_all=True,
        append_images=frames_pil[1:],
        optimize=True,
        duration=int(1000 / fps),
        loop=0,
    )
    print(f"  wrote {gif_path}  ({gif_path.stat().st_size // 1024} KB)")

    # Build MP4 with ffmpeg
    print("  encoding MP4...", flush=True)
    mp4_path = OUT / f"{out_stem}.mp4"
    cmd = [
        "ffmpeg", "-y", "-loglevel", "error",
        "-framerate", str(fps),
        "-i", str(frames_dir / "frame_%04d.png"),
        "-vf", "scale=trunc(iw/2)*2:trunc(ih/2)*2",
        "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "23",
        str(mp4_path),
    ]
    subprocess.run(cmd, check=True)
    print(f"  wrote {mp4_path}  ({mp4_path.stat().st_size // 1024} KB)")

    # Clean up frame directory
    shutil.rmtree(frames_dir)


def render_side_by_side(folder_left: str, label_left: str,
                         folder_right: str, label_right: str,
                         out_stem: str, fps: int = 12, step: int = 2) -> None:
    print(f"Loading and aligning {folder_left} vs {folder_right}...",
          flush=True)
    u_l = load_aligned(SIM_ROOT / folder_left)
    u_r = load_aligned(SIM_ROOT / folder_right)

    bounds_l = fixed_bounds(u_l)
    bounds_r = fixed_bounds(u_r)

    frames_dir = OUT / f"_frames_{out_stem}"
    if frames_dir.exists():
        shutil.rmtree(frames_dir)
    frames_dir.mkdir(parents=True)

    fig = plt.figure(figsize=(13, 6.2), facecolor=BG_COLOR)
    ax_l = fig.add_subplot(121, projection="3d")
    ax_r = fig.add_subplot(122, projection="3d")
    ax_l._x_bounds, ax_l._y_bounds, ax_l._z_bounds = bounds_l
    ax_r._x_bounds, ax_r._y_bounds, ax_r._z_bounds = bounds_r

    n_frames = min(len(u_l.trajectory), len(u_r.trajectory))
    selected = list(range(0, n_frames, step))

    print(f"  rendering {len(selected)} frames...", flush=True)
    for i, fi in enumerate(selected):
        t_ps = fi * 10.0
        title_l = f"{label_left}    |    t = {t_ps:>4.0f} ps"
        title_r = f"{label_right}    |    t = {t_ps:>4.0f} ps"
        render_frame_single(u_l, fi, ax_l, title_l, show_legend=True)
        render_frame_single(u_r, fi, ax_r, title_r, show_legend=False)
        fig.suptitle("Same DNA, different temperature — C4' backbone",
                     color=ACCENT, fontsize=13, fontweight="bold", y=0.97)
        fig.tight_layout()
        fp = frames_dir / f"frame_{i:04d}.png"
        fig.savefig(fp, facecolor=BG_COLOR, dpi=110)

    plt.close(fig)

    # GIF
    print("  encoding GIF...", flush=True)
    frames_pil = [Image.open(p) for p in sorted(frames_dir.glob("frame_*.png"))]
    gif_path = OUT / f"{out_stem}.gif"
    frames_pil[0].save(
        gif_path, save_all=True, append_images=frames_pil[1:],
        optimize=True, duration=int(1000 / fps), loop=0,
    )
    print(f"  wrote {gif_path}  ({gif_path.stat().st_size // 1024} KB)")

    # MP4
    print("  encoding MP4...", flush=True)
    mp4_path = OUT / f"{out_stem}.mp4"
    cmd = [
        "ffmpeg", "-y", "-loglevel", "error",
        "-framerate", str(fps),
        "-i", str(frames_dir / "frame_%04d.png"),
        "-vf", "scale=trunc(iw/2)*2:trunc(ih/2)*2",
        "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "23",
        str(mp4_path),
    ]
    subprocess.run(cmd, check=True)
    print(f"  wrote {mp4_path}  ({mp4_path.stat().st_size // 1024} KB)")

    shutil.rmtree(frames_dir)


def main() -> int:
    # 1) Single canonical trajectory at T=300 K, pH=7.0, [NaCl]=100 mM
    render_single_animation(
        "T300_pH_7_0_Na100mM",
        "T = 300 K | pH 7.0 | [NaCl] = 100 mM",
        out_stem="trajectory_T300_pH7_Na100",
        fps=12, step=2,
    )

    # 2) Side-by-side T=290 vs T=330 at same (pH, NaCl)
    render_side_by_side(
        "T290_pH_7_0_Na100mM", "T = 290 K | pH 7.0 | [NaCl] = 100 mM",
        "T330_pH_7_0_Na100mM", "T = 330 K | pH 7.0 | [NaCl] = 100 mM",
        out_stem="trajectory_T290_vs_T330_side_by_side",
        fps=12, step=2,
    )

    print("\nDone. Outputs in", OUT)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
