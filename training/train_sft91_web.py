"""Glimmer QLoRA SFT training (Unsloth) -> glimmer-web-v8.
PHASE 12 (fallback angle 2: ONE MIXED DATASET, ONE RUN FRESH FROM BASE).
The soup angle (Phase 11) proved averaging moves the tradeoff instead of
resolving it: soup-v1 (equal) failed eBay; soup-v2 (web-v6-heavy) passed
eBay but broke N1 (4/5->2/5) and N2 (5/6->0/6, final-report truncation).
This run mixes the per-axis best DATA into a single SFT run instead:
  SFT70 (70 ex, terminal) + Phase-10's 10 new examples AUDITED AND FIXED +
  11 NEW Phase-12 examples = 91 examples, 217 terminal tool turns, 0 exec.
Audit fixes (verified live Nov 19): new0-3 sign-off finals rewritten to list
EVERY answer (the sign-off shape taught web-v7's report failures); new1
torvalds/linux GPL-2.0 -> NOASSERTION (GitHub API ground truth); new6
nodejs/node MIT -> NOASSERTION (same). New examples: 5 short complete-report
lists (P12-LIST-5 mirrors the S2-6 task set), 3 MDN-verbatim lists
(filter/includes/map, text verified on MDN Nov 19), 3 must-browse live-fact
examples (HN/BBC never from memory; empty fetch = BLOCKED, never guessed).
seq 2304: REAL tokenizer measurement (measure_tokens12.py) shows the longest
example is 2162 tok and ZERO examples exceed 2304 — no final report is
truncated in training (Phase 6/9/10 trained at 1280/1536, cutting list tails).
Train FRESH FROM BASE. Settings: QLoRA 4-bit, rank 16, alpha 32, batch 1,
grad accum 8, LR 2e-4, 3 epochs, vision frozen, bf16 compute.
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
DATA = r"E:\glimmer-mvp\data\glimmer-phase12-sft91.jsonl"
OUT = r"E:\glimmer-mvp\output-web-v8\adapter"
MAXLEN = 2304
os.makedirs(OUT, exist_ok=True)

t0 = time.time()
print("=== Glimmer QLoRA SFT training (glimmer-web-v8) ===", flush=True)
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
# tokenizer (measure_tokens12.py: apply_chat_template then tok(text)):
# longest example 2162 tok, ZERO examples exceed seq 2304.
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
        output_dir=r"E:\glimmer-mvp\output-web-v8\trainer",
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
print("=== SFT TRAINING COMPLETE (glimmer-web-v8) ===", flush=True)
