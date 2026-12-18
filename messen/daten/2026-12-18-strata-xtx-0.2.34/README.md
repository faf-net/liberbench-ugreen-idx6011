# Measurements of 18 Dec 2026: Strata 0.2.34 and my own build `0.2.34-xtx3`, in use since 18 Dec, 15:16

Strata 0.2.34 ships engine 0.1.84 and control 0.1.84, again a new package of the main engine for the RX 7900; its notes name faster runs on the RX 7900 class and identical tokens and logits for Flash-Next against 0.2.33. My patch applied unchanged to the 0.2.34 source, so the build is `0.2.34-xtx3`. My release chain tested it and switched over at 15:16. Card in my quiet power setting unless a file or a run says `max`; NAS services running, my agent and its memory service paused during the chain.

"plain" is the original Flash-Next IQ3_XXS (`faber`), "steered" the variant with control vector and image input that my agent works with (`liber`).

| File | What |
|---|---|
| `checks/build-test.json` | `0.2.34-xtx3` (`t-fo-*`) against the build in use (`0.2.33-xtx3`), plain and steered, two rounds; `t-fo-aus` = `0.2.34-xtx3` with the gfx1100 prompt switches off |
| `checks/comparison-block.json`, `-verdict.json`, `-loads.json` | in the format of the Strata release notes: `alt` = 0.2.33 package, `neu` = 0.2.34 package, `xtx` = `0.2.34-xtx3`, each steered and plain, a fresh load each time, four quiet rounds plus one at full power, prose and a 4K document, reading 16K and 32K with hidden numbers; per load the writing speed |
| `checks/task-set-and-250k.json`, `task-set-summary.json` | task set and 250K prompts on `0.2.34-xtx3` |
| `checks/rescue-steered.json`, `checks/soak-90min.txt` | self-rescue and 90 minutes of continuous load, steered |
| `strata-bench-alternating/`, `strata-bench-alternating-max/` | `tools/strata_bench.py --long`, plain, three rounds alternating between the 0.2.34 package and `0.2.34-xtx3`, and one round at full power |
| `strom-*.json`, `kaltstart-*.json`, `wartezeit*.json`, `zwei.json`, `memory-*.json`, `needles-*-faber.json`, `needles-*-liber.json`, `bench/`, `../tiefe-20261218-0.2.34.jsonl` | the operating measurements on `0.2.34-xtx3` after the switch-over |

There is no needle test of the unchanged 0.2.34 release; the release's figure in the comparison is the one measured on 4 Dec with engine 0.1.73 (`../2026-12-04-strata-xtx-0.2.25/release-0.2.25/`). The task set was not repeated on this build; the range of repeated runs is in `../2026-12-13-strata-xtx-0.2.30/task-set-repeats.json`.

## Comparison in the format of the release notes

| Median of four quiet rounds, tokens/s | 0.2.33 package | 0.2.34 package | `0.2.34-xtx3` |
|---|---:|---:|---:|
| steered, prose | 64.8 | 65.5 | 67.2 |
| steered, 4K document | 66.5 | 68.0 | 72.6 |
| plain, prose | 70.4 | 70.5 | 69.7 |
| plain, 4K document | 74.7 | 74.7 | 74.3 |
| reading the 4K document, steered / plain | 767 / 829 | 767 / 827 | 996 / 1,084 |
| reading 16K, steered / plain | 1,991 / 2,001 | 2,002 / 2,012 | 2,391 / 2,554 |
| reading 32K, steered / plain | 2,542 / 2,448 | 2,545 / 2,440 | 3,224 / 3,250 |

All hidden numbers were found; no error lines in any engine log.

## Checks before it went into use

| Check | Result |
|---|---|
| comparison with `0.2.33-xtx3`, two rounds | steered 16K / 58K / 128K reading 2,416 / 3,486 / 3,627 against 2,433 / 3,521 / 3,659 (median of two rounds), all hidden numbers found, image input, tool call and control vector as before, no error lines |
| task set, 102 graded tasks | steered 98, plain 98 (on `0.2.33-xtx3`: 97 and 97) |
| 250K prompt | 70.7 to 72.1 s, the hidden number found every time |
| self-rescue, steered | passed |
| 90 minutes of continuous load, steered | 1,330 requests, 0 errors, 190 of 190 hidden numbers, no non-finite values |
| switch-over (18 Dec, 15:16), acceptance | passed for steered and plain |

## Operating measurements after the switch-over

| What | steered | plain |
|---|---:|---:|
| writing, answers of 1,500 tokens | 71.7 tokens/s | 72.8 tokens/s |
| energy per 1,000 written tokens, whole UPS branch | 1.5 Wh | 1.5 Wh |
| first answer after loading (median of five runs) | 19.5 s | 19.5 s |
| available RAM, loaded and idle | 8.3 GiB | 4.5 GiB |
| 250K needle | 75.8 s, found | 76.5 s, found |

The engine holds about the same as before (steered 43.5 GiB, plain 47.8 GiB).
