# Measurements of 25 Dec 2026: Strata 0.2.42 and my own build `0.2.42-xtx3`, in use for a few hours, and why it writes more slowly

Strata 0.2.42 ships a new engine package for the RX 7900 (engine and control 0.1.94). My patch applied unchanged, so the build is `0.2.42-xtx3`. My release chain passed it and switched over at 03:22; because of the slower writing I went back to `0.2.35-xtx3` at 11:58. Card at full power (`max`); one round of the comparison block and one `strata_bench` round in my quiet power setting. NAS services running, my agent and its memory service paused.

"plain" is the original Flash-Next IQ3_XXS (`faber`), "steered" the variant with control vector and image input that my agent works with (`liber`).

| File | What |
|---|---|
| `pin-limit/pin-limit.json` | the search for the cause: writing speed per fresh load with different settings, both of my builds and the unchanged release packages |
| `strata-bench-0.2.35-against-0.2.42-max/` | `tools/strata_bench.py --long`: `0.2.35-xtx3` and `0.2.42-xtx3` directly against each other, steered and plain, three alternating rounds at full power |
| `checks/build-test.json` | `0.2.42-xtx3` (`t-fo-*`) against the build in use (`0.2.35-xtx3`), plain and steered, two rounds; `t-fo-aus` = `0.2.42-xtx3` with the gfx1100 prompt switches off |
| `checks/comparison-block.json`, `-verdict.json`, `-loads.json` | in the format of the Strata release notes: `alt` = 0.2.39 package (engine 0.1.91), `neu` = 0.2.42 package (engine 0.1.94), `xtx` = `0.2.42-xtx3`, each steered and plain, a fresh load each time, four rounds at full power plus one quiet |
| `checks/task-set-and-250k.json`, `task-set-summary.json` | task set and 250K prompts on `0.2.42-xtx3` |
| `checks/rescue-steered.json`, `checks/soak-90min.txt` | self-rescue and 90 minutes of continuous load, steered |
| `strata-bench-alternating-max/`, `strata-bench-alternating/` | `tools/strata_bench.py --long`, plain, three rounds at full power alternating between the 0.2.42 package and `0.2.42-xtx3`, and one quiet round |
| `strom-*.json`, `kaltstart-*.json`, `wartezeit*.json`, `zwei.json`, `memory-*.json`, `needles-*.json`, `bench/`, `../tiefe-20261225-0.2.42.jsonl` | the operating measurements on `0.2.42-xtx3` after the switch-over, at full power |

## My own builds against each other

| Median of three rounds at full power, tokens/s | `0.2.35-xtx3` | `0.2.42-xtx3` |
|---|---:|---:|
| steered, chat / agent | 77.3 / 84.2 | 70.1 / 78.6 |
| steered, reading 4K / 16K / 32K | 1,618 / 2,363 / 3,239 | 1,580 / 2,448 / 3,313 |
| plain, chat / agent | 81.4 / 85.0 | 71.9 / 75.0 |
| plain, reading 4K / 16K / 32K | 1,673 / 2,522 / 3,152 | 1,546 / 2,433 / 3,252 |

Compared question by question (three questions, median per question over the rounds, geometric mean of the ratios), the new build writes 5.6 % (steered) and 10.8 % (plain) more slowly in chat.

## The cause: only part of the experts is pinned in RAM

Up to 0.2.35 the engine registers the whole expert arena (about 40 GiB) with the driver. Since the source of 0.2.37 it caps that under Linux at 85 % of `ttm.pages_limit`, less the pinned host KV; the rest stays pageable. On this machine (`pages_limit` 8,171,133 pages, about 31 GiB, the kernel's default) that leaves 22 GiB plain and 25 GiB steered. `STRATA_ARENA_PIN_GIB=0` turns the cap off, and with it the protection against stalls and heavy swapping it is there for. The 0.2.37 release package for this card still had the older engine 0.1.84 without the cap.

Each load: three warm-up answers, then 15 answers of 100 tokens at temperature 0. Tokens/s, mean over the loads (number of loads):

| | plain | steered | pinned |
|---|---:|---:|---|
| `0.2.35-xtx3` | 78.8 (5) | 75.5 (5) | all |
| `0.2.42-xtx3` | 71.8 (3) | 73.8 (3) | 22 / 25 GiB |
| `0.2.42-xtx3`, `STRATA_ARENA_PIN_GIB=0` | 77.3 (2) | 80.2 (2) | all |
| `0.2.42-xtx3`, kernel limit read by the engine raised (test container only) | 78.3 (3) | 80.3 (3) | all |
| 0.2.42 release package (engine 0.1.94) | 72.5 (2) | – | 22 GiB |
| 0.2.42 release package, `STRATA_ARENA_PIN_GIB=0` | 78.2 (2) | – | all |
| 0.2.35 release package (engine 0.1.84) | 71.5 (2) | – | all |

Draft acceptance is the same in all of them (0.58 to 0.60 plain, 0.62 to 0.64 steered). Single loads with other settings are in the file as well: the packed decode matrices off, a larger share of video memory for the experts, the new attention kernels off. None of them brings the speed back while the limit is in place. One load each is a hint, not a result.

Not checked yet with everything pinned on 0.2.42: long prompts, continuous load, available RAM.

## `strata_bench.py --long`, plain

| Median of three rounds at full power, tokens/s | 0.2.42 package | `0.2.42-xtx3` |
|---|---:|---:|
| reading 4K / 16K / 32K | 772 / 1,928 / 2,371 | 1,567 / 2,428 / 3,248 |
| chat / agent | 74.8 / 77.7 | 73.1 / 76.1 |

## Comparison in the format of the release notes

| Median of four rounds at full power, tokens/s | 0.2.39 package | 0.2.42 package | `0.2.42-xtx3` |
|---|---:|---:|---:|
| steered, prose | 70.7 | 69.8 | 70.6 |
| steered, 4K document | 72.5 | 73.4 | 72.2 |
| plain, prose | 72.8 | 70.7 | 71.0 |
| plain, 4K document | 75.8 | 74.7 | 75.8 |
| reading the 4K document, steered / plain | 762 / 750 | 758 / 754 | 983 / 976 |
| reading 16K, steered / plain | 1,942 / 1,937 | 1,946 / 1,926 | 2,445 / 2,436 |
| reading 32K, steered / plain | 2,386 / 2,406 | 2,399 / 2,388 | 3,298 / 3,286 |

All hidden numbers were found; no slow loads.

## Checks

| Check | Result |
|---|---|
| comparison with `0.2.35-xtx3`, two rounds | steered 16K / 58K / 128K reading 2,460 / 3,466 / 3,581 against 2,380 / 3,352 / 3,542, writing 66.5 against 68.2; plain writing 69.5 against 68.2, reading 4K / 16K / 58K 776 / 2,445 / 3,510 against 768 / 2,530 / 3,438; every hidden number found; image input, tool call and control vector as before |
| available RAM, steered, against `0.2.35-xtx3` | 7.9 against 8.5 GiB after loading; lowest value during long prompts 4.6 against 6.3 GiB (two rounds) |
| task set, 102 graded tasks | steered 95, plain 98 |
| 250K prompt | 72.9 to 73.4 s, the hidden number found every time |
| self-rescue, steered | passed |
| 90 minutes of continuous load, steered | 1,316 requests, 0 errors, 188 of 188 hidden numbers, no non-finite values, available RAM never below 5.8 GiB |
| cold start, median | 20.5 s with both models |

The chain's short comparison did not show the slower writing; it only came out in `strata_bench.py`.
