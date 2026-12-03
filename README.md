# ritual-docs-audit

**Finding: Ritual's docs state the block time two ways, ~350 ms in Quick Start (`llms-full:44`) and 150–200 ms in Execution Models (`:98`) and Long-Running Tasks (`:1136`). Two block timestamps 200,000 blocks apart on the public RPC the docs list (chain 784) give 166.0 ms per block, so the 150–200 ms figure matches the chain and the ~350 ms figure is 2.1× too slow. Using it to convert the docs' block limits gives wrong durations: the 500-block short-async budget is 83 s (the docs print "75–100 seconds"), not 175 s; the 10,000-block scheduler lifespan is 27.7 min, not 58 min.** (`python run.py`, section `B_block_time_conflict`)

## Question
Do the fee formulas, escrow rules and scheduler limits in Ritual Chain's public docs (https://docs.ritualfoundation.org/, snapshot of 2026-11-28) reproduce their own worked examples and agree with each other, and what do they imply for cost and incentives?

## Method
Every number is transcribed once in `ritualaudit/params.py` with its source line; the provenance tests read the pinned 2026-11-28 snapshot and fail if a cited line does not hold the value. `audit.py` evaluates the formulas; `errorfee.py` runs a seeded (784) simulation of an executor that answers cheap requests with `hasError=true`; `probe_rpc.py` reads two block timestamps (read-only RPC; the record is in `measurements/`). Standard library only. `llms-full:N` is line N of Ritual's plain-text docs mirror `https://docs.ritualfoundation.org/llms-full.txt`, fetched by `fetch_sources.py` and pinned by SHA-256 (the text is Ritual's and is not copied here).

## Results (all from `outputs/results.json`)
| # | Result | Section |
|---|---|---|
| 1 | All 8 worked pricing examples (text, cached text, image, audio, video) reproduce at the printed precision. The image and video examples hold at steps=15 and steps=20 / fps=16, the divisors in their formulas; the docs say "baseline settings" (`:250`) without listing them. | `A_worked_examples` |
| 2 | Block time: finding above. Measured 166.0 ms (one read, 2026-11-27 21:25 UTC; timestamps are whole seconds). Converted with 350 ms, the limits of 500, 2,000, 10,000 and 70,000 blocks come out 2.1× longer than on chain (the 150–200 ms figure gives 1.75–2.33× shorter ones). | `B` |
| 3 | Scheduler: reading "from the current block until the call's expiry" (`:1354`) as start offset + frequency × (numCalls − 1) + ttl, the docs' own example (`:1371-1374`) is charged 0.0119 RITUAL at admission, 20× their text-call example. Keeping one call resident costs at least 1e13 wei per block, 5.2 RITUAL/day at the measured block time (2.47 at 350 ms). `numCalls` = 256 fits the 10,000-block bound only for `frequency` ≤ 39 at ttl 30 (frequency 50 would need 12,780). | `C` |
| 4 | Error fee: a failed call settles with a fixed 0.01 RITUAL (`:697`), 16.8× the docs' example call. For the assumed workloads in `errorfee.py`, the honest fee is below it for 99.9 % of chat-like requests and 7 % of long-context ones. The pages do not say how the 0.01 is split among the recipients named for settlement (`:1299`) or whether a false `hasError` is penalised; the table gives the penalty × detection probability that would offset it. | `F` |
| 5 | Escrow: the reserve is "from the model's maximum sequence length" (`:697`), value not given. If that is the 1M-token context (`:187`), one call reserves 2.158 RITUAL, 3,633× the example fee, and a 0.01 RITUAL deposit like the one in the docs' wallet snippet (`:293`) covers 4,632 output tokens. `maxCompletionTokens` (`:670`) may bound the reserve; the docs do not say. | `D` |
| 6 | Prose: Block Validity says "Six conjuncts" (`:2506`) and "all five conjuncts" (`:2508`) above a six-term formula (`:2510`). On TTL expiry the design chapter says "the executor is slashed and the request is rescheduled" (`:2388`); the lifecycle table says expired jobs are "cleaned up" and escrow reclaimed (`:133`) and failures have "no automatic retry" (`:132`). The two pages are different layers and the docs do not reconcile them. | `E`, `params.QUOTES` |

## Rerun
```
git clone <repo-url> ritual-docs-audit && cd ritual-docs-audit
python run.py                          # prints all results, rewrites outputs/results.json
python -m unittest discover -s tests   # results tests; provenance tests skip until sources are fetched
python fetch_sources.py                # downloads Ritual's docs, checks SHA-256, enables provenance tests
python probe_rpc.py                    # optional: repeats the block-time read (network, read-only)
```
Python 3.12, no packages; the tests take about 12 s. If the docs change after 2026-11-28 `fetch_sources.py` exits 2 and the provenance tests skip with a message, because the line citations apply to the pinned snapshot.

## Scope
Docs text plus one read-only block-timestamp measurement; no transaction was sent and no executor was queried, so results 3–5 state what the pages imply, not live behaviour. The block time is a measurement at one moment and can move. Workload profiles in result 4 and the reserve reading in result 5 are explicit assumptions in the code; the docs publish one example call, not a distribution, and no registry values.

MIT License, © 2026 Chih-Chun Tsai.
