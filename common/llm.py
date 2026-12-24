"""Local chat model (Qwen2.5-0.5B-Instruct on CPU, no API key) used by Tasks 2 and 4.

ask()        one prompt, temperature 0 (greedy: always take the most likely token)
ask_json()   same, but in "JSON mode": tokens that would break JSON syntax are skipped.
             Like the API feature, this guarantees JSON *syntax*, not the right fields.
ask_batch()  several prompts in one pass; can sample with temperature and top_p

bfloat16 halves the memory (about 1 GB), which this 4 GB laptop needs.
"""
import copy
import os
import time

os.environ.setdefault("HF_HUB_OFFLINE", "1")  # the model is already downloaded

import torch
from transformers import AutoModelForCausalLM, AutoTokenizer

from json_prefix import json_prefix_state

MODEL_ID = "Qwen/Qwen2.5-0.5B-Instruct"
torch.set_num_threads(os.cpu_count() or 4)
tok = AutoTokenizer.from_pretrained(MODEL_ID, padding_side="left")
model = AutoModelForCausalLM.from_pretrained(MODEL_ID, dtype=torch.bfloat16).eval()
SPECIAL = set(tok.all_special_ids)
STOP = {tok.eos_token_id, tok.convert_tokens_to_ids("<|im_end|>")}
_cache = {}  # the last shared prompt prefix, already processed


def messages(user, system=None):
    out = [{"role": "system", "content": system}] if system else []
    return out + [{"role": "user", "content": user}]


def _ids(text):
    return tok(text, return_tensors="pt", add_special_tokens=False)["input_ids"]


def _prefill(ids, prefix_text):
    """Process the prompt. If many prompts start with prefix_text, process that part once."""
    past, start = None, 0
    if prefix_text:
        prefix = _ids(prefix_text)
        n = prefix.shape[1]
        if n < ids.shape[1] and torch.equal(ids[0, :n], prefix[0]):
            if prefix_text not in _cache:
                _cache.clear()
                _cache[prefix_text] = model(prefix, use_cache=True, logits_to_keep=1).past_key_values
            past, start = copy.deepcopy(_cache[prefix_text]), n
    out = model(ids[:, start:], past_key_values=past, use_cache=True, logits_to_keep=1)
    return out.logits[0, -1], out.past_key_values


@torch.no_grad()
def _greedy(user, system, max_new_tokens, prefix, json_mode):
    text_in = tok.apply_chat_template(messages(user, system), add_generation_prompt=True, tokenize=False)
    prefix_text = None
    if prefix:  # everything in the chat text up to the end of `prefix`
        prefix_text = text_in[: text_in.index(prefix) + len(prefix)]
    ids = _ids(text_in)
    t0 = time.perf_counter()
    logits, past = _prefill(ids, prefix_text)
    out, text = [], ""
    for _ in range(max_new_tokens):
        if json_mode:
            nxt = None
            for t in torch.argsort(logits, descending=True)[:3000].tolist():
                piece = tok.decode([t])
                if t in SPECIAL or not piece or "\ufffd" in piece:
                    continue
                if json_prefix_state(text + piece) != "invalid":
                    nxt = t
                    text += piece
                    break
            if nxt is None:
                break
        else:
            nxt = int(logits.argmax())
            if nxt in STOP:
                break
        out.append(nxt)
        if json_mode and json_prefix_state(text) == "complete":
            break
        step = model(torch.tensor([[nxt]]), past_key_values=past, use_cache=True)
        logits, past = step.logits[0, -1], step.past_key_values
    return {"answer": tok.decode(out, skip_special_tokens=True).strip(),
            "tokens_in": ids.shape[1], "tokens_out": len(out),
            "seconds": round(time.perf_counter() - t0, 1)}


def ask(user, system=None, max_new_tokens=200, prefix=None):
    return _greedy(user, system, max_new_tokens, prefix, json_mode=False)


def ask_json(user, system=None, max_new_tokens=200, prefix=None):
    return _greedy(user, system, max_new_tokens, prefix, json_mode=True)


@torch.no_grad()
def ask_batch(users, system=None, temperature=0.0, top_p=1.0, max_new_tokens=200, seed=0):
    """Answers for several prompts at once. Returns (answers, output token counts, seconds)."""
    texts = [tok.apply_chat_template(messages(u, system), add_generation_prompt=True, tokenize=False)
             for u in users]
    enc = tok(texts, return_tensors="pt", padding=True, add_special_tokens=False)
    if temperature == 0:
        mode = dict(do_sample=False, temperature=None, top_p=None, top_k=None)
    else:
        torch.manual_seed(seed)
        mode = dict(do_sample=True, temperature=temperature, top_p=top_p, top_k=0)
    t0 = time.perf_counter()
    out = model.generate(**enc, **mode, max_new_tokens=max_new_tokens,
                         repetition_penalty=1.0, pad_token_id=tok.pad_token_id)
    new = out[:, enc["input_ids"].shape[1]:]
    counts = [sum(int(t) not in SPECIAL for t in row) for row in new]
    return ([a.strip() for a in tok.batch_decode(new, skip_special_tokens=True)],
            counts, round(time.perf_counter() - t0, 1))
