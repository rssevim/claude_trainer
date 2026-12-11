"""Module 16 — Property tests and a differential test (no API calls).

The functions below are the kind of code an agent writes quickly and an example-based
test checks badly. Properties are written independently of the implementation, so they
don't share the author's blind spots. Hypothesis generates many inputs and shrinks any
failure to the smallest counterexample — a short, actionable message for an agent.

Run:  pytest modules/16-verification/examples/test_properties.py -q
"""
import re
import unicodedata

from hypothesis import given, settings, strategies as st


# --- Code under test ---------------------------------------------------------
def slugify(text: str) -> str:
    """'Hello, World!' -> 'hello-world'"""
    text = unicodedata.normalize("NFKD", text).encode("ascii", "ignore").decode()
    text = re.sub(r"[^a-zA-Z0-9]+", "-", text).strip("-")
    return text.lower()


def encode_kv(d: dict[str, str]) -> str:
    """{'a': '1'} -> 'a=1' (keys sorted, '%', '&' and '=' escaped)."""
    def esc(s: str) -> str:
        return s.replace("%", "%25").replace("&", "%26").replace("=", "%3D")
    return "&".join(f"{esc(k)}={esc(v)}" for k, v in sorted(d.items()))


def decode_kv(s: str) -> dict[str, str]:
    def unesc(x: str) -> str:
        return x.replace("%3D", "=").replace("%26", "&").replace("%25", "%")
    if not s:
        return {}
    return {unesc(k): unesc(v) for k, v in (pair.split("=", 1) for pair in s.split("&"))}


def apply_transactions(balance: int, amounts: list[int]) -> int:
    """Withdrawals that would overdraw the account are rejected."""
    for a in amounts:
        if balance + a >= 0:
            balance += a
    return balance


def total_slow(prices: list[int]) -> int:          # "old system" (obviously correct)
    t = 0
    for p in prices:
        t += p
    return t


def total_fast(prices: list[int]) -> int:          # "new system" (the rewrite)
    return sum(prices)


# --- Properties ----------------------------------------------------------------
@given(st.text())
def test_slugify_is_idempotent(s):
    # Idempotency: doing it twice == doing it once
    assert slugify(slugify(s)) == slugify(s)


@given(st.text())
def test_slugify_output_alphabet(s):
    # Invariant: only [a-z0-9-], no leading/trailing or doubled dashes
    out = slugify(s)
    assert re.fullmatch(r"[a-z0-9]*(-[a-z0-9]+)*", out), out


@given(st.dictionaries(st.text(), st.text()))
def test_kv_round_trip(d):
    # Round-trip: decode(encode(x)) == x
    assert decode_kv(encode_kv(d)) == d


@given(st.integers(min_value=0, max_value=10_000), st.lists(st.integers(-5_000, 5_000)))
def test_balance_never_negative(start, amounts):
    # Invariant: balance can never go negative
    assert apply_transactions(start, amounts) >= 0


@settings(max_examples=500)
@given(st.lists(st.integers(-10**9, 10**9)))
def test_differential_total(prices):
    # Differential / equivalence: the rewrite must agree with the old implementation
    assert total_fast(prices) == total_slow(prices)
