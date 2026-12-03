#!/usr/bin/env python3
"""Glimmer QLoRA SFT training (Unsloth) -> glimmer-web-v7.
PHASE 7 (generation stability / turn continuation): trains SFT on the
combined 61-example dataset: 55 Phase-5 SFT examples (the PROVEN-STABLE
web-v3 data -- web-v3 never produced an empty response in evals) + 6 NEW
short continuation examples (P7-1..P7-6: Sessions P/Q real trajectories +
constructed ideals; narration on EVERY turn, including tool-call turns;
3 tasks each, all fit seq 1280).
  The Phase-6 regression was GENERATION STABILITY: web-v4 (SFT64, seq 2304)
  failed to produce a working first response in 5/10 eval attempts and in
  both live eBay runs. Temp-0 diagnostic (glimmer-web-v4-t0) failed
  DETERMINISTICALLY on L1-L5 and N1 -- the instability is NOT sampling;
  it is a model/distribution issue from the Phase 6 training. Control
  (web-v2-greedy = glimmer-web-v2 at temp 0): L1-L5 3/5, NO empty responses
  -- the instability is SPECIFIC to web-v4's training. The empty-turn
  ratio does NOT explain it (SFT50 47.6%, SFT55 43.6%, SFT64 45.8%).
  Remaining differences: seq 2304 vs 1280, and the 9 long Phase-6 list
  examples (1467-1925 tok). Phase 7 therefore REVERTS to the proven
  recipe (SFT55 base, seq 1280) and adds short narrated continuation
  examples. If web-v5 is stable, the cause was the long examples and/or
  seq 2304. If web-v5 is ALSO unstable, Phase 8 will transform the base
  data to eliminate empty turns entirely.
seq 1280: REAL tokenizer measurement (measure_tokens7.py on server-3090) shows
all 6 new examples fit (1035-1274 tok); only 3 pre-existing base examples
exceed 1280 (ex2 2162, ex3 1431, ex29 1470 -- also over in web-v3's
training, which was stable, so their truncation is accepted).
Train FRESH FROM BASE (not from web-v4) -- continuing from the web-v4
adapter would carry the instability forward; fresh training on the
combined 61 keeps the driver skill and general-browsing gains.
Settings: QLoRA 4-bit, rank 16, alpha 32, batch 1, grad accum 8, LR 2e-4,
3 epochs, vision frozen, bf16 compute.
"""
import os
# Force eager mode: the torch inductor/triton path is broken for this model
# (misaligned-address CUDA error). Set BEFORE importing torch.
os.environ["TORCHDYNAMO_DISABLE"] = "1"
os.environ["TORCHINDUCTOR_DISABLE"] = "1"
import json, time
import torch
try:
    torch._dynamo.config.disable = True
except Exception:
    pass
from datasets import Dataset

BASE = r"E:\glimmer-mvp\base"
DATA = r"E:\glimmer-mvp\data\glimmer-phase10-sft80.jsonl"
OUT = r"E:\glimmer-mvp\output-web-v7\adapter"
MAXLEN = 1536
os.makedirs(OUT, exist_ok=True)

t0 = time.time()
print("=== Glimmer QLoRA SFT training (glimmer-web-v7) ===", flush=True)
print("base:", BASE, flush=True)
print("data:", DATA, flush=True)
print("max_seq_length:", MAXLEN, flush=True)
print("cuda:", torch.cuda.is_available(), torch.cuda.get_device_name(0) if torch.cuda.is_available() else "none", flush=True)

from unsloth import FastModel

print("loading base model (4-bit)...", flush=True)
model, tokenizer = FastModel.from_pretrained(
    model_name=BASE,
    max_seq_length=MAXLEN,
    load_in_4bit=True,
    dtype=None,
)
print("base loaded.", flush=True)

print("attaching LoRA (r=16, alpha=32)...", flush=True)
model = FastModel.get_peft_model(
    model,
    r=16,
    lora_alpha=32,
    lora_dropout=0,
    bias="none",
    target_modules=["q_proj", "k_proj", "v_proj", "o_proj", "gate_proj", "up_proj", "down_proj"],
    use_gradient_checkpointing="unsloth",
    random_state=3407,
)
print("LoRA attached.", flush=True)

print("loading + formatting dataset...", flush=True)
rows = []
with open(DATA) as f:
    for line in f:
        ex = json.loads(line)
        text = tokenizer.apply_chat_template(ex["messages"], tokenize=False, add_generation_prompt=False)
        rows.append({"text": text})
        print(f"  ex{len(rows)-1}: {len(text)} chars", flush=True)
print(f"dataset: {len(rows)} examples", flush=True)
# NOTE: do NOT call tokenizer(text) directly here to count tokens -- the
# object returned by FastModel is the multimodal PROCESSOR, and calling it
# positionally treats the string as an IMAGE (crash: "Unsupported image
# file" in decode_image). The SFTTrainer tokenizes the text field correctly
# (Phase-4 precedent). Token lengths were pre-verified with the real
# tokenizer (measure_tokens7.py: apply_chat_template then tok(text)):
# all 6 new examples fit seq 1280 (1035-1274 tok); only 3 pre-existing
# base examples exceed 1280 (ex2 2162, ex3 1431, ex29 1470 -- also over
# in web-v3's training, accepted).
ds = Dataset.from_list(rows)

from trl import SFTTrainer, SFTConfig

print("starting training (3 epochs, batch 1, grad accum 8, lr 2e-4)...", flush=True)
trainer = SFTTrainer(
    model=model,
    tokenizer=tokenizer,
    train_dataset=ds,
    args=SFTConfig(
        dataset_text_field="text",
        per_device_train_batch_size=1,
        gradient_accumulation_steps=8,
        num_train_epochs=3,
        learning_rate=2e-4,
        logging_steps=1,
        save_strategy="no",
        optim="paged_adamw_8bit",
        bf16=True,
        max_seq_length=MAXLEN,
        report_to="none",
        output_dir=r"E:\glimmer-mvp\output-web-v7\trainer",
    ),
)
trainer.train()
print("training done.", flush=True)

peak = torch.cuda.max_memory_allocated() / (1024 ** 3)
print(f"PEAK VRAM: {peak:.2f} GiB", flush=True)
print(f"elapsed: {(time.time() - t0) / 60:.1f} min", flush=True)

print(f"saving adapter to {OUT} ...", flush=True)
model.save_pretrained(OUT)
tokenizer.save_pretrained(OUT)
print("adapter saved.", flush=True)
print("=== SFT TRAINING COMPLETE (glimmer-web-v7) ===", flush=True)
