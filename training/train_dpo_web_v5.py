#!/usr/bin/env python3
"""Glimmer DPO step (Phase 8): DPO on the 20 Phase-8 turn-continuation pairs,
on top of the web-v5 SFT adapter (standard SFT -> DPO pipeline).
- Base for DPO: web-v5 SFT adapter (E:\\glimmer-mvp\\output-web-v5\\adapter),
  loaded via FastModel.from_pretrained(adapter_path) -- base resolved from
  adapter_config.json. NOT fresh from base: the SFT knowledge (tool format,
  browsing trajectories, continuation SFT) must be retained; DPO refines
  preferences on top. Web-v5 (not web-v2) is the base because web-v5 is the
  model that EXHIBITS the target failure (turn continuation / announce-and-
  stop) most clearly; DPO works best on-policy, refining the model that
  already produces the relevant behaviour. Web-v2 stays untouched as fallback.
- Reference model: TRL 1.15 PEFT path. With precompute_ref_log_probs=True
  (the Nov 17 post-mortem fix for the 652s/step pathology), the reference log
  probs are computed ONCE over the dataset before training (PEFT: the
  reference is recovered by disabling the adapter), and the ref model is NOT
  kept in memory during training -- removing the per-step ref forward that
  was suspected of interacting with the fused-LM-head + gradient-
  checkpointing path. This should cut both step time AND peak VRAM (Nov 17
  DPO peaked 24,060 MiB with the ref in memory; SFT at seq 2304 peaked
  21.65 GiB).
- Seq: max_length=2048 (measured with the real tokenizer: max prompt+chosen
  1875 tok, max prompt+rejected 1512 tok; 16/20 pairs fit 1280, 4 need more).
  No truncation expected at 2048.
- Hyperparams: beta=0.1 (TRL default), LR 5e-5, 3 epochs, batch 1, grad
  accum 2 (20 pairs * 3 / 2 = 30 optimizer steps), loss sigmoid, optim
  paged_adamw_8bit, bf16, gradient checkpointing on.
Usage: train_dpo_web_v5.py [data_jsonl] [epochs] [out_adapter_dir]
Defaults: phase8-dpo.jsonl, 3 epochs, output-web-v5-dpo\\adapter.
"""
import os
# Force eager mode: the torch inductor/triton path is broken for this model
# (misaligned-address CUDA error). Set BEFORE importing torch.
os.environ["TORCHDYNAMO_DISABLE"] = "1"
os.environ["TORCHINDUCTOR_DISABLE"] = "1"
import json, sys, time
import torch
try:
    torch._dynamo.config.disable = True
except Exception:
    pass
from datasets import Dataset

BASE = r"E:\glimmer-mvp\base"
SFT_ADAPTER = r"E:\glimmer-mvp\output-web-v5\adapter"
DATA = sys.argv[1] if len(sys.argv) > 1 else r"E:\glimmer-mvp\data\glimmer-phase8-dpo.jsonl"
EPOCHS = float(sys.argv[2]) if len(sys.argv) > 2 else 3
OUT = sys.argv[3] if len(sys.argv) > 3 else r"E:\glimmer-mvp\output-web-v5-dpo\adapter"
os.makedirs(OUT, exist_ok=True)

t0 = time.time()
print("=== Glimmer DPO step (glimmer-web-v5-dpo, Phase 8) ===", flush=True)
print("sft adapter:", SFT_ADAPTER, flush=True)
print("data:", DATA, flush=True)
print("epochs:", EPOCHS, flush=True)
print("out:", OUT, flush=True)
print("precompute_ref_log_probs: True", flush=True)
print("max_length: 2048", flush=True)
print("cuda:", torch.cuda.is_available(), torch.cuda.get_device_name(0) if torch.cuda.is_available() else "none", flush=True)

from unsloth import FastModel

print("loading SFT adapter (base from adapter_config.json, 4-bit)...", flush=True)
model, tokenizer = FastModel.from_pretrained(
    model_name=SFT_ADAPTER,
    max_seq_length=2048,
    load_in_4bit=True,
    dtype=None,
)
print("SFT adapter loaded.", flush=True)
print("peft adapters:", list(model.peft_config.keys()) if hasattr(model, "peft_config") else "NO peft_config", flush=True)
# NOTE: do NOT pre-load a "ref" adapter here. Unsloth's DPOTrainer creates it
# itself during DPOTrainer.__init__ (model.add_adapter("ref", default_config)
# + copies the "default" adapter weights into it), so a manual "ref" load
# collides ("Adapter with name 'ref' already exists") -- that killed the
# Nov 17 attempt 1. With precompute_ref_log_probs=True the trainer may skip
# keeping a ref adapter at all (ref log-probs are precomputed once, then the
# ref is dropped); either way, do not create one manually.
model.set_adapter("default")
print("active adapter:", model.active_adapter if hasattr(model, "active_adapter") else "?", flush=True)

# Explicit trainable state: only the "default" (policy) LoRA is trainable;
# the "ref" LoRA (if created) and the base model are frozen.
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

print("starting DPO (beta 0.1, lr 5e-5, epochs %s, batch 1, grad accum 2, precompute_ref_log_probs=True)..." % EPOCHS, flush=True)
trainer = DPOTrainer(
    model=model,
    ref_model=None,
    args=DPOConfig(
        per_device_train_batch_size=1,
        gradient_accumulation_steps=2,
        num_train_epochs=EPOCHS,
        learning_rate=5e-5,
        lr_scheduler_type="cosine",
        warmup_ratio=0.1,
        logging_steps=1,
        save_strategy="no",
        optim="paged_adamw_8bit",
        bf16=True,
        gradient_checkpointing=True,
        max_length=2048,
        beta=0.1,
        loss_type="sigmoid",
        precompute_ref_log_probs=True,
        report_to="none",
        output_dir=os.path.join(os.path.dirname(OUT), "trainer"),
    ),
    train_dataset=ds,
    processing_class=tokenizer,
)
print("DPOTrainer created.", flush=True)
print("peft adapters after trainer init:", list(model.peft_config.keys()) if hasattr(model, "peft_config") else "?", flush=True)
n_train2 = sum(p.numel() for p in model.parameters() if p.requires_grad)
print("trainable params after trainer init:", n_train2, flush=True)
assert n_train2 > 0, "NO TRAINABLE PARAMS after trainer init!"
# The trainer-created "ref" adapter (if any) must be frozen (it is the SFT reference).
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
