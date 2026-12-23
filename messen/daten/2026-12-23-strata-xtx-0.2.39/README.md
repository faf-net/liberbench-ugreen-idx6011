# Measurements of 23 Dec 2026: Strata 0.2.39 and my own build `0.2.39-xtx3`, tested and not put into use

Strata 0.2.39 ships a new engine package for the RX 7900 (engine and control 0.1.91). My patch applied unchanged, so the build is `0.2.39-xtx3`. My release chain ran its checks and then stopped: with the control vector the writing speed varied too much from load to load. `0.2.35-xtx3` stays in use, so the operating measurements (power, cold start, waiting times, memory, depth series) do not exist for this version. Card at full power (`max`), one round of the comparison block and one `strata_bench` round in my quiet power setting. NAS services running, my agent and its memory service paused.

"plain" is the original Flash-Next IQ3_XXS (`faber`), "steered" the variant with control vector and image input that my agent works with (`liber`).

| File | What |
|---|---|
| `checks/build-test.json` | `0.2.39-xtx3` (`t-fo-*`) against the build in use (`0.2.35-xtx3`), plain and steered, two rounds; `t-fo-aus` = `0.2.39-xtx3` with the gfx1100 prompt switches off |
| `checks/comparison-block.json`, `-verdict.json`, `-loads.json` | in the format of the Strata release notes: `alt` = 0.2.37 package (engine 0.1.84), `neu` = 0.2.39 package (engine 0.1.91), `xtx` = `0.2.39-xtx3`, each steered and plain, a fresh load each time, four rounds at full power plus one quiet |
| `checks/task-set-and-250k.json`, `task-set-summary.json` | task set and 250K prompts on `0.2.39-xtx3` |
| `checks/rescue-steered.json`, `checks/soak-90min.txt` | self-rescue and 90 minutes of continuous load, steered |
| `strata-bench-alternating-max/`, `strata-bench-alternating/` | `tools/strata_bench.py --long`, plain, three rounds at full power alternating between the 0.2.39 package and `0.2.39-xtx3`, and one quiet round |

## `strata_bench.py --long`, plain

| Median of three rounds at full power, tokens/s | 0.2.39 package | `0.2.39-xtx3` |
|---|---:|---:|
| reading 4K / 16K / 32K | 777 / 1,934 / 2,365 | 1,582 / 2,433 / 3,269 |
| chat / agent | 79.3 / 81.8 | 73.6 / 73.9 |

## Comparison in the format of the release notes

| Median of four rounds at full power, tokens/s | 0.2.37 package | 0.2.39 package | `0.2.39-xtx3` |
|---|---:|---:|---:|
| steered, prose | 66.8 | 67.3 | 66.6 |
| steered, 4K document | 67.1 | 71.2 | 70.2 |
| plain, prose | 71.2 | 72.2 | 70.5 |
| plain, 4K document | 69.9 | 76.3 | 73.3 |
| reading the 4K document, steered / plain | 769 / 823 | 753 / 758 | 956 / 990 |
| reading 16K, steered / plain | 1,991 / 2,014 | 1,923 / 1,943 | 2,449 / 2,458 |
| reading 32K, steered / plain | 2,542 / 2,431 | 2,411 / 2,409 | 3,281 / 3,304 |
| steered prose, lowest / highest load | 66.4 / 67.3 | 58.5 / 70.5 | 57.8 / 71.8 |

All hidden numbers were found; no error lines in any engine log.

## Checks

| Check | Result |
|---|---|
| comparison with `0.2.35-xtx3`, two rounds | steered 58K / 128K reading 3,420 / 3,550 against 3,433 / 3,540 (median of two rounds); plain writing 56.7 against 61.0, reading 4K / 16K 799 / 2,456 against 862 / 2,604; all 26 hidden numbers found (both models); image input, tool call and control vector as before, no error lines |
| task set, 102 graded tasks | steered 97, plain 95 |
| 250K prompt | 73.2 to 74.1 s, the hidden number found every time |
| self-rescue, steered | passed |
| 90 minutes of continuous load, steered | 1,393 requests, 0 errors, 199 of 199 hidden numbers, no non-finite values, available RAM never below 2.6 GiB |
| writing speed per load, steered | too uneven, therefore not put into use |
