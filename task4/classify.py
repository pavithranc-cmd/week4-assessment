"""Task 4.1: accuracy of 3 classification prompts on the 15 golden tickets, temperature 0.

A ticket is correct only if the category AND the priority match the golden answer.
An answer that names several categories, such as "Billing|Technical", counts as no answer.

    python classify.py             ask the model, then score
    python classify.py --rescore   score the saved answers again (no model needed)
"""
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "common"))
sys.stdout.reconfigure(encoding="utf-8", line_buffering=True)

CATEGORIES, PRIORITIES = ("Billing", "Technical", "Account"), ("High", "Medium", "Low")
VERSIONS = ("v1", "v2", "v3")
SAVED = HERE / "results/classify.json"


def the_label(text, labels):
    """The one allowed label that the text names, or None if it names none or several."""
    found = {m.capitalize() for m in re.findall(r"\b(" + "|".join(labels) + r")\b", str(text), re.I)}
    return found.pop() if len(found) == 1 else None


def parse(answer):
    """Read (category, priority) from JSON if possible, otherwise from the free text."""
    try:
        data = json.loads(answer)
        return the_label(data.get("category"), CATEGORIES), the_label(data.get("priority"), PRIORITIES)
    except (json.JSONDecodeError, AttributeError):
        return the_label(answer, CATEGORIES), the_label(answer, PRIORITIES)


def ask_all(tickets):
    from llm import ask  # loads the model, so only when it is needed
    saved = {}
    for v in VERSIONS:
        system = (HERE / f"prompts/{v}.txt").read_text("utf-8").strip()
        saved[v] = []
        for t in tickets:
            r = ask("Ticket: " + t["text"], system=system, max_new_tokens=60, prefix=system)
            saved[v].append({"id": t["id"], "answer": r["answer"]})
        SAVED.write_text(json.dumps(saved, indent=1, ensure_ascii=False), "utf-8")
    return saved


if __name__ == "__main__":
    tickets = json.loads((HERE / "data/tickets.json").read_text("utf-8"))
    n = len(tickets)
    saved = json.loads(SAVED.read_text("utf-8")) if "--rescore" in sys.argv else ask_all(tickets)

    cells = {t["id"]: [] for t in tickets}
    for v in VERSIONS:
        both = cat = pri = unclear = 0
        for t, s in zip(tickets, saved[v], strict=True):
            c, p = parse(s["answer"])
            c_ok, p_ok = c == t["category"], p == t["priority"]
            both, cat, pri = both + (c_ok and p_ok), cat + c_ok, pri + p_ok
            unclear += c is None or p is None
            cells[t["id"]].append(f"{c or '?'}/{p or '?'}" + ("" if c_ok and p_ok else " x"))
        print(f"{v}: {both}/{n} ({both / n:.0%})   category only {cat}/{n}, priority only {pri}/{n}, "
              f"no clear answer {unclear}/{n}")

    print(f"\n{'Ticket':<8}{'Golden':<20}{'v1':<22}{'v2':<22}{'v3':<22}(x = wrong, ? = no clear label)")
    for t in tickets:
        print(f"{t['id']:<8}{t['category'] + '/' + t['priority']:<20}" + "".join(f"{x:<22}" for x in cells[t["id"]]))
