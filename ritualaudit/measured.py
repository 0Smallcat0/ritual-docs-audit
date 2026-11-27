"""The one number in this repo that does not come from the docs: block time read from the chain.

The record is written by `probe_rpc.py` (two eth_getBlockByNumber reads, read-only) and committed in
`measurements/`, so results do not depend on the network. It is a measurement at one moment, not a constant.
"""
import json
from pathlib import Path

RECORD = Path(__file__).resolve().parent.parent / "measurements" / "rpc_block_time_2026-11-27.json"


def record():
    return json.loads(RECORD.read_text(encoding="utf-8"))


def ms_per_block():
    r = record()
    lo, hi = r["blocks"]
    return (hi["timestamp"] - lo["timestamp"]) * 1000.0 / (hi["number"] - lo["number"])
