# Metric Twins

**Teaching AI to measure AI**

How often did an agent pass on the first try? How often did it pass with retries? We ask Glimmer to write one SQL query per question. Each pair covers retries, review acceptance, spending or success rates. Model and effort are grouping columns. The agents and their logs are fictional.

## Development comparison

We compare unmodified Glimmer with two Halo LoRA recipes using seeds 41, 42 and 43. Both recipes teach the same 192 answers. Ordinary training uses separate conversations (64,700 tokens). Paired training puts the two related questions in one conversation (64,604 tokens). Both train on every assistant answer. At inference each question stands alone with identical greedy decoding and a 256-token limit.

The primary score counts both answers correct on all four databases, out of 16 development pairs. Report every seed, single answers, valid SQL and errors. Each pair agrees on the simple database and differs on the mixed database. An independent Python calculation checks every reference answer. A runnable wrong query measures an error, without implying a confidence score.

The split hashes in seal.json cover tasks and logical database contents. Training, development and the reserved 24-pair quiz use separate layouts, wording families and projects. Examples share metric definitions and repeat forms within each split. Treat scores as descriptive. This pilot contains no ambiguous prompts and cannot rank real coding agents.

## Try the prototype

```bash
python -m competition.metric_twins.effort.demo /tmp/effort.html
python -m unittest competition.metric_twins.effort.test_trials
```

Open the HTML file locally. All trial data are synthetic. Finch and Heron are fictional. The calculator has no learned component. It gives a checkable answer for each policy on this fixed set of ten issues.

With one attempt and an 80% pass requirement, Finch high passes eight issues for 80 cents. Allow one retry and Finch low passes eight for 42 cents. At 90% with retries, Heron low wins. A tight deadline can leave no qualifying setting. The calculator charges failed work, stops after success, counts each issue once, keeps ties and rejects unmatched issue sets.
