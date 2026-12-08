"""Filter the capability-v11 SFT dataset (glimmer-ebay-v11 run, Nov 29 2026) to examples whose rendered chat-template
text is <= CAP tokens (real base tokenizer), for the memory-headroom restart.
Writes E:\\glimmer-mvp\\data\\glimmer-capability-v11-sft-2040.jsonl and prints
total / kept / dropped with the dropped examples token counts.
Mix: 40 verified Phase 22 trajectories + 100 pool rows sampled from the
Phase 18 training file (1 per unique prompt + 35 extras, seed 19).
"""
import json
from transformers import AutoTokenizer

BASE = r"E:\glimmer-mvp\base"
SRC = r"E:\glimmer-mvp\data\glimmer-capability-v11-sft.jsonl"
DST = r"E:\glimmer-mvp\data\glimmer-capability-v11-sft-2040.jsonl"
CAP = 2040  # margin under the 2048 trainer max_seq_length

tok = AutoTokenizer.from_pretrained(BASE)
kept, dropped = [], []
def normalize_args(ex):
    # capability-v11 build note (Nov 29 2026): the four folded candidates
    # (dataset lines 15-18) carry OpenAI wire-form string arguments; the
    # Glimmer chat template requires dict arguments (as in the other 35
    # examples). Parse strings to dicts -- semantically identical content.
    changed = False
    for m in ex["messages"]:
        for tc in (m.get("tool_calls") or []):
            fn = tc.get("function", {})
            if isinstance(fn.get("arguments"), str):
                fn["arguments"] = json.loads(fn["arguments"])
                changed = True
    return changed

with open(SRC, encoding="utf-8") as f:
    for i, line in enumerate(f):
        ex = json.loads(line)
        if normalize_args(ex):
            line = json.dumps(ex, ensure_ascii=False) + "\n"
            print(f"  normalized string->dict arguments: ex{i}")
        text = tok.apply_chat_template(ex["messages"], tokenize=False, add_generation_prompt=False)
        n = len(tok(text, add_special_tokens=False)["input_ids"])
        if n <= CAP:
            kept.append(line if line.endswith("\n") else line + "\n")
        else:
            dropped.append((i, n))

with open(DST, "w") as f:
    f.writelines(kept)

print(f"total={len(kept) + len(dropped)} kept={len(kept)} dropped={len(dropped)}")
for i, n in dropped:
    print(f"  dropped ex{i}: {n} tok")
print("wrote", DST)
