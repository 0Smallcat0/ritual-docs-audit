"""Every number used anywhere in this repo, transcribed once, with the line it came from.

SRC is the copy of https://docs.ritualfoundation.org/llms-full.txt that `python fetch_sources.py` downloads
(snapshot of 2026-11-28, SHA-256 in sources/SHA256SUMS). `tests/test_provenance.py` re-opens SRC and fails if the
cited line no longer contains `needle`; it skips, saying so, when SRC is absent or is not that snapshot.
"""
from dataclasses import dataclass
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "sources" / "llms-full-2026-11-28.txt"
SRC_NAME = "llms-full-2026-11-28.txt"


@dataclass(frozen=True)
class P:
    value: float
    line: int       # 1-based, lines split on "\n"
    needle: str     # literal substring that must occur on that line


PARAMS = {
    # --- Inference Pricing, text (lines 226-239)
    "text.base_fee":        P(0.0000005, 234, "0.0000005 RITUAL"),
    "text.input_per_m":     P(1.0792, 235, "1.0792 RITUAL per 1M tokens"),
    "text.cached_per_m":    P(0.1079, 236, "0.1079 RITUAL per 1M tokens"),
    "text.output_per_m":    P(2.1584, 237, "2.1584 RITUAL per 1M tokens"),
    "text.cached_fraction": P(0.10, 227, "input rate × 10%"),
    "text.example_in":      P(250, 239, "250 fresh input tokens"),
    "text.example_out":     P(150, 239, "150 output tokens"),
    "text.example_stated":  P(0.00059, 239, "≈ 0.00059 RITUAL"),
    "text.example_cached_stated": P(0.00035, 239, "≈ 0.00035 RITUAL"),
    # --- media (lines 246-250)
    "image.px_rate":    P(0.0000000396, 246, "pixels × 0.0000000396"),
    "image.floor":      P(0.0005, 246, "0.0005)"),
    "image.base_steps": P(15, 246, "steps ÷ 15"),
    "image.phase1":     P(0.01, 246, "0.01 RITUAL"),
    "audio.rate":       P(0.0000333, 247, "seconds × 0.0000333"),
    "audio.floor":      P(0.0001, 247, "0.0001)"),
    "audio.phase1":     P(0.01, 247, "0.01 RITUAL"),
    "video.base":       P(0.205, 248, "0.205 +"),
    "video.rate":       P(0.000001456, 248, "0.000001456"),
    "video.base_steps": P(20, 248, "steps ÷ 20"),
    "video.base_fps":   P(16, 248, "fps ÷ 16"),
    "video.phase1":     P(0.10, 248, "0.10 RITUAL"),
    "media.image_stated_total": P(0.052, 250, "≈ 0.052 RITUAL"),
    "media.image_stated_metered": P(0.0415, 250, "costs 0.0415 + 0.01"),
    "media.audio_stated_total": P(0.010, 250, "≈ 0.010 RITUAL"),
    "media.audio_stated_metered": P(0.00033, 250, "cost 0.00033 + 0.01"),
    "media.video_stated_total": P(2.21, 250, "≈ 2.21 RITUAL"),
    "media.video_stated_metered": P(2.113, 250, "costs 2.113 + 0.10"),
    # --- HTTP (line 484)
    "http.base_fee":    P(0.01, 484, "0.01 RITUAL base fee"),
    "http.gwei_per_byte": P(0.35, 484, "0.35 gwei per encoded input/output byte"),
    # --- LLM errors / escrow
    "llm.error_fee":    P(0.01, 697, "fixed 0.01 RITUAL error fee"),
    "llm.context_tokens": P(1_000_000, 187, "1M-token context"),
    "wallet.example_deposit": P(0.01, 293, "Deposit 0.01 RITUAL"),
    # --- Scheduler (lines 1354, 1371-1374, 1395, 1403)
    "sched.residency_wei_per_block": P(1e13, 1354, "1e13 wei"),
    "sched.numcalls_cap": P(256, 1395, "hard cap 256"),
    "sched.max_lifespan": P(10_000, 1403, "≤ 10,000 blocks"),
    "sched.ex_start_offset": P(10, 1371, "block.number + 10"),
    "sched.ex_numcalls":  P(24, 1372, "24,"),
    "sched.ex_frequency": P(50, 1373, "50,"),
    "sched.ex_ttl":       P(30, 1374, "30,"),
    # --- block time and the durations the docs state in blocks
    "block.ms_quickstart": P(350, 44, "Block Time — ~350ms"),
    "block.ms_fast_low":   P(150, 98, "150–200 ms blocks"),
    "block.ms_fast_high":  P(200, 98, "150–200 ms blocks"),
    "spc.budget_blocks":   P(500, 98, "500-block budget"),
    "spc.stated_s_low":    P(75, 98, "75–100 seconds"),
    "spc.stated_s_high":   P(100, 98, "75–100 seconds"),
    "heartbeat.interval_blocks": P(2000, 777, "every 2,000 blocks"),
    "revival.cooldown_blocks":   P(10_000, 779, "10,000-block cooldown"),
    "phase2.max_blocks":   P(70_000, 927, "phase2Ttl ≤ 70,000"),
    # --- counts stated in prose
    "precompiles.total": P(15, 62, "15 precompiled contracts"),
    "precompiles.sync":  P(4, 62, "four synchronous"),
    "precompiles.async": P(11, 62, "eleven async"),
}


def v(name: str) -> float:
    return PARAMS[name].value


# Short quotes the findings rest on, cited by line (checked by needle in tests, also against the raw HTML).
QUOTES = {
    "block_time_350":   (44, "Block Time — ~350ms"),
    "block_time_fast":  (98, "roughly 75–100 seconds at 150–200 ms blocks"),
    "block_time_fast2": (1136, "roughly 75–100 seconds at 150–200 ms blocks"),
    "rpc_listed":       (45, "RPC (HTTP) — rpc.ritualfoundation.org"),
    "chain_id":         (43, "Chain ID — 784"),
    "six_subtitle":     (2506, "Six conjuncts compose the block validity function"),
    "five_text":        (2508, "if and only if all five conjuncts hold"),
    "six_formula":      (2510, "Structural ∧ Execution ∧ InclusionComplete ∧ ExclusionCompliant ∧ OrderingCompliant ∧ MiniBlocksCompliant"),
    "ttl_resched":      (2388, "the executor is slashed and the request is rescheduled"),
    "failed_no_retry":  (132, "there is no automatic retry; submit a new request"),
    "expired_cleanup":  (133, "Expired jobs are cleaned up and the sponsor reclaims eligible escrow"),
    "reserve_rule":     (697, "worst-case amount (from the model's maximum sequence length) is reserved"),
    "reserve_media":    (1124, "orders of magnitude above the realized cost"),
    "error_fee_rule":   (697, "Failed calls still settle with hasError=true and charge a fixed 0.01 RITUAL error fee"),
    "settlement_recipients": (1299, "settlement pays the recipients (executor, commitment validator, proposer)"),
    "executor_share":   (219, "earn the executor share of the fees for requests it serves"),
    "baseline_unnamed": (250, "Examples at baseline settings"),
    "max_completion":   (670, "maxCompletionTokens"),
    "deposit_snippet":  (293, "Deposit 0.01 RITUAL"),
}
