"""Glimmer QLoRA SFT training (Unsloth) -> glimmer-web-v10.
PHASE 16 (STaR-style self-training). Phases 1-15 trained on small hand-made
datasets (20-91 examples). Phase 16 inverts the data source: the current
models (web-v9 / web-v9-t08 browsing, web-v6 + v2 eBay) generated 251
attempts on a PARALLEL task battery (eval stays held-out); only
ground-truth-verified successes became training data, in the models' own
words. Dataset: glimmer-phase16-sft.jsonl (151 ex: lists 47, multihop 45,
fresh 47, ebay 12; 582 terminal turns, 0 exec; 2 pathological eBay
trajectories excluded by hand: a qty-2 add reported as fine, and a
post-success retry storm).
Settings identical to Phase 14 (web-v9): train FRESH FROM BASE, QLoRA
r32 alpha 64, seq 2304, batch 1, grad accum 8, LR 2e-4, 3 epochs,
vision frozen, bf16 compute.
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
DATA = r"E:\glimmer-mvp\data\glimmer-phase16-sft.jsonl"
OUT = r"E:\glimmer-mvp\output-web-v10\adapter"
MAXLEN = 2304
os.makedirs(OUT, exist_ok=True)

t0 = time.time()
print("=== Glimmer QLoRA SFT training (glimmer-web-v10, r32, Phase 16 STaR) ===", flush=True)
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
        save_strategy="epoch",
        optim="paged_adamw_8bit",
        bf16=True,
        max_seq_length=MAXLEN,
        report_to="none",
        output_dir=r"E:\glimmer-mvp\output-web-v10\trainer",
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
print("=== SFT TRAINING COMPLETE (glimmer-web-v10) ===", flush=True)
