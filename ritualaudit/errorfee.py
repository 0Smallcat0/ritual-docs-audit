"""F. LLM error fee vs honest fee, and an adversarial-executor simulation (fixed seed).

Stated rule (docs line 697): a failed call settles with hasError=true and charges a fixed 0.01 RITUAL error fee.
The docs do not say who receives it, whether an executor can be penalised for a false error,
or how a false error is told apart from a real one. This module measures, for given workloads,
how often 0.01 exceeds the honest fee, and what penalty x detection would offset it.
Any split of a fee between executor/validator/proposer applies to both fees alike, so it cancels in the comparison.
"""
import math
import random
from . import fees
from .params import v

SEED = 784  # chain id in the docs (line 43)
N = 100_000

# Workload profiles are ASSUMPTIONS (the docs publish one example, not a distribution).
PROFILES = {
    "docs example (fixed 250 in / 150 out)": dict(kind="fixed", fresh=250, cached=0, out=150),
    "chat (lognormal, median 400 in / 200 out)": dict(
        kind="ln", in_med=400, in_sig=0.9, out_med=200, out_sig=0.9, cached_share=0.0),
    "RAG (lognormal, median 6k in / 400 out, 50% cached)": dict(
        kind="ln", in_med=6000, in_sig=0.8, out_med=400, out_sig=0.8, cached_share=0.5),
    "long-context (lognormal, median 60k in / 1k out, 70% cached)": dict(
        kind="ln", in_med=60000, in_sig=0.8, out_med=1000, out_sig=0.8, cached_share=0.7),
}


def breakeven_output_tokens(fresh_in=0, cached_in=0):
    """Output tokens at which the honest fee reaches the error fee, for a given prompt."""
    in_part = fees.text_fee(fresh_in, 0, cached_in)
    return (v("llm.error_fee") - in_part) / (v("text.output_per_m") / 1e6)


def sample(profile, rng):
    if profile["kind"] == "fixed":
        return profile["fresh"], profile["cached"], profile["out"]
    tin = max(1, round(rng.lognormvariate(math.log(profile["in_med"]), profile["in_sig"])))
    out = max(1, round(rng.lognormvariate(math.log(profile["out_med"]), profile["out_sig"])))
    cached = round(tin * profile["cached_share"])
    return tin - cached, cached, out


def simulate():
    err = v("llm.error_fee")
    result = {}
    for name, prof in PROFILES.items():
        rng = random.Random(SEED)
        n = 1 if prof["kind"] == "fixed" else N
        honest, gains = [], []
        for _ in range(n):
            f, c, o = sample(prof, rng)
            fee = fees.text_fee(f, o, c)
            honest.append(fee)
            gains.append(max(0.0, err - fee))
        cheaper = sum(1 for h in honest if h < err) / n
        mean_h = sum(honest) / n
        mean_gain = sum(gains) / n
        entry = {
            "requests": n,
            "mean_honest_fee": float(f"{mean_h:.6g}"),
            "share_requests_where_error_fee_exceeds_honest_fee": round(cheaper, 4),
            "mean_extra_revenue_per_request_if_erroring_on_those": float(f"{mean_gain:.6g}"),
            "error_always_revenue_over_honest_revenue": float(f"{err / mean_h:.4g}"),
        }
        # penalty S that makes lying break even at detection probability p:  p * S = gain
        entry["breakeven_penalty_ritual_by_detection_prob"] = {
            str(p): float(f"{mean_gain / p:.6g}") for p in (0.01, 0.1, 0.5, 1.0)}
        result[name] = entry
    return {
        "seed": SEED,
        "profiles_are_assumptions": True,
        "breakeven_output_tokens_no_prompt": int(breakeven_output_tokens()),
        "breakeven_output_tokens_250_fresh_in": int(breakeven_output_tokens(250)),
        "error_fee_over_docs_example_fee": float(f"{err / fees.text_fee(250, 150):.4g}"),
        "by_profile": result,
    }
