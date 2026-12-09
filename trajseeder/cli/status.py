import typer
from pathlib import Path
from typing import Annotated
from trajseeder.core.jobs import log_all_jobs_status, confirm_calibrated, log_all_jobs_verbose, which_jobs

def status(
    project_dir: Annotated[
        str,
        typer.Argument(help="Project directory name"),
    ],
    verbose: Annotated[
        bool,
        typer.Option("--verbose", help="Report the status of every individual job in detail. Use status flags to limit reporting."),
    ] = False,
    pending: Annotated[
        bool,
        typer.Option("--pending", help="Report the ids of pending jobs."),
    ] = False,
    running: Annotated[
        bool,
        typer.Option("--running", help="Report the ids of running jobs."),
    ] = False,
    complete: Annotated[
        bool,
        typer.Option("--complete", help="Report the ids of complete jobs."),
    ] = False,
    failed: Annotated[
        bool,
        typer.Option("--failed", help="Report the ids of failed jobs."),
    ] = False,
):
    """ Report the current status of all jobs in a project. """

    project_path = Path(project_dir).expanduser().resolve()
    confirm_calibrated(project_path)

    if verbose:
        log_all_jobs_verbose(project_path, pending, running, complete, failed)
    else:
        if pending:
            which_jobs(project_path, "PENDING")
        if running:
            which_jobs(project_path, "RUNNING")
        if complete:
            which_jobs(project_path, "COMPLETE")
        if failed:
            which_jobs(project_path, "FAILED")
        if not (pending or running or complete or failed):
            log_all_jobs_status(project_path)
        