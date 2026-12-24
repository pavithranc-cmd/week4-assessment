# Week 4 Assessment: LLM Fundamentals

What can LLMs do, where do they fail, and what do they cost? This project measures token cost, tests limitations, builds attention from scratch and compares prompts for support tickets and data extraction.

Everything runs locally on a CPU. No API key is needed.

| Task | Results | Scripts |
|---|---|---|
| 1. Models, tokens and cost | [task1/results.md](task1/results.md) | `tokens_cost.py` |
| 2. Capabilities and limitations | [task2/results.md](task2/results.md) | `limits_lab.py`, `test_generated_code.py` |
| 3. Transformer concepts | [task3/notes.md](task3/notes.md) | `attention.py`, `positional_encoding.py`, `bert_vs_gpt2.py` |
| 4. Prompt engineering toolkit | [task4/results.md](task4/results.md) | `classify.py`, `cot.py`, `sampling.py`, `extract.py`, `rewrites.py` |

## Main findings

- **Cost:** 1000 chats a day cost about $10.50 a month on Claude Haiku 5.5 or GPT-6 Luna, and $840 on GPT-6.3 Astra. The same sentence needs twice as many tokens in Tamil as in English.
- **Limits:** the model summarised a paper that does not exist. Adding "Say I don't know if you are unsure" stopped it in this test. It also failed the arithmetic problem and the logic puzzle.
- **Prompts:** v1 1/15 (7%), v2 5/15 (33%), v3 5/15 (33%). The examples in v3 raised the category score from 8 to 14 of 15 but did not help with priority.
- **Chain-of-thought:** 0/5 without, 3/5 with, for about 55 times more output tokens.
- **Structured output:** plain 5/5 invalid JSON, JSON mode 0/5 invalid.
- **Conclusion:** a model this small should not make decisions alone. Every output needs a check in code, and important cases need a person.

## How to run

```
pip install -r requirements.txt
.\run_all.cmd -Quick     # tokens, cost, attention and positional encoding (seconds)
.\run_all.cmd            # everything; the model runs take close to an hour on this laptop
```

`run_all.ps1` uses `C:\New folder\venv`. On another computer, pass `-Python python`. To show one part, run its script from its own folder, for example `python extract.py` in `task4`. A run overwrites the JSON results of that script, but not the saved `.txt` output.

The scripts read the models from the local Hugging Face cache. For a first download, set `HF_HUB_OFFLINE=0`.

## Decisions

- **Model: Qwen2.5-0.5B-Instruct.** It is free, private and fits in 4 GB of memory. It is very small, so its scores are lower than a commercial model would get. The comparisons between prompts are the useful part.
- **Temperature 0** for every test except the sampling one, so that runs can be repeated.
- **Strict scoring.** A ticket is correct only if the category and the priority both match. An answer that names two categories counts as wrong.
- **JSON mode is built locally.** `common/llm.py` skips any token that would break JSON syntax. Like the API feature, it guarantees valid JSON but not the right fields, so Pydantic still checks the result.
- **Failed attempts are kept** in `task4/prompts/first_draft` and `task4/results/first_draft`.

## Use of AI

The code, test data and write-ups were produced with help from Claude (Anthropic). The measured results come from running the scripts on this laptop.

## Limits

- The test sets are small (15 tickets, 5 resumes, 5 word problems), so one answer changes a score by 7 to 20 points.
- The tickets, expected answers and prompts were written for this assessment with help from Claude, so the scores show progress on this set, not accuracy on real customers.
- The 1-5 ratings in Task 2 were suggested by Claude and are a judgement, not a measurement.
