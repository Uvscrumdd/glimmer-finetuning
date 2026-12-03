"""Glimmer QLoRA SFT training (Unsloth) -> glimmer-web-v9.
PHASE 14 (fallback angle 4: HIGHER ADAPTER RANK).
Angles 1-3 are exhausted (soup moves the tradeoff; mixed dataset fixed
reporting but multi-hop 0/2; harness fixes verified but failures are
model-side variance). The remaining capacity lever is adapter rank:
r16 = 112M trainable params (0.37%). r32 doubles it to ~224M.

VRAM FIT (decided before launch, Nov 19 ~02:45):
  r16 peaked 21.66 GiB at seq 2304 on the 24 GiB RTX 3090 (24576 MiB).
  r32 adds +112M trainable params. Worst case (fp32 params + fp32 grads +
  8-bit optimizer states): +112M x (4+4+2) bytes ~= 1.1 GiB -> peak ~22.8 GiB,
  margin ~1.2 GiB. Activation memory is unchanged by rank (gradient
  checkpointing "unsloth" already on). r64 (+336M params, ~+3.4 GiB) would
  exceed 24 GiB at seq 2304 and would need seq ~1024-1536, truncating the
  list examples that matter -- NOT attempted. If r32 OOMs, the fallback is
  seq 2048 (longest example 2162 tok; only 1-2 examples slightly truncated).
  alpha 64 keeps the scaling alpha/r = 2.0, same as r16/alpha 32.

Dataset: glimmer-phase13-sft91-nolicense.jsonl (89 ex, 219 terminal turns,
0 exec) -- the Phase 13 license-cleaned dataset (stale PSF-2.0/GPL-2.0
license claims removed/rewritten; cpython -> NOASSERTION; apple/swift ->
redirect sequence to swiftlang/swift). Train FRESH FROM BASE.
Settings otherwise identical to Phase 12 (web-v8): QLoRA 4-bit, batch 1,
grad accum 8, LR 2e-4, 3 epochs, vision frozen, bf16 compute, seq 2304.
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
DATA = r"E:\glimmer-mvp\data\glimmer-phase13-sft91-nolicense.jsonl"
OUT = r"E:\glimmer-mvp\output-web-v9\adapter"
MAXLEN = 2304
os.makedirs(OUT, exist_ok=True)

t0 = time.time()
print("=== Glimmer QLoRA SFT training (glimmer-web-v9, r32) ===", flush=True)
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

print("attaching LoRA (r=32, alpha=64)...", flush=True)
model = FastModel.get_peft_model(
    model,
    r=32,
    lora_alpha=64,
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
# tokenizer (measure_tokens12.py on the SFT91 parent: longest example
# 2162 tok, ZERO examples exceed seq 2304; the cleaned set drops 2 and
# rewrites 9, all shorter-or-equal).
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
        output_dir=r"E:\glimmer-mvp\output-web-v9\trainer",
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
print("=== SFT TRAINING COMPLETE (glimmer-web-v9) ===", flush=True)
