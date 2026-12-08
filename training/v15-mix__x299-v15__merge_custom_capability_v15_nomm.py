#!/usr/bin/env python3
"""Custom PEFT layer-by-layer merge, no-mmap variant (Phase 16 lineage, capability-v15 / glimmer-ebay-v15).

WHY no-mmap: safe_open().get_tensor() on the base shards crashes in
torch_cpu.dll (0xc0000005, fault offset 0x6655d19 -- the SAME offset as
the Unsloth merge crashes) at the FIRST tensor read, 5x Nov 18 19:02-19:03
(incl. single-threaded and a GPU-math variant -- the crash is in the
mmap-backed get_tensor, not the math: CPU/GPU matmuls and bf16 converts
all pass in isolation, and a plain read of the same bytes works). This
variant reads base tensors with plain file reads + torch.frombuffer
(no memory mapping). Adapter reads still use safe_open (verified fine).

CPU version (Phase 8): Unsloth's merge (FastModel load_in_4bit +
save_pretrained_gguf) crashes deterministically in torch_cpu.dll at
"Merging weights into 16bit: 0%" (Phase 7: 5 crashes, Phase 8: 2 crashes,
same module/offset). The merge works directly on the ORIGINAL bf16 base
safetensors: for each adapted weight W, W_merged = W + (alpha/r) * (B @ A),
computed in fp32 with plain torch ops. Tensors are processed ONE AT A TIME
from memory-mapped shards and streamed to ~4.5 GB output shards, so peak RAM
stays ~6-8 GB (never the full 60 GB model).

Usage:
  merge_custom_webv6_nomm.py [--smoke N]   --smoke N: merge only the first
                                     N adapted tensors in memory (no writes) and exit.
Output: D:\\glimmer-mvp\\output-capability-v15\\merged-bf16\\ (HF dir: sharded
bf16 safetensors + index + config/tokenizer copied from base).
"""
import os
import sys
import json
import struct
import time
import shutil
import argparse

os.environ["TORCHDYNAMO_DISABLE"] = "1"
os.environ["TORCHINDUCTOR_DISABLE"] = "1"
os.chdir(r"D:\glimmer-mvp")

import torch
from safetensors import safe_open
from safetensors.torch import save_file

BASE_DIR = r"D:\glimmer-mvp\base-sharded"
ADAPTER_DIR = r"E:\glimmer-mvp\output-capability-v15\adapter"
ADAPTER_FILE = os.path.join(ADAPTER_DIR, "adapter_model.safetensors")
OUT_DIR = r"D:\glimmer-mvp\output-capability-v15\merged-bf16"
SHARD_BYTES = 4_500_000_000  # ~4.5 GB per output shard

def log(msg):
    print(f"[{time.strftime('%H:%M:%S')}] {msg}", flush=True)

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--smoke", type=int, default=0,
                    help="merge only the first N adapted tensors, write nothing")
    args = ap.parse_args()
    t0 = time.time()

    # ---- adapter config: scaling + target modules -------------------------
    with open(os.path.join(ADAPTER_DIR, "adapter_config.json")) as f:
        acfg = json.load(f)
    scaling = acfg["lora_alpha"] / acfg["r"]
    log(f"adapter: r={acfg['r']} alpha={acfg['lora_alpha']} scaling={scaling} "
        f"targets={acfg['target_modules']} base={acfg['base_model_name_or_path']}")
    assert acfg["base_model_name_or_path"] == BASE_DIR, "adapter base mismatch"
    assert not acfg.get("use_dora"), "DoRA not supported by this script"
    assert not acfg.get("modules_to_save"), "modules_to_save not supported"

    # ---- load adapter (448 MB fp32) and build base_key -> (A, B) ----------
    log("loading adapter safetensors...")
    adapted = {}
    with safe_open(ADAPTER_FILE, framework="pt") as f:
        akeys = list(f.keys())
        for k in akeys:
            if not k.startswith("base_model.model."):
                raise RuntimeError(f"unexpected adapter key prefix: {k}")
            rest = k[len("base_model.model."):]
            if rest.endswith(".lora_A.weight"):
                base_key = rest[:-len(".lora_A.weight")] + ".weight"
                side = "A"
            elif rest.endswith(".lora_B.weight"):
                base_key = rest[:-len(".lora_B.weight")] + ".weight"
                side = "B"
            else:
                raise RuntimeError(f"adapter key is not lora_A/lora_B: {k}")
            adapted.setdefault(base_key, {})[side] = f.get_tensor(k)
    for bk, sides in adapted.items():
        assert set(sides) == {"A", "B"}, f"incomplete LoRA pair for {bk}"
    log(f"adapter tensors: {len(akeys)} -> {len(adapted)} adapted base weights "
        f"({sum(1 for k in adapted if 'language_model' in k)} text, "
        f"{sum(1 for k in adapted if 'vision_tower' in k)} vision)")

    # ---- base index --------------------------------------------------------
    with open(os.path.join(BASE_DIR, "model.safetensors.index.json")) as f:
        index = json.load(f)
    weight_map = index["weight_map"]
    total_size = index.get("metadata", {}).get("total_size", 0)
    log(f"base tensors: {len(weight_map)} total_size={total_size/1e9:.2f} GB "
        f"shards={sorted(set(weight_map.values()))}")
    missing = [bk for bk in adapted if bk not in weight_map]
    assert not missing, f"adapted keys missing from base index: {missing[:5]}"
    # sanity: every adapted base tensor's shape must match A/B
    # No-mmap base reader (Phase 9): safe_open().get_tensor() on the base
    # shards crashes in torch_cpu.dll (0xc0000005, offset 0x6655d19 -- the
    # SAME offset as the Unsloth merge crashes) at the first tensor read,
    # while a plain file read of the same bytes + torch.frombuffer works
    # (verified in diag_merge4.py). Adapter reads via safe_open are fine.
    _base_headers = {}
    def read_base_tensor(bk):
        shard = weight_map[bk]
        if shard not in _base_headers:
            path = os.path.join(BASE_DIR, shard)
            with open(path, "rb") as f:
                n = struct.unpack("<Q", f.read(8))[0]
                _base_headers[shard] = (n, json.loads(f.read(n)))
        n, header = _base_headers[shard]
        meta = header[bk]
        start, end = meta["data_offsets"]
        with open(os.path.join(BASE_DIR, shard), "rb") as f:
            f.seek(8 + n + start)
            data = f.read(end - start)
        return torch.frombuffer(bytearray(data), dtype=torch.bfloat16).reshape(meta["shape"])

    if args.smoke:
        log(f"SMOKE MODE: merging first {args.smoke} adapted tensors, no writes")
        n = 0
        for bk in sorted(adapted):
            if n >= args.smoke:
                break
            A, B = adapted[bk]["A"], adapted[bk]["B"]
            W = read_base_tensor(bk)
            assert W.dtype == torch.bfloat16, f"{bk} dtype {W.dtype}"
            delta = (B @ A) * scaling
            merged = (W.float() + delta).to(torch.bfloat16)
            assert torch.isfinite(merged.float()).all(), f"non-finite in {bk}"
            rel = (delta.abs().mean() / W.float().abs().mean()).item()
            log(f"  {bk}: W {tuple(W.shape)} delta_rel={rel:.4f} "
                f"max|delta|={delta.abs().max():.4f}")
            n += 1
            del W, delta, merged
        log(f"SMOKE OK: {n} adapted tensors merged cleanly in "
            f"{time.time()-t0:.1f}s")
        return

    # ---- full merge --------------------------------------------------------
    os.makedirs(OUT_DIR, exist_ok=True)
    out_buf = {}
    out_bytes = 0
    shard_no = 1
    out_index = {"metadata": {"total_size": 0}, "weight_map": {}}
    n_merged = 0
    n_copied = 0
    delta_rel_sum = 0.0
    max_delta = 0.0

    def flush():
        nonlocal out_buf, out_bytes, shard_no
        if not out_buf:
            return
        path = os.path.join(OUT_DIR, f"model-{shard_no:05d}.safetensors")
        save_file(out_buf, path, metadata={"format": "pt"})
        log(f"  wrote shard {shard_no}: {len(out_buf)} tensors, "
            f"{out_bytes/1e9:.2f} GB -> {path}")
        out_buf = {}
        out_bytes = 0
        shard_no += 1

    keys_in_order = list(weight_map.keys())
    for i, bk in enumerate(keys_in_order):
        W = read_base_tensor(bk)
        if bk in adapted:
            A, B = adapted[bk]["A"], adapted[bk]["B"]
            assert W.dtype == torch.bfloat16, f"{bk} dtype {W.dtype}"
            assert tuple(A.shape) == (acfg["r"], W.shape[1]), f"A shape {bk}"
            assert tuple(B.shape) == (W.shape[0], acfg["r"]), f"B shape {bk}"
            delta = (B @ A) * scaling
            merged = (W.float() + delta).to(torch.bfloat16)
            assert torch.isfinite(merged.float()).all(), f"non-finite in {bk}"
            rel = (delta.abs().mean() / W.float().abs().mean()).item()
            delta_rel_sum += rel
            max_delta = max(max_delta, delta.abs().max().item())
            out_buf[bk] = merged
            n_merged += 1
            del W, delta, merged
        else:
            out_buf[bk] = W
            n_copied += 1
        out_bytes += out_buf[bk].numel() * out_buf[bk].element_size()
        if out_bytes >= SHARD_BYTES:
            flush()
        if (i + 1) % 200 == 0:
            log(f"  progress {i+1}/{len(keys_in_order)} tensors "
                f"(merged {n_merged}, copied {n_copied}) "
                f"elapsed {(time.time()-t0)/60:.1f} min")
    flush()
    n_shards = shard_no - 1

    # rename shards to model-0000X-of-0000N and build the index
    for s in range(1, n_shards + 1):
        src = os.path.join(OUT_DIR, f"model-{s:05d}.safetensors")
        dst = os.path.join(OUT_DIR, f"model-{s:05d}-of-{n_shards:05d}.safetensors")
        os.rename(src, dst)
    # rebuild weight_map with final shard names (order preserved)
    per_shard = {}
    # re-derive: walk keys in order, assign by the same flush boundaries is
    # complex; instead re-read the written shards.
    from safetensors import safe_open as _so
    total = 0
    for s in range(1, n_shards + 1):
        path = os.path.join(OUT_DIR, f"model-{s:05d}-of-{n_shards:05d}.safetensors")
        with _so(path, framework="pt") as f:
            for k in f.keys():
                out_index["weight_map"][k] = os.path.basename(path)
                total += f.get_tensor(k).numel() * f.get_tensor(k).element_size()
    out_index["metadata"]["total_size"] = total
    assert len(out_index["weight_map"]) == len(weight_map), "tensor count mismatch"
    with open(os.path.join(OUT_DIR, "model.safetensors.index.json"), "w") as f:
        json.dump(out_index, f, indent=2)

    # copy config + tokenizer files from base
    for fn in ["config.json", "generation_config.json", "tokenizer.json",
               "tokenizer_config.json", "processor_config.json",
               "chat_template.jinja"]:
        src = os.path.join(BASE_DIR, fn)
        if os.path.exists(src):
            shutil.copy2(src, os.path.join(OUT_DIR, fn))

    log(f"MERGE DONE: {n_merged} merged + {n_copied} copied = "
        f"{n_merged+n_copied} tensors, {n_shards} shards, "
        f"{total/1e9:.2f} GB, mean delta_rel={delta_rel_sum/max(n_merged,1):.4f}, "
        f"max|delta|={max_delta:.4f}, elapsed {(time.time()-t0)/60:.1f} min")

    # ---- verification pass: recompute 3 merged tensors independently -------
    import random
    random.seed(0)
    sample = random.sample(sorted(adapted), 3)
    log("verification: recomputing 3 merged tensors from base + adapter...")
    for bk in sample:
        A, B = adapted[bk]["A"], adapted[bk]["B"]
        W = read_base_tensor(bk)
        expect = (W.float() + (B @ A) * scaling).to(torch.bfloat16)
        shard = out_index["weight_map"][bk]
        with safe_open(os.path.join(OUT_DIR, shard), framework="pt") as f:
            got = f.get_tensor(bk)
        ok = torch.equal(expect, got)
        log(f"  {bk}: {'MATCH' if ok else 'MISMATCH!!!'}")
        assert ok, f"verification failed for {bk}"
    log("VERIFICATION PASSED: 3/3 sampled merged tensors bit-identical")
    log("=== CUSTOM MERGE COMPLETE ===")

if __name__ == "__main__":
    main()

