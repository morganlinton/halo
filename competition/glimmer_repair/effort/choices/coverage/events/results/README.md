# Naming the event helped classification but increased false claims of completeness

Halo training improved the number of correct event labels from 72 of 192 to 76, 106 and 83. Yet the trained models called 13, 16 and 17 incomplete reports complete, compared with 6 for original Glimmer using the same event prompt. Each run had 24 incomplete reports. Across the three runs, that is 46 false claims in 72 opportunities on the same reports.

Ordinary yes-or-no training also struggled. One run rejected every field. Another accepted 183 of 192. Changing the cutoff using development records did not consistently help. Original Glimmer answering directly made 137 correct inclusion decisions. Event training followed by the calculator made 107, 130 and 116.

None of the primary methods solved all sixteen field choices in any workflow. One secondary combination solved one workflow when we gave the first event adapter the direct prompt and applied its development cutoff. See [every comparison and token count](tables.md) and [workflow scores](scores.json). All six runs had equal supervised tokens. Event instructions used about five percent more input and output tokens combined.

## Try the routing example

Open the replay on model routing, event-42, first wording. Every ID has a verdict for whether the premium backend actually served the run. ID 542 lacks a verdict for whether someone requested it. The model describes every field as measuring the requested event, even the recommendation. When the goal changes to actual usage, it relabels the very same fields as measuring usage. It declares both reports complete.

Across 96 comparisons with field, wording and candidate order fixed, changing the requested goal changed the predicted field meaning 26 times for original Glimmer and 31, 57 and 51 times for the three event adapters. We examined this after the first seed. The label should stay fixed even when the decision to use the field changes.

## Decision

The method failed the [criteria set before inference](../README.md). Keep the existing SQL candidate. These twelve synthetic workflows test supplied event names. They do not establish whether a model understands raw production logs. A missing or ambiguous definition in a real log may require clarification.

## What changed when we hid the goal?

In the [eight-workflow follow-up](hidden/tables.md), original Glimmer solved every coverage decision in six workflows with the goal hidden and zero with it visible. False complete fell from six to one out of sixteen. Exact selection rose from zero to two workflows. Every trained model also improved exact selection. With the goal hidden they solved three, three and two workflows exactly, but each solved only five on coverage and made more false complete errors than original Glimmer.

The hidden condition removes the requested goal from demonstrations and queries. Code then uses one classification for both goals. It still supplies both possible event names. This makes contradictory field labels impossible across goals, and halves the number of model calls. We cannot attribute the gain to a single cause. The next training experiment should teach this same goal-independent classification during practice, then compare it against original Glimmer with the goal hidden on a larger fresh quiz.

The [training job](job.json) and [follow-up job](hidden/job.json) used the [pinned Halo image](../../../../README.md). Training metadata and adapter hashes are included. Weights remain private.
