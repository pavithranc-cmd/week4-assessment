"""Task 4.5: 3 deliberately bad prompts, each rewritten and checked by a program.

Rewrites 1 and 2 failed for prompts 1 and 2, so there is a third round. All versions are kept.

    python rewrites.py                 run everything
    python rewrites.py "rewrite 3"     run only the versions whose name contains this text
"""
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "common"))
sys.stdout.reconfigure(encoding="utf-8", line_buffering=True)

from llm import ask

NOTE = ("customer called 3pm router BN-20417 broken since tuesday, sent new one, arrives thursday, "
        "she was angry, said thanks at the end")
sentences = lambda t: len(re.findall(r"[.!?](?:\s|$)", t))

CASES = [
    {"problem": "No facts, audience or length",
     "bad": "Write something about refunds.",
     "rewrite 1": "Write a reply to a BrightNet customer who asks how refunds work. Use only these facts: "
             "refunds take 5 working days; the money goes back to the original card. "
             "Write exactly 2 polite sentences.",
     # shorter job: the facts are given as text to rephrase, not as rules to remember
     "rewrite 2": "Rewrite these two facts as a short, polite reply to a customer. Keep every detail.\n\n"
                  "Facts: Refunds take 5 working days. The money goes back to the original card.",
     # the customer's question plus the policy text, so the model only has to answer from it
     "rewrite 3": "A customer asks: How long does a refund take, and where does the money go?\n\n"
                  "Our policy: Refunds take 5 working days and go back to the original card.\n\n"
                  "Answer the customer in one or two polite sentences.",
     "goal": "names 5 working days and the original card, at most 3 sentences",
     "check": lambda a: bool(re.search(r"\b(5|five)\b", a)) and "original" in a.lower() and sentences(a) <= 3},
    {"problem": "Does not say what 'fix' means",
     "bad": f"Fix this: {NOTE}",
     "rewrite 1": "Rewrite this call note as 3 bullet points for a colleague: Problem, Action, Next step. "
             f"Keep the router number and the days. Leave out the customer's mood.\n\nNote: {NOTE}",
     # one worked example (a different call) shows the format and what to keep
     "rewrite 2": "Turn the call note into 3 lines: Problem, Action, Next step. Copy device numbers and days "
                  "exactly. Leave out the customer's mood.\n\n"
                  "Note: customer called 10am modem BN-11350 dead since sunday, booked engineer, comes friday, "
                  "he was upset\n"
                  "Problem: Modem BN-11350 has not worked since Sunday.\nAction: We booked an engineer.\n"
                  "Next step: The engineer comes on Friday.\n\n"
                  f"Note: {NOTE}",
     # no example to copy: a form that says what belongs on each line
     "rewrite 3a": "Fill in this form from the call note. Leave out the customer's mood.\n\n"
                   f"Call note: {NOTE}\n\nForm:\n"
                   "Problem: [device, number, broken since which day]\n"
                   "Action: [what we sent]\nNext step: [what arrives and on which day]",
     # the example again, but clearly separated from the real note
     "rewrite 3b": "Here is an example.\n<example>\nNote: modem BN-11350 dead since sunday, booked engineer, "
                   "comes friday, he was upset\nProblem: Modem BN-11350 has not worked since Sunday.\n"
                   "Action: We booked an engineer.\nNext step: The engineer comes on Friday.\n</example>\n\n"
                   "Now write the 3 lines (Problem, Action, Next step) for this note only. "
                   f"Leave out the customer's mood.\n<note>\n{NOTE}\n</note>",
     "goal": "3 labelled points, router number and both days kept, mood left out",
     "check": lambda a: all(w in a.lower() for w in ("problem", "action", "next step", "bn-20417", "tuesday", "thursday"))
              and "angry" not in a.lower()},
    {"problem": "Vague question with no answer format",
     "bad": "Is this one bad? The internet has been down in our whole building since this morning.",
     "rewrite 1": "Does this ticket say that the customer has no internet at all? Answer with one word, Yes or No.\n\n"
             "Ticket: The internet has been down in our whole building since this morning.",
     "goal": "exactly 'Yes', so that a program can use it",
     "check": lambda a: a.strip().rstrip(".").lower() == "yes"},
]

only = sys.argv[1] if len(sys.argv) > 1 else ""
path = HERE / "results/rewrites.json"
saved = json.loads(path.read_text("utf-8")) if only else [{} for _ in CASES]
bad_ok = fixed_ok = 0
for i, (c, row) in enumerate(zip(CASES, saved), 1):
    print(f"\n{i}. {c['problem']}\n   Goal: {c['goal']}")
    row.update(problem=c["problem"], goal=c["goal"])
    versions = [k for k in c if k == "bad" or k.startswith("rewrite")]
    for kind in versions:
        if only in kind:
            r = ask(c[kind], max_new_tokens=130)
            row[kind] = {"prompt": c[kind], "answer": r["answer"], "tokens_out": r["tokens_out"],
                         "passed": c["check"](r["answer"])}
        r = row[kind]
        print(f"   [{kind}] {'PASS' if r['passed'] else 'FAIL'}, {r['tokens_out']} tokens out"
              f"\n      Prompt: {r['prompt']!r}\n      Answer: {r['answer']!r}")
    bad_ok += row["bad"]["passed"]
    fixed_ok += any(row[k]["passed"] for k in versions if k != "bad")
path.write_text(json.dumps(saved, indent=1, ensure_ascii=False), "utf-8")
print(f"\nBad prompts: {bad_ok}/3 reach the goal | Prompts with a rewrite that reaches it: {fixed_ok}/3")
