# Does pairing the same question across price representations help?

The [column trial](../columns/README.md) exposed a recurring error. Glimmer often counted each line once even when several units sold. Here each sale appears twice. One database records the full line charge. The other records a price per unit. Both include quantity. The same question has the same numeric answer and needs different arithmetic.

## Decision recorded before inference

Train three Halo LoRA adapters per seed (41, 42, 43). All see the same 384 question, schema and answer triples from 96 synthetic scenarios. Ordinary training sees individual examples. Scope twins change the question on one database. Unit twins keep the wording and change the database. Both paired arms see 192 conversations. Evaluation asks each question alone.

Use the frozen 64-question development set. Compare mean correct pairs out of 32, report every seed, and separate the two layouts. Count runnable wrong answers and invalid queries separately. The main contrast is unit twins minus ordinary training. Scope twins control for the two-turn format. These are exploratory results on eight reused cases.

Advance a method for independent validation only if it beats original Glimmer on mean pairs, solves at least one pair on each layout in at least two seeds, and reduces mean runnable wrong answers without reducing mean single accuracy. Among qualifying methods prefer the highest mean pair score, then fewer invalid queries, then ordinary training on a tie. Use the first scheduled seed for a representative checkpoint and report all seeds. If none qualifies, keep the current candidate and diagnose the failures. No test inference during selection.
