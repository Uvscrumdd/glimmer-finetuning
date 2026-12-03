#!/usr/bin/env python3
"""Direct adapter test (Phase 7): load base 4-bit + web-v5 LoRA adapter and
generate a first response to a multi-task list prompt, WITHOUT merging to
GGUF and WITHOUT Ollama. This tests whether the adapter itself is stable
(produces a coherent first response with a tool call) or reproduces the
empty-response failure that web-v4 showed in Ollama evals.
If the adapter generates a coherent tool-call response here, the training
fixed the stability issue and only the (environment-blocked) merge stands
between web-v5 and deployment. If it generates empty/garbled output, the
training did NOT fix stability.
"""
import os
os.environ["TORCHDYNAMO_DISABLE"] = "1"
os.environ["TORCHINDUCTOR_DISABLE"] = "1"
import torch
try:
    torch._dynamo.config.disable = True
except Exception:
    pass

from unsloth import FastModel

BASE = r"E:\glimmer-mvp\base"
ADAPTER = r"E:\glimmer-mvp\output-web-v5\adapter"

print("loading web-v5 adapter (Unsloth loads base from adapter_config.json) ...", flush=True)
model, tokenizer = FastModel.from_pretrained(
    model_name=ADAPTER,
    max_seq_length=1280,
    load_in_4bit=True,
    dtype=None,
)
print("adapter loaded.", flush=True)

SYSTEM = (
    "You are a bot that browses the web for the operator using the real OS mouse and the real headed Chrome "
    "on the browser-vm browser VM. Use the vm-browser skill (~/bin/vm-browse <url>) for general pages. "
    "TASK LIST: do ALL assigned tasks in order and report each one -- never skip a task, never stop "
    "after one hard task, never invent a task. If a task is blocked or has no answer, say so explicitly "
    "for that task and move on. Quote titles and facts VERBATIM. Use --reasoning low for tool work."
)
USER = (
    "Using the vm-browser skill, do ALL 3 of these tasks in order and report each one. "
    "1. On Wikipedia, what is the capital of Australia? "
    "2. On MDN, what does String.prototype.trim() return? Report the return value verbatim. "
    "3. On arXiv, what is the title of the most recent paper in cs.AI? "
    "Report all 3 answers, one per task, in order."
)

msgs = [
    {"role": "system", "content": SYSTEM},
    {"role": "user", "content": USER},
]
# NOTE: do NOT call tokenizer(text) positionally -- the FastModel object is
# the MULTIMODAL PROCESSOR and a positional string is treated as an IMAGE
# (crash: "Incorrect image source"). Use apply_chat_template with
# tokenize=True + return_tensors="pt", which tokenizes the text correctly.
# The return may be a BatchEncoding (dict) or a bare tensor depending on
# the transformers version -- handle both.
enc = tokenizer.apply_chat_template(
    msgs, tokenize=True, add_generation_prompt=True, return_tensors="pt"
)
input_ids = enc["input_ids"] if isinstance(enc, dict) else enc
input_ids = input_ids.to("cuda")
n_tok = input_ids.shape[1]
print(f"prompt tokens: {n_tok}", flush=True)

print("generating (greedy, max 512 new tokens) ...", flush=True)
model.eval()
with torch.no_grad():
    out = model.generate(
        input_ids,
        max_new_tokens=512,
        do_sample=False,
        pad_token_id=tokenizer.eos_token_id,
    )
resp = tokenizer.decode(out[0][n_tok:], skip_special_tokens=False)
print("=== RAW RESPONSE (first 2000 chars) ===", flush=True)
print(resp[:2000], flush=True)
print("=== END ===", flush=True)
stripped = resp.replace("<|im_end|>", "").replace("<|endoftext|>", "").strip()
print(f"response chars (excl. end tokens): {len(stripped)}", flush=True)
print(f"EMPTY: {len(stripped) == 0}", flush=True)
print(f"HAS tool-call marker: {'function_calls' in resp or 'invoke' in resp or 'vm-browse' in resp}", flush=True)
