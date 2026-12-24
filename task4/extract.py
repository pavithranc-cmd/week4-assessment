"""Task 4.4: extract {name, skills[], years_experience} from 5 resumes, with and without JSON mode.

The prompt is the same in both runs. Every answer is checked in two steps:
json.loads (is it JSON at all?) and Pydantic (does it have the right fields and types?).
"""
import json
import sys
from pathlib import Path

from pydantic import BaseModel, ConfigDict, Field, ValidationError

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "common"))
sys.stdout.reconfigure(encoding="utf-8", line_buffering=True)

from llm import ask, ask_json


class Resume(BaseModel):
    model_config = ConfigDict(strict=True)  # "4" (text) is not accepted as a number
    name: str = Field(min_length=1)
    skills: list[str]
    years_experience: float = Field(ge=0)


PROMPT = ("Extract the candidate's details from the paragraph below. Return a JSON object with the keys "
          "name (string), skills (list of strings) and years_experience (number).\n\nParagraph: ")


def check(answer):
    """Returns (status, parsed resume or None)."""
    try:
        data = json.loads(answer)
    except json.JSONDecodeError:
        return "invalid JSON", None
    try:
        return "valid", Resume.model_validate(data)
    except ValidationError as e:
        return "wrong schema: " + "; ".join(f"{'.'.join(map(str, x['loc']))} {x['msg']}" for x in e.errors()), None


def strip_fence(text):
    """Remove the ```json ... ``` wrapper that chat models like to add."""
    if "```" not in text:
        return text
    return text.split("```")[1].removeprefix("json").strip()


def wrong_fields(resume, gold):
    bad = [] if resume.name == gold["name"] else ["name"]
    if {s.lower() for s in resume.skills} != {s.lower() for s in gold["skills"]}:
        bad.append("skills")
    if resume.years_experience != gold["years_experience"]:
        bad.append("years_experience")
    return bad


if __name__ == "__main__":
    resumes = json.loads((HERE / "data/resumes.json").read_text("utf-8"))
    saved, summary = {}, []
    for label, call in (("Plain", ask), ("JSON mode", ask_json)):
        invalid = schema = after_strip = correct = 0
        saved[label] = []
        print(f"\n{label}")
        for r in resumes:
            answer = call(PROMPT + r["text"], max_new_tokens=130)["answer"]
            status, resume = check(answer)
            invalid += status == "invalid JSON"
            schema += status.startswith("wrong")
            fixed_status, fixed = check(strip_fence(answer))
            after_strip += fixed is None
            bad = wrong_fields(fixed, r["expected"]) if fixed else ["not usable"]
            correct += not bad
            saved[label].append({"id": r["id"], "answer": answer, "status": status, "wrong_fields": bad})
            print(f"  Resume {r['id']}: {status}; content: {'all correct' if not bad else 'wrong ' + ', '.join(bad)}")
            print("    " + " ".join(answer.split()))
        summary.append(f"{label}: {invalid}/5 invalid JSON, {schema}/5 wrong schema | "
                       f"unusable after removing the ``` fence: {after_strip}/5 | all fields correct: {correct}/5")
    (HERE / "results/extract.json").write_text(json.dumps(saved, indent=1, ensure_ascii=False), "utf-8")
    print("\nSUMMARY\n" + "\n".join(summary))
