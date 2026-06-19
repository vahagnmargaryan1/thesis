# VMD trajectory loader for the 36-condition matrix.
#
# Usage:
#   /Applications/VMD\ 1.9.4.app/Contents/MacOS/startup.command \
#       -e analytics/final_results/scripts/load_in_vmd.tcl \
#       -args <condition_dir>
#
# Or inside VMD:
#   File -> Load Visualization State... -> pick a saved .vmd file
#   OR in the TkCon (Extensions -> Tk Console):
#       cd /Users/vahagnmargaryan/gromacs/thesis
#       source analytics/final_results/scripts/load_in_vmd.tcl
#       load_traj T300_pH_7_0_Na100mM
#
# Helper procs:
#   load_traj <folder_name>        — loads md.gro + md.xtc + applies the
#                                     G-tetrad / loop colouring used in the
#                                     thesis figures.
#   list_runs                      — prints all 36 condition folders.

set THESIS_ROOT "/Users/vahagnmargaryan/gromacs/thesis"
set RUNS_DIR    "$THESIS_ROOT/runs/36_simulation_results"

proc list_runs {} {
    global RUNS_DIR
    foreach f [lsort [glob -tails -directory $RUNS_DIR T*]] {
        puts "  $f"
    }
}

proc load_traj {name} {
    global RUNS_DIR
    set d "$RUNS_DIR/$name"
    if {![file isdirectory $d]} {
        puts "Folder not found: $d"
        return
    }
    set gro "$d/md.gro"
    set xtc "$d/md.xtc"
    if {![file exists $gro] || ![file exists $xtc]} {
        puts "md.gro or md.xtc missing in $d"
        return
    }

    # Wipe existing molecules
    foreach m [molinfo list] { mol delete $m }

    # Load topology (.gro) then trajectory (.xtc)
    set mol [mol new $gro type gro waitfor all]
    mol addfile $xtc type xtc waitfor all $mol

    # Hide default Lines representation
    mol delrep 0 $mol

    # G-tetrad guanines (12) — coloured GREEN, NewCartoon
    mol addrep $mol
    mol modselect 0 $mol "resname DG and name C1' C2' C3' C4' C5' O3' O5' P N9 C8 N7 C5 C6 O6 N1 C2 N2 N3 C4"
    mol modstyle 0 $mol "Licorice 0.30 12.0 12.0"
    mol modcolor 0 $mol ColorID 7   ;# green

    # TTA loop thymines — ORANGE
    mol addrep $mol
    mol modselect 1 $mol "resname DT"
    mol modstyle 1 $mol "Licorice 0.30 12.0 12.0"
    mol modcolor 1 $mol ColorID 3   ;# orange

    # Adenines — PURPLE
    mol addrep $mol
    mol modselect 2 $mol "resname DA"
    mol modstyle 2 $mol "Licorice 0.30 12.0 12.0"
    mol modcolor 2 $mol ColorID 11  ;# purple

    # Na+ ions inside DNA — blue spheres (only ones within 6 Å of DNA)
    mol addrep $mol
    mol modselect 3 $mol "resname NA and within 6 of (resname DG DA DT)"
    mol modstyle 3 $mol "VDW 0.6 16.0"
    mol modcolor 3 $mol ColorID 0   ;# blue

    # Cosmetic
    display projection Orthographic
    color Display Background black
    display depthcue off
    axes location off

    puts "Loaded $name : $mol"
    puts "  Frames: [molinfo $mol get numframes]"
    puts "  Use Animate menu to play, or in TkCon:  animate forward"
}

# Print quick guide if loaded interactively without args
if {[info exists argv] && [llength $argv] >= 1} {
    load_traj [lindex $argv 0]
} else {
    puts "VMD loader ready. Try:"
    puts "  list_runs                       — list 36 conditions"
    puts "  load_traj T300_pH_7_0_Na100mM   — load canonical run"
    puts "  load_traj T330_pH_7_0_Na100mM   — load hot run"
}
