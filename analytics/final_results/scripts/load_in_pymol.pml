# PyMOL trajectory loader for the 36-condition matrix.
#
# Usage from terminal (with conda env activated):
#   conda activate pymol
#   pymol -r /Users/vahagnmargaryan/gromacs/thesis/analytics/final_results/scripts/load_in_pymol.pml
#
# Or from within PyMOL:
#   cd /Users/vahagnmargaryan/gromacs/thesis
#   @ analytics/final_results/scripts/load_in_pymol.pml
#   load_traj T300_pH_7_0_Na100mM
#
# Helper commands defined below:
#   list_runs                    — print all 36 condition folders.
#   load_traj <folder_name>      — load md.gro + md.xtc and apply
#                                  G-tetrad/loop colouring + dark background.
#   compare T1 T2 ...            — load multiple trajectories into one scene
#                                  (overlay aligned to first).

python

import os, glob

THESIS_ROOT = "/Users/vahagnmargaryan/gromacs/thesis"
RUNS_DIR    = os.path.join(THESIS_ROOT, "runs", "36_simulation_results")

# Colour palette matching the thesis figures
G_RGB  = [0.18, 0.80, 0.44]   # green   (G-tetrad)
T_RGB  = [0.99, 0.68, 0.38]   # orange  (TTA loop T)
A_RGB  = [0.66, 0.66, 0.85]   # purple  (A1 / loop A)
NA_RGB = [0.14, 0.80, 0.90]   # teal    (Na+ near DNA)


def list_runs():
    """Print all 36 condition folders."""
    folders = sorted(os.listdir(RUNS_DIR))
    folders = [f for f in folders if f.startswith("T") and "_pH_" in f]
    cmd.feedback("push")
    cmd.feedback("disable", "all", "everything")
    for f in folders:
        print("  " + f)
    cmd.feedback("pop")


def load_traj(name, n_load=50):
    """Load md.gro + md.xtc from <name> and apply standard colouring.

    n_load: max frames to load (None or 0 = all 101).
    """
    d = os.path.join(RUNS_DIR, name)
    gro = os.path.join(d, "md.gro")
    xtc = os.path.join(d, "md.xtc")
    if not (os.path.exists(gro) and os.path.exists(xtc)):
        print("Files not found in", d)
        return

    obj = name
    cmd.delete("all")
    cmd.load(gro, obj)
    # Load all frames of the XTC
    cmd.load_traj(xtc, obj, state=1, stop=int(n_load) if n_load else -1)

    # Hide default
    cmd.hide("everything", obj)

    # G-tetrad guanines (12)
    sel_g = f"{obj} and resn DG"
    cmd.show("sticks", sel_g)
    cmd.set_color("g_color", G_RGB)
    cmd.color("g_color", sel_g)

    # TTA loop thymines
    sel_t = f"{obj} and resn DT"
    cmd.show("sticks", sel_t)
    cmd.set_color("t_color", T_RGB)
    cmd.color("t_color", sel_t)

    # Adenines (A1 + loop)
    sel_a = f"{obj} and resn DA"
    cmd.show("sticks", sel_a)
    cmd.set_color("a_color", A_RGB)
    cmd.color("a_color", sel_a)

    # Na+ ions within 6 Å of DNA (mostly channel ions)
    sel_na = f"({obj} and resn NA) within 6 of ({obj} and resn DG+DT+DA)"
    cmd.show("spheres", sel_na)
    cmd.set_color("na_color", NA_RGB)
    cmd.color("na_color", sel_na)
    cmd.set("sphere_scale", 0.45, sel_na)

    # Cosmetic
    cmd.bg_color("black")
    cmd.set("ray_shadows", 0)
    cmd.set("depth_cue", 0)
    cmd.set("specular", 0.2)
    cmd.set("stick_radius", 0.22)
    cmd.orient(obj)
    cmd.zoom(obj, buffer=2.0)

    print(f"Loaded {name}  |  frames: {cmd.count_states(obj)}")
    print("Tip: press the 'play' button at the bottom right to animate.")


def compare(*names):
    """Load multiple trajectories side-by-side, aligned to the first one."""
    cmd.delete("all")
    base = None
    for i, name in enumerate(names):
        d = os.path.join(RUNS_DIR, name)
        gro = os.path.join(d, "md.gro")
        xtc = os.path.join(d, "md.xtc")
        if not (os.path.exists(gro) and os.path.exists(xtc)):
            print("skip (missing):", name); continue
        obj = name
        cmd.load(gro, obj)
        cmd.load_traj(xtc, obj, state=1, stop=50)
        cmd.hide("everything", obj)
        sel_g = f"{obj} and resn DG"
        sel_t = f"{obj} and resn DT"
        sel_a = f"{obj} and resn DA"
        cmd.show("cartoon", obj)
        cmd.color("green",  sel_g)
        cmd.color("orange", sel_t)
        cmd.color("purple", sel_a)
        if base is None:
            base = obj
        else:
            cmd.align(obj, base)
    cmd.bg_color("black")
    cmd.set("depth_cue", 0)
    cmd.orient()


cmd.extend("list_runs", list_runs)
cmd.extend("load_traj", load_traj)
cmd.extend("compare",   compare)


print("="*60)
print("36-condition MD trajectory loader ready.")
print("Commands:")
print("  list_runs                          — print all 36 conditions")
print("  load_traj T300_pH_7_0_Na100mM       — canonical run")
print("  load_traj T330_pH_7_0_Na100mM       — hot run")
print("  compare T290_pH_7_0_Na100mM T330_pH_7_0_Na100mM")
print("="*60)
python end
