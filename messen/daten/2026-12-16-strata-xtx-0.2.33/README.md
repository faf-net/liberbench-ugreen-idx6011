# Measurements of 16 Dec 2026: Strata 0.2.33 and my own build `0.2.33-xtx3`, in use since 16 Dec, 20:13

Strata 0.2.33 ships engine 0.1.83 and control 0.1.83, again a new package of the main engine for the RX 7900, rebuilt from the 0.2.33 source; for Flash-Next its notes name word-for-word identical answers against 0.1.81. Its focus is Qwen4-35B-A3B on the main engine on AMD cards and DFlash2 for Qwen4. My patch applied unchanged to the 0.2.33 source, so the build is `0.2.33-xtx3`. My release chain started by itself at 15:36, tested it and switched over by itself at 20:13. Card in my quiet power setting unless a file or a run says `max`; NAS services running, my agent and its memory service paused during the chain.

"plain" is the original Flash-Next IQ3_XXS (`faber`), "steered" the variant with control vector and image input that my agent works with (`liber`).

| File | What |
|---|---|
| `checks/build-test.json` | `0.2.33-xtx3` (`t-fo-*`) against the build in use (`0.2.32-xtx3`), plain and steered, two rounds; `t-fo-aus` = `0.2.33-xtx3` with the gfx1100 prompt switches off |
| `checks/comparison-block.json`, `-verdict.json`, `-loads.json` | in the format of the Strata release notes: `alt` = 0.2.32 package, `neu` = 0.2.33 package, `xtx` = `0.2.33-xtx3`, each steered and plain, a fresh load each time, four quiet rounds plus one at full power, prose and a 4K document, reading 16K and 32K with hidden numbers; per load the writing speed |
| `checks/task-set-and-250k.json`, `task-set-summary.json` | task set and 250K prompts on `0.2.33-xtx3` |
| `checks/rescue-steered.json`, `checks/soak-90min.txt` | self-rescue and 90 minutes of continuous load, steered |
| `strata-bench-alternating/`, `strata-bench-alternating-max/` | `tools/strata_bench.py --long`, plain, three rounds alternating between the 0.2.33 package and `0.2.33-xtx3`, and one round at full power |
| `strom-*.json`, `kaltstart-*.json`, `wartezeit*.json`, `zwei.json`, `memory-*.json`, `needles-*-faber.json`, `needles-*-liber.json`, `bench/`, `../tiefe-20261216-0.2.33.jsonl` | the operating measurements on `0.2.33-xtx3` after the switch-over |

There is no needle test of the unchanged 0.2.33 release; the release's figure in the comparison is the one measured on 4 Dec with engine 0.1.73 (`../2026-12-04-strata-xtx-0.2.25/release-0.2.25/`), which reads as fast as 0.1.83 in the alternating runs. The task set was not repeated on this build; the range of repeated runs is in `../2026-12-13-strata-xtx-0.2.30/task-set-repeats.json`.

## Comparison in the format of the release notes

| Median of four quiet rounds, tokens/s | 0.2.32 package | 0.2.33 package | `0.2.33-xtx3` |
|---|---:|---:|---:|
| steered, prose | 65.4 | 65.1 | 67.6 |
| steered, 4K document | 69.8 | 67.4 | 72.8 |
| plain, prose | 67.1 | 70.0 | 71.0 |
| plain, 4K document | 67.2 | 75.4 | 78.5 |
| reading the 4K document, steered / plain | 766 / 813 | 769 / 827 | 1,001 / 1,099 |
| reading 16K, steered / plain | 1,994 / 2,010 | 1,987 / 1,987 | 2,371 / 2,527 |
| reading 32K, steered / plain | 2,547 / 2,432 | 2,550 / 2,431 | 3,225 / 3,241 |

All hidden numbers were found; no error lines in any engine log. The 0.2.32 package (engine 0.1.81) and the 0.2.33 package (engine 0.1.83) read equally fast.

## Checks before it went into use

| Check | Result |
|---|---|
| comparison with `0.2.32-xtx3`, two rounds | steered 16K / 58K / 128K reading 2,417 / 3,412 / 3,535 against 2,423 / 3,438 / 3,548 (median of two rounds), all hidden numbers found, image input, tool call and control vector as before, no error lines |
| task set, 102 graded tasks | steered 97, plain 97 (on `0.2.32-xtx3`: 97 and 97) |
| 250K prompt | 72.8 to 73.8 s, the hidden number found every time |
| self-rescue, steered | passed |
| 90 minutes of continuous load, steered | 1,323 requests, 0 errors, 189 of 189 hidden numbers, no non-finite values |
| switch-over (16 Dec, 20:13), acceptance | passed for steered and plain |

## Operating measurements after the switch-over

| What | steered | plain |
|---|---:|---:|
| writing, answers of 1,500 tokens | 68.8 tokens/s | 72.2 tokens/s |
| energy per 1,000 written tokens, whole UPS branch | 1.5 Wh | 1.5 Wh |
| first answer after loading (median of five runs) | 19.5 s | 22.5 s |
| available RAM, loaded and idle | 7.7 GiB | 3.9 GiB |
| 250K needle | 77.3 s, found | 78.4 s, found |

The engine holds about the same as before (steered 43.4 GiB, plain 47.8 GiB).
