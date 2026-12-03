#!/usr/bin/env python3
"""Glimmer QLoRA Phase-4 training run (Unsloth).
Loads the base model from E:\\glimmer-mvp\\base (bf16 safetensors), trains a LoRA
adapter on the Phase-4 SFT dataset (E:\\glimmer-mvp\\data\\glimmer-phase4-sft.jsonl,
30 examples: 17 Phase-2 + 13 new Phase-4), saves the adapter to
E:\\glimmer-mvp\\output-web-v1\\adapter, and logs peak VRAM.
Settings (Phase-2 precedent): QLoRA 4-bit, rank 16, alpha 32, max_seq_length 1024,
batch 1, grad accum 8, LR 2e-4, 3 epochs, vision frozen, bf16 compute.
Train FRESH FROM BASE (not from v2): the combined dataset already contains all
eBay trajectories (so eBay skill is retained), and v2's dominant failure
(eBay drift / task-list abandonment) is a behavior to counter, not continue from.
"""
import os
# Force eager mode: the torch inductor/triton path is broken for this model
# (misaligned-address CUDA error). Set BEFORE importing torch so the env var
# is read at torch import time; also disable dynamo programmatically below.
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
DATA = r"E:\glimmer-mvp\data\glimmer-phase4-sft.jsonl"
OUT = r"E:\glimmer-mvp\output-web-v1\adapter"
os.makedirs(OUT, exist_ok=True)

t0 = time.time()
print("=== Glimmer QLoRA Phase-4 training (glimmer-web-v1) ===", flush=True)
print("base:", BASE, flush=True)
print("data:", DATA, flush=True)
print("cuda:", torch.cuda.is_available(), torch.cuda.get_device_name(0) if torch.cuda.is_available() else "none", flush=True)

from unsloth import FastModel

print("loading base model (4-bit)...", flush=True)
model, tokenizer = FastModel.from_pretrained(
    model_name=BASE,
    max_seq_length=1024,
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
print(f"dataset: {len(rows)} examples", flush=True)
for i, r in enumerate(rows):
    print(f"  ex{i}: {len(r['text'])} chars", flush=True)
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
        max_seq_length=1024,
        report_to="none",
        output_dir=r"E:\glimmer-mvp\output-web-v1\trainer",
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
print("=== PHASE-4 TRAINING COMPLETE ===", flush=True)
