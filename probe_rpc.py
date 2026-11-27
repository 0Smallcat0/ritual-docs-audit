"""Read-only check of the block time: two eth_getBlockByNumber calls on the public RPC the docs list.

    python probe_rpc.py                 # prints the measurement
    python probe_rpc.py --save PATH     # also writes the record (see measurements/)

Only eth_chainId, eth_blockNumber and two eth_getBlockByNumber (no transaction objects) are sent.
Timestamps are whole seconds, so over SPAN blocks the reading is exact to about 2 s / SPAN.
"""
import argparse
import datetime
import json
import urllib.request

RPC = "https://rpc.ritualfoundation.org"   # docs: Quick Start table (llms-full:45)
SPAN = 200_000
LAG = 3                                      # stay off the very tip


def call(method, params):
    req = urllib.request.Request(
        RPC, json.dumps({"jsonrpc": "2.0", "id": 1, "method": method, "params": params}).encode(),
        {"content-type": "application/json", "user-agent": "ritual-docs-audit/1"})
    return json.load(urllib.request.urlopen(req, timeout=30))["result"]


def measure():
    chain_id = int(call("eth_chainId", []), 16)
    head = int(call("eth_blockNumber", []), 16)
    hi, lo = head - LAG, head - LAG - SPAN
    blocks = []
    for n in (lo, hi):
        b = call("eth_getBlockByNumber", [hex(n), False])
        blocks.append({"number": int(b["number"], 16), "timestamp": int(b["timestamp"], 16)})
    dn = blocks[1]["number"] - blocks[0]["number"]
    dt = blocks[1]["timestamp"] - blocks[0]["timestamp"]
    return {
        "rpc": RPC, "chain_id": chain_id,
        "read_at_utc": datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "blocks": blocks, "block_span": dn, "seconds_span": dt,
        "ms_per_block": round(dt * 1000 / dn, 1),
    }


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--save")
    a = ap.parse_args()
    m = measure()
    print(json.dumps(m, indent=2))
    if a.save:
        with open(a.save, "w", encoding="utf-8", newline="\n") as fh:
            fh.write(json.dumps(m, indent=2) + "\n")
