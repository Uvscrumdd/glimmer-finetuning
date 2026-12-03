#!/usr/bin/env python3
"""Glimmer DPO step (Phase-4 follow-up): DPO on the 20 Phase-4 pairs, on top of
the web-v1 SFT adapter (standard SFT -> DPO pipeline).
- Base for DPO: web-v1 SFT adapter (E:\\glimmer-mvp\\output-web-v1\\adapter),
  loaded via FastModel.from_pretrained(adapter_path) -- base resolved from
  adapter_config.json. NOT fresh from base: the SFT knowledge (tool format,
  browsing trajectories) must be retained; DPO refines preferences on top.
- Reference model: TRL 1.15 PEFT path. When ref_model=None and the model is a
  PEFT model, TRL uses adapter "ref" if one exists in peft_config, else the
  base model (adapters disabled). We load a FROZEN copy of the SFT adapter
  under the name "ref", so the reference IS the SFT model (the textbook DPO
  anchor), while the "default" adapter is the trainable policy. This is the
  setup TRL's own comment describes ("Re-training an existing adapter: an
  initial copy is loaded under the name 'ref'").
- Seq: max_length=1280, max_prompt_length is NOT a DPOConfig field in TRL
  1.15 (verified). max_length=1280 covers every pair (measured with the real
  tokenizer: max prompt 656 tok, max prompt+chosen 1068 tok, max
  prompt+rejected 1216 tok). At seq 1024, 2 chosen + 1 rejected completions
  would truncate -- the same truncation issue that likely hurt the SFT
  list example (P4-13). DPO processes chosen+rejected (2 sequences) per
  example; VRAM is watched (SFT peak was 21.04 GiB at seq 1024).
- Hyperparams: beta=0.1 (TRL default), LR 5e-5 (lower than SFT 2e-4; DPO is a
  refinement), 3 epochs, batch 1, grad accum 2 (20 pairs * 3 / 2 = 30
  optimizer steps), loss sigmoid, optim paged_adamw_8bit, bf16, gradient
  checkpointing on.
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
SFT_ADAPTER = r"E:\glimmer-mvp\output-web-v1\adapter"
DATA = r"E:\glimmer-mvp\data\glimmer-phase4-dpo.jsonl"
OUT = r"E:\glimmer-mvp\output-web-v1-dpo\adapter"
os.makedirs(OUT, exist_ok=True)

t0 = time.time()
print("=== Glimmer DPO step (glimmer-web-v1-dpo) ===", flush=True)
print("sft adapter:", SFT_ADAPTER, flush=True)
print("data:", DATA, flush=True)
print("cuda:", torch.cuda.is_available(), torch.cuda.get_device_name(0) if torch.cuda.is_available() else "none", flush=True)

from unsloth import FastModel

print("loading SFT adapter (base from adapter_config.json, 4-bit)...", flush=True)
model, tokenizer = FastModel.from_pretrained(
    model_name=SFT_ADAPTER,
    max_seq_length=1280,
    load_in_4bit=True,
    dtype=None,
)
print("SFT adapter loaded.", flush=True)
print("peft adapters:", list(model.peft_config.keys()) if hasattr(model, "peft_config") else "NO peft_config", flush=True)
# NOTE: do NOT pre-load a "ref" adapter here. Unsloth's DPOTrainer creates it
# itself during DPOTrainer.__init__ (model.add_adapter("ref", default_config)
# + copies the "default" adapter weights into it), so a manual "ref" load
# collides ("Adapter with name 'ref' already exists") -- that killed attempt 1.
# The trainer-created "ref" IS the SFT model (weights copied), which is the
# textbook DPO reference anchor.
model.set_adapter("default")
print("active adapter:", model.active_adapter if hasattr(model, "active_adapter") else "?", flush=True)

# Explicit trainable state: only the "default" (policy) LoRA is trainable;
# the "ref" LoRA and the base model are frozen.
for name, p in model.named_parameters():
    if "lora" in name and "ref" not in name:
        p.requires_grad = True
    else:
        p.requires_grad = False
n_train = sum(p.numel() for p in model.parameters() if p.requires_grad)
print("trainable params:", n_train, flush=True)
assert n_train > 0, "NO TRAINABLE PARAMS - the policy adapter is not trainable!"

print("loading DPO dataset (conversational prompt/chosen/rejected)...", flush=True)
rows = []
with open(DATA) as f:
    for line in f:
        ex = json.loads(line)
        rows.append({"prompt": ex["prompt"], "chosen": ex["chosen"], "rejected": ex["rejected"]})
print(f"DPO pairs: {len(rows)}", flush=True)
ds = Dataset.from_list(rows)

from trl import DPOTrainer, DPOConfig

print("starting DPO (beta 0.1, lr 5e-5, 3 epochs, batch 1, grad accum 2)...", flush=True)
trainer = DPOTrainer(
    model=model,
    ref_model=None,
    args=DPOConfig(
        per_device_train_batch_size=1,
        gradient_accumulation_steps=2,
        num_train_epochs=3,
        learning_rate=5e-5,
        lr_scheduler_type="cosine",
        warmup_ratio=0.1,
        logging_steps=1,
        save_strategy="no",
        optim="paged_adamw_8bit",
        bf16=True,
        gradient_checkpointing=True,
        max_length=1280,
        beta=0.1,
        loss_type="sigmoid",
        precompute_ref_log_probs=False,
        report_to="none",
        output_dir=r"E:\glimmer-mvp\output-web-v1-dpo\trainer",
    ),
    train_dataset=ds,
    processing_class=tokenizer,
)
print("DPOTrainer created.", flush=True)
print("peft adapters after trainer init:", list(model.peft_config.keys()) if hasattr(model, "peft_config") else "?", flush=True)
n_train2 = sum(p.numel() for p in model.parameters() if p.requires_grad)
print("trainable params after trainer init:", n_train2, flush=True)
assert n_train2 > 0, "NO TRAINABLE PARAMS after trainer init!"
# The trainer-created "ref" adapter must be frozen (it is the SFT reference).
n_ref_train = sum(p.numel() for n, p in model.named_parameters() if "ref" in n and p.requires_grad)
print("trainable params in 'ref' adapter (must be 0):", n_ref_train, flush=True)
assert n_ref_train == 0, "'ref' adapter is trainable -- reference would drift!"
trainer.train()
print("DPO training done.", flush=True)

peak = torch.cuda.max_memory_allocated() / (1024 ** 3)
print(f"PEAK VRAM: {peak:.2f} GiB", flush=True)
print(f"elapsed: {(time.time() - t0) / 60:.1f} min", flush=True)

print(f"saving DPO adapter to {OUT} ...", flush=True)
model.save_pretrained(OUT)
tokenizer.save_pretrained(OUT)
print("DPO adapter saved.", flush=True)
print("=== DPO TRAINING COMPLETE ===", flush=True)
