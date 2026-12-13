"""Bundle the offline checker with only its local Python dependencies."""

import sys
import zipfile
from pathlib import Path

from . import check, design


def build(dest):
    here = Path(__file__).resolve().parent
    root = here.parents[4]
    base = root / "competition/glimmer_repair"
    files = [
        *(
            base / f
            for f in ("worker.py", "evaluate.py", "generate.py", "questions.py", "effort/decisions/context.py")
        ),
        *(here.parent / f for f in ("cell/field.py", "witness/scope_practice.py", "witness/scope_score.py")),
        *(here / f for f in ("check.py", "design.py", "fixtures.py")),
    ]
    with zipfile.ZipFile(dest, "w", zipfile.ZIP_DEFLATED) as z:
        z.write(root / "APACHE-2.0.txt", "LICENSE")
        for p in sorted(files):
            z.write(p, p.relative_to(root))
        z.write(here / "CHECK.md", "README.md")
        for name, index in [("rescue", 6), ("cost", 4)]:
            z.writestr(name + ".sql", design.query(check.TEST[2], design.QUESTIONS[index][1], "staged") + "\n")
        z.writestr("wrong.sql", "SELECT candidate, AVG(1.0*success) FROM observations GROUP BY candidate\n")


if __name__ == "__main__":
    build(Path(sys.argv[1]))
