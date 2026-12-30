# Measurements of 30 Dec 2026: Strata 0.2.46 and my own build `0.2.46-xtx3`, in use

Strata 0.2.46 (engine and control 0.1.98) repacks the Linux packages for AMD cards on ROCm 7.14.1, which according to the release notes fixes a crash at start-up of 0.2.45. My patch applied unchanged, so the build is `0.2.46-xtx3`. My release chain passed it and switched over on 30 Dec 2026 at 16:47. Before that `0.2.45-xtx3` (engine 0.1.97) was in use from 29 Dec, 23:11; I did not publish that build, because it contains the same faulty library as the 0.2.45 package. Card at full power (`max`) unless marked quiet. NAS services running, my agent and its memory service paused.

"plain" is the original Flash-Next IQ3_XXS (`faber`), "steered" the variant with control vector and image input that my agent works with (`liber`). The run configs are in [`konfig/strata-xtx-0.2.46/`](../../../konfig/strata-xtx-0.2.46/).

| File | What |
|---|---|
| `strata-bench-alternating-max/` | `tools/strata_bench.py --long`, plain, three rounds at full power in alternation: `release` = 0.2.46 package with the tuning table it ships, `release-own-table` = the same package with my table, `strata-xtx` = `0.2.46-xtx3` with my table |
| `strata-bench-alternating/` | one quiet round, 0.2.46 package and `0.2.46-xtx3` |
| `release-0.2.46/needles-*.json` | `tools/needle_bench.py` on the unchanged 0.2.46 package, plain |
| `checks/build-test.json` | `0.2.46-xtx3` (`t-fo-*`) against the build in use at that time (`0.2.45-xtx3`), plain and steered, two rounds; `t-fo-aus` = `0.2.46-xtx3` with the gfx1100 prompt switches off |
| `checks/against-build-in-use.json`, `-loads.json` | `0.2.46-xtx3` against `0.2.45-xtx3`, eight fresh loads each, plain and steered |
| `checks/0.2.45-against-0.2.35.json` | `0.2.45-xtx3` against `0.2.35-xtx3` on 29 Dec, fresh loads in alternation |
| `checks/comparison-block.json`, `-verdict.json`, `-loads.json` | in the format of the Strata release notes: `alt` = 0.2.45 package, `neu` = 0.2.46 package, `xtx` = `0.2.46-xtx3`, each steered and plain, a fresh load each time |
| `checks/task-set-and-250k.json`, `task-set-summary.json` | task set and 250K prompts on `0.2.46-xtx3` |
| `checks/rescue-steered.json`, `checks/soak-90min.txt` | self-rescue and 90 minutes of continuous load, steered |
| `strom-faber.json`, `strom-liber.json`, `kaltstart-*.json`, `wartezeit*.json`, `zwei.json`, `memory-*.json`, `needles-*.json`, `bench/`, `../tiefe-20261230-0.2.46.jsonl` | the operating measurements on `0.2.46-xtx3` after the switch-over, at full power |
| `strom-*-leise.json` | the power measurement repeated on the same build with the card on its quiet setting (2,800 MHz, −100 mV), the way it runs every day; the power chart uses these |
| `nebenlast.json` | download and transcoding while the model writes, original and uncensored, card on its quiet setting |

## `strata_bench.py --long`, plain

| Median of three rounds at full power, tokens/s | 0.2.46 package | 0.2.46 package, my tuning table | `0.2.46-xtx3` |
|---|---:|---:|---:|
| reading 4K / 16K / 32K | 830 / 1,897 / 2,259 | 834 / 1,993 / 2,379 | 1,737 / 2,499 / 3,256 |
| chat / agent | 83.9 / 83.8 | 89.1 / 84.1 | 82.7 / 86.8 |

All three ran with `STRATA_ARENA_PIN_GIB=0`, that is with all model data pinned in RAM.

My table gives the release about 5 % at 16K and 32K and nothing at 4K. With the same table my own build reads 108 / 25 / 37 % faster. In decode the single runs spread more than the medians differ: in chat the package reached 79.2 to 85.8, the package with my table 81.6 to 89.1 and my own build 81.2 to 86.3.

In the quiet round and in the comparison block the 0.2.46 package was started with a path to a table that does not exist in the package, so it ran without one. Since the package's own table covers none of the shapes, reading speed is the same with it and without it.

## My own builds against each other

| Mean over the loads, tokens/s | `0.2.35-xtx3` | `0.2.45-xtx3` |
|---|---:|---:|
| steered (6 loads each), chat / document | 76.0 / 67.4 | 79.0 / 71.4 |
| steered, reading 58K / 128K | 3,393 / 3,540 | 3,388 / 3,530 |
| steered, writing after 58K / 128K | 60.8 / 58.4 | 65.6 / 65.3 |
| steered, lowest available RAM | 4.8 GiB | 4.8 GiB |
| plain (4 loads each), chat / document | 78.8 / 70.7 | 82.9 / 76.3 |
| plain, reading 58K / 128K | 3,425 / 3,568 | 3,455 / 3,569 |
| plain, writing after 58K / 128K | 62.1 / 68.0 | 68.8 / 68.4 |
| plain, lowest available RAM | 2.8 GiB | 3.5 GiB |

`0.2.46-xtx3` against `0.2.45-xtx3`, eight loads each:

| | steered | plain |
|---|---:|---:|
| chat | −1.0 % | −1.0 % |
| document | −1.0 % | −1.6 % |
| reading 58K / 128K | −0.6 % / +0.1 % | −0.2 % / +0.2 % |
| lowest available RAM | 4.9 GiB | 3.0 GiB |

## Settings

`STRATA_ARENA_PIN_GIB=0` pins the whole expert arena again; the reason is in [the README of 25 Dec](../2026-12-25-strata-xtx-0.2.42/README.md). `STRATA_KV_AUTO_RESIDENT=0` (steered only) keeps the K/V on the card; with it moved to RAM, less than 4 GiB stay available during long prompts. `STRATA_HIPBLASLT_TUNING` points to a table measured on this card with Strata's `tools/hip/tune_hipblaslt`: 26 shapes, under a minute. Of the 8 shapes the engine uses here for reading, my table covers 7; the file `gfx1100-hipblaslt-100401.txt` in the 0.2.46 package covers none.

## Checks

| Check | Result |
|---|---|
| comparison with `0.2.45-xtx3`, two rounds | every hidden number found; image input, tool call and control vector as before |
| task set, 102 graded tasks | steered 98, plain 98 |
| 250K prompt | 72.3 to 74.1 s, the hidden number found every time |
| self-rescue, steered | passed |
| 90 minutes of continuous load, steered | 1,092 requests, 0 errors, 156 of 156 hidden numbers, no non-finite values, available RAM never below 6.3 GiB |
| cold start, median | 21.5 s plain, 19.5 s steered |
