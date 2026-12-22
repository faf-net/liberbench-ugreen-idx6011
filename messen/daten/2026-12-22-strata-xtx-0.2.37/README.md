# Measurements of 22 Dec 2026: Strata 0.2.37 and my own build `0.2.37-xtx3`, in use on 22 Dec from 07:11 to 14:47

Strata 0.2.37 ships control 0.1.89 but no new engine package for the RX 7900; the release runs here with engine 0.1.84 from the 0.2.34 package. Its notes are mainly about Qwen4 (`strata-q4-lite` 0.1.89). My patch applied unchanged to the 0.2.37 source, so the build is `0.2.37-xtx3` with engine 0.1.89. My release chain tested it and switched over at 07:11. Card at full power (`max`), one round of the comparison block and one `strata_bench` round in my quiet power setting, which stays the setting in use. NAS services running, my agent and its memory service paused during the chain. I did not measure 0.2.36.

"plain" is the original Flash-Next IQ3_XXS (`faber`), "steered" the variant with control vector and image input that my agent works with (`liber`).

| File | What |
|---|---|
| `checks/build-test.json` | `0.2.37-xtx3` (`t-fo-*`) against the build in use (`0.2.35-xtx3`), plain and steered, two rounds; `t-fo-aus` = `0.2.37-xtx3` with the gfx1100 prompt switches off |
| `checks/comparison-block.json`, `-verdict.json`, `-loads.json` | in the format of the Strata release notes: `alt` = 0.2.35 package, `neu` = 0.2.37 package (engine 0.1.84, control 0.1.89), `xtx` = `0.2.37-xtx3`, each steered and plain, a fresh load each time, four rounds at full power plus one quiet, prose and a 4K document, reading 16K and 32K with hidden numbers; per load the writing speed |
| `checks/task-set-and-250k.json`, `task-set-summary.json` | task set and 250K prompts on `0.2.37-xtx3` |
| `checks/rescue-steered.json`, `checks/soak-90min.txt` | self-rescue and 90 minutes of continuous load, steered |
| `strata-bench-alternating-max/`, `strata-bench-alternating/` | `tools/strata_bench.py --long`, plain, three rounds at full power alternating between the 0.2.37 package and `0.2.37-xtx3`, and one quiet round |
| `strata-bench-own-builds-max/` | `tools/strata_bench.py --long` after the switch-over: `0.2.35-xtx3` and `0.2.37-xtx3` directly against each other, steered and plain, three alternating rounds at full power |
| `strom-*.json`, `kaltstart-*.json`, `wartezeit*.json`, `zwei.json`, `memory-*.json`, `needles-*-faber.json`, `needles-*-liber.json`, `bench/`, `../tiefe-20261222-0.2.37.jsonl` | the operating measurements on `0.2.37-xtx3` after the switch-over, at full power |

There is no needle test of the unchanged 0.2.37 release; the release's figure in the comparison is the one measured on 4 Dec with engine 0.1.73 (`../2026-12-04-strata-xtx-0.2.25/release-0.2.25/`). The task set was not repeated on this build; the range of repeated runs is in `../2026-12-13-strata-xtx-0.2.30/task-set-repeats.json`. The power figures here are at full power; for the quiet setting in use, `../2026-12-18-strata-xtx-0.2.34/strom-*.json` stands.

## My own builds against each other

| Median of three rounds at full power, tokens/s | `0.2.35-xtx3` | `0.2.37-xtx3` |
|---|---:|---:|
| steered, chat / agent | 75.7 / 89.3 | 72.3 / 78.9 |
| steered, reading 4K / 16K / 32K | 1,631 / 2,371 / 3,231 | 1,592 / 2,465 / 3,318 |
| plain, chat / agent | 78.9 / 82.9 | 72.5 / 81.4 |
| plain, reading 4K / 16K / 32K | 1,703 / 2,532 / 3,170 | 1,539 / 2,456 / 3,101 |

In chat the new build writes more slowly in each round, with both versions of the model. The cause is open; `0.2.35-xtx3` runs here again for that reason.

## Comparison in the format of the release notes

| Median of four rounds at full power, tokens/s | 0.2.35 package | 0.2.37 package | `0.2.37-xtx3` |
|---|---:|---:|---:|
| steered, prose | 65.8 | 66.9 | 69.3 |
| steered, 4K document | 68.2 | 71.6 | 70.3 |
| plain, prose | 72.0 | 70.8 | 71.2 |
| plain, 4K document | 74.0 | 73.2 | 72.8 |
| reading the 4K document, steered / plain | 765 / 809 | 767 / 827 | 975 / 1,000 |
| reading 16K, steered / plain | 1,987 / 1,993 | 1,994 / 2,012 | 2,401 / 2,457 |
| reading 32K, steered / plain | 2,533 / 2,429 | 2,541 / 2,423 | 3,281 / 3,288 |

The quiet round: steered prose 66.7 / 66.0 / 69.6, plain prose 66.2 / 68.7 / 66.8 tokens/s (same order). All hidden numbers were found; no error lines in any engine log.

## Checks before it went into use

| Check | Result |
|---|---|
| comparison with `0.2.35-xtx3`, two rounds | steered 58K / 128K reading 3,496 / 3,608 against 3,417 / 3,559 (median of two rounds), all 26 hidden numbers found, image input, tool call and control vector as before, no error lines |
| task set, 102 graded tasks | steered 98, plain 96 (on `0.2.35-xtx3`: 97 and 98) |
| 250K prompt | 72.6 to 74.0 s, the hidden number found every time |
| self-rescue, steered | passed |
| 90 minutes of continuous load, steered | 1,421 requests, 0 errors, 203 of 203 hidden numbers, no non-finite values, available RAM never below 2.6 GiB |
| switch-over (22 Dec, 07:11), acceptance | passed for steered and plain |

## Operating measurements after the switch-over (full power)

| What | steered | plain |
|---|---:|---:|
| writing, answers of 1,500 tokens | 74.1 tokens/s | 73.2 tokens/s |
| energy per 1,000 written tokens, whole UPS branch | 1.7 Wh | 1.7 Wh |
| first answer after loading (median of five runs) | 21.6 s | 20.5 s |
| available RAM, loaded and idle | 8.0 GiB | 4.6 GiB |
| 250K needle | 77.3 s, found | 77.7 s, found |

The engine holds the same as before (steered 43.5 GiB, plain 47.8 GiB).
