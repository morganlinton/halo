# Metric Twins

Metric Twins tests whether showing a small model pairs of similar retail questions helps it choose the correct SQL on an unfamiliar database. An order placed in December and returned in January counts toward January returns. Counting by the sale date drops that order.

We use the Hugging Face post-training track (`ft-hf`) and `Qwen/Qwen3-4B-Instruct-2507`. The ordinary and paired training sets contain the same questions and answers. The paired set presents the two meanings in one conversation. The evaluator gives a pair credit when both queries return the correct rows on every fixture. It also checks whether a clarification asks for the missing business definition.

The development probe and its raw outputs are in [results](metric_twins/results). A paired adapter completed the Halo smoke run on a Hugging Face H200 using the [original retail generator](metric_twins/generate.py). The [harder practice quiz](metric_twins/results/harder-practice/README.md) caught both models counting only boots when asked for the full value of the receipts. The [spending comparison](metric_twins/spending_v1/README.md) has matched training files and a frozen quiz. Head-to-head training and final evaluation are pending. The [experiment instructions](metric_twins/README.md) cover reproduction and the upstream Qwen and Halo LoRA recipe. The private work is on branch `work`. The public submission branch is pending.

## Acknowledgment

- Rules read and accepted by: @morganlinton, 2026-12-02
