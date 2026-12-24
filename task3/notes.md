# Task 3: Transformer Concepts

| File | Shows | Saved output |
|---|---|---|
| `attention.py` | Single-head attention, then 2 heads with an output projection | `attention_output.txt` |
| `positional_encoding.py` | Sinusoidal encoding, 10 positions × 8 dimensions | `positional_encoding.png` |
| `bert_vs_gpt2.py` | BERT fill-mask and GPT-2 text generation | `bert_vs_gpt2_output.txt` |

## How attention works

`Attention(Q, K, V) = softmax(Q Kᵀ / √d) V`

- **Q** (query) is what a token is looking for, **K** (key) is what each token offers, and **V** (value) is the content that gets passed on.
- `Q @ K.T` gives one score for every pair of tokens. For 4 tokens that is a 4×4 matrix.
- Dividing by √d keeps the scores small. Without it, large scores can push almost all the weight onto one token, which slows down learning.
- Softmax turns each row into shares that add up to 1.0. The code checks this for every row.
- With 2 heads, the 8 dimensions are split into 2 × 4. Each head has its own attention matrix, the two outputs are joined, and `W_o` mixes them.

The weight matrices here are random, so the pattern means nothing. In a trained model these matrices are learned.

## Positional encoding

Attention alone does not know the order of the tokens. Adding a different pattern of sine and cosine values to each position gives it that information. In the plot, low dimensions change quickly and high dimensions change slowly, so every position gets its own pattern.

## BERT and GPT-2 examples

| Model | Input | Output |
|---|---|---|
| BERT fill-mask | The customer asked for a [MASK] because the **bill was wrong**. | check (0.134), bill (0.046), change (0.044) |
| BERT fill-mask | The customer asked for a [MASK] because the **soup was cold**. | coffee (0.090), drink (0.079), cup (0.075) |
| GPT-2 text generation | The customer asked for a refund because | he had been charged $100 for a service that was not available to him. … |

The two BERT sentences are the same up to the gap. The guesses differ because BERT also reads the words *after* it. GPT-2 only continues from the words before.

## Encoder-only, decoder-only and RNNs (6 lines)

1. An **encoder-only** model such as BERT reads the whole text at once, so each token sees the words on its left and on its right.
2. It is trained to fill in hidden words, and it suits understanding tasks: classification, search and entity extraction.
3. A **decoder-only** model such as GPT-2 uses a causal mask, so each token sees only the tokens before it.
4. It is trained to predict the next token, and it suits writing tasks: chat, summaries and code.
5. RNNs read one token after another, so training cannot run in parallel and details from far back fade away.
6. Transformers replaced them because attention links any two tokens directly and processes all tokens in parallel during training, although its cost grows with the square of the text length.
