# Task 4: Prompt Engineering Toolkit

**Model:** Qwen2.5-0.5B-Instruct, local, temperature 0 unless stated. Every prompt and answer is saved in `results/`.

| Part | Data | Script |
|---|---|---|
| Classification | `data/tickets.json` (15 tickets), `prompts/v1.txt` to `v3.txt` | `classify.py` |
| Chain-of-thought | 5 word problems in the script | `cot.py` |
| Temperature and top-p | 1 creative prompt | `sampling.py` |
| Extraction | `data/resumes.json` (5 paragraphs with expected JSON) | `extract.py` |
| Bad prompts and rewrites | 3 cases in the script | `rewrites.py` |

## 1. Classification: 3 prompt versions

The golden set has 5 Billing, 5 Technical and 5 Account tickets: 4 High, 6 Medium and 5 Low. A ticket is correct only if the category **and** the priority match.

| Version | Correct | Category only | Priority only | No clear label |
|---|---|---|---|---|
| v1 basic | **1/15 (7%)** | 6/15 | 3/15 | 10/15 |
| v2 Role / Task / Constraints / Output format | **5/15 (33%)** | 8/15 | 7/15 | 0/15 |
| v3 = v2 + 3 examples | **5/15 (33%)** | 14/15 | 6/15 | 0/15 |

- **Structure made the answers usable.** v1 often gave two different priorities for one ticket. v2 always returned one line of JSON with one category and one priority.
- **Examples fixed the category** (8 to 14 of 15) but not the priority, so the total stayed the same.
- **The examples also taught a wrong shortcut.** The only Account example has Low priority, and v3 then marked all five Account tickets Low, even the hijacked profile (ticket 11). Three examples cannot cover nine combinations.
- **This should not be used for priority.** A larger model, or clear rules in code for words such as "cannot work" or "not me", would be safer. The category from v3 is usable with a human check.

**What went wrong first.** In the first draft, the output format said `"category": "Billing|Technical|Account"`. The model copied that text into its answer, so v2 scored 0/15 (v3 scored 6/15). The first scoring script also took the first word as the answer, which hid the problem. The scoring was then made strict and the format line was changed to `"<one category>"` in v2 and v3. The golden answers were not changed. The first draft is kept in `prompts/first_draft` and `results/first_draft`.

The prompts were not changed again after this fix. More changes based on these 15 tickets would fit the prompt to the test set.

## 2. Chain-of-thought

| Problem | Correct answer | Without | With "think step by step" |
|---|---|---|---|
| Taxi: Rs. 50 + Rs. 12 per km, 18 km | 266 | 180 ✗ | 216 ✗ |
| 6 rows of 8 chocolates, 15 eaten | 33 | 54 ✗ | 33 ✓ |
| Minutes from 9:40 to 12:15 | 155 | 25 ✗ | "2:20" ✗ |
| Ravi has 3 times Tina's stamps, 64 together | 48 | 128 ✗ | 48 ✓ |
| Rs. 800 less 25%, plus Rs. 50 | 650 | 600 ✗ | 650 ✓ |
| **Score** | | **0/5** | **3/5** |
| Output tokens per answer | | 4 | 223 |

Writing the steps helps because each step becomes text that the model can use for the next one. It costs about 55 times more output tokens, and it does not guarantee a right answer: the taxi answer forgot the Rs. 50, and the train answer lost the last 15 minutes.

## 3. Temperature and top-p

Prompt: "Write a one-sentence slogan for a bakery run by robots." 5 runs per setting. Word overlap is the average share of words that two runs have in common (1.00 = identical).

| Setting | Different answers | Word overlap | Example |
|---|---|---|---|
| Temperature 0 | 1 of 5 | 1.00 | "Crafted by Robots, Delivered with Precision: A Bakery for the Future" |
| Temperature 0.7 | 5 of 5 | 0.09 | "Craftsman's delight: A robot bakery that brings your dreams to life." |
| Temperature 1.2 | 5 of 5 | 0.02 | "🤖iless Creations by Wonderbots: Gourmet Explosions, Joyous Delights Everywhere!" |
| Top-p 0.3 (temperature 1.0) | 5 of 5 | 0.20 | "Crafted by technology, baked by nature, your daily treat." |
| Top-p 0.95 (temperature 1.0) | 5 of 5 | 0.07 | "Crafts with Robots: Your Personal Subway Line, Lively Slaughters!" |

- **Temperature** changes how often unlikely words are picked. 0 always gives the same text, 0.7 gave variety that still made sense, and 1.2 produced invented words and a stray Chinese phrase.
- **Top-p** limits which words can be picked at all. At 0.3 only the most likely words remain, so the slogans are safe and similar. At 0.95 they vary more, and one is nonsense.
- **Suggested settings:** temperature 0 for classification and extraction, and about 0.7 for creative text.

## 4. Structured extraction

The same prompt was used in both runs. Each answer goes through `json.loads` and then a strict Pydantic model: `name` (text), `skills` (list of text), `years_experience` (number, 0 or more).

| Mode | Invalid JSON | Wrong fields or types | All fields correct |
|---|---|---|---|
| Plain | **5/5** | 0/5 | 5/5 |
| JSON mode | **0/5** | 0/5 | 5/5 |

- The plain answers had the right content, but each was wrapped in a ```` ```json ```` fence, so `json.loads` failed. Removing the fence in code would also fix all five.
- The model added 3 + 5 = 8 years (resume 4), read "two and a half" as 2.5 (resume 5) and gave 0 to the graduate without a job (resume 3).
- JSON mode guarantees the syntax only. Pydantic is still needed, because valid JSON can have a missing field or text where a number belongs.
- Five short paragraphs are an easy test. Real resumes are longer and less tidy.

## 5. Three bad prompts, rewritten

Each case has a goal that a program checks. **0 of 3 bad prompts reached the goal, and 1 of 3 did after rewriting.** The other two improved but still failed the strict check, after three rounds.

| Bad prompt | Problem | Bad answer | Best rewrite | Answer after the rewrite |
|---|---|---|---|---|
| "Is this one bad? …" | Vague question, no answer format | 130 tokens of advice | "Does this ticket say that the customer has no internet at all? Answer with one word, Yes or No." | `Yes`. **Pass**, 1 token |
| "Write something about refunds." | No facts, audience or length | A general essay about online shopping | The customer's question + our policy text + "Answer … in one or two polite sentences." | Gives the 5 working days and the original card, but in 5 sentences. **Fail on length only** |
| "Fix this: …" (call note) | Does not say what "fix" means | One paragraph; says that the customer sent the router and was "very angry" | A form that says what belongs on each line | `Problem: router BN-20417 / Action: new one / Next step: arrives thursday`. Right layout, no mood. **Fail: Tuesday is missing** |

Lessons from the failed rounds:

- **Round 1** listed facts and rules in one long instruction. The model ignored the facts.
- **Round 2** asked it to rephrase two facts, and it refused ("I'm unable to assist with that"). With a worked example, it repeated the example instead of doing the new note.
- **Round 3** put the question, the policy and the task in separate parts, which got the facts into the answer. Marking the example with tags stopped the copying, but that version lost the arrival day.
- A good prompt says what to use, what to do and what the answer looks like. For exact rules such as "keep both days", a check in code is still needed.

All versions are in `results/rewrites.txt`. The first run is in `results/first_draft`.

