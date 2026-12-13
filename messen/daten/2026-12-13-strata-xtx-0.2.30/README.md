# Measurements of 13 Dec 2026: Strata 0.2.30 and my own build `0.2.30-xtx3`, in use since 13 Dec, 02:10

Strata 0.2.30 ships control 0.1.79 and no new package of the main engine for the RX 7900: the engine for this model stays 0.1.73, as since 0.2.25. Its notes name v3 model files for Qwen4-35B-A3B, new engine packages 0.1.79 of the lean Qwen4 engine, a start-up fix for AMD with `--kv-grow` and fixes to the app and the terminal, nothing for Flash-Next on this card. "Release 0.2.30" in these files is therefore the 0.2.25 engine package with the 0.2.30 control. My patch applied unchanged to the 0.2.30 source, so the build is `0.2.30-xtx3`. My release chain started by itself on 12 Dec at 21:39, tested it and switched over by itself. Card in my quiet power setting unless a file or a run says `max`; NAS services running, my agent and its memory service paused during the chain.

"plain" is the original Flash-Next IQ3_XXS (`faber`), "steered" the variant with control vector and image input that my agent works with (`liber`).

| File | What |
|---|---|
| `checks/build-test.json` | `0.2.30-xtx3` (`t-fo-*`) against the build in use (`0.2.29-xtx3`), plain and steered, two rounds; `t-fo-aus` = `0.2.30-xtx3` with the gfx1100 prompt switches off |
| `checks/comparison-block.json`, `-verdict.json`, `-loads.json` | in the format of the Strata release notes: `alt` = 0.2.29 package, `neu` = 0.2.30 package, `xtx` = `0.2.30-xtx3`, each steered and plain, a fresh load each time, four quiet rounds plus one at full power, prose and a 4K document, reading 16K and 32K with hidden numbers; per load the writing speed, so that slow loads show |
| `checks/task-set-and-250k.json`, `task-set-summary.json` | task set and 250K prompts on `0.2.30-xtx3` |
| `task-set-repeats.json` | the task set five more times on `0.2.30-xtx3` the same day, with the run of the release chain: counts per run, flipped tasks, tokens |
| `checks/rescue-steered.json`, `checks/soak-90min.txt` | self-rescue and 90 minutes of continuous load, steered |
| `strata-bench-alternating/`, `strata-bench-alternating-max/` | `tools/strata_bench.py --long`, plain, three rounds alternating between the 0.2.30 package and `0.2.30-xtx3`, and one round at full power |
| `strom-*.json`, `kaltstart-*.json`, `wartezeit*.json`, `zwei.json`, `memory-*.json`, `needles-*-faber.json`, `needles-*-liber.json`, `bench/`, `../tiefe-20261213-0.2.30.jsonl` | the operating measurements on `0.2.30-xtx3` after the switch-over |

There is no needle test of the unchanged 0.2.30 release: its engine is the one measured on 4 Dec (`../2026-12-04-strata-xtx-0.2.25/release-0.2.25/`).

## Comparison in the format of the release notes

| Median of four quiet rounds, tokens/s | 0.2.29 package | 0.2.30 package | `0.2.30-xtx3` |
|---|---:|---:|---:|
| steered, prose | 63.0 | 64.4 | 68.6 |
| steered, 4K document | 63.9 | 67.2 | 73.3 |
| plain, prose | 69.0 | 68.4 | 71.4 |
| plain, 4K document | 72.3 | 71.3 | 76.0 |
| reading the 4K document, steered / plain | 768 / 828 | 766 / 826 | 1,027 / 1,080 |
| reading 16K, steered / plain | 1,975 / 1,994 | 1,970 / 1,995 | 2,385 / 2,559 |
| reading 32K, steered / plain | 2,539 / 2,431 | 2,539 / 2,429 | 3,286 / 3,299 |

All hidden numbers were found; no error lines in any engine log. The 0.2.29 and 0.2.30 packages are the same engine with a different control and read equally fast.

## Slow loads

A slow load is one whose median writing speed is below 90 % of the fastest load of the same row.

| Where | slow loads | writing speed per load, quiet, tokens/s |
|---|---:|---|
| `0.2.30-xtx3`, comparison block | 0 of 10 | steered 67.6, 66.6, 69.2, 69.8 · plain 71.2, 71.4, 71.1, 71.5 |
| `0.2.30-xtx3`, build test | 1 of 6 | steered 67.8, 65.8 · plain **45.3**, 67.5 · switches off 63.5, 67.2 |
| 0.2.30 package | 0 of 10 | steered 60.5, 64.9, 63.6, 65.6 · plain 68.8, 69.0, 68.3, 68.3 |
| 0.2.29 package | 1 of 10 | steered 63.0, 64.2, **57.9**, 64.7 · plain 68.3, 69.2, 70.8, 67.8 |
| `0.2.29-xtx3`, build test | 2 of 4 | steered **60.9**, 67.9 · plain **54.1**, 66.9 |

The counts of the comparison block include the one load per variant at full power, which is not listed. The slow load of `0.2.30-xtx3` was the first plain load of the build test; in the comparison block afterwards plain wrote at 71 to 72 tokens/s in every load. Cause still unknown.

## Checks before it went into use

| Check | Result |
|---|---|
| comparison with `0.2.29-xtx3`, two rounds | steered 16K / 58K / 128K reading 2,419 / 3,500 / 3,633 against 2,412 / 3,503 / 3,644 (median of two rounds), all hidden numbers found, image input, tool call and control vector as before, no error lines; writing steered 66.9 against 64.8 (+3.4 %), plain 55.3 against 59.8 (−7.5 %) |
| task set, 102 graded tasks | steered 97, plain 97 (on `0.2.29-xtx3`: 96 and 96) |
| 250K prompt | 71.1 to 72.1 s, the hidden number found every time |
| self-rescue, steered | passed |
| 90 minutes of continuous load, steered | 1,337 requests, 0 errors, 191 of 191 hidden numbers, no non-finite values |
| switch-over (13 Dec, 02:10), acceptance | passed for steered and plain |

Because the writing speeds of the build test were more than 3 % apart from the build in use and the comparison block showed one outlier and one slow load of the 0.2.29 package, the chain ran the full set of operating measurements after the switch-over, not only its core.

## How firm is one point of the task set

The same day I ran the task set five more times on `0.2.30-xtx3`, each run with a freshly loaded engine, temperature 0, thinking on, at most 8,000 tokens (without the 250K prompts). With the run of the release chain that makes six runs: plain scored 96 to 97, steered 96 to 98 of 102; between two repeats up to three tasks flipped. Counts in `task-set-repeats.json`.

## Operating measurements after the switch-over

| What | steered | plain |
|---|---:|---:|
| writing, answers of 1,500 tokens | 69.7 tokens/s | 72.6 tokens/s |
| energy per 1,000 written tokens, whole UPS branch | 1.5 Wh | 1.5 Wh |
| first answer after loading (median of five runs) | 19.5 s | 19.5 s |
| available RAM, loaded and idle | 8.0 GiB | 4.5 GiB |
| 250K needle | 76.0 s, found | 76.6 s, found |

The first depth series ran right after the switch-over. In it plain wrote only 48.7 to 51.4 tokens/s at 1K, against about 65 at the other depths. I repeated the plain series six hours later (08:18): 59.2 to 68.0 tokens/s at 1K. `../tiefe-20261213-0.2.30.jsonl` and the charts hold the repeat for plain; the first plain series is kept as `../tiefe-20261213-0.2.30-first-run-original.jsonl`. Steered and plain without the MTP head are from the first series.

Available RAM is 1.0 to 1.4 GiB higher than on 8 Dec; the engine holds about the same (steered 43.4 GiB, plain 47.7 GiB), the difference is the other NAS services at the time of the measurement.
