import subprocess
import sys
from pathlib import Path


def test_cpu_import_without_training_packages():
    subprocess.run(
        [sys.executable, "-S", "-E", "-c", "from competition.glimmer_repair.muse.prepare import render_training"],
        cwd=Path(__file__).resolve().parents[3],
        check=True,
    )
