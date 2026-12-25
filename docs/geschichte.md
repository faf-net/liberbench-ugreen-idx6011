# Earlier measurements and derivations

Earlier measurements and derivations that are no longer in the README. Today's values are in the [README](../README.md).

## The first measurement against Ollama (October 2026)

The first measurement, in October 2026 with the engine I built myself back then (Strata 0.1.44.1) against Ollama: all values from `messen/bench.py`, median of 3 runs each. The table shows why I stayed with Strata; today's values on my own build are in the [README](../README.md) (a 32,000-token prompt is read in about 10 s today).

| | Ollama, Qwen3.8 27B | **Strata, Flash-Next IQ3_XXS** | Strata, Flash-Next IQ2_XS |
|---|---|---|---|
| Writing, long answer | 31.2 T/s | **64–70 T/s** | 76.5 T/s |
| Reading 32,000 tokens | 42.7 s | **25–26 s** | 24.0 s |
| Agent session, 6 coding turns | 162.5 s | **48–54 s** | 35.7 s |
| Context | 64k | **256k** (tested with 249,928 tokens) | 256k |
| RAM used, whole machine | 21.7 GiB | 53.4 GiB | 48.9 GiB |
| Card power while writing | 322 W | 283 W | 288 W |
| Quality per the quantizer | – | 99.4 % of the full model | 95.7 % |

Card at idle with no model loaded: about 9 W, 44–51 °C.

## Throughput vs context depth: the first run of 17 Oct 2026

Compared with the first run on 17 Oct on 0.1.44.1 (`messen/daten/tiefe-20261017.jsonl`: 62 → 56 tok/s with MTP, prefill 1,080–1,270 tok/s from 16K on) the 0.2.14 release read faster and decoded 1–6 tok/s slower at every depth, without the MTP head too. I have not found out why.

## --pool-workers (up to 0.2.0)

| Setting | Value | Effect |
|---|---|---|
| `--pool-workers` | 9 up to 0.2.0, **leave it out from 0.2.1** | up to 0.2.0: 76.8 instead of 56.1 T/s vs. automatic (measured with IQ2_XS); 0.2.1 plans 10 workers itself and keeps them off the LP-E cores |

![--pool-workers on a hybrid CPU](../bilder/pool-workers-en.png)

## How it came about: 28 environment switches on the 0.2.14 release (17/18 Nov 2026)

Strata's engine ships environment switches for prompt reading that are off on this card generation. I measured a set of 28 of them on the stock engine of Strata 0.2.14 on 17 and 18 Nov 2026. On 18 Nov 2026 the uncensored version and the original ran with them here for a day, as entries in the run config; that measurement was the reason for my own build. Steel blue is before, amber is after:

![Reading and decode without and with 28 environment switches](../bilder/schalter-en.png)

![Long prompts from 70K to 250K tokens, uncensored version and original](../bilder/schalter-lang-en.png)

- A prompt of 250,000 tokens was read in 90 instead of 201 seconds, one of 16K at 2,365 instead of 1,406 tok/s. Decode was about 10 % faster in that measurement; in my own build it shows only in `strata_bench.py`: 72.5 against 69.6 tok/s in chat when alternating with the release on 0.2.16, 77.7 against 67.9 on 0.2.17, 76.3 against 69.5 on 0.2.18, 75.3 against 70.6 on 0.2.19 (81.7 against 75.9 in an agent run), 72.2 against 65.1 on 0.2.20 (83.6 against 79.7); in the other series no clear difference.
- My task set scored 98 and 98 of 102 without the switches and 98 and 97 with them. 90 minutes of continuous load ran without an error (1,232 requests).
- The 28 became 27 in my own build: `STRATA_PREFILL_AUTO_MAX` is a fixed rule for the chunk size of `--prefill auto` there, `GPU_MAX_HW_QUEUES` brought nothing and was dropped, `STRATA_CVEC_FUSE` was added. With `0.2.19-xtx3`, `STRATA_GFX11_CHUNK` joined as the 28th.
- Strata deliberately does not turn them on by itself on this card generation, because the rounding changes; 12 of the 28 are not described either. Any of them may vanish with a release, and the engine silently ignores a name it does not know. As entries in every run config that was error-prone; in my own build the names sit in one place in the code, and its patch aborts when a new release changes the places it hooks into. The measurement in detail: [docs/schalter.md](schalter.md).

## What the faster reading costs in power: the measurement of 18 Nov 2026

Measured on one evening, 18 Nov 2026, with the same script and in alternation (`faber`, 150 s of load after 80 s of rest each, the own build still on the base of 0.2.15, `messen/daten/2026-11-18-strata-xtx/stromvergleich/`):

| State | Card while writing | Card while reading | NAS and dock while reading | Reading | per 1,000 tokens read |
|---|---:|---:|---:|---:|---:|
| Release 0.2.14 without switches (two runs) | 235 / 238 W | 270 / 267 W | 413 / 341 W | 1,314 / 1,348 tok/s | 0.087 / 0.070 Wh |
| Release 0.2.14 with the 28 switches | 245 W | 300 W | 469 W | 2,975 tok/s | 0.044 Wh |
| Own build (two runs) | 235 / 236 W | 292 / 296 W | 494 / 483 W | 2,943 / 2,945 tok/s | 0.047 / 0.046 Wh |

While writing, the card draws the same in every state. While reading it draws 25 to 30 W more with the switches. What NAS and dock draw together while reading varies too much from run to run for one fixed number: on my own builds between 390 and 501 W from 19 Nov to 16 Dec. What is certain is the energy per token read: with my own build it is about half as high (0.03 to 0.05 against 0.070 to 0.087 Wh per 1,000 tokens), because reading is done a good twice as fast.

Between days the values differ more than between states: on 16 Nov 2026 the same machine drew 336 W while writing on the 0.2.14 release (card 205 W, 65.9 tokens/s, 1.4 Wh) and 377 W while reading (card 231 W, 1,339 tokens/s), and 49 W idle (`messen/daten/2026-11-16-betrieb/`). On 18 Nov the same state was at 235 W at the card and 60 W idle. I do not know the cause of this difference between the days; so I only compare within one evening. On 0.2.12 it was 66.3 tokens/s at 355 W and 1.5 Wh while writing on 15 Nov, and 1,159 tokens/s while reading (`messen/daten/2026-11-15-betrieb/`). The very first measurement, with a network switch on the same UPS, and its deduction are in `messen/daten/2026-11-15-betrieb/mit-switch/`.

## The Docker image up to 0.2.3

**The engine now finds its gfx1100 hipBLASLt table by itself.** With `STRATA_HIPBLASLT_TUNING` removed from the run config, the log still says `hipBLASLt tuning enabled (26 rows, gfx1100, version 100200)`. That is the biggest change of 0.2.3 for RX 7000 owners who use the Docker image with its defaults: it reads 16K prompts at 1,220 instead of 781 tok/s, the first token of a 16K prompt comes after 13.5 s instead of 21 s.

![Docker image defaults against a tuned run config](../bilder/docker-image-en.png)

With 0.2.3 the unchanged image is within a few percent of the tuned config. What still differs: setup picks `--max-context 131072` and a 700 MiB VRAM reserve, and the engine warned once that only 427 MiB were free at the start of a request. If you need 256K, set `CONTEXT` and a reserve of about 830 MiB yourself. On images before 0.2.3, set `STRATA_HIPBLASLT_TABLE=on`.

## UGOS up to 1.19 and switching to UGREEN's firmware on 1.21

Up to 1.19: copy 15 files from Debian's `firmware-amd-graphics` (20250410) to `/lib/firmware/amdgpu/`: `gc_11_0_0_{imu,me,mec,mes,mes1,mes_2,pfp,rlc,rlc_1}.bin`, `psp_13_0_0_{sos,ta}.bin`, `smu_13_0_0.bin`, `sdma_6_0_0.bin`, `vcn_4_0_0.bin`, `dcn_3_2_0_dmcub.bin`. They survived the update to 1.19 (UGOS uses an overlay).

**Switching to UGREEN's firmware on 1.21** (what I did on 2 Nov 2026): move your copies out of
`/overlay/upper/usr/lib/firmware/amdgpu/` (keep them on the data pool as a fallback), `systemctl disable
amdgpu-gfx1100-restore.service`, reboot. Do not delete them through `/lib/firmware`: on an overlay that creates a
whiteout and hides UGREEN's files as well. Result here: card ready 8 s after boot, DMUB firmware 0x07002D00 →
0x07003101, models load, throughput unchanged within noise. Everything else in the upper layer (own units,
`modprobe.d`, Docker) survived the update.

## Dock dropout on UGOS 1.21: the re-test of 2 Nov 2026

**Still present in UGOS 1.21 (tested 2 Nov 2026).** The kernel is still 6.18.15, rebuilt on 16 Oct 2026. Same test as
before: model loaded (25 GB VRAM), card removed with `echo 1 > /sys/bus/pci/devices/<GPU>/remove`. The same warning
appears at once, and the remove call itself never returns. About 8 minutes later `kswapd` reclaims memory, walks into
`kfd_process_evict_queues` via `amdgpu_hmm_invalidate_hsa` / `amdgpu_amdkfd_evict_userptr` and hits a general
protection fault: the KFD process still holds userptr mappings of the removed card. Kernel panic, restart. The delay
(3 minutes in September, 8 now) depends on when memory reclaim touches those pages, not on a fixed timer. Reported
to UGREEN with the pstore record. The mitigation stays the same.

## Dock dropout on UGOS 1.22.1: the test of 9 Dec 2026 and UGREEN's reply

**The bug is still there in UGOS 1.22.1.** The kernel is still called 6.18.15, but it is a new build of 27 Nov 2026
(`#dde0e9437de2`). UGREEN had said it would contain both fixes. Same test as before, this time with a Strata model
loaded: card removed with `remove`. The same warning at `kfd_device_queue_manager.c:1536` appears, plus a new NULL
pointer oops during teardown (`amdgpu_device_fini_hw` called from `amdgpu_pci_remove`), then the general protection
fault in `kfd_process_evict_queues` and "scheduling while atomic" in the Strata process. Since 9 Nov 2026 an oops no
longer becomes a panic on my box (`kernel.panic_on_oops=0`); a watchdog of my own stops Strata and restarts the iDX
in an orderly way a little over a minute later. That is what happened here, and the card was back after the restart.

The exchange with UGREEN in short:

```
  12 Nov 2026  UGREEN: the fix comes with the next rollout, around the end of November
  09 Dec 2026  UGOS 1.22.1 installed and tested: same crash as before, reported to UGREEN
  11 Dec 2026  UGREEN: 6cca686dfce7 backported since 25 Oct, 81665e35f143 since 9 Nov;
               both should have been in the build of 27 Nov. Asked for dmesg and firmware logs
  12 Dec 2026  uploaded the dmesg capture, my own diagnostic package (kernel build, amdgpu.ko
               checksum, KFD symbols, kern.log) and the iDX firmware logs
  14 Dec 2026  UGREEN confirms all three packages and traces the fault sequence. Escalated to the
               kernel team, which is checking whether the patches are fully included in UGOS 1.22.1.
               No target version, no date. My offer to test a pre-release kernel has been passed on
```

Until a fix ships, UGREEN advises what already applies here: do not disconnect OCuLink or remove the card from the bus
while a ROCm model is loaded. The mitigation above stays.

## Launch configs of earlier releases

```
  konfig/strata-0.2.1/          launch configs and llama-swap macro for the prebuilt 0.2.1 packages
  konfig/strata-0.2.2/          the same launch configs, llama-swap macro for the prebuilt 0.2.2 packages
  konfig/strata-0.2.3.1/        launch configs (faber = was arbeit, velox = was schnell) and llama-swap macro for 0.2.3.1
  konfig/strata-0.2.8/          launch configs and llama-swap macro for 0.2.8 (configs unchanged from 0.2.3.1)
  konfig/strata-0.2.11/         launch configs and llama-swap macro for 0.2.11 (configs unchanged since 0.2.3.1)
  konfig/strata-0.2.12/         launch configs and llama-swap macro for 0.2.12, plus the DFlash2 test config, and liber.json (the uncensored model)
  konfig/strata-xtx-0.2.34/     the same for 0.2.34-xtx3 (in use from 18 Dec 2026, 15:16, to 19 Dec 2026, 19:39)
  konfig/strata-xtx-0.2.33/     the same for 0.2.33-xtx3 (in use from 16 Dec 2026, 20:13, to 18 Dec 2026, 15:16)
  konfig/strata-xtx-0.2.32/     the same for 0.2.32-xtx3 (in use on 16 Dec 2026, 03:48 to 20:13)
  konfig/strata-xtx-0.2.31/     the same for 0.2.31-xtx3 (in use from 14 Dec, 16:41, to 16 Dec 2026, 03:48)
  konfig/strata-xtx-0.2.30/     the same for 0.2.30-xtx3 (in use from 13 Dec, 02:10, to 14 Dec 2026, 16:41)
  konfig/strata-xtx-0.2.29/     the same for 0.2.29-xtx3 (in use from 8 Dec, 13:00, to 13 Dec 2026, 02:10)
  konfig/strata-xtx-0.2.28/     the same for 0.2.28-xtx3 (in use from 5 Dec, 17:40, to 8 Dec 2026, 13:00)
  konfig/strata-xtx-0.2.25/     the same for 0.2.25-xtx3 (in use from 4 Dec to 5 Dec 2026)
  konfig/strata-xtx-0.2.23/     the same for 0.2.23-xtx3 (29 Nov 2026, 08:51, to 4 Dec, 03:33)
  konfig/strata-xtx-0.2.22/     the same for 0.2.22-xtx3 (26 Nov 2026, 07:15, to 29 Nov, 08:51), with the sampling block
  konfig/strata-xtx-0.2.21/     the same for 0.2.21-xtx3 (24 Nov 2026, 20:38, to 26 Nov, 07:15), without the sampling block
  konfig/strata-xtx-0.2.20/     the same for 0.2.20-xtx3 (23 Nov 2026, 12:10, to 24 Nov, 20:38)
  konfig/strata-xtx-0.2.19/     the same for 0.2.19-xtx3 (22 Nov 2026, 20:04, to 23 Nov, 12:10)
  konfig/strata-xtx-0.2.18/     the same for 0.2.18-xtx2 (22 Nov 2026, 10:34 to 20:04)
  konfig/strata-xtx-0.2.17/     the same for the build on 0.2.17 (20 to 22 Nov 2026)
  konfig/strata-xtx-0.2.16/     the same for the build on 0.2.16 (19 to 20 Nov 2026)
```
