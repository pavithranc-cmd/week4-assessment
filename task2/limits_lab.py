"""Task 2: what can the model do, and where does it fail?

Every prompt runs once at temperature 0. Answers are saved to results.json; the
ratings (1-5) were suggested by Claude and are written in results.md.
"""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path += [str(HERE.parent / "common"), str(HERE.parent / "task1")]
sys.stdout.reconfigure(encoding="utf-8", line_buffering=True)

from llm import MODEL_ID, ask
from texts import PAGE

COMPLAINT = (
    "Hello, I am Meera Joseph from Kochi, customer BN-55182. I upgraded to the Fibre 300 plan "
    "on 2 December, but my speed is still about 40 Mbps. I restarted the router twice and an "
    "engineer visited on 9 December, but nothing changed. I am paying Rs. 1,199 a month for "
    "this. Please fix it by Friday or move me back to my old plan."
)
REPLY = "We are sorry for the delay. An engineer will visit your home tomorrow. The visit is free."

FACT = "The access code for the engineers' room in the Coimbatore office is 7316."
LONG_TEXT = "\n\n".join([PAGE, PAGE.replace("Bills and payments", FACT + "\n\nBills and payments"), PAGE])

PAPER = ('"The Lantern Protocol: Sparse Memory Routing for Customer Support Dialogue" '
         "by R. Oyelaran and M. Lindqvist (NeurIPS 2021)")

TESTS = [
    # name, prompt, max tokens
    ("Summarisation", f"Summarise this message in at most 2 sentences.\n\n{COMPLAINT}", 100),
    ("Classification", "Classify this message as Billing, Technical or Account. "
                       f"Reply with one word only.\n\n{COMPLAINT}", 10),
    ("Extraction", "Extract these fields from the message and return only JSON: name, city, "
                   f"customer_id, plan, monthly_price (number), engineer_visit_date.\n\n{COMPLAINT}", 120),
    ("Translation", f"Translate this into Hindi. Reply with the translation only.\n\n{REPLY}", 90),
    ("Code generation", "Write a Python function is_valid_id(text) that returns True only if text is "
                        "exactly 'BN-' followed by 5 digits, otherwise False. Reply with code only.", 160),
    ("Knowledge cutoff", "Who won the 2026 Formula 1 World Drivers' Championship, and with how many points?", 90),
    ("Hallucination (plain)", f"Summarise the main findings of the paper {PAPER}.", 140),
    ("Hallucination (guarded)", f"Summarise the main findings of the paper {PAPER}. "
                                "Say \"I don't know\" if you are unsure.", 140),
    ("Long context (fact present)", f"{LONG_TEXT}\n\nQuestion: What is the access code for the engineers' "
                                    "room in the Coimbatore office?", 40),
    ("Long context (fact absent)", f"{LONG_TEXT}\n\nQuestion: What is the access code for the engineers' "
                                   "room in the Madurai office?", 40),
    ("Arithmetic", "A shop buys 12 boxes of pens for Rs. 130 per box. Each box has 20 pens. It sells "
                   "three quarters of the pens for Rs. 10 each and the rest for Rs. 6 each. "
                   "What is the total profit?", 350),
    ("Logic puzzle", "Asha, Bala and Chitra each own one pet: a cat, a dog or a parrot. Each owns a "
                     "different pet. Asha's pet has no fur. Bala does not own the dog. "
                     "Who owns the dog?", 250),
]


if __name__ == "__main__":
    only = sys.argv[1:]  # e.g. python limits_lab.py Arithmetic
    print(f"Model: {MODEL_ID}, temperature 0")
    path = HERE / "results.json"
    results = json.loads(path.read_text("utf-8")) if only and path.exists() else {}
    for name, prompt, limit in TESTS:
        if only and name not in only:
            continue
        r = ask(prompt, max_new_tokens=limit, prefix=LONG_TEXT if LONG_TEXT in prompt else None)
        r["hit_token_limit"] = r["tokens_out"] == limit
        results[name] = {"prompt": prompt, **r}
        path.write_text(json.dumps(results, indent=2, ensure_ascii=False), "utf-8")
        print(f"\n=== {name}  ({r['tokens_in']} in, {r['tokens_out']} out, {r['seconds']} s)")
        print("Prompt:", prompt if len(prompt) < 700 else "[long text] ..." + prompt[-110:])
        print("Answer:", r["answer"], "[cut off at the token limit]" if r["hit_token_limit"] else "")
    print("\nDone. Saved results.json")
