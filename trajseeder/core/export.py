
import shutil
import textwrap
from pathlib import Path
from datetime import date
from openmm.app import PDBFile

from trajseeder.trajseeder.core.jobs import get_job_status


def export_FAH(project_path: Path):

    export_dir = project_path / f"{project_path.name}_export"
    if export_dir.is_dir():
        raise RuntimeError("Export directory already exists! Please remove it if you'd like to re-export.")
    
    jobs_path = project_path / "jobs"

    write_readmemd(export_dir, jobs_path)

    write_projectxml(export_dir)

    write_corexml(export_dir)

    write_integratorxml(export_dir)

    jobs_path = project_path / "jobs"
    for job in jobs_path.iterdir():

        if(get_job_status(job) == "FAILED"):
            continue

        num = job.name.lstrip("0")
        if num == "": num = "0"

        run_dir = export_dir / f"RUN{num}"
        run_dir.mkdir()

        shutil.copy((job / "system.xml"), run_dir)
        shutil.copy((job / "state.xml"), run_dir)
        shutil.copy((job / "topology.pdb"), run_dir)

    print(f"Export directory completed.", flush=True)
    print(f"Please review ALL top level files, as many placeholders must be filled in manually.", flush=True)


# ---------------------------------------------------------------------
# Helper functions
# ---------------------------------------------------------------------

# XXX for values are used for things we cannot fill in automatically

# TODO: unfinished
def write_readmemd(export_dir: Path, jobs_path: Path):

    readme_dir = export_dir / "README.md"
    
    content = textwrap.dedent("""\
        Generated with trajseeder on __TODAY__
        Source: __SOURCE__
        Target: __TARGET__
        Atom Count: __ATOMCOUNT__
        Per work unit: __PERWORK__
        CLONE start: __CLONE__
        Guidance: __GUIDANCE__

        RUN     Atoms   Box (nm)   Source              Structure File
        -----------------------------------------------------------------
        """)

    rows = []
    num_atoms = -1
    for i, job in enumerate(jobs_path.iterdir()):

        # Catch failed jobs
        if(get_job_status(job) == "FAILED"):
            rows.append(
                f"RUN{i:<4}  <FAILED JOB EXCLUDED FROM EXPORT>"
            )
            continue

        pdb = PDBFile(job / "topology.pdb")
        num_atoms = pdb.topology.getNumAtoms()
        vectors = pdb.topology.getPeriodicBoxVectors()
        assert vectors[0] == vectors[1] == vectors[2]

        rows.append(
            # TODO: source: production_1ns   <- where do I find this, is it always 1 nanosecond?
            f"RUN{i:<4}  {num_atoms:<7} {vectors[0]:<10.3f} {"XXXXX":<19} {"RUN{i}/system.xml"}"
        )
    
    content = content + "\n".join(rows) + "\n"

    # TODO: FILL IN PLACE HOLDERS
    content.replace("__TODAY__", date.today().isoformat())
    #content.replace("__SOURCE__", "/home/xingyuc/voelzlab/git/spiro-CD40L/examples/cd40l/output/cd40l_surface20_paired_commonbox_100mMNaCl_20260923")
    #content.replace("__TARGET__", "openmm-core 0x28 (OpenMM 8.3.1); built with OpenMM 8.3.1 on CUDA (Precision=mixed)")
    content.replace("__ATOMCOUNT__", f"{num_atoms}")
    #content.replace("__PERWORK__", "2500000 steps x 2.0 fs = 5 ns; plain MD, no bias")
    #content.replace("__CLONE__", "every CLONE/RUN links the RUN's one shared state.xml, decorrelating via the Langevin integrator's own noise (openmm-core README pattern)")
    #content.replace("__GUIDANCE__", "build_topology/FAH_PROJECT.md")

    readme_dir.write_text(content, encoding="utf-8")

    return


# TODO: unfinished
def write_projectxml(export_dir: Path):

    project_dir = export_dir / "project.xml"

    # TODO: This is a placeholder! I don't know what to put here.

    xml_text= textwrap.dedent("""\
    <project type="0x28" id="15506"> <--  This number needs to be unique to the project
        <gpu/>
        <min-core-version v="8.3.1"/> <-- This is fine, just using same openmm version trajseeder requires
        <contact v="vvoelz@temple.edu"/> <-- Do we always want to nag DrV?

        <runs v="20"/>  <-- this is the number of structures
        <clones v="100"/> <-- ???
        <gens v="1000"/> <-- ???
        <atoms v="96809"/>.  <-- this is the number of atoms in the PDB system (trajseeder makes this the same -- yay!)

        <timeout v="1.5"/> <-- ???
        <deadline v="2"/> <-- ???
        <k-factor v="0.75"/> <-- ???
        <stats_credit v="42602"/>  <--  this is a dummy value that needs a good heuristic; ultimately this is determined through the Slack testers
        <job-priority v="-gen clone run"/> <-- ???

        <send> <-- ???<-- ???<-- ???<-- ???<-- ???<-- ??? For the rest
            $home/core.xml
            $home/integrator.xml
            $home/RUN$run/system.xml
            $home/RUN$run/state.xml
        </send>

        <create-command>
            ln -s -f $home/RUN$run/state.xml $jobdir/state.xml
        </create-command>

        <next-gen-command>
            mv -f $results/checkpointState.xml $jobdir/state.xml
        </next-gen-command>
    </project>
    """)

    with open(project_dir, "w", encoding="utf-8") as f:
        f.write(xml_text)

    return


# TODO: unfinished
def write_corexml(export_dir: Path):

    core_dir = export_dir / "core.xml"

    # TODO: This is a placeholder! I don't know what to put here.

    xml_text= textwrap.dedent("""\
    <config>
        <!-- 2500000 steps x 2 fs = 5 ns per work unit; a frame every 0.5 ns -->
        <numSteps>2500000</numSteps>
        <xtcFreq>250000</xtcFreq>
        <precision>mixed</precision>
        <xtcAtoms>solute</xtcAtoms>
        <energyTolerance>10000</energyTolerance>
    </config>
    """)

    with open(core_dir, "w", encoding="utf-8") as f:
        f.write(xml_text)

    return


# TODO: unfinished
def write_integratorxml(export_dir: Path):

    integrator_dir = export_dir / "integrator.xml"

    # TODO: None of this integrator information is actually saved in any of the files, ask VAV what to do
    # I guess it would exist in the user's prep script (likely but not guarenteed, and HARD to dig for.)
    # I could just make it so finished jobs serialize the integrator?

    xml_text= textwrap.dedent("""\
    <?xml version="1.0"?>
    <Integrator constraintTolerance="1e-06" friction="1" integrationForceGroups="-1" randomSeed="0" stepSize=".002" temperature="300" type="LangevinMiddleIntegrator" version="1"/>
    """)

    with open(integrator_dir, "w", encoding="utf-8") as f:
        f.write(xml_text)

    return