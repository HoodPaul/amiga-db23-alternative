"""Rebuild the Amiga DB23 Alternative printable parts and run the geometry checks."""

import os
from pathlib import Path
import subprocess
import sys


SOURCE = Path(__file__).resolve().parent
BUILD = SOURCE.parent / "build"
BRACKET = "DB23-D1.7"
PRESS = "DB23-D1.7-Jig-J0.1"


def run(script, *args):
    print(f"Building with {script}", flush=True)
    # The CAD scripts use assertions to check clearances and mesh integrity.
    env = os.environ.copy()
    env.pop("PYTHONOPTIMIZE", None)
    subprocess.run(
        [sys.executable, "-B", str(SOURCE / script), *args],
        cwd=BUILD, env=env, check=True,
    )


def main():
    BUILD.mkdir(exist_ok=True)
    run("direct.py", BRACKET)
    run("verify.py", BRACKET)
    run("trial.py", BRACKET)
    run("motion.py", BRACKET)
    run("press.py")
    run("check_press.py", BRACKET)
    run("plate.py")
    print(f"Bracket and gauges: {BUILD / BRACKET}")
    print(f"Forming tools and trial plate: {BUILD / PRESS}")


if __name__ == "__main__":
    main()
