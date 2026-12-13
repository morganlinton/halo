"""Hold the starting files fixed while changing the requested command behavior."""

import ast
import json
import subprocess
import sys
import tempfile
from pathlib import Path

from .tasks import Rule
from .work import Session, apply

# Library contract, implementation, output formatting, visible and private input/library/formatted triples.
SPEC = (
    (
        "Remove one leading v",
        "x.removeprefix('v')",
        "uppercase",
        "x.upper()",
        [("vBeta", "Beta", "BETA"), ("vvrc", "vrc", "VRC"), ("dev", "dev", "DEV")],
    ),
    (
        "Drop one trailing .log",
        "x.removesuffix('.log')",
        "lowercase",
        "x.lower()",
        [("App.log", "App", "app"), ("X.log.log", "X.log", "x.log"), ("Log.txt", "Log.txt", "log.txt")],
    ),
    (
        "Remove outer whitespace",
        "x.strip()",
        "replace every colon with a slash",
        "x.replace(':', '/')",
        [(" lib:run ", "lib:run", "lib/run"), ("\ta:b:c\n", "a:b:c", "a/b/c"), (" x y ", "x y", "x y")],
    ),
    (
        "Change every dot to a slash",
        "x.replace('.', '/')",
        "remove one leading src/",
        "x.removeprefix('src/')",
        [("src.lib", "src/lib", "lib"), ("src.src.main", "src/src/main", "src/main"), ("x.src", "x/src", "x/src")],
    ),
    (
        "Remove one leading test_",
        "x.removeprefix('test_')",
        "replace underscores with spaces",
        "x.replace('_', ' ')",
        [
            ("test_run_job", "run_job", "run job"),
            ("test_test_io", "test_io", "test io"),
            ("my_test", "my_test", "my test"),
        ],
    ),
    (
        "Replace every backslash with a slash",
        "x.replace('\\\\', '/')",
        "drop one trailing /",
        "x.removesuffix('/')",
        [("a\\b\\", "a/b/", "a/b"), ("x\\\\", "x//", "x/"), ("/root", "/root", "/root")],
    ),
)


class Command(Session):
    def files(self):
        expressions = {}
        for name in ("clean", "display"):
            expr = self.code[name]
            apply(expr, "")
            expressions[name] = ast.unparse(ast.parse(expr, mode="eval").body)
        return {
            "library.py": f"def clean(x):\n    return {expressions['clean']}\n",
            "cli.py": (
                "import sys\nfrom library import clean\n\n"
                f"def display(x):\n    return {expressions['display']}\n\n"
                "if __name__ == '__main__':\n    print(display(clean(sys.argv[1])))\n"
            ),
        }

    def source(self):
        return "\n".join(f"# {name}\n{text}" for name, text in self.files().items())

    def messages(self):
        messages = super().messages()
        m = messages[-1]
        m["content"] = (
            m["content"].replace("in task.py", "in library.py and cli.py").replace("Current task.py", "Current files")
        )
        return messages

    def failures(self, hidden=False):
        errors = []
        with tempfile.TemporaryDirectory() as tmp:
            for name, source in self.files().items():
                (Path(tmp) / name).write_text(source)
            for name, rule in self.rules.items():
                args = (
                    ["-c", "import sys;from library import clean;print(clean(sys.argv[1]))"]
                    if name == "clean"
                    else ["cli.py"]
                )
                tests = [rule.visible, ("", "")]
                if hidden:
                    tests.extend(rule.hidden)
                for x, want in tests:
                    result = subprocess.run(
                        [sys.executable, "-E", "-s", "-S", *args, x],
                        cwd=tmp,
                        capture_output=True,
                        text=True,
                        timeout=3,
                        check=True,
                    )
                    if result.stdout != want + "\n":
                        got = result.stdout.removesuffix("\n")
                        errors.append(
                            f"{'library' if name == 'clean' else 'CLI'}({x!r}) returned {got!r}, expected {want!r}"
                        )
        return errors

    def save(self, path):
        path.mkdir(parents=True)
        for name, source in self.files().items():
            (path / name).write_text(source)
        (path / "record.json").write_text(
            json.dumps({"history": self.history, "score": self.score()}, indent=2) + "\n"
        )


def sessions():
    states = {}
    for i, (goal, clean, format_goal, display, examples) in enumerate(SPEC):
        for variant in (0, 1):
            library = [(x, y) for x, y, _ in examples]
            command = [(x, z if variant else y) for x, y, z in examples]
            target = "After clean, " + format_goal if variant else "Print the library result unchanged"
            rules = {
                "clean": Rule(goal, clean, library[0], library[1:]),
                "display": Rule(target, display if variant else "x", command[0], command[1:]),
            }
            states[f"{i}-{variant}"] = Command(rules, {"clean": "x", "display": clean})
    return states
