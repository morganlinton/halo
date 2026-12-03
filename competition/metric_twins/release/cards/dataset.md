---
license: apache-2.0
language: [en]
configs:
- config_name: paired
  default: true
  data_files:
  - split: train
    path: paired.jsonl
- config_name: regular
  data_files:
  - split: train
    path: regular.jsonl
- config_name: quiz_prompts
  data_files:
  - split: test
    path: quiz-prompts.jsonl
---

# Metric Twins retail spending

This synthetic English text-to-SQL dataset is for the White Circle Halo Competition. It contains the exact training conversations used by the reviewed-wording Glimmer adapters, the regular-training control, and the evaluation prompts.

The paired set contains 72 conversations with two SQL answers per conversation. The regular set contains the same 144 question and answer turns as individual conversations. A seeded Python generator created the retail rows. Nebius Token Factory served `zai-org/GLM-5.4` for one wording draft. Four questions were edited for clarity. The answers are verified SQL and the spending unit is integer cents.

The quiz contains 24 pairs. Its two schemas, four question families, products and months are held out from training. Extract `sqlite-fixtures.zip` for the databases, training and quiz task records, metric contracts and reference SQL. Each database path in a task record is relative to the extracted directory. The archive contains 288 training databases and 96 quiz databases. Use the training split for practice. The released quiz has already been scored and should be retired for future tuning.

Team lead: @morganlinton
