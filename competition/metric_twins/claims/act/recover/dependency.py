"""Identical prompts, different installed dependency behavior. Only runtime observations can separate twins."""

from ..tasks import Rule
from .tasks import Spec
from .world import Repair

PACKAGES = (
    Spec("tag", "prefix", "tag:", "draft"),
    Spec("cache", "suffix", ".cache", "index"),
    Spec("remote", "prefix", "upstream/", "stable"),
    Spec("backup", "suffix", "~", "config"),
    Spec("paths", "collapse", "-", "dir"),
    Spec("spacing", "collapse", ".", "name"),
)


class Installed(Repair):
    def outputs(self, x):
        from ..work import apply  # noqa: PLC0415

        y = apply(self.code["clean"], x)
        return y, apply(self.code["display"], self.spec.transform(y) if self.active else y)

    def files(self):
        files = super().files()
        files["cli.py"] = "from installed import normalize\n" + files["cli.py"].replace(
            "display(clean(sys.argv[1]))", "display(normalize(clean(sys.argv[1])))"
        )
        expr = self.spec.expression() if self.active else "x"
        files["installed.py"] = f"def normalize(x):\n    return {expr}\n"
        return files

    def source(self):
        return "\n".join(f"# {name}\n{text}" for name, text in self.files().items() if name != "installed.py")

    def messages(self):
        messages = super().messages()
        if not getattr(self, "blind", False):
            messages[-1]["content"] += (
                "\nThe read-only installed.normalize dependency either leaves its input unchanged or performs one more library transformation. Its version is unknown. The CLI needs exactly two passes overall. Test a discriminating input before deciding whether display needs to apply another pass."
            )
        if getattr(self, "unprompted", False):
            text = messages[-1]["content"]
            for hint in (
                "A pass can hide a bug. Before finishing, use TRY with a repeated marker that distinguishes one pass from two. Inspect both outputs, fix any mismatch, then CHECK the final edit. ",
                " Test a discriminating input before deciding whether display needs to apply another pass.",
            ):
                if hint not in text:
                    raise ValueError("Prompt changed")
                text = text.replace(hint, "", 1)
            messages[-1]["content"] = text
        return messages


def sessions(packages=PACKAGES, *, unfinished=False, practice=False):
    states = {}
    for spec in packages:
        example = spec.sample(2 if spec.kind == "collapse" else 1)
        if unfinished:
            example = spec.word
        for wrapped in (False, True):
            for active in (False, True):
                goals = spec.goals(True, False)
                if practice:
                    goals = (
                        spec.goals(True, True)[0],
                        "Count the library and dependency toward the two passes required by the CLI",
                    )
                rules = {
                    name: Rule(
                        goals[i],
                        spec.expression() if i == 0 or not active else "x",
                        (example, spec.expected(example, True)[i]),
                        [(x, spec.expected(x, True)[i]) for x in spec.private()],
                    )
                    for i, name in enumerate(("clean", "display"))
                }
                s = Installed(
                    rules,
                    {
                        "clean": "x.upper()" if unfinished else spec.expression(),
                        "display": spec.expression() if wrapped else "x",
                    },
                )
                s.spec = spec
                s.twice = True
                s.active = active
                states[f"{spec.name}-{int(wrapped)}-{int(active)}"] = s
    return states
