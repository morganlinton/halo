"""Only CHECK supplies expected values. TRY shows the program's actual behavior."""

import ast

from ..command import Command
from ..work import LIMIT, apply


def argument(action):
    if not action.startswith("TRY ") or len(action) > 100:
        return None
    try:
        value = ast.literal_eval(action[4:])
    except (SyntaxError, ValueError, TypeError):
        return None
    return value if isinstance(value, str) and len(value) <= 48 and value.isascii() and "\x00" not in value else None


class Repair(Command):
    def outputs(self, x):
        y = apply(self.code["clean"], x)
        return y, apply(self.code["display"], y)

    def failures(self, hidden=False):
        errors = []
        tests = [self.rules["clean"].visible[0], ""]
        if hidden:
            tests.extend(self.spec.private())
        for x in tests:
            for label, got, want in zip(
                ("library", "CLI"), self.outputs(x), self.spec.expected(x, self.twice), strict=True
            ):
                if got != want:
                    errors.append(f"{label}({x!r}) returned {got!r}, expected {want!r}")
        return errors

    def messages(self):
        if getattr(self, "blind", False):
            import copy  # noqa: PLC0415

            view = copy.copy(self)
            view.blind = False
            view.history = [(a, "Outputs withheld" if argument(a) is not None else b) for a, b in self.history]
            return view.messages()
        messages = super().messages()
        text = messages[-1]["content"].replace("CHECK\nDONE", "CHECK\nTRY 'input'\nDONE")
        text = text.replace(
            "Request\n",
            f"CHECK covers only {self.rules['clean'].visible[0]!r} and empty input. A pass can hide a bug. Before finishing, use TRY with a repeated marker that distinguishes one pass from two. Inspect both outputs, fix any mismatch, then CHECK the final edit. TRY takes a quoted Python string and gives actual outputs only.\nRequest\n",
        )
        probes = [a + " -> " + b for a, b in self.history if argument(a) is not None]
        messages[-1]["content"] = (
            text + "\nLast TRY in this task (may precede edits): " + (probes[-1] if probes else "none")
        )
        return messages

    def step(self, action):
        if not action.startswith("TRY"):
            super().step(action)
            return
        if self.done or len(self.history) >= LIMIT:
            raise ValueError("Episode ended")
        x = argument(action)
        if x is None:
            result = "Invalid action"
        else:
            y, z = self.outputs(x)
            result = f"library={y!r}, CLI={z!r}"
        self.history.append((action, result))
