"""Task 4.3: one creative prompt, 5 runs per setting: temperature 0 / 0.7 / 1.2, then top-p 0.3 / 0.95."""
import json
import re
import sys
from itertools import combinations
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "common"))
sys.stdout.reconfigure(encoding="utf-8", line_buffering=True)

from llm import ask_batch

PROMPT = "Write a one-sentence slogan for a bakery run by robots."
SETTINGS = [(0, 1.0), (0.7, 1.0), (1.2, 1.0), (1.0, 0.3), (1.0, 0.95)]


def overlap(texts):
    """Average share of words that two runs have in common (1.0 = identical)."""
    sets = [set(re.findall(r"\w+", t.lower())) for t in texts]
    pairs = list(combinations(sets, 2))
    return sum(len(a & b) / max(1, len(a | b)) for a, b in pairs) / len(pairs)


print("Prompt:", PROMPT)
saved = []
for temperature, top_p in SETTINGS:
    answers, _, _ = ask_batch([PROMPT] * 5, temperature=temperature, top_p=top_p,
                              max_new_tokens=40, seed=7)
    saved.append({"temperature": temperature, "top_p": top_p, "answers": answers})
    print(f"\ntemperature {temperature}, top-p {top_p}: {len(set(answers))} different answers of 5, "
          f"word overlap {overlap(answers):.2f}")
    for a in answers:
        print("  -", a.replace("\n", " "))
(HERE / "results/sampling.json").write_text(json.dumps(saved, indent=1, ensure_ascii=False), "utf-8")
