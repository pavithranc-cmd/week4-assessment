"""Task 3a: self-attention from scratch in NumPy, first with 1 head, then with 2.

The weight matrices are random (seeded), not trained, so the attention pattern has
no meaning. The point is the calculation. A trained model learns these matrices.
"""
import numpy as np

np.set_printoptions(precision=3, suppress=True)


def softmax(scores):
    """Turn each row into probabilities. Subtracting the row maximum avoids overflow."""
    e = np.exp(scores - scores.max(axis=-1, keepdims=True))
    return e / e.sum(axis=-1, keepdims=True)


def attention(Q, K, V):
    """Scaled dot-product attention. Returns the output and the attention weights."""
    d = K.shape[-1]
    scores = Q @ K.T / np.sqrt(d)  # how well each token's query matches every key
    weights = softmax(scores)      # each row: how one token shares its attention
    return weights @ V, weights    # output = weighted average of the values


def multi_head(X, W_q, W_k, W_v, W_o, heads):
    """Split Q, K and V into heads, attend in each, concatenate, then project."""
    split = lambda M: np.split(M, heads, axis=-1)
    parts = [attention(q, k, v) for q, k, v in
             zip(split(X @ W_q), split(X @ W_k), split(X @ W_v))]
    joined = np.concatenate([out for out, _ in parts], axis=-1)
    return joined @ W_o, [w for _, w in parts]


def show(weights, tokens):
    print(" " * 10 + "".join(f"{t:>12}" for t in tokens) + "         sum")
    for t, row in zip(tokens, weights):
        print(f"{t:<10}" + "".join(f"{v:>12.3f}" for v in row) + f"{row.sum():>12.3f}")


if __name__ == "__main__":
    tokens = ["my", "router", "keeps", "restarting"]
    n, d_model = len(tokens), 8
    rng = np.random.default_rng(42)
    X = rng.normal(size=(n, d_model))  # one random embedding per token
    W_q, W_k, W_v, W_o = (rng.normal(size=(d_model, d_model)) for _ in range(4))

    print("SINGLE HEAD")
    out, weights = attention(X @ W_q, X @ W_k, X @ W_v)
    print("Attention weights (4x4), one row per token:")
    show(weights, tokens)
    assert weights.shape == (4, 4) and np.allclose(weights.sum(axis=1), 1.0)
    print("Check: each row sums to 1.0 -> OK")
    print(f"Output, shape {out.shape}:\n{out}")

    print("\nTWO HEADS (8 dimensions split into 2 x 4)")
    out2, head_weights = multi_head(X, W_q, W_k, W_v, W_o, heads=2)
    for i, w in enumerate(head_weights, 1):
        print(f"Head {i} weights:")
        show(w, tokens)
        assert np.allclose(w.sum(axis=1), 1.0)
    assert out2.shape == X.shape
    print("Check: each row sums to 1.0 in both heads -> OK")
    print(f"After concatenation and output projection, shape {out2.shape} (same as the input):\n{out2}")
