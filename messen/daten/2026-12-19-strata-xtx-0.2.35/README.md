# Measurements of 19 Dec 2026: Strata 0.2.35 and my own build `0.2.35-xtx3`, in use since 19 Dec, 19:39

Strata 0.2.35 ships control 0.1.85 but no new engine package for the RX 7900; the release runs here with engine 0.1.84 from the 0.2.34 package. Its notes are mainly about Qwen4 (`strata-q4-lite` 0.1.85). My patch applied unchanged to the 0.2.35 source, so the build is `0.2.35-xtx3` with engine 0.1.85. My release chain tested it and switched over at 19:39. From this release on the chain measures with the card at full power (`max`); one round of the comparison block and one `strata_bench` round still run in my quiet power setting, which stays the setting in use. NAS services running, my agent and its memory service paused during the chain.

"plain" is the original Flash-Next IQ3_XXS (`faber`), "steered" the variant with control vector and image input that my agent works with (`liber`).

| File | What |
|---|---|
| `checks/build-test.json` | `0.2.35-xtx3` (`t-fo-*`) against the build in use (`0.2.34-xtx3`), plain and steered, two rounds; `t-fo-aus` = `0.2.35-xtx3` with the gfx1100 prompt switches off |
| `checks/comparison-block.json`, `-verdict.json`, `-loads.json` | in the format of the Strata release notes: `alt` = 0.2.34 package, `neu` = 0.2.35 package (engine 0.1.84, control 0.1.85), `xtx` = `0.2.35-xtx3`, each steered and plain, a fresh load each time, four rounds at full power plus one quiet, prose and a 4K document, reading 16K and 32K with hidden numbers; per load the writing speed |
| `checks/task-set-and-250k.json`, `task-set-summary.json` | task set and 250K prompts on `0.2.35-xtx3` |
| `checks/rescue-steered.json`, `checks/soak-90min.txt` | self-rescue and 90 minutes of continuous load, steered |
| `strata-bench-alternating-max/`, `strata-bench-alternating/` | `tools/strata_bench.py --long`, plain, three rounds at full power alternating between the 0.2.35 package and `0.2.35-xtx3`, and one quiet round (until 0.2.34 it was the other way round) |
| `strom-*.json`, `kaltstart-*.json`, `wartezeit*.json`, `zwei.json`, `memory-*.json`, `needles-*-faber.json`, `needles-*-liber.json`, `bench/`, `../tiefe-20261219-0.2.35.jsonl` | the operating measurements on `0.2.35-xtx3` after the switch-over, at full power |

There is no needle test of the unchanged 0.2.35 release; the release's figure in the comparison is the one measured on 4 Dec with engine 0.1.73 (`../2026-12-04-strata-xtx-0.2.25/release-0.2.25/`). The task set was not repeated on this build; the range of repeated runs is in `../2026-12-13-strata-xtx-0.2.30/task-set-repeats.json`. The power figures here are at full power; for the quiet setting in use, `../2026-12-18-strata-xtx-0.2.34/strom-*.json` stands.

## Comparison in the format of the release notes

| Median of four rounds at full power, tokens/s | 0.2.34 package | 0.2.35 package | `0.2.35-xtx3` |
|---|---:|---:|---:|
| steered, prose | 67.1 | 66.4 | 70.1 |
| steered, 4K document | 70.7 | 70.1 | 72.4 |
| plain, prose | 70.6 | 70.9 | 73.8 |
| plain, 4K document | 72.0 | 73.3 | 80.1 |
| reading the 4K document, steered / plain | 767 / 827 | 770 / 829 | 1,000 / 1,078 |
| reading 16K, steered / plain | 1,995 / 2,006 | 1,997 / 2,011 | 2,385 / 2,560 |
| reading 32K, steered / plain | 2,532 / 2,446 | 2,548 / 2,443 | 3,228 / 3,253 |

The quiet round: steered prose 65.3 / 64.9 / 66.4, plain prose 68.5 / 70.2 / 71.2 tokens/s (same order). All hidden numbers were found; no error lines in any engine log.

## Checks before it went into use

| Check | Result |
|---|---|
| comparison with `0.2.34-xtx3`, two rounds | steered 58K / 128K reading 3,454 / 3,559 against 3,452 / 3,578 (median of two rounds), all 26 hidden numbers found, image input, tool call and control vector as before, no error lines |
| task set, 102 graded tasks | steered 97, plain 98 (on `0.2.34-xtx3`: 98 and 98) |
| 250K prompt | 72.8 to 73.6 s, the hidden number found every time |
| self-rescue, steered | passed |
| 90 minutes of continuous load, steered | 1,337 requests, 0 errors, 191 of 191 hidden numbers, no non-finite values |
| switch-over (19 Dec, 19:39), acceptance | passed for steered and plain |

## Operating measurements after the switch-over (full power)

| What | steered | plain |
|---|---:|---:|
| writing, answers of 1,500 tokens | 70.0 tokens/s | 76.0 tokens/s |
| energy per 1,000 written tokens, whole UPS branch | 1.7 Wh | 1.7 Wh |
| first answer after loading (median of five runs) | 19.5 s | 22.5 s |
| available RAM, loaded and idle | 8.0 GiB | 4.2 GiB |
| 250K needle | 76.2 s, found | 77.3 s, found |

The engine holds the same as before (steered 43.5 GiB, plain 47.8 GiB).
