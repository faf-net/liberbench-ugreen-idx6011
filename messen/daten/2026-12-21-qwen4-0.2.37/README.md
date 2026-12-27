# Qwen4-35B-A3B on Strata 0.2.37 against Flash-Next 125B: writing and reading

**English** · [Deutsch](README.de.md)

> [!NOTE]
> **Conclusion: on Strata 0.2.37 Qwen4-35B-A3B writes at 116 to 132 tokens/s, about twice as fast as Flash-Next 125B.** I did not test its German again here. That is where Qwen4 failed on [4/5 December](../2026-12-04-qwen4-35b-a3b/README.md) (38 to 44 against 56 of 60 points, graded blind), so Flash-Next stays in use.

Measured on 21 Dec 2026 on the RX 7900 XTX in the dock of a NAS with 64 GB of RAM, card at full power, NAS services running, my agent parked. All with 262,144 tokens of context and K/V in 8 bits.

- **Qwen4-35B-A3B Q4_K_S, uncensored version**: Strata 0.2.37 (engine `strata-q4-lite` 0.1.89), with draft head (MTP) and image input on the CPU. The K/V of the first 32,768 tokens sits on the card, the rest in RAM.
- **Qwen4-35B-A3B Heretic IQ4_XS** (synthetic0x), the same file as on 4 December: Strata 0.2.37, no draft head, no image input.
- **Flash-Next 125B IQ3_XXS, uncensored (control vector)**: my working model on strata-xtx `0.2.35-xtx3`.

## Result

| Median, tokens/s | Qwen4 Q4_K_S | Qwen4 Heretic IQ4_XS | Flash-Next 125B |
|---|---:|---:|---:|
| Writing, short prompt | **131.6** | 120.6 | 65.2 |
| Writing after 4K | **126.7** | 117.7 | 62.4 |
| Writing after 16K | **124.7** | 115.8 | 64.5 |
| Reading 32K | 3,235 | **4,386** | 3,230 |
| Reading 128K | 3,084 | **4,284** | 3,542 |
| Hidden number found at 242K, wait | yes, 80 s | yes, 59 s | yes, 71 s |
| Selection from the task set: code, logic, tools (of 20) | 18 | 20 | 20 |

- **Reading:** on 0.2.37 Heretic reads long prompts faster than Flash-Next. On 4 December on Strata 0.2.27 it was the other way round.
- **Compared with 4 December:** back then Heretic wrote at 86 to 89 tokens/s on Strata 0.2.27. The methods are not the same, so take the gap as a rough guide only.
- **Flash-Next in longer answers:** these runs write only 256 tokens per answer. In longer chat answers it writes at up to 76 tokens/s, see the [README](../../../README.md).
- **Tasks:** one run per model and only 20 of the 102 tasks. That is not enough to judge quality.

## Method

Two requests per length and load (reading 128K: one), 256 new tokens when writing, temperature 0, no thinking, engine timings. Heretic was loaded fresh three times, the other two five times each. Single runs that fell out of line were repeated and left out of the median; they are marked in the file. The tasks ran with thinking.

Data: [`speed.json`](speed.json), every single run of these three models, plus the card's watts and clock (no answer texts). Reading at 4K is only in there; for Flash-Next the values scatter too much to give one number.
