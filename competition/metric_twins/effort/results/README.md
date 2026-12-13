# Teaching AI to measure AI

Halo training improved Glimmer on this small development quiz. Ordinary training got 40 correct pairs across 48 opportunities (83.3%). Paired training got 38 (79.2%). The same 16 pairs appear in each run. The difference is too small and inconsistent to claim a pairing benefit.

## Every run

A pair needs both queries right on four logs. “Both wordings” also requires both answers under a second phrasing, using the same databases. “Explicit cents” covers only the four cost pairs. Singles and runnable errors refer to the original 32 questions.

| Analyst | Original /16 | Rephrased /16 | Both wordings /16 | Explicit cents /4 | Singles /32 | Ran but wrong |
|---|---:|---:|---:|---:|---:|---:|
| Original Glimmer | 4 | 4 | 4 | 0 | 14 | 17 |
| Regular 41 | 14 | 14 | 14 | 4 | 30 | 2 |
| Twins 41 | 14 | 14 | 12 | 2 | 30 | 2 |
| Regular 42 | 14 | 14 | 12 | 4 | 30 | 2 |
| Twins 42 | 16 | 16 | 16 | 4 | 32 | 0 |
| Regular 43 | 12 | 12 | 10 | 1 | 27 | 5 |
| Twins 43 | 8 | 8 | 6 | 1 | 19 | 13 |

Original Glimmer produced one invalid query. Every trained query ran on the original quiz. The two wording checks are exploratory. Explicit units alone did not fix original Glimmer's cost pairs. Some individual answers can improve without changing pair accuracy.

## Why one run fell to eight

In the mixed log for the first outcomes project, Finch low passed six issues and reviewers accepted five. Twins 43 reported two and one. It counted distinct outcome codes. Many issues can share one code. The generated name `call_key` can mislead readers because it links to a shared verdict row. The schema declares that relationship. A future test should vary the key name and explicitly document what each ID identifies.

As a diagnostic, we replaced that counted column with the issue ID while preserving the join. All twelve affected queries became correct. That manual edit would give 15 pairs. The measured score stays eight. The remaining error excluded failed attempts from the full bill.

## Evidence and limits

The [replay commands](../README.md) rebuild [the report](report.json) from the saved predictions. The training folders contain configurations, step logs and adapter hashes. Each training method saw the same answers. Pairing changes conversation context and grouping. The design cannot isolate those effects. There are only two development schemas and two wording forms. Repeated repositories are related cases. No inference has used the reserved quiz.

The [training job](https://huggingface.co/jobs/morganlinton/6b1180a49a452457e185b535) used the frozen data from revision `66cab5c9`. The [wording job](https://huggingface.co/jobs/morganlinton/6b1185d49a452457e185ca8b) reloaded each adapter and verified its hash. Both jobs were private and used one H200. All measurements can be inspected locally without access to the job pages.
