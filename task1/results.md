# Task 1: Models, Tokens and Cost

Run `python tokens_cost.py`. The saved output is in `output.txt`.

## 1. Comparison table

Figures were read from the official pages on 24 December 2026.

| Family | Owner | Weights | Current models | Context window | Strengths |
|---|---|---|---|---|---|
| **GPT** | OpenAI | Closed | GPT-6.3 Astra, GPT-6.2 Sol, GPT-6.1 Terra, GPT-6 Luna | 1.05M tokens [1] | Astra for complex reasoning and coding, Sol for everyday work, Luna for cheap high-volume tasks |
| **Claude** | Anthropic | Closed | Fable 5.2, Opus 5.6, Sonnet 5.6, Haiku 5.5 | 1M tokens [3] | Opus for long coding and knowledge work, Sonnet for speed with intelligence, Haiku for classification, extraction and routing |
| **Llama** | Meta | **Open** (Llama 4 Community License) | Llama 4 Scout, Llama 4 Maverick | Scout 10M, Maverick 1M [4] | Runs on your own servers, can be fine-tuned, accepts text and images, supports 12 languages including Hindi |
| **Gemini** | Google | Closed | Gemini 4 Carbon, Gemini 4 Neon | 1M tokens [5] | Carbon for complex coding, multimodal work and science; Neon for fast task completion |

"Open weights" means that the model can be downloaded and run privately. It is not the same as open source: the Llama licence has its own conditions.

## 2. Token table

Counted with tiktoken, encoding `o200k_base`.

| Text | Words | Tokens | Words per token |
|---|---|---|---|
| Sentence | 10 | 11 | 0.91 |
| Paragraph | 78 | 89 | 0.88 |
| Page | 407 | 459 | 0.89 |
| JSON | 38 | 141 | **0.27** |
| Tamil sentence | 8 | 22 | **0.36** |

- English costs a little more than one token per word.
- JSON is expensive because quotes, brackets, digits and spaces also use tokens.
- The Tamil sentence says the same as the English one but needs twice as many tokens (22 against 11), so the same chat costs more in Tamil.
- tiktoken is OpenAI's tokenizer. Claude, Gemini and Llama split text differently, so their counts will not be the same.

## 3. Monthly cost

1000 chats a day × 30 days × (1500 input + 400 output tokens) = **45M input and 12M output tokens a month**.

Worked example for Claude Haiku 5.5: 45 × $0.10 + 12 × $0.50 = $4.50 + $6.00 = **$10.50**.

| Model | Input $/1M | Output $/1M | Cost per month |
|---|---|---|---|
| Claude Haiku 5.5 | 0.10 | 0.50 | **$10.50** |
| GPT-6 Luna | 0.10 | 0.50 | **$10.50** |
| Claude Sonnet 5.6 | 2.00 | 10.00 | $210 |
| GPT-6.2 Sol | 2.00 | 10.00 | $210 |
| Claude Opus 5.6 | 4.00 | 20.00 | $420 |
| Gemini 4 Carbon | 4.00 | 20.00 | $420 |
| GPT-6.3 Astra | 8.00 | 40.00 | $840 |

The largest model costs 80 times as much as the smallest for the same traffic. These are standard prices for short prompts, without caching or batch discounts. The table uses the same token counts for every model; thinking tokens, where a model uses them, are billed as extra output. Llama has no price per token from Meta: you pay for the server.

## 4. Context windows

400 tokens are kept free for the answer, because the prompt and the answer share the window.

| Text | Tokens | 8k | 128k |
|---|---|---|---|
| Sentence, paragraph, page, JSON, Tamil | 11 to 459 | fits | fits |
| Manual (the page × 30) | 13,770 | **too long** | fits |
| Book (the page × 400) | 183,600 | **too long** | **too long** |

All five texts fit easily, so two long ones were added to show where each limit is reached.

## 5. Recommendation

1. **Public support bot: Claude Haiku 5.5.** Support chats are short, frequent and need fast answers, and Anthropic lists classification, extraction and routing as its main uses.
2. It costs about $10.50 a month for 1000 chats a day, and hard cases can be passed to Sonnet 5.6 or a person.
3. GPT-6 Luna has the same price, so both should be tested on real tickets before the final choice.
4. **Private on-premise tool: Llama 4 Scout.** It is the only family in the table with open weights, so company documents never leave the building.
4. Meta says that Scout fits on one H100 GPU with int4 quantization, and its 10M-token window suits long documents. The cost is the hardware and the people who run it.

## Sources

1. OpenAI models: https://developers.openai.com/api/docs/models
2. OpenAI pricing: https://developers.openai.com/api/docs/pricing
3. Anthropic models and prices: https://platform.claude.com/docs/en/models/overview
4. Meta Llama 4 model card: https://github.com/meta-llama/llama-models/blob/main/models/llama4/MODEL_CARD.md
5. Google Gemini models: https://aistudio.google.com/docs/models
6. Google Gemini pricing: https://aistudio.google.com/docs/pricing
