"""Deterministic checks over the transcribed parameters. Pure functions, no I/O."""
from .params import v
from . import fees, measured


def _sig(x, n=10):
    return float(f"{x:.{n}g}")


def worked_examples():
    """A. Re-compute every worked example in 'Inference Pricing' and compare at the precision the docs print."""
    fi, fo = v("text.example_in"), v("text.example_out")
    px_img = 1024 * 1024
    px_vid = 512 * 512
    rows = []

    def row(name, computed, stated, digits):
        rows.append({"example": name, "computed": _sig(computed), "stated": stated,
                     "stated_digits": digits, "agrees": round(computed, digits) == round(stated, digits)})

    row("text, 250 fresh in + 150 out", fees.text_fee(fi, fo), v("text.example_stated"), 5)
    row("text, 250 cached in + 150 out", fees.text_fee(0, fo, cached_in=fi), v("text.example_cached_stated"), 5)
    m = fees.image_metered(px_img, 15)
    row("image 1024x1024, steps=15, metered", m, v("media.image_stated_metered"), 4)
    row("image 1024x1024, total", m + v("image.phase1"), v("media.image_stated_total"), 3)
    a = fees.audio_metered(10)
    row("audio 10 s, metered", a, v("media.audio_stated_metered"), 5)
    row("audio 10 s, total", a + v("audio.phase1"), v("media.audio_stated_total"), 3)
    vid = fees.video_metered(px_vid, 5, 20, 16)
    row("video 512x512, 5 s, steps=20, fps=16, metered", vid, v("media.video_stated_metered"), 3)
    row("video 512x512, 5 s, total", vid + v("video.phase1"), v("media.video_stated_total"), 2)
    return rows


def derived_fee_facts():
    """Break-even points implied by the formulas (no new parameters)."""
    floor_px = v("image.floor") / v("image.px_rate")
    http_bytes = v("http.base_fee") / (v("http.gwei_per_byte") * 1e-9)
    return {
        "image_floor_binds_below_pixels": _sig(floor_px),
        "image_floor_binds_below_side_px_square": _sig(floor_px ** 0.5),
        "http_bytes_to_double_base_fee": _sig(http_bytes),
        "audio_floor_binds_below_seconds": _sig(v("audio.floor") / v("audio.rate")),
    }


def block_time_conflict():
    """B. The docs give two block times; the chain gives a third reading (measurements/). Convert every duration the
    docs state in blocks under each. Only the 500-block budget is given in seconds by the docs themselves."""
    meas = measured.ms_per_block()
    ms = {"350 ms (Quick Start, line 44)": v("block.ms_quickstart"),
          "200 ms (Execution Models, line 98)": v("block.ms_fast_high"),
          "150 ms (Execution Models, line 98)": v("block.ms_fast_low"),
          "measured on chain 784 (200,000-block span)": meas}
    spans = {
        "SPC budget (500 blocks)": v("spc.budget_blocks"),
        "heartbeat interval (2,000 blocks)": v("heartbeat.interval_blocks"),
        "max scheduled lifespan (10,000 blocks)": v("sched.max_lifespan"),
        "revival cooldown (10,000 blocks)": v("revival.cooldown_blocks"),
        "phase-two deadline cap (70,000 blocks)": v("phase2.max_blocks"),
    }
    table = {name: {lab: _sig(n * m / 1000.0) for lab, m in ms.items()} for name, n in spans.items()}
    stated_lo, stated_hi = v("spc.stated_s_low"), v("spc.stated_s_high")
    spc_350 = v("spc.budget_blocks") * v("block.ms_quickstart") / 1000.0
    spc_meas = v("spc.budget_blocks") * meas / 1000.0
    return {
        "measured_ms_per_block": _sig(meas, 4),
        "seconds_by_block_time": table,
        "spc_budget_seconds_stated": [stated_lo, stated_hi],
        "spc_budget_seconds_at_350ms": _sig(spc_350),
        "spc_350_inside_stated_window": stated_lo <= spc_350 <= stated_hi,
        "spc_budget_seconds_at_measured": _sig(spc_meas, 4),
        "spc_measured_inside_stated_window": stated_lo <= spc_meas <= stated_hi,
        "stated_window_implies_ms_per_block": [_sig(stated_lo * 1000 / v("spc.budget_blocks")),
                                              _sig(stated_hi * 1000 / v("spc.budget_blocks"))],
        "measured_inside_150_200_ms": v("block.ms_fast_low") <= meas <= v("block.ms_fast_high"),
        "quickstart_350_over_measured": _sig(v("block.ms_quickstart") / meas, 4),
        "max_lifespan_minutes_at_350ms": _sig(v("sched.max_lifespan") * v("block.ms_quickstart") / 60000.0, 4),
        "max_lifespan_minutes_at_measured": _sig(v("sched.max_lifespan") * meas / 60000.0, 4),
    }


def scheduler():
    """C. The Scheduler section: its own example, its caps, and the cost of staying scheduled."""
    n, f, t, off = (int(v("sched.ex_numcalls")), int(v("sched.ex_frequency")),
                    int(v("sched.ex_ttl")), int(v("sched.ex_start_offset")))
    span = fees.scheduler_expiry_offset(n, f, t)
    cap, life = int(v("sched.numcalls_cap")), int(v("sched.max_lifespan"))
    # residency is charged "from the current block until the call's expiry":
    # current block -> first due block (+off) -> last due block + ttl
    resident_blocks = off + span
    max_freq_at_cap = (life - t) // (cap - 1)
    per_day = {}
    for lab, ms in (("350 ms", 350), ("200 ms", 200), ("150 ms", 150), ("measured", measured.ms_per_block())):
        blocks_day = 86_400_000 / ms
        per_day[lab] = {"blocks_per_day": _sig(blocks_day, 7),
                        "min_residency_ritual_per_day": _sig(fees.residency_fee(blocks_day), 4)}
    text_ex = fees.text_fee(v("text.example_in"), v("text.example_out"))
    return {
        "example_lifespan_blocks": span,
        "example_within_10000_bound": span <= life,
        "example_resident_blocks_current_to_expiry": resident_blocks,
        "example_residency_fee_ritual": _sig(fees.residency_fee(resident_blocks)),
        "example_residency_in_text_example_fees": _sig(fees.residency_fee(resident_blocks) / text_ex),
        "max_residency_fee_ritual_10000_blocks": _sig(fees.residency_fee(life)),
        "max_frequency_for_256_calls_at_ttl30": max_freq_at_cap,
        "cap_256_with_example_frequency_50_lifespan": fees.scheduler_expiry_offset(cap, f, t),
        "cap_256_with_example_frequency_50_within_bound": fees.scheduler_expiry_offset(cap, f, t) <= life,
        "residency_floor_for_one_always_resident_call": per_day,
    }


def escrow():
    """D. Worst-case reserve for one text call, under the reading 'maximum sequence length = context window'."""
    ctx = v("llm.context_tokens")
    base = v("text.base_fee")
    out_rate = v("text.output_per_m") / 1e6
    in_rate = v("text.input_per_m") / 1e6
    reserve_all_out = base + ctx * out_rate      # most expensive way to spend ctx tokens
    reserve_all_in = base + ctx * in_rate        # cheapest way (all fresh input)
    dep = v("wallet.example_deposit")
    ex_fee = fees.text_fee(v("text.example_in"), v("text.example_out"))
    return {
        "assumption": "reserve = base + max_sequence_tokens * rate with max_sequence_tokens = 1M (docs line 187); "
                      "docs line 697 does not give the registry value",
        "reserve_ritual_all_output": _sig(reserve_all_out),
        "reserve_ritual_all_fresh_input": _sig(reserve_all_in),
        "reserve_over_example_fee": _sig(reserve_all_out / ex_fee),
        "example_deposit_ritual": dep,
        "deposit_covers_reserve": dep >= reserve_all_in,
        "max_sequence_tokens_a_0.01_deposit_can_reserve_as_output": int((dep - base) / out_rate),
        "max_sequence_tokens_a_0.01_deposit_can_reserve_as_input": int((dep - base) / in_rate),
        "concurrent_max_reserve_jobs_per_100_ritual": int(100 // reserve_all_out),
    }


def counts():
    """E. Prose counts that must add up."""
    return {
        "precompiles_sync_plus_async": int(v("precompiles.sync") + v("precompiles.async")),
        "precompiles_stated_total": int(v("precompiles.total")),
        "sums_to_total": v("precompiles.sync") + v("precompiles.async") == v("precompiles.total"),
        # Structural, Execution, InclusionComplete, ExclusionCompliant, OrderingCompliant, MiniBlocksCompliant
        "block_validity_conjuncts_in_formula": 6,
        "block_validity_conjuncts_in_subtitle": 6,
        "block_validity_conjuncts_in_sentence": 5,
    }
