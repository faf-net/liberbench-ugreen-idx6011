# Measurements of 8 Dec 2026: Strata 0.2.29 and my own build `0.2.29-xtx3`, in use since 8 Dec, 13:00

Strata 0.2.29 ships control 0.1.77 and no new engine package for the RX 7900: the engine for this model stays 0.1.73, as since 0.2.25. Its notes name an updated MTP layer for Qwen4-35B-A3B, DFlash2 for NVIDIA and fixes to the app and the terminal, nothing for Flash-Next on this card. "Release 0.2.29" in these files is therefore the 0.2.25 engine package with the 0.2.29 control. My patch applied unchanged to the 0.2.29 source, so the build is `0.2.29-xtx3`. My release chain tested it and switched over by itself. Card in my quiet power setting unless a file or a run says `max`; NAS services running, my agent and its memory service paused during the chain.

"plain" is the original Flash-Next IQ3_XXS (`faber`), "steered" the variant with control vector and image input that my agent works with (`liber`).

| File | What |
|---|---|
| `checks/build-test.json` | `0.2.29-xtx3` (`t-fo-*`) against the build in use (`0.2.28-xtx3`), plain and steered, two rounds; `t-fo-aus` = `0.2.29-xtx3` with the gfx1100 prompt switches off |
| `checks/comparison-block.json`, `-verdict.json`, `-loads.json` | in the format of the Strata release notes: `alt` = 0.2.28 package, `neu` = 0.2.29 package, `xtx` = `0.2.29-xtx3`, each steered and plain, a fresh load each time, four quiet rounds plus one at full power, prose and a 4K document, reading 16K and 32K with hidden numbers; per load the writing speed, so that slow loads show |
| `checks/task-set-and-250k.json`, `task-set-summary.json` | task set and 250K prompts on `0.2.29-xtx3` |
| `checks/rescue-steered.json`, `checks/soak-90min.txt` | self-rescue and 90 minutes of continuous load, steered |
| `strata-bench-alternating/`, `strata-bench-alternating-max/` | `tools/strata_bench.py --long`, plain, three rounds alternating between the 0.2.29 package and `0.2.29-xtx3`, and one round at full power |
| `strom-*.json`, `kaltstart-*.json`, `wartezeit*.json`, `zwei.json`, `memory-*.json`, `needles-*-faber.json`, `needles-*-liber.json`, `bench/`, `../tiefe-20261208-0.2.29.jsonl` | the operating measurements on `0.2.29-xtx3` after the switch-over |

There is no needle test of the unchanged 0.2.29 release: its engine is the one measured on 4 Dec (`../2026-12-04-strata-xtx-0.2.25/release-0.2.25/`).

## Comparison in the format of the release notes

| Median of four quiet rounds, tokens/s | 0.2.28 package | 0.2.29 package | `0.2.29-xtx3` |
|---|---:|---:|---:|
| steered, prose | 65.2 | 64.7 | 68.2 |
| steered, 4K document | 66.2 | 63.2 | 73.3 |
| plain, prose | 68.8 | 70.3 | 71.8 |
| plain, 4K document | 69.2 | 73.7 | 79.5 |
| reading the 4K document, steered / plain | 749 / 821 | 743 / 826 | 997 / 1,080 |
| reading 16K, steered / plain | 1,981 / 2,000 | 1,984 / 1,992 | 2,358 / 2,522 |
| reading 32K, steered / plain | 2,537 / 2,430 | 2,534 / 2,416 | 3,202 / 3,200 |

All hidden numbers were found; no error lines in any engine log. The 0.2.28 and 0.2.29 packages are the same engine with a different control and read equally fast; their decode differences go in opposite directions for the two variants and are within the noise.

## Slow loads

A slow load is one whose median writing speed is below 90 % of the fastest load of the same row.

| Where | slow loads | writing speed per load, quiet, tokens/s |
|---|---:|---|
| `0.2.29-xtx3` | 0 of 16 | steered 69.0, 68.5, 69.1, 66.8 · plain 71.1, 72.8, 71.8, 69.8 |
| 0.2.29 package | 1 of 10 | plain 75.4, 70.3, **65.0**, 72.0 |
| 0.2.28 package | 0 of 10 | steered 64.4, 67.3, 64.9, 65.9 · plain 69.0, 66.3, 68.7, 68.9 |

None in production after the switch-over. Cause still unknown.

## Checks before it went into use

| Check | Result |
|---|---|
| comparison with `0.2.28-xtx3`, two rounds | steered 16K / 58K / 128K reading 2,393 / 3,379 / 3,537 against 2,378 / 3,382 / 3,471 (median of two rounds), all hidden numbers found, image input, tool call and control vector as before, no error lines |
| task set, 102 graded tasks | steered 96, plain 96 (on `0.2.28-xtx3`: 98 and 94) |
| 250K prompt | 73.3 to 75.1 s, the hidden number found every time |
| self-rescue, steered | passed |
| 90 minutes of continuous load, steered | 1,309 requests, 0 errors, 187 of 187 hidden numbers, no non-finite values |
| switch-over (13:00), acceptance | passed for steered and plain |

## How firm is one point of the task set

The same evening I ran the task set five times in a row on `0.2.29-xtx3`, each run with a freshly loaded engine, temperature 0, thinking on, at most 8,000 tokens (without the 250K prompts). Plain scored 97 to 98, steered 96 to 98 of 102 (after the correction of task `si-1` on 8 Dec, see `docs/releases.md`); between two runs up to three tasks flipped, and only about half of the answers were word for word the same. A difference of one or two points between builds is therefore not a finding. The raw runs are not part of this folder.

## Operating measurements after the switch-over

| What | steered | plain |
|---|---:|---:|
| writing, answers of 1,500 tokens | 68.3 tokens/s | 71.3 tokens/s |
| energy per 1,000 written tokens, whole UPS branch | 1.6 Wh | 1.5 Wh |
| first answer after loading, warm (median) | 19.5 s | 20.6 s |
| available RAM, loaded and idle | 6.5 GiB | 3.5 GiB |
| 250K needle | 77.5 s, found | 78.9 s, found |

Available RAM is 1.1 to 1.8 GiB lower than on 5 Dec; the engine holds the same (steered 43.4 GiB, plain 47.4 GiB), the difference is the other NAS services at the time of the measurement.
