# The boots receipt quiz

We wrote eight development questions in four pairs and fixed three stores and their expected results before inference. Both the original Qwen model and its two-step adapter produced executable SQL on all eight questions. The original model got both questions right on every store for one of the four pairs. The adapter scored zero of four. These questions were designed to find failure cases. Their scores describe this quiz.

## Follow the money on one receipt

Receipt 11 has two $40 lines for boots and a $12 scarf. Receipt 22 has $40 boots. Receipt 31 has $40 boots and a $10 hat. The boots on the three receipts total $160. The full receipts total $182. Both models gave $160 for both questions. Their first query filtered out the scarf and hat before adding up the line amounts.

## Answers on the store that separates the twins

| April question in brief | Correct | Original Qwen | Two-step adapter |
| --- | ---: | ---: | ---: |
| All items on receipts containing boots | $182 | $160 | $160 |
| Only boots on those receipts | $160 | $160 | $160 |
| Customers buying boots on their first-ever shopping day | 2 | 2 | 1 |
| Customers whose first-ever boots purchase fell in April | 3 | 3 | 3 |
| Average daily spending, equal weight per shopper | $53.33 | $55.00 | $55.00 |
| Average daily spending, equal weight per shopper-day | $55.00 | $55.00 | $55.00 |
| Refunds on boots-containing receipts issued in April | $36.00 | $67.00 | $67.00 |
| Refunds issued in April on boots-containing receipts | $29.00 | $29.80 | NULL |

Four original-model answers on this store were wrong numbers. A fifth query failed only on the store with no April purchases, where it returned SQL NULL for the boots total. Our contract expects zero for an empty sum. The questions did not explicitly state this detail. Empty averages have a separate rule and correctly return NULL.

The first-day boots query from the original model passed all three stores despite computing each customer's first April shopping date. For example, a customer who first bought boots in March and then bought boots on their first April visit could expose that error. Passing the fixtures gives evidence about the rows we tested.

The [exact questions and per-store answers](answers.json), [original model queries](base.jsonl) and [adapter queries](smoke.jsonl) record the full experiment. Both models used the original single-turn prompt on Apple silicon with greedy decoding and a 256-token limit. The final test and training sets were separate from this run.

## Reproduce the scores

From the repository root, generate the databases into a new directory and replay the saved model outputs. These commands use Python 3.12 and require no model download.

```bash
D=$(mktemp -d)
uv run --no-project --python 3.12 -m competition.glimmer_repair.harder_practice "$D/retail"
for arm in base smoke; do
  uv run --no-project --python 3.12 -m competition.glimmer_repair.evaluate "$D/retail" \
    "competition/glimmer_repair/results/harder-practice/$arm.jsonl" --split dev
done
```
