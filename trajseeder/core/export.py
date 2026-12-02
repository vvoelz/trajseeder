
import shutil
import textwrap
from pathlib import Path
from datetime import date

from trajseeder.core.jobs import get_job_status


def export_FAH(project_path: Path):

    export_dir = project_path / f"{project_path.name}_export"
    if export_dir.is_dir():
        raise RuntimeError("Export directory already exists! Please remove it if you'd like to re-export.")
    
    export_dir.mkdir()
    
    jobs_path = project_path / "jobs"

    print(f"Writing README.md", flush=True)
    write_readmemd(export_dir)

    print(f"Writing project.xml", flush=True)
    write_projectxml(export_dir)

    print(f"Writing core.xml", flush=True)
    write_corexml(export_dir)

    print(f"Writing integrator.xml", flush=True)
    write_integratorxml(export_dir)

    print(f"Writing RUN directories.", flush=True)
    jobs_path = project_path / "jobs"
    for job in jobs_path.iterdir():

        if(get_job_status(job) != "COMPLETE"):
            continue

        num = job.name.lstrip("0")
        if num == "": num = "0"

        run_dir = export_dir / f"RUN{num}"
        run_dir.mkdir()

        shutil.copy((job / "system.xml"), run_dir)
        shutil.copy((job / "state.xml"), run_dir)
        shutil.copy((job / "topology.pdb"), run_dir)

    print(f"Export directory completed.", flush=True)
    print(f"Please review ALL top level files, to ensure default values work for you.", flush=True)
    print(f"You must fill in <check id=\"XXXXXXX\"> in project.xml manually.)", flush=True)


# ---------------------------------------------------------------------
# Helper functions
# ---------------------------------------------------------------------

def write_readmemd(export_dir: Path):

    readme_dir = export_dir / "README.md"
    project_dir = export_dir.parent
    jobs_dir = project_dir / "jobs"
    
    content = textwrap.dedent("""\
        Generated with trajseeder on __TODAY__
        Source: __SOURCE__
        Target: __TARGET__
        Atom Count: __ATOMCOUNT__
        Per work unit: __PERWORK__

        RUN     Atoms   Box (nm)   Structure File
        -----------------------------------------------------------------
        """)

    rows = []
    num_atoms = -1

    for i, job in enumerate(jobs_dir.iterdir()):

        # Catch failed/incomplete jobs
        if(get_job_status(job) != "COMPLETE"):
            rows.append(
                f"RUN{i:<4}  <INCOMPLETE JOB EXCLUDED FROM EXPORT>"
            )
            continue

        top = job / "topology.pdb"
        num_atoms = 0
        with open(top) as f:
            for line in f:
                if line.startswith(("ATOM", "HETATM")):
                    num_atoms += 1
                elif line.startswith("CRYST1"):
                    a, b, c = (float(line[i:i+9]) for i in (6, 15, 24))

        if not (a == b == c):
            print(f"{a}  {b}  {c}", flush=True)

        rows.append(
            f"RUN{i:<4}  {num_atoms:<7} {a:<10.3f} RUN{i}/system.xml"
        )
    
    content = content + "\n".join(rows) + "\n"

    content = content.replace("__TODAY__", date.today().isoformat())
    content = content.replace("__SOURCE__", str(project_dir.resolve()))
    content = content.replace("__TARGET__", "openmm-core 0x28 (OpenMM 8.3.1); built with OpenMM 8.3.1")
    content = content.replace("__ATOMCOUNT__", f"{num_atoms}")
    content = content.replace("__PERWORK__", "2500000 steps x 2.0 fs = 5 ns; plain MD, no bias")

    readme_dir.write_text(content, encoding="utf-8")

    return


def write_projectxml(export_dir: Path):

    projectxml_dir = export_dir / "project.xml"
    jobs_dir = export_dir.parent / "jobs"

    top = None
    for job in jobs_dir.iterdir():
        if(get_job_status(job) == "COMPLETE"):
            top = job / "topology.pdb"

    if top == None:
        raise RuntimeError("You have no completed jobs!")

    top = job / "topology.pdb"
    num_atoms = 0
    with open(top) as f:
        for line in f:
            if line.startswith(("ATOM", "HETATM")):
                num_atoms += 1

    job_count = 0
    for job in jobs_dir.iterdir():
        if(get_job_status(job) == "COMPLETE"):
            job_count+=1

    xml_text= textwrap.dedent("""\
    <project type="0x28" id="XXXXXXX">
        <gpu/>
        <min-core-version v="8.3.1"/>
        <contact v="vvoelz@temple.edu"/>

        <runs v="__STRUCTS__"/>
        <clones v="100"/>
        <gens v="2000"/>
        <atoms v="__ATOMS__"/>

        <timeout v="1.5"/>
        <deadline v="2"/>
        <stats_credit v="__STATS__"/>
        <job-priority v="-gen clone run"/>

        <send>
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

    xml_text = xml_text.replace("__STRUCTS__", str(job_count))
    xml_text = xml_text.replace("__ATOMS__", str(num_atoms))
    xml_text = xml_text.replace("__STATS__", str(int(((0.112*num_atoms)-3235)*5))) # good heuristic for (stat credit / ns) * 5 ns
    
    with open(projectxml_dir, "w", encoding="utf-8") as f:
        f.write(xml_text)

    return


def write_corexml(export_dir: Path):

    core_dir = export_dir / "core.xml"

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


def write_integratorxml(export_dir: Path):

    integrator_dir = export_dir / "integrator.xml"

    xml_text= textwrap.dedent("""\
    <?xml version="1.0"?>
    <Integrator constraintTolerance="1e-06" friction="1" integrationForceGroups="-1" randomSeed="0" stepSize=".002" temperature="300" type="LangevinMiddleIntegrator" version="1"/>
    """)

    with open(integrator_dir, "w", encoding="utf-8") as f:
        f.write(xml_text)

    return