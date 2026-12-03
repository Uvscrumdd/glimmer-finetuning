#!/usr/bin/env python3
"""Convert the custom-merged bf16 HF model to GGUF Q4_K_M.

Mirrors Unsloth's own save_pretrained_gguf flow (see unsloth/save.py), but
on the ALREADY-MERGED model dir produced by merge_custom_dpo.py -- no model
loading, no merge step, no 4-bit round-trip:
  [1] convert_to_gguf (unsloth_zoo.llama_cpp) HF dir -> BF16 GGUF (+ mmproj)
  [2] quantize_gguf BF16 GGUF -> Q4_K_M (llama-quantize binary)
Disk sequence (D: ~133 GB free): merged bf16 (60 GB) + BF16 GGUF (60 GB)
would leave too little room for the Q4 file, so the merged bf16 dir is
deleted AFTER the BF16 GGUF is verified, and the BF16 GGUF is deleted AFTER
the Q4 file is verified. Kept at the end: base.Q4_K_M.gguf + base.BF16-mmproj.gguf.

Run from D:\\glimmer-mvp\\output-capability-v10\\gguf_gguf as CWD (the converter
writes to the CWD when no staging folder is given).
"""
import os
import sys
import time
import shutil

os.environ["TORCHDYNAMO_DISABLE"] = "1"
os.environ["TORCHINDUCTOR_DISABLE"] = "1"
# unsloth_zoo/__init__.py raises unless UNSLOTH_IS_PRESENT is set; importing
# the `unsloth` package sets it, but we only need the zoo's GGUF helpers.
# Unsloth IS installed in this venv (training/merges used it) -- set the flag
# directly instead of importing all of unsloth.
os.environ["UNSLOTH_IS_PRESENT"] = "1"

MERGED_DIR = r"D:\glimmer-mvp\output-capability-v10\merged-bf16"
GGUF_DIR = r"D:\glimmer-mvp\output-capability-v10\gguf_gguf"  # D: 159 GB free after deleting soup-v1/v2 GGUFs; E: only 63 GB

def log(msg):
    print(f"[{time.strftime('%H:%M:%S')}] {msg}", flush=True)

def disk_free_gb(path):
    total, used, free = shutil.disk_usage(path)
    return free / 1e9

def main():
    t0 = time.time()
    os.makedirs(GGUF_DIR, exist_ok=True)
    os.chdir(GGUF_DIR)
    log(f"D: free before conversion: {disk_free_gb(GGUF_DIR):.1f} GB")
    assert os.path.isdir(MERGED_DIR), f"merged dir missing: {MERGED_DIR}"
    assert os.path.exists(os.path.join(MERGED_DIR, "config.json"))
    assert disk_free_gb(GGUF_DIR) > 70, "not enough D: space for BF16 GGUF"

    from unsloth_zoo.llama_cpp import (
        _download_convert_hf_to_gguf,
        convert_to_gguf,
        quantize_gguf,
        use_local_gguf,
    )

    log("[1] converting merged bf16 HF dir to BF16 GGUF...")
    with use_local_gguf():
        converter_path, text_archs, vision_archs = _download_convert_hf_to_gguf()
        log(f"converter: {converter_path}")
        initial_files, is_vlm_update = convert_to_gguf(
            model_name="base",
            input_folder=MERGED_DIR,
            model_dtype="bf16",
            quantization_type="bf16",
            converter_location=converter_path,
            supported_text_archs=text_archs,
            supported_vision_archs=vision_archs,
            is_vlm=True,
            is_gpt_oss=False,
            max_shard_size="50GB",
            print_output=True,
        )
    log(f"initial files: {initial_files} (is_vlm_update={is_vlm_update})")
    for fp in initial_files:
        assert os.path.exists(fp), f"converter output missing: {fp}"
        log(f"  exists: {fp} ({os.path.getsize(fp)/1e9:.2f} GB)")
    text_bf16 = sorted(f for f in initial_files
                       if "mmproj" not in os.path.basename(f).lower())
    mmproj = [f for f in initial_files if "mmproj" in os.path.basename(f).lower()]
    assert len(text_bf16) >= 1, f"expected >=1 text GGUF, got {text_bf16}"
    assert len(mmproj) == 1, f"expected 1 mmproj GGUF, got {mmproj}"
    # The text model may be sharded (max_shard_size 50GB -> 2 shards);
    # llama-quantize follows split shards from the FIRST shard.
    text_bf16 = text_bf16[0]
    log(f"text BF16 GGUF: {text_bf16}")
    log(f"mmproj GGUF: {mmproj}")

    # free the 60 GB merged bf16 dir BEFORE quantizing (need room for Q4)
    log("deleting merged bf16 HF dir (regenerable from base + adapter)...")
    shutil.rmtree(MERGED_DIR)
    log(f"D: free after deleting merged dir: {disk_free_gb(GGUF_DIR):.1f} GB")

    log("[2] quantizing BF16 GGUF to Q4_K_M (llama-quantize)...")
    q4_path = os.path.join(GGUF_DIR, "base.Q4_K_M.gguf")
    quantize_gguf(
        input_gguf=text_bf16,
        output_gguf=q4_path,
        quant_type="q4_k_m",
        print_output=True,
    )
    assert os.path.exists(q4_path), "Q4_K_M output missing"
    log(f"Q4_K_M: {q4_path} ({os.path.getsize(q4_path)/1e9:.2f} GB)")
    mmproj = mmproj[0]  # list -> single path (Phase 9 fix: exists() needs a str, not a list)
    assert os.path.exists(mmproj), "mmproj missing after quantize"
    log(f"mmproj: {mmproj} ({os.path.getsize(mmproj)/1e9:.2f} GB)")

    # delete the BF16 intermediate shards (Q4 + mmproj are what ollama needs)
    log("deleting BF16 GGUF intermediate shards...")
    for _sh in sorted(f for f in initial_files if "mmproj" not in os.path.basename(f).lower()):
        os.remove(_sh)
        log(f"  removed {_sh}")
    log(f"D: free at end: {disk_free_gb(GGUF_DIR):.1f} GB")
    log("final files in gguf dir:")
    for fn in sorted(os.listdir(GGUF_DIR)):
        log(f"  {fn} ({os.path.getsize(os.path.join(GGUF_DIR, fn))/1e9:.2f} GB)")
    log(f"elapsed {(time.time()-t0)/60:.1f} min")
    log("=== GGUF CONVERSION COMPLETE ===")

if __name__ == "__main__":
    main()

