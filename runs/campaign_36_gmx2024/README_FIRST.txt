Campaign 36 — inputs for GROMACS 2024.x
========================================
em.tpr files were rebuilt with GROMACS 2024.5 so mdrun 2024 on the server
should accept them without manual grompp.

Cluster installs GROMACS under /home/soft/gromacs2024 (see server_site_paths.sh).
Use slurm_campaign_36_example.sh + run_all_md_pipeline_36_slurm.sh for that layout.

If unzip created a nested campaign_36_gmx2024/campaign_36_gmx2024/, see EXTRACT.txt.

Read BUILD_INFO.txt, then INSTRUCTIONS_FOR_PROFESSOR.md (folder name: campaign_36_gmx2024).
