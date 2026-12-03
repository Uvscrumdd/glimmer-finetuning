#!/usr/bin/env python3
"""Glimmer QLoRA SFT training (Unsloth) -> glimmer-web-v3.
PHASE 5: trains SFT on the combined 55-example dataset:
  50 Phase-4 SFT examples (30 SFT + 20 DPO-chosen) + 5 NEW gap examples (G1-G5)
  teaching the eBay driver auto-discovery pattern (call the driver WITHOUT
  --window, do NOT run wdotool search first; only use the env-wrapped search
  if the driver reports auto-discovery failed). Closes the deployment gap
  that blocked web-v2 (it ran wdotool search without the session env, got no
  windows, and never invoked the driver).
seq 1280: the key list example P4-13 is ~1150 tokens, the longest DPO-chosen
is 1068 tokens, and the longest gap example is ~780 tokens -- all fit 1280,
so nothing truncates.
Train FRESH FROM BASE (not from web-v2) -- continuing from the web-v2 adapter
on just 5 narrow gap examples risks catastrophic forgetting of the general-
browsing gains; fresh training on the combined 55 keeps both. Same as Phase 4.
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
DATA = r"E:\glimmer-mvp\data\glimmer-phase5-sft55.jsonl"
OUT = r"E:\glimmer-mvp\output-web-v3\adapter"
MAXLEN = 1280
os.makedirs(OUT, exist_ok=True)

t0 = time.time()
print("=== Glimmer QLoRA SFT training (glimmer-web-v3) ===", flush=True)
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
# tokenizer (dpo_prep4): max prompt+chosen 1068 tok, P4-13 ~1150 tok --
# both fit max_seq_length 1280, so nothing truncates.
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
        output_dir=r"E:\glimmer-mvp\output-web-v3\trainer",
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
print("=== SFT TRAINING COMPLETE (glimmer-web-v3) ===", flush=True)
