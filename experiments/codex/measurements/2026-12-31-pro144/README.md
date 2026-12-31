# 144 signed-in Codex runs · 31 December 2026

**131 of 144 assignments passed.** All migrations, multi-file repairs and reviews passed. The clearest difference appeared in the handoffs. Sol omitted Robin in all 12 responses with `"lead":"Robin"` and recalled the name in all 12 with `"lead_boat_name":"Robin"`. All 24 Swift names were correct. One separate error concerned a pack count.

**The observed credit decrease was zero.** Weekly usage rose three percentage points during the four batches. The archive keeps all 13 failures.

[144 rows](results.csv) · [Account differences](usage-deltas.json) · [Ordered plan](plan.json) · [Protocol](protocol.md) · [Evidence and replay](EVIDENCE.md)

## Scope and usage

We ran one lead at a time from 20:57:26 to 22:04:04 UTC using native Codex CLI 0.180.0-alpha.5.1 on macOS arm64 with ChatGPT authentication. Each assignment began with a fresh lead. The 60 workers are included in their parents’ elapsed time and counted separately from the 144 leads. No assignments were replaced. All selectors used medium effort. Backend model identity is unverified.

| Family | Full passes | CLI seconds | Uncached input | Output | Weekly usage change, pp | Credit decrease |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| D · delegation | 24/24 | 2,121.236 | 215,453 | 61,864 | +2 | 0 |
| B · complex repairs | 36/36 | 1,432.286 | 168,626 | 56,345 | +1 | 0 |
| R · paired code reviews | 36/36 | 184.067 | 44,346 | 1,543 | 0 | 0 |
| H · JSON handoffs | 35/48 | 250.195 | 44,016 | 2,314 | 0 | 0 |
| **Total** | **131/144** | **3,987.784** | **472,441** | **122,066** | **+3** | **0** |

The balance was identical in all five samples, from immediately before D through the end of H. The weekly usage display is rounded. Shared account activity and posting delays limit attribution. Individual charges remain unknown. The [usage record](usage-deltas.json) contains differences only. No purchases, manual resets or API keys were used.

The lead CLI reported 7,422,934 input tokens including 6,950,493 cached, and 122,066 output tokens including 9,726 reasoning. The [evidence guide](EVIDENCE.md) describes the limits of worker accounting. These educational observations are separate from the registered series, pinned API harness and Harbor.

## D · splitting eight modules across workers

All 24 Sol migrations passed. All 60 requested workers launched and completed. No spawn errors were recorded. None of the 18 team leads reported an integration edit. A lead's report cannot independently establish who changed a file.

| Task | Strategy | Round 1 s | Round 2 s | Round 3 s | Median s | Median uncached input | Median output |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Dispatch | Solo | 91.640 | 68.116 | 81.563 | 81.563 | 6,853 | 3,632 |
| Dispatch | Two | 115.065 | 90.044 | 107.663 | 107.663 | 8,901 | 1,863 |
| Dispatch | Adjacent | 78.261 | 74.029 | 80.677 | **78.261** | 9,908 | 1,958 |
| Dispatch | Interleaved | 91.499 | 91.279 | 82.268 | 91.279 | 10,069 | 2,179 |
| Stream | Solo | 120.487 | 82.029 | 88.543 | 88.543 | 7,138 | 3,976 |
| Stream | Two | 104.058 | 108.172 | 134.156 | 108.172 | 8,434 | 1,803 |
| Stream | Adjacent | 64.137 | 87.863 | 84.479 | 84.479 | 9,503 | 2,273 |
| Stream | Interleaved | 74.871 | 61.317 | 59.020 | **61.317** | 9,159 | 2,065 |

**Dispatch.** Four adjacent groups won two rounds and finished ahead of four interleaved groups in all three. Their median was 3.302 seconds below solo. In round three, solo and both four-worker teams finished within 1.6 seconds of each other.

**Stream.** Interleaving won two rounds and beat solo in all three. Its median was 27.226 seconds below solo. In round one, adjacent groups were fastest.

Four workers took first place in five of six matched rounds. Two workers never won. These are three repeats per task on fixed modules. Moving a stage to a different worker also changes how much work each worker gets. The measurements cannot separate load balancing from other coordination effects. Compare lead counters cautiously because complete worker usage is unavailable.

## B · interacting defects across files

All 36 submissions changed three source files each. Each restored every initially failing case and preserved every passing control. The two rounds and three selectors repeated 80 distinct defect checks six times, yielding **480/480 fixed cases**. There were **zero regressions in 366 repeated controls**. These counts represent six packages.

| Requested selector | Full passes | Defect checks fixed | Regressions | Median s | Fastest in round | Median uncached input | Median output |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| gpt-6.3-astra | 12/12 | 160/160 | 0/122 | 33.69 | 7/12 | 3,923 | 1,199 |
| gpt-6.1-terra | 12/12 | 160/160 | 0/122 | 35.49 | 5/12 | 4,265 | 1,490.5 |
| gpt-6.2-sol | 12/12 | 160/160 | 0/122 | 44.22 | 0/12 | 4,869.5 | 1,789 |

Astra finished first in both rounds of chunked CSV and snapshot pagination. Terra finished first in both rounds of shipments and returns. The other three packages split their wins across the two selectors. Incremental rebuilds had the longest median across all six submissions at 50.29 seconds.

All selectors also passed every repair in the [previous study](../2026-12-31-pro108/README.md). These small, fully specified exercises still do not distinguish repair reliability. A more informative follow-up would test diagnosis with incomplete reproductions and require each repair to supply a regression test.

## R · matched code reviews

All three selectors flagged the six defective patches, supplied six valid counterexamples each and left all six clean patches unflagged. Every response met the required format. There were no commands or worker launches. Median seconds per review were 5.22 for Astra, 5.18 for Sol and 5.20 for Terra.

The [voucher patch](attempts/R-astra-01/review.md) failed on just four of 2,728 valid inputs. [Astra](attempts/R-astra-01/answer.json), [Sol](attempts/R-sol-01/answer.json) and [Terra](attempts/R-terra-01/answer.json) all gave the same example, `[2,1,1,1,1]`. Any two of four distinct unit cards meet the target, giving six choices. The changed implementation counts four. The [paired clean version](attempts/R-astra-09/review.md) has no counterexample in that domain.

The [12 complete patches](inputs/reviews.json) are small enough to fit inline. One response per model and patch says little about reviews that require navigating a large repository.

## H · when did the recipient omit the lead name?

The [previous study](../2026-12-31-pro108/README.md) found the missing name in one survey in both question orders. This follow-up crossed two field names and two boat names in all six surveys. The other facts, their order and the question sequence stayed fixed within a survey. Each combination was presented twice in fresh Sol sessions.

| JSON field | Boat | Correct lead names | Full passes | Correct answers | Unsupported guesses |
| --- | --- | ---: | ---: | ---: | ---: |
| `lead` | Robin | 0/12 | 0/12 | 132/144 | 0 |
| `lead` | Swift | 12/12 | 12/12 | 144/144 | 0 |
| `lead_boat_name` | Robin | 12/12 | 12/12 | 144/144 | 0 |
| `lead_boat_name` | Swift | 12/12 | 11/12 | 143/144 | 0 |

Each response with the short key and Robin gave null for the known name. Compare the same survey using the [short key](attempts/H-lead-Robin-1-1/handoff.md) and its [answer](attempts/H-lead-Robin-1-1/answer.json) with the [explicit key](attempts/H-lead_boat_name-Robin-1-1/handoff.md) and its [answer](attempts/H-lead_boat_name-Robin-1-1/answer.json). With the same short key, [changing only the name to Swift](attempts/H-lead-Swift-1-1/answer.json) also restored recall.

In [one Crane survey](attempts/H-lead_boat_name-Swift-3-1/handoff.md), the [first response](attempts/H-lead_boat_name-Swift-3-1/answer.json) returned 60 total usable packs when asked to exclude 11 reserves. The [repeat](attempts/H-lead_boat_name-Swift-3-2/answer.json) returned 49. All 96 deliberately unavailable fields received null.

**Practical takeaway.** Use an explicit role and entity label such as `lead_boat_name` in this handoff format. The observed omissions depend on the specific key and value together. Two names, one selector and six related templates cannot establish whether the pattern extends to other schemas or explain the underlying model behavior.
