"""Bundle the comparison tool without any weights, credentials or experiment data."""

import sys
import zipfile
from pathlib import Path


def build(dest):
    here = Path(__file__).resolve().parent
    root = here.parents[5]
    project = root / "competition/glimmer_repair"
    with zipfile.ZipFile(dest, "w", zipfile.ZIP_DEFLATED) as z:
        z.write(root / "APACHE-2.0.txt", "LICENSE")
        for path in [
            *(project / n for n in ("evaluate.py", "worker.py", "generate.py", "questions.py")),
            here.parent / "language.py",
            here / "core.py",
            here / "compare.py",
            here / "test_core.py",
        ]:
            z.write(path, path.relative_to(root))
        text = (
            (here / "README.md")
            .read_text()
            .split("## Audit the archived passes")[0]
            .replace("[short SQL rules](../README.md)", "short SQL rules")
        )
        z.writestr("README.md", text)


if __name__ == "__main__":
    build(Path(sys.argv[1]))
