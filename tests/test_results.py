"""Results are pinned: a changed parameter, formula or seed changes outputs/results.json and fails here."""
import copy
import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
import run  # noqa: E402
from ritualaudit import params  # noqa: E402


def fresh():
    return json.loads(json.dumps(run.compute()))


class Results(unittest.TestCase):
    def test_matches_committed_outputs(self):
        golden = json.loads((ROOT / "outputs" / "results.json").read_text(encoding="utf-8"))
        self.assertEqual(fresh(), golden)

    def test_deterministic(self):
        self.assertEqual(fresh(), fresh())

    def test_changed_parameter_changes_results(self):
        golden = json.loads((ROOT / "outputs" / "results.json").read_text(encoding="utf-8"))
        saved = copy.copy(params.PARAMS)
        try:
            params.PARAMS["text.output_per_m"] = params.P(2.1585, 237, "2.1584 RITUAL per 1M tokens")
            self.assertNotEqual(fresh(), golden)
        finally:
            params.PARAMS.clear()
            params.PARAMS.update(saved)
        self.assertEqual(fresh(), golden)

    def test_all_worked_examples_reproduce(self):
        rows = run.compute()["A_worked_examples"]
        self.assertEqual(len(rows), 8)
        self.assertTrue(all(r["agrees"] for r in rows), rows)

    def test_measured_block_time_is_recomputed_from_the_record(self):
        rec = json.loads((ROOT / "measurements" / "rpc_block_time_2026-11-27.json").read_text(encoding="utf-8"))
        lo, hi = rec["blocks"]
        self.assertEqual(rec["chain_id"], 784)
        self.assertEqual(hi["number"] - lo["number"], rec["block_span"])
        self.assertEqual(hi["timestamp"] - lo["timestamp"], rec["seconds_span"])
        self.assertEqual(rec["ms_per_block"], round(rec["seconds_span"] * 1000 / rec["block_span"], 1))
        self.assertEqual(rec["ms_per_block"], 166.0)

    def test_headline_numbers(self):
        r = fresh()
        b = r["B_block_time_conflict"]
        self.assertEqual(b["measured_ms_per_block"], 166.0)
        self.assertTrue(b["measured_inside_150_200_ms"])
        self.assertEqual(b["spc_budget_seconds_at_350ms"], 175.0)
        self.assertFalse(b["spc_350_inside_stated_window"])
        self.assertEqual(b["spc_budget_seconds_at_measured"], 83.01)
        self.assertTrue(b["spc_measured_inside_stated_window"])
        self.assertEqual(b["stated_window_implies_ms_per_block"], [150.0, 200.0])
        self.assertEqual(b["max_lifespan_minutes_at_350ms"], 58.33)
        self.assertEqual(b["max_lifespan_minutes_at_measured"], 27.67)
        c = r["C_scheduler"]
        self.assertEqual(c["example_residency_fee_ritual"], 0.0119)
        self.assertEqual(c["max_frequency_for_256_calls_at_ttl30"], 39)
        self.assertEqual(c["residency_floor_for_one_always_resident_call"]["measured"]["min_residency_ritual_per_day"], 5.204)
        d = r["D_escrow"]
        self.assertEqual(d["max_sequence_tokens_a_0.01_deposit_can_reserve_as_output"], 4632)
        f = r["F_error_fee"]
        self.assertEqual(f["breakeven_output_tokens_no_prompt"], 4632)
        self.assertEqual(f["error_fee_over_docs_example_fee"], 16.83)
        self.assertEqual(r["E_counts"]["block_validity_conjuncts_in_sentence"], 5)


if __name__ == "__main__":
    unittest.main()
