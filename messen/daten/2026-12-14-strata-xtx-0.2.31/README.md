# Measurements of 14 Dec 2026: Strata 0.2.31 and my own build `0.2.31-xtx3`, in use since 14 Dec, 16:41

Strata 0.2.31 ships control 0.1.80 and no new package of the main engine for the RX 7900: the engine for this model stays 0.1.73, as since 0.2.25. Its notes name a fix for the update to the v3 model files, faster engine downloads, ModelScope as a second download source, more Qwen4 builds and fixes to image input of the lean Qwen4 engine, nothing for Flash-Next on this card. "Release 0.2.31" in these files is therefore the 0.2.25 engine package with the 0.2.31 control. My patch applied unchanged to the 0.2.31 source, so the build is `0.2.31-xtx3`. My release chain started on 14 Dec at 12:13, tested it and switched over by itself. Card in my quiet power setting unless a file or a run says `max`; NAS services running, my agent and its memory service paused during the chain.

"plain" is the original Flash-Next IQ3_XXS (`faber`), "steered" the variant with control vector and image input that my agent works with (`liber`).

| File | What |
|---|---|
| `checks/build-test.json` | `0.2.31-xtx3` (`t-fo-*`) against the build in use (`0.2.30-xtx3`), plain and steered, two rounds; `t-fo-aus` = `0.2.31-xtx3` with the gfx1100 prompt switches off |
| `checks/comparison-block.json`, `-verdict.json`, `-loads.json` | in the format of the Strata release notes: `alt` = 0.2.30 package, `neu` = 0.2.31 package, `xtx` = `0.2.31-xtx3`, each steered and plain, a fresh load each time, four quiet rounds plus one at full power, prose and a 4K document, reading 16K and 32K with hidden numbers; per load the writing speed |
| `checks/task-set-and-250k.json`, `task-set-summary.json` | task set and 250K prompts on `0.2.31-xtx3` |
| `checks/rescue-steered.json`, `checks/soak-90min.txt` | self-rescue and 90 minutes of continuous load, steered |
| `strata-bench-alternating/`, `strata-bench-alternating-max/` | `tools/strata_bench.py --long`, plain, three rounds alternating between the 0.2.31 package and `0.2.31-xtx3`, and one round at full power |
| `strom-*.json`, `kaltstart-*.json`, `wartezeit*.json`, `zwei.json`, `memory-*.json`, `needles-*-faber.json`, `needles-*-liber.json`, `bench/`, `../tiefe-20261214-0.2.31.jsonl` | the operating measurements on `0.2.31-xtx3` after the switch-over |

There is no needle test of the unchanged 0.2.31 release: its engine is the one measured on 4 Dec (`../2026-12-04-strata-xtx-0.2.25/release-0.2.25/`). The task set was not repeated on this build; the range of repeated runs is in `../2026-12-13-strata-xtx-0.2.30/task-set-repeats.json`.

## Comparison in the format of the release notes

| Median of four quiet rounds, tokens/s | 0.2.30 package | 0.2.31 package | `0.2.31-xtx3` |
|---|---:|---:|---:|
| steered, prose | 64.8 | 64.9 | 68.7 |
| steered, 4K document | 67.8 | 67.6 | 74.2 |
| plain, prose | 67.6 | 69.8 | 70.7 |
| plain, 4K document | 70.6 | 71.6 | 78.8 |
| reading the 4K document, steered / plain | 769 / 826 | 767 / 827 | 997 / 1,094 |
| reading 16K, steered / plain | 1,984 / 2,006 | 1,989 / 2,001 | 2,386 / 2,535 |
| reading 32K, steered / plain | 2,538 / 2,437 | 2,535 / 2,436 | 3,220 / 3,243 |

All hidden numbers were found; no error lines in any engine log. The 0.2.30 and 0.2.31 packages are the same engine with a different control and read equally fast.

## Checks before it went into use

| Check | Result |
|---|---|
| comparison with `0.2.30-xtx3`, two rounds | steered 16K / 58K / 128K reading 2,407 / 3,426 / 3,541 against 2,426 / 3,431 / 3,539 (median of two rounds), all hidden numbers found, image input, tool call and control vector as before, no error lines |
| task set, 102 graded tasks | steered 97, plain 97 (on `0.2.30-xtx3`: 97 and 97) |
| 250K prompt | 72.9 to 74.2 s, the hidden number found every time |
| self-rescue, steered | passed |
| 90 minutes of continuous load, steered | 1,323 requests, 0 errors, 189 of 189 hidden numbers, no non-finite values |
| switch-over (14 Dec, 16:41), acceptance | passed for steered and plain |

## Operating measurements after the switch-over

| What | steered | plain |
|---|---:|---:|
| writing, answers of 1,500 tokens | 71.1 tokens/s | 72.4 tokens/s |
| energy per 1,000 written tokens, whole UPS branch | 1.4 Wh | 1.5 Wh |
| first answer after loading (median of five runs) | 18.5 s | 19.5 s |
| available RAM, loaded and idle | 7.9 GiB | 4.5 GiB |
| 250K needle | 76.1 s, found | 77.8 s, found |

The engine holds the same as on 13 Dec (steered 43.4 GiB, plain 47.7 GiB).
