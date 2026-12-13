# Does a record establish the requested event?

Incident 702 had a resolution verdict but lacked a first response verdict. All three ordinary source selectors combined them. Tonight we test whether showing the same record under two different goals teaches Glimmer when to exclude it.

## Plan fixed before inference

1. Generate fictional practice records in six workflows. Each question asks whether one field establishes one event. Use 144 answers in every training arm. Compare ordinary single turns, matched two-turn conversations and shuffled two-turn conversations. Rotate the second turn across workflows to break matching. Train three Halo LoRA seeds per arm for eight updates. Check answer inventories, token counts and hashes.
2. Freeze 32 fresh pairs across eight other workflows. Each pair asks about two events on the same roster. Repeat with the field labels and wording changed. Include cases where the decision should stay the same. Keep the existing contest candidate and its quiz separate.
3. Give original Glimmer and every adapter identical prompts with four practice examples. Compare the next-token scores for Y and N. This forces valid answers and tests field selection independently of arithmetic. A fixed calculator unions selected IDs and checks the roster. Also run a simple word overlap rule.
4. The primary score requires the exact eligible fields for both goals in both presentations. Also report complete versus incomplete decisions, false claims of completeness, misses and the same pairs solved across all seeds. Report failures and all seeds. These synthetic pairs share a generator. Count workflows separately and avoid claims about real production accuracy.
5. Pursue matched training only if it beats both training controls on mean exact pairs, wins against each in at least two seeds and does not increase total false completeness against either. Require a gain over original Glimmer too. Otherwise keep the best supported finding and inspect a repeated failure. A promising method still needs independent confirmation.

The morning handoff includes all scores, a worked mistake, compute used and a recommendation. Keep publication, final review and the original SQL candidate unchanged.

## Reproduce

Each model sees one field at a time, with its letter and description. It never sees IDs. The calculator receives the IDs separately. The second presentation rotates letters and changes wording. Fields recur within each workflow. The eight workflows are the relevant units for generalization. The overlap rule accepts a field if it shares any non-stopword with the goal. A tied model score excludes the field.

Use the pinned Halo image and a fresh output directory on one H200. The probe contains practice demonstrations and unlabeled questions. The scoring command needs only Python and saved predictions.

```bash
m=competition.glimmer_repair.effort.choices.coverage.eligibility
python -m "$m.build" /tmp/fields
bash competition/glimmer_repair/effort/choices/coverage/eligibility/run.sh /tmp/fields /tmp/field-results
python -m "$m.score" /tmp/field-results
python -m unittest "$m.test_eligibility"
```

## Outcome and offline replay

Read the [findings](results/README.md) and [all runs](results/tables.md). The model sees each field separately. The alternate presentation rotates the source letters and changes the question wording. No model sees a sequence of test fields together.

```bash
r=competition/glimmer_repair/effort/choices/coverage/eligibility/results
python -m "$m.audit" "$r" | diff - "$r/tables.md"
python -m "$m.score" "$r" | diff - "$r/scores.json"
python -m "$m.view" "$r" /tmp/fields.html
```
