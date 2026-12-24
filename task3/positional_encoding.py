"""Task 3b: sinusoidal positional encoding for 10 positions and 8 dimensions.

PE(pos, 2i)   = sin(pos / 10000^(2i/d))
PE(pos, 2i+1) = cos(pos / 10000^(2i/d))
"""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.colors import LinearSegmentedColormap


def positional_encoding(positions, d):
    pos = np.arange(positions)[:, None]
    freq = 1 / 10000 ** (np.arange(0, d, 2) / d)  # one frequency per sin/cos pair
    pe = np.zeros((positions, d))
    pe[:, 0::2] = np.sin(pos * freq)
    pe[:, 1::2] = np.cos(pos * freq)
    return pe


if __name__ == "__main__":
    np.set_printoptions(precision=3, suppress=True, linewidth=100)
    pe = positional_encoding(10, 8)
    print("Positional encoding, shape", pe.shape)
    print(pe)
    assert np.allclose(pe[0], [0, 1] * 4)                      # sin 0 = 0, cos 0 = 1
    assert len({tuple(r.round(6)) for r in pe}) == len(pe)     # every position is different
    print("Check: position 0 is [0 1 0 1 ...] and all 10 rows are different -> OK")

    INK, MUTED = "#191919", "#666666"
    fig, (a, b) = plt.subplots(1, 2, figsize=(12, 4.8), layout="constrained")
    cmap = LinearSegmentedColormap.from_list("div", ["#257de0", "#f0f0f0", "#ec4647"])
    im = a.imshow(pe, cmap=cmap, vmin=-1, vmax=1, aspect="auto")
    a.set(title="All 8 dimensions", xlabel="Dimension", ylabel="Position",
          xticks=range(8), yticks=range(10))
    a.set_xticks(np.arange(-0.5, 8), minor=True)
    a.set_yticks(np.arange(-0.5, 10), minor=True)
    a.grid(which="minor", color="white", linewidth=2)
    a.tick_params(which="both", length=0, colors=MUTED)
    fig.colorbar(im, ax=a, label="Encoding value", ticks=[-1, 0, 1]).outline.set_visible(False)

    for dim, color in ((0, "#257de0"), (2, "#f47230"), (4, "#00b894")):
        b.plot(pe[:, dim], color=color, linewidth=2, marker="o", markersize=6,
               label=f"Dimension {dim}")
    b.set(title="Low dimensions change fast, high ones slowly", xlabel="Position",
          ylabel="Encoding value", xticks=range(10), ylim=(-1.1, 1.1), yticks=[-1, 0, 1])
    b.grid(axis="y", color="#e5e5e5", linewidth=1)
    b.tick_params(length=0, colors=MUTED)
    b.legend(frameon=False, loc="upper center", bbox_to_anchor=(0.5, -0.14), ncols=3)
    for ax in (a, b):
        ax.spines[:].set_visible(False)
        ax.title.set_color(INK)
    fig.savefig(Path(__file__).with_name("positional_encoding.png"), dpi=150)
    print("Saved positional_encoding.png")
