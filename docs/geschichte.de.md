# Frühere Messungen und Herleitungen

Frühere Messungen und Herleitungen, die im README nicht mehr stehen. Die heutigen Werte stehen im [README](../README.de.md).

## Die erste Messung gegen Ollama (Oktober 2026)

Die erste Messung, im Oktober 2026 mit der damals selbst gebauten Engine (Strata 0.1.44.1) gegen Ollama: alle Werte mit `messen/bench.py`, jeweils Median aus 3 Läufen. Die Tabelle zeigt, warum ich bei Strata geblieben bin; die heutigen Werte auf dem Eigenbau stehen im [README](../README.de.md) (ein Prompt von 32.000 Token ist heute in rund 10 s eingelesen).

| | Ollama, Qwen3.8 27B | **Strata, Flash-Next IQ3_XXS** | Strata, Flash-Next IQ2_XS |
|---|---|---|---|
| Schreiben, lange Antwort | 31,2 T/s | **64–70 T/s** | 76,5 T/s |
| 32.000 Token einlesen | 42,7 s | **25–26 s** | 24,0 s |
| Agenten-Sitzung, 6 Runden Programmieren | 162,5 s | **48–54 s** | 35,7 s |
| Kontext | 64k | **256k** (mit 249.928 Token getestet) | 256k |
| RAM der ganzen Maschine | 21,7 GiB | 53,4 GiB | 48,9 GiB |
| Leistung der Karte beim Schreiben | 322 W | 283 W | 288 W |
| Qualität laut Quantisierer | – | 99,4 % des vollen Modells | 95,7 % |

Karte im Leerlauf ohne geladenes Modell: rund 9 W, 44–51 °C.

## Tempo über die Kontexttiefe: der erste Lauf vom 17.10.2026

Gegenüber dem ersten Lauf am 17.10. auf 0.1.44.1 (`messen/daten/tiefe-20261017.jsonl`: mit MTP 62 → 56 T/s, Einlesen ab 16K 1.080–1.270 T/s) las das Release 0.2.14 schneller und schrieb in jeder Tiefe 1–6 T/s langsamer, auch ohne MTP-Kopf. Woran das liegt, habe ich nicht geklärt.

## --pool-workers (bis 0.2.0)

| Einstellung | Wert | Wirkung |
|---|---|---|
| `--pool-workers` | 9 bis 0.2.0, **ab 0.2.1 weglassen** | bis 0.2.0: 76,8 statt 56,1 T/s gegenüber der Automatik (gemessen mit IQ2_XS); 0.2.1 plant selbst 10 Worker und lässt die LP-E-Kerne frei |

![--pool-workers auf einer Hybrid-CPU](../bilder/pool-workers-de.png)

## Wie er entstand: 28 Umgebungsschalter auf dem Release 0.2.14 (17./18.11.2026)

Stratas Engine bringt Umgebungsschalter für das Einlesen mit, die auf dieser Kartengeneration aus sind. Einen Satz von 28 davon habe ich am 17. und 18.11.2026 auf der unveränderten Engine von Strata 0.2.14 gemessen. Am 18.11.2026 liefen die unzensierte Fassung und das Original hier einen Tag lang damit, als Einträge in der Laufkonfiguration; diese Messung war der Anlass für den Eigenbau. Stahlblau ist vorher, Bernstein nachher:

![Einlesen und Schreiben ohne und mit 28 Umgebungsschaltern](../bilder/schalter-de.png)

![Lange Prompts von 70K bis 250K Token, unzensierte Fassung und Original](../bilder/schalter-lang-de.png)

- Ein Prompt von 250.000 Token war in 90 statt 201 Sekunden eingelesen, einer von 16K mit 2.365 statt 1.406 Token/s. Das Schreiben war in dieser Messung rund 10 % schneller; im Eigenbau zeigt es sich nur in `strata_bench.py`: im Wechsel mit dem Release 72,5 gegen 69,6 Token/s im Chat auf 0.2.16, 77,7 gegen 67,9 auf 0.2.17, 76,3 gegen 69,5 auf 0.2.18, 75,3 gegen 70,6 auf 0.2.19 (im Agentenlauf 81,7 gegen 75,9), 72,2 gegen 65,1 auf 0.2.20 (83,6 gegen 79,7); in den übrigen Messreihen kein klarer Unterschied.
- Mein Aufgabensatz kam ohne Schalter auf 98 und 98 von 102, mit Schaltern auf 98 und 97. 90 Minuten Dauerlast liefen ohne Fehler durch (1.232 Anfragen).
- Aus den 28 wurden im Eigenbau 27: `STRATA_PREFILL_AUTO_MAX` ist dort eine feste Regel für die Stückgröße bei `--prefill auto`, `GPU_MAX_HW_QUEUES` brachte nichts und entfiel, `STRATA_CVEC_FUSE` kam dazu. Mit `0.2.19-xtx3` kam `STRATA_GFX11_CHUNK` als 28. hinzu.
- Strata schaltet sie auf dieser Kartengeneration bewusst nicht von selbst ein, weil sich die Rundung ändert; 12 der 28 sind auch nicht beschrieben. Jeder kann mit einem Release entfallen, und die Engine ignoriert einen unbekannten Namen stillschweigend. Als Einträge in jeder Laufkonfiguration war das fehleranfällig; im Eigenbau stehen die Namen an einer Stelle im Code, und sein Patch bricht ab, wenn ein neues Release die Stellen ändert, an denen er ansetzt. Die Messung im Einzelnen: [docs/schalter.de.md](schalter.de.md).

## Was das schnellere Einlesen an Strom kostet: die Messung vom 18.11.2026

Am 18.11.2026 an einem Abend, mit demselben Skript und im Wechsel gemessen (`faber`, je 150 s Last nach 80 s Ruhe, Eigenbau noch auf der Basis 0.2.15, `messen/daten/2026-11-18-strata-xtx/stromvergleich/`):

| Stand | Karte beim Schreiben | Karte beim Einlesen | NAS und Dock beim Einlesen | Einlesen | je 1.000 gelesene Token |
|---|---:|---:|---:|---:|---:|
| Release 0.2.14 ohne Schalter (zwei Läufe) | 235 / 238 W | 270 / 267 W | 413 / 341 W | 1.314 / 1.348 T/s | 0,087 / 0,070 Wh |
| Release 0.2.14 mit den 28 Schaltern | 245 W | 300 W | 469 W | 2.975 T/s | 0,044 Wh |
| Eigenbau (zwei Läufe) | 235 / 236 W | 292 / 296 W | 494 / 483 W | 2.943 / 2.945 T/s | 0,047 / 0,046 Wh |

Beim Schreiben zieht die Karte in allen Ständen gleich viel. Beim Einlesen zieht sie mit den Schaltern 25 bis 30 W mehr. Was NAS und Dock zusammen beim Einlesen ziehen, schwankt von Lauf zu Lauf zu stark für eine feste Zahl: auf meinen Bauten vom 19.11. bis 16.12. zwischen 390 und 501 W. Sicher ist die Energie je gelesenem Token: Sie ist mit dem Eigenbau rund halb so hoch (0,03 bis 0,05 gegen 0,070 bis 0,087 Wh je 1.000 Token), weil das Einlesen gut doppelt so schnell fertig ist.

Zwischen den Tagen unterscheiden sich die Werte stärker als zwischen den Ständen: Am 16.11.2026 zog dieselbe Maschine auf dem Release 0.2.14 beim Schreiben 336 W (Karte 205 W, 65,9 Token/s, 1,4 Wh) und beim Einlesen 377 W (Karte 231 W, 1.339 Token/s), im Leerlauf 49 W (`messen/daten/2026-11-16-betrieb/`). Am 18.11. lag derselbe Stand bei 235 W an der Karte und 60 W im Leerlauf. Die Ursache dieses Unterschieds zwischen den Tagen kenne ich nicht; verglichen wird deshalb nur innerhalb eines Abends. Auf 0.2.12 waren es am 15.11. beim Schreiben 66,3 Token/s bei 355 W und 1,5 Wh, beim Einlesen 1.159 Token/s (`messen/daten/2026-11-15-betrieb/`). Die allererste Messung mit einem Netzwerk-Switch an derselben USV liegt mit ihrem Abzug in `messen/daten/2026-11-15-betrieb/mit-switch/`.

## Das Docker-Image bis 0.2.3

**Die Engine findet ihre hipBLASLt-Tabelle für gfx1100 jetzt selbst.** Ohne `STRATA_HIPBLASLT_TUNING` in der Laufkonfiguration steht im Log trotzdem `hipBLASLt tuning enabled (26 rows, gfx1100, version 100200)`. Für Besitzer einer RX 7000, die das Docker-Image mit Voreinstellungen nutzen, ist das die größte Änderung von 0.2.3: Es liest 16K-Prompts mit 1.220 statt 781 Token/s, das erste Token eines 16K-Prompts kommt nach 13,5 statt 21 Sekunden.

![Docker-Image mit Voreinstellungen gegen abgestimmte Konfiguration](../bilder/docker-image-de.png)

Mit 0.2.3 liegt das unveränderte Image wenige Prozent hinter der abgestimmten Konfiguration. Was noch abweicht: Setup wählt `--max-context 131072` und 700 MiB VRAM-Reserve, und die Engine warnte einmal, dass zu Beginn einer Anfrage nur 427 MiB frei waren. Wer 256K braucht, setzt `CONTEXT` und eine Reserve von etwa 830 MiB selbst. Bei Images vor 0.2.3 `STRATA_HIPBLASLT_TABLE=on` setzen.

## UGOS bis 1.19 und der Umstieg auf UGREENs Firmware unter 1.21

Bis 1.19: 15 Dateien aus Debians `firmware-amd-graphics` (20250410) nach `/lib/firmware/amdgpu/` kopieren: `gc_11_0_0_{imu,me,mec,mes,mes1,mes_2,pfp,rlc,rlc_1}.bin`, `psp_13_0_0_{sos,ta}.bin`, `smu_13_0_0.bin`, `sdma_6_0_0.bin`, `vcn_4_0_0.bin`, `dcn_3_2_0_dmcub.bin`. Sie überlebten das Update auf 1.19 (UGOS arbeitet mit einem Overlay).

**Umstieg auf UGREENs Firmware unter 1.21** (so am 02.11.2026 gemacht): die eigenen Kopien aus
`/overlay/upper/usr/lib/firmware/amdgpu/` herausnehmen (als Rückweg auf dem Datenpool aufheben), `systemctl disable
amdgpu-gfx1100-restore.service`, neu starten. Nicht über `/lib/firmware` löschen: Auf einem Overlay entsteht dabei
ein Whiteout, der UGREENs Dateien gleich mit verdeckt. Ergebnis bei mir: Karte 8 s nach dem Start bereit,
DMUB-Firmware 0x07002D00 → 0x07003101, Modelle laden, Tempo im Rahmen der Messschwankung unverändert. Alles andere
in der oberen Schicht (eigene Units, `modprobe.d`, Docker) hat das Update überstanden.

## Dock-Abriss unter UGOS 1.21: der Nachtest vom 02.11.2026

**Unter UGOS 1.21 unverändert (getestet am 02.11.2026).** Der Kernel ist weiter 6.18.15, neu gebaut am 16.10.2026.
Gleicher Test wie zuvor: Modell geladen (25 GB VRAM), Karte mit `echo 1 > /sys/bus/pci/devices/<GPU>/remove` vom Bus
genommen. Sofort dieselbe Warnung, und der Aufruf zum Entfernen kehrt nie zurück. Rund 8 Minuten später räumt
`kswapd` Speicher auf, läuft über `amdgpu_hmm_invalidate_hsa` / `amdgpu_amdkfd_evict_userptr` in
`kfd_process_evict_queues` und trifft auf eine Schutzverletzung: Der KFD-Prozess hält noch Speicherzuordnungen der
entfernten Karte. Kernel-Panik, Neustart. Die Wartezeit (im September 3 Minuten, jetzt 8) hängt davon ab, wann die
Speicherverwaltung diese Seiten anfasst, nicht an einer festen Frist. An UGREEN gemeldet, mit pstore-Aufzeichnung.
Die Gegenmaßnahme bleibt dieselbe.

## Dock-Abriss unter UGOS 1.22.1: der Test vom 09.12.2026 und UGREENs Antwort

**Der Fehler steckt auch in UGOS 1.22.1.** Der Kernel heißt weiter 6.18.15, ist aber ein neuer Build vom 27.11.2026
(`#dde0e9437de2`). UGREEN hatte zugesagt, dass er die beiden Korrekturen enthält. Gleicher Test wie zuvor, diesmal mit
geladenem Strata-Modell: Karte per `remove` vom Bus genommen. Es kommt dieselbe Warnung an
`kfd_device_queue_manager.c:1536`, dazu neu ein NULL-Pointer-Oops im Abbau (`amdgpu_device_fini_hw` aus
`amdgpu_pci_remove`), danach die Schutzverletzung in `kfd_process_evict_queues` und „scheduling while atomic“ im
Strata-Prozess. Seit dem 09.11.2026 wird bei mir aus einem Oops keine Panik mehr (`kernel.panic_on_oops=0`); ein
eigener Wächter beendet Strata und startet die iDX gut eine Minute später geordnet neu. So lief es auch hier, die Karte war
nach dem Neustart wieder da.

Der Verlauf mit UGREEN in Kürze:

```
  12.11.2026  UGREEN: Korrektur kommt mit dem nächsten Rollout, etwa Ende November
  09.12.2026  UGOS 1.22.1 eingespielt und getestet: Absturz wie vorher, an UGREEN gemeldet
  11.12.2026  UGREEN: 6cca686dfce7 seit 25.10. zurückportiert, 81665e35f143 seit 09.11.;
              beide hätten im Build vom 27.11. sein sollen. Bitte um dmesg und Firmware-Logs
  12.12.2026  dmesg-Mitschnitt, eigenes Diagnosepaket (Kernel-Build, Prüfsumme der amdgpu.ko,
              KFD-Symbole, kern.log) und die Firmware-Logs der iDX hochgeladen
  14.12.2026  UGREEN bestätigt alle drei Pakete und vollzieht die Fehlerfolge nach. Eskaliert an das
              Kernel-Team: Es prüft, ob die Patches in UGOS 1.22.1 vollständig enthalten sind.
              Keine Zielversion, kein Termin. Mein Angebot, einen Vorab-Kernel zu testen, ist weitergereicht
```

Bis zur Korrektur rät UGREEN dasselbe, was hier ohnehin gilt: OCuLink nicht trennen und die Karte nicht vom Bus nehmen,
solange ein ROCm-Modell geladen ist. Die Gegenmaßnahme oben bleibt.

## Startkonfigurationen früherer Versionen

```
  konfig/strata-0.2.1/          Startkonfigurationen und llama-swap-Makro für die fertigen 0.2.1-Pakete
  konfig/strata-0.2.2/          dieselben Startkonfigurationen, llama-swap-Makro für die fertigen 0.2.2-Pakete
  konfig/strata-0.2.3.1/        Startkonfigurationen (faber = vorher arbeit, velox = vorher schnell), llama-swap-Makro für 0.2.3.1
  konfig/strata-0.2.8/          Startkonfigurationen und llama-swap-Makro für 0.2.8 (Konfigurationen wie bei 0.2.3.1)
  konfig/strata-0.2.11/         Startkonfigurationen und llama-swap-Makro für 0.2.11 (Konfigurationen wie seit 0.2.3.1)
  konfig/strata-0.2.12/         Startkonfigurationen und llama-swap-Makro für 0.2.12, dazu die DFlash2-Testkonfiguration, dazu liber.json (das unzensierte Modell)
  konfig/strata-xtx-0.2.34/     dasselbe für 0.2.34-xtx3 (in Betrieb vom 18.12.2026, 15:16, bis 19.12.2026, 19:39)
  konfig/strata-xtx-0.2.33/     dasselbe für 0.2.33-xtx3 (in Betrieb vom 16.12.2026, 20:13, bis 18.12.2026, 15:16)
  konfig/strata-xtx-0.2.32/     dasselbe für 0.2.32-xtx3 (in Betrieb am 16.12.2026, 03:48 bis 20:13)
  konfig/strata-xtx-0.2.31/     dasselbe für 0.2.31-xtx3 (in Betrieb vom 14.12., 16:41, bis 16.12.2026, 03:48)
  konfig/strata-xtx-0.2.30/     dasselbe für 0.2.30-xtx3 (in Betrieb vom 13.12., 02:10, bis 14.12.2026, 16:41)
  konfig/strata-xtx-0.2.29/     dasselbe für 0.2.29-xtx3 (in Betrieb vom 08.12., 13:00, bis 13.12.2026, 02:10)
  konfig/strata-xtx-0.2.28/     dasselbe für 0.2.28-xtx3 (in Betrieb vom 05.12., 17:40, bis 08.12.2026, 13:00)
  konfig/strata-xtx-0.2.25/     dasselbe für 0.2.25-xtx3 (in Betrieb vom 04.12. bis 05.12.2026)
  konfig/strata-xtx-0.2.23/     dasselbe für 0.2.23-xtx3 (29.11.2026, 08:51, bis 04.12., 03:33)
  konfig/strata-xtx-0.2.22/     dasselbe für 0.2.22-xtx3 (26.11.2026, 07:15, bis 29.11., 08:51), mit dem Sampling-Block
  konfig/strata-xtx-0.2.21/     dasselbe für 0.2.21-xtx3 (24.11.2026, 20:38, bis 26.11., 07:15), ohne Sampling-Block
  konfig/strata-xtx-0.2.20/     dasselbe für 0.2.20-xtx3 (23.11.2026, 12:10, bis 24.11., 20:38)
  konfig/strata-xtx-0.2.19/     dasselbe für 0.2.19-xtx3 (22.11.2026, 20:04, bis 23.11., 12:10)
  konfig/strata-xtx-0.2.18/     dasselbe für 0.2.18-xtx2 (22.11.2026, 10:34 bis 20:04)
  konfig/strata-xtx-0.2.17/     dasselbe für den Bau auf 0.2.17 (20. bis 22.11.2026)
  konfig/strata-xtx-0.2.16/     dasselbe für den Bau auf 0.2.16 (19. bis 20.11.2026)
```
