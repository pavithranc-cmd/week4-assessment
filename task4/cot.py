"""Task 4.2: 5 word problems with and without "think step by step", temperature 0."""
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "common"))
sys.stdout.reconfigure(encoding="utf-8", line_buffering=True)

from llm import ask_batch

PROBLEMS = [  # correct answers, with the working
    ("A taxi charges Rs. 50 plus Rs. 12 per km. What does an 18 km trip cost?", 266),                   # 50 + 216
    ("A box has 6 rows of 8 chocolates. 15 are eaten. How many are left?", 33),                         # 48 - 15
    ("A train leaves at 9:40 and arrives at 12:15. How many minutes does the trip take?", 155),         # 2 h 35 min
    ("Ravi has 3 times as many stamps as Tina. Together they have 64. How many does Ravi have?", 48),   # 64 / 4 * 3
    ("A shirt costs Rs. 800. The price is cut by 25%, then Rs. 50 is added for delivery. "
     "What is the final price in rupees?", 650),                                                        # 600 + 50
]
WITHOUT = " Reply with only the final number."
WITH = " Think step by step. Then write the last line as 'Answer: <number>'."


def final_number(text):
    """The number after the last 'Answer:', or else the last number in the text."""
    tail = re.split(r"answer:", text, flags=re.I)[-1]
    nums = re.findall(r"-?\d+(?:\.\d+)?", tail.replace(",", "")) or re.findall(r"-?\d+(?:\.\d+)?", text.replace(",", ""))
    return float(nums[-1]) if nums else None


saved, table = {}, []
for label, suffix, limit in (("without", WITHOUT, 15), ("with", WITH, 320)):
    answers, tokens, secs = ask_batch([q + suffix for q, _ in PROBLEMS], max_new_tokens=limit)
    got = [final_number(a) for a in answers]
    right = sum(g == gold for g, (_, gold) in zip(got, PROBLEMS))
    saved[label] = [{"problem": q, "gold": gold, "got": g, "tokens": n, "answer": a}
                    for (q, gold), g, n, a in zip(PROBLEMS, got, tokens, answers)]
    table.append(got)
    print(f"{label:<8} 'think step by step': {right}/5 correct, "
          f"{sum(tokens) / 5:.0f} output tokens on average, {secs} s for all 5")
(HERE / "results/cot.json").write_text(json.dumps(saved, indent=1, ensure_ascii=False), "utf-8")

print(f"\n{'Problem':<62}{'Correct':>8}{'Without':>9}{'With':>7}")
for (q, gold), a, b in zip(PROBLEMS, *table):
    print(f"{q[:58]:<62}{gold:>8}{a if a is None else f'{a:g}':>9}{b if b is None else f'{b:g}':>7}")
