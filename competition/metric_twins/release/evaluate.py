import hashlib

import pyarrow.parquet as pq
from huggingface_hub import hf_hub_download

ARC_REVISION = "210d026faf9955653af8916fad021475a3f00453"


def science_questions():
    path = hf_hub_download(
        "allenai/ai2_arc", "ARC-Easy/validation-00000-of-00001.parquet", repo_type="dataset", revision=ARC_REVISION
    )
    rows = pq.read_table(path).to_pylist()
    sample = sorted(rows, key=lambda row: hashlib.sha256(row["id"].encode()).digest())[:32]
    prompts, answers = [], {}
    for row in sample:
        choices = row["choices"]
        options = "\n".join(f"{k}. {v}" for k, v in zip(choices["label"], choices["text"], strict=True))
        key = "arc-" + row["id"]
        text = f"{row['question']}\n{options}\nReply with only the label of the correct choice."
        prompts.append({"id": key, "messages": [{"role": "user", "content": text}]})
        answers[key] = row["answerKey"]
    return prompts, answers
