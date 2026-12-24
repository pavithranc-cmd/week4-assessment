"""Task 1: count tokens, estimate cost and check context windows."""
import sys
import tiktoken
from texts import TEXTS, PAGE

sys.stdout.reconfigure(encoding="utf-8")
enc = tiktoken.get_encoding("o200k_base")  # the encoding tiktoken uses for GPT-4o and later


def count_tokens(text):
    return len(enc.encode(text))


def estimate_cost(input_tokens, output_tokens, price_in, price_out):
    """Cost in dollars. Prices are dollars per 1M tokens."""
    return input_tokens / 1_000_000 * price_in + output_tokens / 1_000_000 * price_out


# ---------------------------------------------------------------- 1. tokens
print("1. TOKEN TABLE (tiktoken, o200k_base)")
print(f"{'Text':<16}{'Words':>7}{'Chars':>8}{'Tokens':>8}{'Words/token':>13}")
for name, text in TEXTS.items():
    words, tokens = len(text.split()), count_tokens(text)
    print(f"{name:<16}{words:>7}{len(text):>8}{tokens:>8}{words / tokens:>13.2f}")

# ------------------------------------------------------------------ 2. cost
CHATS, DAYS, T_IN, T_OUT = 1000, 30, 1500, 400
# $ per 1M tokens (input, output), standard tier, read from the official pages on 24 Dec 2026
PRICES = {
    "Claude Haiku 5.5": (0.10, 0.50),
    "GPT-6 Luna": (0.10, 0.50),
    "Claude Sonnet 5.6": (2.00, 10.00),
    "GPT-6.2 Sol": (2.00, 10.00),
    "Claude Opus 5.6": (4.00, 20.00),
    "Gemini 4 Carbon": (4.00, 20.00),
    "GPT-6.3 Astra": (8.00, 40.00),
}
month_in, month_out = CHATS * DAYS * T_IN, CHATS * DAYS * T_OUT
print(f"\n2. MONTHLY COST: {CHATS} chats/day x {DAYS} days, {T_IN} input + {T_OUT} output tokens per chat")
print(f"Monthly tokens: {month_in:,} input + {month_out:,} output")
print(f"{'Model':<20}{'In $/1M':>9}{'Out $/1M':>10}{'Per chat $':>13}{'Per month $':>13}")
for name, (p_in, p_out) in PRICES.items():
    print(f"{name:<20}{p_in:>9.2f}{p_out:>10.2f}{estimate_cost(T_IN, T_OUT, p_in, p_out):>13.5f}"
          f"{estimate_cost(month_in, month_out, p_in, p_out):>13,.2f}")

# -------------------------------------------------------- 3. context windows
# The 5 texts are all short, so two long ones are added by repeating the page.
RESERVED = 400  # the answer must fit in the window too
long_texts = {"Manual (page x 30)": PAGE * 30, "Book (page x 400)": PAGE * 400}
print(f"\n3. CONTEXT WINDOWS (text + {RESERVED} tokens kept free for the answer)")
print(f"{'Text':<20}{'Tokens':>9}{'8k (8,192)':>13}{'128k (128,000)':>16}")
for name, text in {**TEXTS, **long_texts}.items():
    n = count_tokens(text)
    fits = ["fits" if n + RESERVED <= w else "TOO LONG" for w in (8_192, 128_000)]
    print(f"{name:<20}{n:>9,}{fits[0]:>13}{fits[1]:>16}")

# quick self-checks
assert estimate_cost(1_000_000, 1_000_000, 2, 10) == 12
assert abs(estimate_cost(month_in, month_out, 0.10, 0.50) - 10.50) < 1e-9
