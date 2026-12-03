#!/usr/bin/env python3
"""Glimmer QLoRA SFT training (Unsloth) -> glimmer-web-v4.
PHASE 6 (list adherence): trains SFT on the combined 64-example dataset:
  55 Phase-5 SFT examples + 8 NEW list examples (L6-1..L6-8: 5-6 task lists,
  every task reported in order, blocked tasks reported explicitly) + 1 NEW
  eBay add example (L6-9, Session M: driver v2.5, no --window).
  The Phase-5 regression was list adherence: web-v3 scored 1/5 on L1-L5
  and 1/2 live, while web-v2 scored 4/5. Data collection showed the
  problem is live and variable (J 6/6, K 1/6, L 0/6); only J was a real
  full-list success, the other list examples are constructed ideals with
  independently verified facts.
seq 2304: REAL tokenizer measurement (measure_tokens.py on server-3090,
apply_chat_template + tok(text)) shows 11/64 examples exceed seq 1280
and all 8 list examples are 1467-1925 tok -- at seq 1280 every list
example's tail (the completion signal) would truncate, which is the
Phase-4 failure mode. Longest example is ex2 (manual eBay add) at 2162
tok; 0 examples exceed 2304, so NOTHING truncates. (The old chars/4
estimate on content chars understated lengths: template overhead is
~1400 chars and must be counted on the RENDERED text.)
Train FRESH FROM BASE (not from web-v3) -- continuing from the web-v3
adapter on narrow list examples risks catastrophic forgetting of the
driver skill and general-browsing gains; fresh training on the combined
64 keeps both. Same precedent as Phases 4 and 5.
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
DATA = r"E:\glimmer-mvp\data\glimmer-phase6-sft64.jsonl"
OUT = r"E:\glimmer-mvp\output-web-v4\adapter"
MAXLEN = 2304
os.makedirs(OUT, exist_ok=True)

t0 = time.time()
print("=== Glimmer QLoRA SFT training (glimmer-web-v4) ===", flush=True)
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
# tokenizer (measure_tokens.py: apply_chat_template then tok(text)):
# longest example ex2 2162 tok, all 8 list examples 1467-1925 tok,
# 0/64 over seq 2304 -- nothing truncates.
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
        output_dir=r"E:\glimmer-mvp\output-web-v4\trainer",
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
print("=== SFT TRAINING COMPLETE (glimmer-web-v4) ===", flush=True)
