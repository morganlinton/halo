"""Export two comparisons as runnable Python and a small offline walkthrough."""

import argparse
import json
from pathlib import Path

from . import demo, feedback, score, tasks
from .verify import ROOT


def build(out):
    out.mkdir(parents=True, exist_ok=False)
    for name, installed, runtime in [
        ("repairs", False, False),
        ("installations", True, False),
        ("feedback", False, True),
    ]:
        (out / (name + ".html")).write_text(demo.render(ROOT, installed, runtime))
    (out / "prediction.html").write_text(demo.render(ROOT, False, predict=True))
    (out / "FINDINGS.md").write_text(ROOT.with_name("FINDINGS.md").read_text())
    panels = []
    for title, folder, factory, key, names in [
        ("A repair that worked", ROOT, tasks.sessions, "branch-0-1", ["ordinary-41", "recovery-41"]),
        ("A mistake it could see", ROOT / "feedback", feedback.sessions, "ticket-0-0", ["recovery-41", "feedback-41"]),
    ]:
        runs = []
        for name in names:
            s = score.replay(folder / (name + ".jsonl"), factory)[0][key]
            dest = out / key / name
            dest.mkdir(parents=True)
            for file, source in s.files().items():
                (dest / file).write_text(source)
            cases = [s.rules["clean"].visible[0], *[s.spec.sample(n) for n in range(1, 5)]]
            cases = list(dict.fromkeys(cases))
            values = [{"input": x, "expected": s.spec.expected(x, s.twice), "actual": s.outputs(x)} for x in cases]
            (dest / "examples.json").write_text(json.dumps(values, indent=2) + "\n")
            runs.append(
                {
                    "name": name,
                    "history": s.history,
                    "verified": s.score()["verified"],
                    "values": values,
                    "files": s.files(),
                }
            )
        panels.append({"title": title, "key": key, "runs": runs})
    template = Path(__file__).with_name("showcase.template").read_text()
    (out / "index.html").write_text(template.replace("/*PANELS*/", json.dumps(panels).replace("<", "\\u003c")))
    (out / "README.md").write_text("""# After the tests pass

Open index.html in a browser. Each folder contains the actual final Python reconstructed from one recorded run. Python 3.9 or newer works without extra packages. From this folder try these commands.

```sh
python3 branch-0-1/ordinary-41/cli.py origin/main
python3 branch-0-1/recovery-41/cli.py origin/main
python3 branch-0-1/ordinary-41/cli.py origin/origin/main
python3 branch-0-1/recovery-41/cli.py origin/origin/main
python3 ticket-0-0/feedback-41/cli.py bug/bug/patch
```

The first two should print main. The next two should also print main, but the ordinary model leaves one prefix. The last should print patch. Compare each result with examples.json. These selected cases illustrate the behavior. The full replays include failures and all seeds.
""")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("out", type=Path)
    build(parser.parse_args().out)
