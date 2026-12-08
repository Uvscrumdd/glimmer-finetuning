"""Adapter finiteness scan (same check Track A ran for v16):
every tensor in adapter_model.safetensors must be finite."""
import sys
import torch
from safetensors import safe_open

path = r"E:\glimmer-mvp\output-capability-v13\adapter\adapter_model.safetensors"
n = 0
bad = 0
maxabs = 0.0
with safe_open(path, framework="pt") as f:
    for k in f.keys():
        t = f.get_tensor(k)
        n += 1
        if not bool(torch.isfinite(t.float()).all()):
            bad += 1
            print("NON-FINITE:", k, flush=True)
        m = float(t.float().abs().max())
        if m > maxabs:
            maxabs = m
print(f"tensors={n} non_finite={bad} max|w|={maxabs:.4f}", flush=True)
sys.exit(1 if bad else 0)
