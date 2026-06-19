#!/bin/bash

#SBATCH --job-name=RNA-DOP_umbrella
#SBATCH --partition=compute
#SBATCH --ntasks=320
#SBATCH --array=0-17
#SBATCH --cpus-per-task=1
#SBATCH --time=144:00:00
#SBATCH --output=RNA-%$SLURM_ARRAY_TASK_ID-1000ns.%j.out # Stdout (%j expands to jobId)
#SBATCH --error=RNA-%$SLURM_ARRAY_TASK_ID-1000ns.%j.err # Stderr (%j expands to jobId)

export LD_LIBRARY_PATH=/home/soft/gromacs2024/libs:$LD_LIBRARY_PATH
export PATH=/home/soft/gromacs2024/gromacs/bin:$PATH
export PATH="/soft/libraries/openmpi/3.1.6/bin":$PATH


TASK_ID=$SLURM_ARRAY_TASK_ID
NVT_TPR="nvt_uf${TASK_ID}.tpr"
NPT_TPR="npt_uf${TASK_ID}.tpr"
OUTPUT_PREFIX="umbrella_${TASK_ID}"

echo "Starting simulation #${TASK_ID}"
echo "Running on node: $(hostname)"

mpirun -np $SLURM_NTASKS -prefix /soft/libraries/openmpi/3.1.6/ /home/soft/gromacs2024/gromacs/bin/gmx_mpi_d grompp -f rvz_nvt.mdp -c win/sep1/conf${TASK_ID}.gro -r win/sep1/conf${TASK_ID}.gro -p system.top -n index.ndx -o win/sep1/frames/${NVT_TPR} -maxwarn 5

echo "created NVT TPR for #${TASK_ID}"

mpirun -np $SLURM_NTASKS -prefix /soft/libraries/openmpi/3.1.6/ /home/soft/gromacs2024/gromacs/bin/gmx_mpi_d mdrun -deffnm win/sep1/frames/nvt_uf${TASK_ID}
# ntomp 1 -dlb auto -pin on

echo "finished NVT for #${TASK_ID}"


mpirun -np $SLURM_NTASKS -prefix /soft/libraries/openmpi/3.1.6/ /home/soft/gromacs2024/gromacs/bin/gmx_mpi_d grompp -f rvz_npt.mdp -c win/sep1/frames/nvt_uf${TASK_ID}.gro -r win/sep1/frames/nvt_uf${TASK_ID}.gro -p system.top -n index.ndx -o win/sep1/frames/${NPT_TPR} -maxwarn 5

echo "created NPT TPR for #${TASK_ID}"


mpirun -np $SLURM_NTASKS -prefix /soft/libraries/openmpi/3.1.6/ /home/soft/gromacs2024/gromacs/bin/gmx_mpi_d mdrun -deffnm win/sep1/frames/npt_uf${TASK_ID}

echo "finished NPT  for #${TASK_ID}"


mpirun -np $SLURM_NTASKS -prefix /soft/libraries/openmpi/3.1.6/ /home/soft/gromacs2024/gromacs/bin/gmx_mpi_d grompp -f rvz_umbrella.mdp -c win/sep1/frames/npt_uf${TASK_ID}.gro -r win/sep1/frames/npt_uf${TASK_ID}.gro -p system.top -n index.ndx -o win/sep1/frames/${OUTPUT_PREFIX}.tpr -maxwarn 5

echo "finished production TPR for #${TASK_ID}"


mpirun -np $SLURM_NTASKS -prefix /soft/libraries/openmpi/3.1.6/ /home/soft/gromacs2024/gromacs/bin/gmx_mpi_d mdrun -deffnm win/sep1/frames/${OUTPUT_PREFIX}

echo "production is finished for #${TASK_ID}"

