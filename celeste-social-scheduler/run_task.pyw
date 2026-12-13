"""Launcher for the Windows scheduled task.

The task fires every few minutes, so anything with a console attached would
flash a window at the user hundreds of times a day. Running this file with
pythonw.exe gives the runner no console at all; it already writes everything
it does to state/runner.log, so nothing is lost by having no stdout.

The .pyw extension matters: it is what tells Windows this is a windowless
script. Keep it.

Paths inside the project are derived from the package location rather than
the working directory, so the task does not need to set one -- it only needs
the project root on sys.path, which is what this file arranges.
"""
import pathlib
import runpy
import sys

ROOT = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))

if __name__ == "__main__":
    runpy.run_module("scheduler.runner", run_name="__main__")
