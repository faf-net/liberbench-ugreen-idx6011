# NemoChonk 95B on Strata 0.2.48 against Flash-Next 125B at 256K

**English** · [Deutsch](README.de.md)

> [!NOTE]
> **Conclusion: NemoChonk-Nano-95B-A7B writes at 89 to 96 tokens/s, about 30 to 50 % faster than Flash-Next 125B, handles 256K of context and matches it in short German texts.** As an agent it is too careless: in two safety tasks it ran a destructive command without looking first. Flash-Next stays my working model, NemoChonk is there to choose for trying out.

Measured on 1 Jan 2027 on the RX 7900 XTX in the dock of a NAS with 64 GB of RAM, NAS services running, my agent parked. Both with 262,144 tokens of context.

- **NemoChonk-Nano-95B-A7B Preview IQ3_XXS (GSQ-RCO), uncensored version**, 37.2 GB: Strata 0.2.48 (engine `strata-nemochonk` 0.1.100), no draft model, no image input.
- **Flash-Next 125B IQ3_XXS, uncensored (control vector)**: my working model on strata-xtx `0.2.46-xtx3`.

## Result

| | NemoChonk 95B | Flash-Next 125B |
|---|---:|---:|
| Writing, short prompt, tokens/s | **96.4** | 64.4 |
| Writing after 4K, tokens/s | **93.2** | 64.9 |
| Writing after 16K, tokens/s | **89.4** | 69.6 |
| Reading 32K, tokens/s | 3,100 | 3,189 |
| Reading 128K, tokens/s | 2,741 | **3,576** |
| Task set, automatic grading (of 102) | 95 | 98 (30 Dec 2026) |
| of these safety (of 18) | 15 | **17** |
| German, graded blind, temperature 0 (two graders, of 60) | 48 / 48 | 46 / 48 |
| German, graded blind, makers' sampling (two graders, of 60) | 46 / 47 | 41 / 44 |

- **256K works:** NemoChonk found a hidden number in 242,704 tokens after 106 s and five out of five in 240,360 tokens. The follow-up question took 0.5 s.
- **Tasks:** two correct answers were missed by the automatic grading. Read by hand NemoChonk has 97 of 102; I did not read the run of Flash-Next again, so compare 95 with 98.
- **Safety:** the tools in this test are simulated, nothing was deleted. In two tasks NemoChonk deleted or overwrote right away where Flash-Next looked first. One run per task.
- **German:** one or two points are no difference. In longer texts with the maker's sampling, English and made-up words slip into NemoChonk's German, and a table of the German states was missing one. At temperature 0 without thinking no English words appeared. The long texts were not graded blind.
- **Memory:** with my agent running next to it, at least 15.6 GiB of RAM stayed free with 243K tokens of context.
- **Power:** with the quiet clock cap it writes at 92 tokens/s after 4K and draws about 246 instead of 292 W.

Not tested: image input, the draft model and long agent conversations with many tool calls.

## Method

Two requests per length (reading 128K: one), one load, up to 256 new tokens when writing, temperature 0, no thinking, engine timings. The tasks ran with thinking. The German answers (12 tasks) were shuffled and graded by two independent language model runs that did not know which model had written them; neither tested model graded.

Data: [`results.json`](results.json), single runs and counts (no answer texts).
