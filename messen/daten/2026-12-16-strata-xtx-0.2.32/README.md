# Measurements of 15/16 Dec 2026: Strata 0.2.32 and my own build `0.2.32-xtx3`, in use since 16 Dec, 03:48

Strata 0.2.32 ships engine 0.1.81 and control 0.1.82: the first new package of the main engine for the RX 7900 since 0.2.25. According to its notes every engine is rebuilt from the 0.2.32 source, with the same answers for Flash-Next and the same or slightly higher speed; besides that it brings K-quant builds of Qwen4-35B-A3B, Qwen4 on the main engine (NVIDIA, Intel, Mac), dedicated kernels for the R9700 and settings for RX 6000 cards. My patch applied unchanged to the 0.2.32 source, so the build is `0.2.32-xtx3`. My release chain ran from 15 Dec, 23:20, tested it and switched over by itself on 16 Dec at 03:48. Card in my quiet power setting unless a file or a run says `max`; NAS services running, my agent and its memory service paused during the chain.

"plain" is the original Flash-Next IQ3_XXS (`faber`), "steered" the variant with control vector and image input that my agent works with (`liber`).

| File | What |
|---|---|
| `checks/build-test.json` | `0.2.32-xtx3` (`t-fo-*`) against the build in use (`0.2.31-xtx3`), plain and steered, two rounds; `t-fo-aus` = `0.2.32-xtx3` with the gfx1100 prompt switches off |
| `checks/comparison-block.json`, `-verdict.json`, `-loads.json` | in the format of the Strata release notes: `alt` = 0.2.31 package, `neu` = 0.2.32 package, `xtx` = `0.2.32-xtx3`, each steered and plain, a fresh load each time, four quiet rounds plus one at full power, prose and a 4K document, reading 16K and 32K with hidden numbers; per load the writing speed |
| `checks/task-set-and-250k.json`, `task-set-summary.json` | task set and 250K prompts on `0.2.32-xtx3` |
| `checks/rescue-steered.json`, `checks/soak-90min.txt` | self-rescue and 90 minutes of continuous load, steered |
| `strata-bench-alternating/`, `strata-bench-alternating-max/` | `tools/strata_bench.py --long`, plain, three rounds alternating between the 0.2.32 package and `0.2.32-xtx3`, and one round at full power |
| `strom-*.json`, `kaltstart-*.json`, `wartezeit*.json`, `zwei.json`, `memory-*.json`, `needles-*-faber.json`, `needles-*-liber.json`, `bench/`, `../tiefe-20261216-0.2.32.jsonl` | the operating measurements on `0.2.32-xtx3` after the switch-over |

There is no needle test of the unchanged 0.2.32 release; the release's figure in the comparison is the one measured on 4 Dec with engine 0.1.73 (`../2026-12-04-strata-xtx-0.2.25/release-0.2.25/`), which reads as fast as 0.1.81 in the alternating runs. The task set was not repeated on this build; the range of repeated runs is in `../2026-12-13-strata-xtx-0.2.30/task-set-repeats.json`.

## Comparison in the format of the release notes

| Median of four quiet rounds, tokens/s | 0.2.31 package | 0.2.32 package | `0.2.32-xtx3` |
|---|---:|---:|---:|
| steered, prose | 64.7 | 66.0 | 68.5 |
| steered, 4K document | 67.5 | 69.5 | 77.6 |
| plain, prose | 68.6 | 70.0 | 70.8 |
| plain, 4K document | 72.0 | 71.9 | 76.0 |
| reading the 4K document, steered / plain | 767 / 824 | 769 / 832 | 1,025 / 1,076 |
| reading 16K, steered / plain | 1,991 / 2,007 | 1,999 / 2,009 | 2,382 / 2,530 |
| reading 32K, steered / plain | 2,541 / 2,430 | 2,538 / 2,443 | 3,223 / 3,240 |

All hidden numbers were found; no error lines in any engine log. The 0.2.31 package (engine 0.1.73) and the 0.2.32 package (engine 0.1.81) read equally fast.

## Checks before it went into use

| Check | Result |
|---|---|
| comparison with `0.2.31-xtx3`, two rounds | steered 16K / 58K / 128K reading 2,378 / 3,416 / 3,540 against 2,383 / 3,433 / 3,557 (median of two rounds), all hidden numbers found, image input, tool call and control vector as before, no error lines |
| task set, 102 graded tasks | steered 97, plain 97 (on `0.2.31-xtx3`: 97 and 97) |
| 250K prompt | 72.9 to 73.7 s, the hidden number found every time |
| self-rescue, steered | passed |
| 90 minutes of continuous load, steered | 1,323 requests, 0 errors, 189 of 189 hidden numbers, no non-finite values |
| switch-over (16 Dec, 03:48), acceptance | passed for steered and plain |

## Operating measurements after the switch-over

| What | steered | plain |
|---|---:|---:|
| writing, answers of 1,500 tokens | 71.0 tokens/s | 72.2 tokens/s |
| energy per 1,000 written tokens, whole UPS branch | 1.5 Wh | 1.4 Wh |
| first answer after loading (median of five runs) | 21.5 s | 19.5 s |
| available RAM, loaded and idle | 7.7 GiB | 4.2 GiB |
| 250K needle | 76.3 s, found | 78.4 s, found |

The new engine holds about the same as the old one (steered 43.5 GiB, plain 47.8 GiB).
