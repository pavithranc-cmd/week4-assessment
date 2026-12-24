"""Task 3c: an encoder-only model (BERT) and a decoder-only model (GPT-2)."""
import os
import sys

os.environ.setdefault("HF_HUB_OFFLINE", "1")  # both models are already downloaded
sys.stdout.reconfigure(encoding="utf-8")

from transformers import pipeline

print("BERT fill-mask (encoder: sees the words on both sides of the gap)")
fill = pipeline("fill-mask", model="bert-base-uncased")
for text in ("The customer asked for a [MASK] because the bill was wrong.",
             "The customer asked for a [MASK] because the soup was cold."):
    print(" ", text)
    for r in fill(text, top_k=3):
        print(f"    {r['token_str']:<14}{r['score']:.3f}")
del fill  # free memory before loading the next model

print("\nGPT-2 text-generation (decoder: sees only the words before, adds one token at a time)")
gen = pipeline("text-generation", model="gpt2")
out = gen("The customer asked for a refund because", max_new_tokens=25, do_sample=False,
          pad_token_id=50256)
print(" ", out[0]["generated_text"].replace("\n", " "))
