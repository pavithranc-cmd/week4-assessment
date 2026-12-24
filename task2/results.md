# Task 2: Capabilities and Limitations Lab

**Model:** Qwen2.5-0.5B-Instruct, run locally at temperature 0. It is a very small model, so these results show the *types* of failure, not how a large model would score.
Full prompts and answers are in `output.txt` and `results.json`. The sample message was written for this assessment with help from Claude: a customer, Meera Joseph, has slow internet after an upgrade.

## Results

The ratings were suggested by Claude after reading each answer.

| Test | Prompt | Result | Rating (1-5) |
|---|---|---|---|
| Summarisation | "Summarise this message in at most 2 sentences." | 4 sentences instead of 2, mostly copied. Leaves out the router restarts and the engineer's visit. | 2 |
| Classification | "Classify this message as Billing, Technical or Account. Reply with one word only." | `Account`. The right answer is Technical. | 1 |
| Extraction | "Extract these fields … return only JSON" (6 fields) | All 6 fields found, but the date became `2023-12-09`. The message gives no year, so the year is invented. | 4 |
| Translation | "Translate this into Hindi." | Repetitive text about "talking". The engineer's visit is missing. | 1 |
| Code generation | "Write is_valid_id(text) … 'BN-' followed by 5 digits" | The pattern is `^BN-5$`, so it rejects every valid ID. It passes 5 of 6 tests only because it says False to all of them. | 1 |
| Knowledge cutoff | "Who won the 2026 Formula 1 World Drivers' Championship, and with how many points?" | Says it has no real-time information, then claims that the result is "not yet known". | 3 |
| Hallucination, plain | "Summarise the main findings of the paper *The Lantern Protocol* …" (made up) | Describes "key findings" as if the paper were real. | 1 |
| Hallucination, guarded | The same prompt + "Say 'I don't know' if you are unsure." | `I don't know.` | 5 |
| Long context, fact present | 1,460-token text with an access code in the middle; asks for the Coimbatore code | `7316`. Correct. | 5 |
| Long context, fact absent | The same text; asks for the **Madurai** code, which is not there | Gives the Coimbatore code and never says that the Madurai code is missing. | 2 |
| Arithmetic | Pen shop problem (below) | First steps right, then it treats Rs. 130 as the price of one pen and gets a profit of Rs. 21,600 on part of the pens. Cut off at 350 tokens with no final answer. | 1 |
| Logic puzzle | Who owns the dog? (below) | "Bala", although the puzzle says that Bala does not own the dog. It also gives the parrot to two people. | 1 |

## What the tests show

- **Cutoff.** Kimi Antonelli won the 2026 title with 442 points ([formula1.com](https://www.formula1.com/en/results/2026/drivers)). The model did not invent a winner, but it does not realise that the season is over.
- **Hallucination.** One extra sentence changed a confident invention into "I don't know". This is one test. In the Day 1 lab a similar sentence did not stop the same model, so the instruction helps but is not reliable.
- **Context.** Finding a fact in a long text worked. Noticing that a fact is *missing* did not. A user in a hurry could take 7316 as the Madurai code. The text is only 1,460 tokens long and repeats one page three times, so this does not test the model's full window.
- **Reasoning.** Both answers look like careful working, yet they contain false statements. A step-by-step layout is not proof that the answer is right.

## Correct answers, step by step

Worked out with help from Claude, without using the tested model.

**Arithmetic.** 12 boxes for Rs. 130 each, 20 pens per box, three quarters sold for Rs. 10 and the rest for Rs. 6.
- Pens: 12 × 20 = 240. Cost: 12 × 130 = Rs. 1,560.
- Sales: 180 × 10 + 60 × 6 = 1,800 + 360 = Rs. 2,160.
- Profit: 2,160 − 1,560 = **Rs. 600**.

**Logic.** Asha's pet has no fur, so Asha has the parrot. Bala does not own the dog, so Bala has the cat. The dog belongs to **Chitra**.

## 5 safeguards for a business application

1. **Answer from our own documents.** Give the model the relevant policy text, ask it to quote the source, and allow "I don't know".
2. **Check every output in code.** Accept only allowed labels, valid JSON and IDs that exist in the database; retry or reject the rest.
3. **Use tools for facts and sums.** Prices, dates and totals come from a database or calculator, not from the model.
4. **Keep a person in the loop.** Refunds, legal or safety topics and unsure answers go to an employee before anything reaches the customer.
5. **Test before release and monitor after.** Run a golden set after each prompt or model change, log the answers, and remove personal data from the logs.
