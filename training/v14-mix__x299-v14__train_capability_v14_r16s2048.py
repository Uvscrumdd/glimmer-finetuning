"""Glimmer QLoRA SFT training (Unsloth) -> glimmer-ebay-v14 (capability run, Nov 29 2026).
PHASE 20 (STaR-style self-training), memory-headroom variant.
Dataset: glimmer-phase20-sft-2040.jsonl â€” the 140-example mix (40 verified Phase 19 trajectories + 100 pool rows
from the Phase 18 training file) filtered to rendered examples <=2040 tok
(135 kept, 5 dropped: the 3 turn-count-bound E trajectories, 6409/10378/2525
tok, plus 2 long H/Q rows). P19 E survivors in training: 1 honest_stop
(E860061058907-a6); the sole recovered E trajectory (E137830347572-a1,
14 attempts) could not fit seq 2048 whole and was dropped, never compressed.. Settings: train FRESH FROM BASE, QLoRA r16 alpha 32,
seq 2048, batch 1, grad accum 8, LR 2e-4, 3 epochs, vision frozen,
bf16 compute.
WHY THIS VARIANT (Nov 19 ~23:45, resume coordinator): four consecutive
attempts (r32 x3, r16 x1) died at/after step 3 with VRAM pegged at the
24.1 GB ceiling and the log frozen â€” the longest trajectory windows push
past dedicated VRAM into WDDM shared-memory paging and never recover.
This variant buys headroom two ways: seq 2304 -> 2048 with the long tail
filtered out (no truncated trajectories), and the launcher sets
PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True. Everything else is
identical to the r16 script; the Phase 16 intervention is the DATA.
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

BASE = r"D:\glimmer-mvp\base-sharded"
DATA = r"E:\glimmer-mvp\data\glimmer-capability-v14-sft-2040.jsonl"
OUT = r"E:\glimmer-mvp\output-capability-v14\adapter"
MAXLEN = 2048
os.makedirs(OUT, exist_ok=True)

t0 = time.time()
print("=== Glimmer QLoRA SFT training (glimmer-ebay-v14 capability run, r16s2048, Phase 23 recipe verbatim) ===", flush=True)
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
ds = Dataset.from_list(rows)

from trl import SFTTrainer, SFTConfig

print("starting training (3 epochs, batch 1, grad accum 8, lr 2e-4)...", flush=True)

class ProbeTrainer(SFTTrainer):
    # Phase 23 NaN-guard: three runs (Phase 21 x2, Phase 22) died when a single
    # micro-batch's backward produced NaN grads (bf16/4-bit marginal numerics,
    # trajectory-dependent; the same examples train clean in other runs).
    # After each substep's backward, scan accumulated grads; if any NaN/Inf is
    # present, zero all grads so the poisoned micro-batch (and this step's
    # partial accumulation) cannot reach the optimizer, log the save, and
    # continue. The step proceeds on the remaining substeps' grads.
    def training_step(self, model, inputs, *args, **kwargs):
        loss = super().training_step(model, inputs, *args, **kwargs)
        self._mb = getattr(self, "_mb", 0) + 1
        bad = 0
        for n, p in model.named_parameters():
            if p.grad is not None and (bool(torch.isnan(p.grad).any()) or bool(torch.isinf(p.grad).any())):
                bad += 1
                break
        if bad:
            self._guard_fires = getattr(self, "_guard_fires", 0) + 1
            with torch.no_grad():
                for p in model.parameters():
                    if p.grad is not None:
                        p.grad.zero_()
            seqlen = -1
            try:
                seqlen = int(inputs["input_ids"].shape[-1])
            except Exception:
                pass
            print(f"NAN-GUARD fired at MB {self._mb} (fire #{self._guard_fires}): grads zeroed, seqlen={seqlen}, loss={float(loss)}", flush=True)
        return loss

trainer = ProbeTrainer(
    model=model,
    tokenizer=tokenizer,
    train_dataset=ds,
    args=SFTConfig(
        dataset_text_field="text",
        per_device_train_batch_size=1,
        gradient_accumulation_steps=8,
        num_train_epochs=3,
        learning_rate=1e-4,
        max_grad_norm=1.0,
        logging_steps=1,
        save_strategy="no",
        optim="paged_adamw_8bit",
        bf16=True,
        max_seq_length=MAXLEN,
        report_to="none",
        output_dir=r"E:\glimmer-mvp\output-capability-v14\trainer",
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
print("=== SFT TRAINING COMPLETE (glimmer-ebay-v14) ===", flush=True)


