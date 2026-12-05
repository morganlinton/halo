"""Build an offline lesson from the training log and archived transfer replies."""

import json
import sys
from html import escape
from pathlib import Path

from .consistency import check
from .data import build
from .route import relaxed
from .score import parse, read
from .transfer import quiz

ROOT = Path(__file__).parent


def mistakes():
    replies = {r["id"]: relaxed(r) for r in read(ROOT / "transfer_results/trained.jsonl")}
    for task in quiz():
        values = parse(replies["direct/" + task["id"]])
        if task["label"] != "MISSED" or not values or values[-1] != "CAUGHT":
            continue
        code = task["messages"][0]["content"].split("\n\n", 1)[1]
        result = check(code.splitlines()[-1], *values)
        reason = "Check the predicted numbers" if result["consistent"] else "The verdict contradicts the numbers"
        yield f"""<details><summary>{escape(task["group"])} · {reason}</summary>
        <pre>{escape(code)}</pre><p>Glimmer predicted {values[0]} → {values[1]} and said CAUGHT.
        Python produced {task["old"]} → {task["new"]}. Both versions pass, so the answer is MISSED.</p></details>"""


def page():
    example = build(True)[0]
    code = example["messages"][0]["content"].split("\n\n", 1)[1]
    logs = json.loads((ROOT / "results/trainer_state.json").read_text())["log_history"]
    bars = "".join(
        f'<li><span>Step {r["step"]}</span><meter min="0" max="2" value="{r["loss"]}"></meter>'
        f"<strong>{r['loss']:.4f}</strong></li>"
        for r in logs
        if "loss" in r
    )
    return f"""<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>How Halo trains Glimmer</title><style>
body{{background:#faf8f2;color:#152c36;font:18px/1.55 system-ui;margin:auto;max-width:43rem;padding:5vw}}
h1,h2{{line-height:1.13}}h1{{font-size:clamp(2rem,6vw,3.6rem)}}h2{{margin-top:2em}}
small,strong{{color:#086559}}pre{{white-space:pre-wrap;background:#12313d;color:white;padding:1em;border-radius:8px}}
summary{{cursor:pointer;font-weight:600;padding:.65em 0}}details{{border-top:1px solid #bbc9c5}}
li{{display:grid;grid-template-columns:5em 1fr 5em;align-items:center}}meter{{width:95%}}ol{{padding:0}}
</style><main><small>MORGAN LINTON &nbsp; / &nbsp; HALO COMPETITION</small>
<h1>How Halo trains Glimmer</h1>
<p>Imagine a coding agent says its new test catches the old bug. A passing test today only tells us half the story.
Would that same test have failed yesterday?</p>
<h2>1. Give Glimmer a worked example</h2>
<p>Here is one of our 270 practice problems. Try substituting −8 for x in both versions.</p>
<pre>{escape(code)}</pre>
<details><summary>Reveal the answer Halo used</summary>
<pre>{example["old"]} {example["new"]} {example["label"]}</pre>
<p>Both −1 and 0 satisfy the test. The output changed, but the test would have let the old bug through.
Our Python program ran both versions to make the answer key.</p></details>
<h2>2. Adjust a small part of the model</h2>
<p>Halo shows Glimmer the problem and the correct answer a piece at a time. At each position it measures how
much probability Glimmer gave the next correct piece. Low probability means a larger penalty, called loss.
Only the answer contributes to the training score in this run.</p>
<p>Halo works backward to estimate which changes would lower that loss. We keep Glimmer’s original numbers
fixed. A small set of extra weights called a LoRA adapter learns the adjustments. After every 18 problems
the optimizer updates those weights. One trip through the practice set gives us 15 updates.</p>
<details><summary>See the actual training loss at all 15 updates</summary><ol>{bars}</ol>
<p>Each step sees different examples. A smaller number means the expected text was easier to predict on that batch.
This chart cannot tell us the score on new problems.</p></details>
<h2>3. Attach the adapter and hide the answers</h2>
<p>At quiz time the adapter changes Glimmer’s predictions. Learning has stopped. We compare its answers
with Python afterward. Removing the adapter gives us the original model again.</p>
<p>On 48 new problems, short answers improved from <strong>20 to 27 fully correct</strong>.
Both versions wrongly approved 7 of the 24 weak tests. Giving original Glimmer room to reason worked best.
It got 46 fully right, ran out of room twice and falsely approved none.</p>
<h2>Where the seven false approvals went wrong</h2>
<p>Four contradict Glimmer’s own numbers. In the other three, the numbers themselves need checking.
Open any case to compare the answer with execution.</p>
{"".join(mistakes())}
<p>We designed this extra check after seeing the mistakes. Sending uncertain cases to the longer original
answer in a replay left three false approvals. That idea still needs a fresh test. These small Python
examples only measure whether a specific test catches an earlier bug. They cannot establish that an entire task is done.</p>
</main></html>"""


if __name__ == "__main__":
    Path(sys.argv[1]).write_text(page(), encoding="utf-8")
