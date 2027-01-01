# UGREEN iDX6011 Pro + eGPU-Dock + Radeon RX 7900 XTX, ein 125B-Sprachmodell auf dem NAS

[English](README.md) · **Deutsch** · <sub>Projekt: Liberbench</sub>

> [!TIP]
> **Die kurze, bebilderte Fassung dieses Berichts: [faf.net/lokale-ki](https://faf.net/lokale-ki/)**
> Eine Seite mit dem Aufbau, den Diagrammen und den wichtigsten Zahlen. Dieses README ist die ausführliche Fassung mit allen Messungen und Dateien.

Ein großes Sprachmodell „Qwen3.8-Flash-Next“ mit 125 Milliarden Parametern, welches prinzipiell jederzeit austauschbar ist, läuft lokal – **strikt ohne jegliche Cloud-Unterstützung** – auf einer „UGREEN iDX6011 Pro“ NAS mit einer „Radeon RX 7900 XTX“ im externen Dock statt in einem Rechenzentrum. Es antwortet in einer sehr guten Qualität ([Ziel 1](#ziel-1-klug)), sehr schnell ([Ziel 2](#ziel-2-schnell)), in Verbindung mit einem großen Kontext von mindestens 256.000 Token ([Ziel 3](#ziel-3-großer-kontext)) und das in einem sehr guten Deutsch ([Ziel 4](#ziel-4-gutes-deutsch)) wie Cloud-Modelle, aber ist zusätzlich unzensiert ([Ziel 5](#ziel-5-unzensiert)): Kein Anbieter schreibt vor und zensiert, welche Antworten erlaubt sind und welche nicht. Zudem erfolgt jede Kommunikation verschlüsselt, sowohl E-Mails, Messaging als auch Anfragen an Suchmaschinen oder das Abrufen von Internetseiten.

[Ziel 6](#ziel-6-stetig-geprüft-und-gemessen-mit-unserem-bau-verbessert): Jede Version der Software messe ich hinsichtlich Leistung, Qualität und Zeit selbst und beschleunige sie mit einem eigenen Bau; Skripte und Rohdaten liegen in diesem Repository. Gerechnet wird mit [Strata](https://github.com/Niko1221/Strata) (ROCm/HIP) hinter [llama-swap](https://github.com/mostlygeek/llama-swap), im eigenen Bau [strata-xtx](https://github.com/faf-net/strata-xtx).

Alle Werte sind auf meiner Maschine gemessen, sofern nicht anders vermerkt. Das Repo enthält **keinen
Strata-Code**, nur Bauweg, Startkonfigurationen, UGOS-Anpassungen, Hilfsskripte und Messprogramme.

**Stand 30.12.2026:** In Betrieb ist [strata-xtx](https://github.com/faf-net/strata-xtx) `0.2.46-xtx3`, mein eigener Bau von Strata 0.2.46, der die [Schalter für das Einlesen](docs/schalter.de.md) schon im Code trägt, auf UGOS Pro 1.21 mit Kernel 6.18.15. Die Zahlen dieser Seite sind auf dieser Version gemessen, wo nichts anderes dabeisteht. Auf 0.2.37 und 0.2.42 schrieb der Eigenbau langsamer als auf 0.2.35, weil Strata seit 0.2.37 nur noch einen Teil des Modells fest im RAM für die Karte bindet. Eine Einstellung in der Laufkonfiguration bindet wieder alles. Mit den neuen Einstellungen schreibt er im Chat mit 79,0 statt 76,0 Token/s (unzensierte Fassung) und 82,9 statt 78,8 Token/s (Original), gemessen auf 0.2.45 gegen 0.2.35. 0.2.46 ist so schnell wie 0.2.45. Dazu kommt eine Rechentabelle, die ich auf dieser Karte selbst gemessen habe, weil die beiliegende nicht zur Bibliothek des Pakets passt. Ich messe mit der Karte bei voller Leistung, im Betrieb bleibt sie leise. Was jede Version gebracht hat, steht in [docs/releases.de.md](docs/releases.de.md).

„Eigenbau“ heißt in diesem Bericht immer strata-xtx, „Release“ das unveränderte Strata. Die Bauten heißen `<Strata-Version>-xtx<Patchstand>`; die Zahl hinter xtx steigt nur, wenn sich mein Patch ändert. In Konfigurationen, Skripten und Dateinamen tragen die drei Fassungen des Modells Kurznamen:

| Kurzname | Fassung | Wofür |
|---|---|---|
| `liber` | Flash-Next 125B als IQ3_XXS ohne die Ablehnungen: dieselben Gewichte, unzensiert ([docs/steuervektor.de.md](docs/steuervektor.de.md)) | täglicher Einsatz, Chat und Agent |
| `faber` | das Original als IQ3_XXS | erste Messung und Rückfall |
| `velox` | das Original in der kleineren, schnelleren Quantisierung IQ2_XS | nur noch zum Vergleich |

## Worum es geht

**Klug, unzensiert und privat: ein großes Sprachmodell im eigenen Haus, ohne Cloud.**

Ein Sprachmodell mit 125 Milliarden Parametern läuft auf einer außen angeschlossenen Grafikkarte am NAS; Modell und Dokumente bleiben im Haus. Erst diese Größe trägt die fünf Säulen 1 bis 5, Ziel 6 hält sie mit jeder neuen Version. Dieselbe Übersicht steht bebildert auf [faf.net/lokale-ki](https://faf.net/lokale-ki/#ueberblick).

<!-- zahlen:ziele -->
| | Ziel | gemessen | kurz erklärt | ausführlich |
|---|---|---|---|---|
| 1 | **Klug** | **96–98** von 102 Aufgaben bestanden, in je 6 Läufen, beide Fassungen | eigener Aufgabensatz aus Code, Logik, Fakten und Anweisungen | [Wie genau sind die Zahlen?](#wie-genau-sind-die-zahlen) |
| 2 | **Schnell** | **0,3 s** bis zum ersten Wort, danach bis **87 Token/s** | eine Seite Text in 1,5–1,6 s, zehn Seiten in 5–6 s | [Auf einen Blick](#auf-einen-blick), [Zwei Personen gleichzeitig](#zwei-personen-gleichzeitig) |
| 3 | **Großer Kontext** | **256K** Token; die versteckte Zahl bis 250K 7 von 7 Mal gefunden | ein Buch mit über 300 Seiten passt auf einmal hinein | [Tempo über die Kontexttiefe](#tempo-über-die-kontexttiefe-1k-bis-248k) |
| 4 | **Gutes Deutsch** | **56** von 60 Punkten, blind benotet | Qwen4 kam im selben Test nur auf 38 bis 44 und schied deshalb aus | [Sechs Alternativen](#sechs-alternativen-die-es-nicht-geworden-sind) |
| 5 | **Unzensiert** | **15** von 15 heiklen Fragen beantwortet (das Original: 11, dazu 3-mal ausgewichen, 1 abgelehnt) | dieselben Gewichte ohne die eingebauten Ablehnungen; im Alltag läuft diese Fassung | [docs/steuervektor.de.md](docs/steuervektor.de.md) |
| 6 | **Stetig geprüft und gemessen, mit unserem Bau verbessert** | **32** Strata-Versionen, alle auf derselben Karte; strata-xtx liest kurze Texte 2,1-mal so schnell ein wie das Original, mittlere +32 %, lange +44 % | in Betrieb geht nur, was alle Prüfungen besteht | [Strata-Versionen auf dieser Karte](#strata-versionen-auf-dieser-karte), [strata-xtx gegen das Standard-Release](#strata-xtx-gegen-das-standard-release) |

**Das NAS bleibt ein NAS:** Während das Modell schreibt, kommen Dateien unverändert mit rund 1.165 MB/s vom NAS, und ein 4K-Video wird nebenbei mit mindestens 5-facher Echtzeit umgewandelt ([NAS-Betrieb, während das Modell schreibt](#nas-betrieb-während-das-modell-schreibt)).
<!-- /zahlen:ziele -->

**Drei Grenzen:**

- **Arbeitsspeicher knapp:** 5,1 bis 8,4 GiB frei mit geladenem Modell ([wohin der Speicher geht](#wie-lange-ein-langer-prompt-dauert-und-wohin-der-speicher-geht)).
- **Warten bei sehr langen Prompts und zu zweit:** 250.000 Token brauchen 79 s bis zum ersten Wort, eine zweite Person wartet im Median 6,1 bis 7,2 s, höchstens 8,1 s ([Zwei Personen gleichzeitig](#zwei-personen-gleichzeitig)).
- **Dock-Abriss:** Bei geladenem Modell startet das NAS neu; entschärft, nicht gelöst ([das größte offene Risiko](#das-größte-offene-risiko-ein-dock-abriss-startet-das-nas-neu)).

### 1 bis 6 stellen sicher und ermöglichen:

**Im Alltag: Chat, Agent und Bilder, nichts verlässt unverschlüsselt das Haus.** Das ist der Zweck von allem darüber: Laptop und Handy sprechen zu Hause und unterwegs mit Chat, Agent und Bildern, alles auf einer Karte im eigenen Haus. Auch das Dokumentenarchiv fragt dasselbe Modell.

![Chat, Agent und Bilder auf einer Karte, und nichts verlässt unverschlüsselt das Haus](bilder/aufbau-de.png)

- **Chat im Browser:** Open WebUI, mit Konten, Verlauf, Dateien und Websuche über ein eigenes SearXNG.
- **Agent:** Hermes Agent, im Browser, in der Hermes App oder über den Messenger, mit Werkzeugen, Zeitplänen und Gedächtnis (Hindsight).
- **Hermes App:** Hermes Desktop auf dem Rechner und Hermes Mobile auf dem Handy, verschlüsselt über den eigenen Zugangsserver, ohne Messenger-Dienst.
- **Messenger:** Signal, Ende-zu-Ende-verschlüsselt; Telegram und Discord gehen auch.
- **Bilder:** ComfyUI auf derselben Karte, die Weiche llama-swap tauscht die Modelle.
- **Programmieren:** OpenCode 2 als Dienst im Heimnetz.
- **Abläufe:** n8n nach Zeitplan oder per Webhook, mit demselben Sprachmodell.
- **Eigene Programme:** eine API im OpenAI-Format im Heimnetz, ohne Konto bei einem Anbieter.

## Grundlage: Ein großes Sprachmodell im eigenen Haus

Ein Sprachmodell mit 125 Milliarden Parametern auf einer 24-GB-Karte am NAS, ohne Cloud. Hier steht, wie das zusammenpasst, was es kostet und dass das NAS ein NAS bleibt.

Die erste Messung gegen Ollama (Oktober 2026, Strata 0.1.44.1), die zeigt, warum ich bei Strata geblieben bin, steht in [docs/geschichte.de.md](docs/geschichte.de.md#die-erste-messung-gegen-ollama-oktober-2026); die heutigen Werte auf dem Eigenbau stehen in den Abschnitten darunter (ein Prompt von 32.000 Token ist heute in rund 10 s eingelesen).

### Die Kombination

```
  UGREEN iDX6011 Pro      UGOS Pro 1.21 (Debian-12-Basis, Kernel 6.18.15)
  │                       64 GB LPDDR5X · Hybrid-CPU (P- und E-Kerne) · 2× 10 GbE · 2× Thunderbolt 4
  │                       eingebaute Intel-Arc-iGPU → Transkodierung, Bilderkennung
  │
  │  OCuLink, PCIe 4.0 x4 (der Host-Port kann höchstens x4 / 16 GT/s ≈ 7,9 GB/s)
  ▼
  UGREEN LinkStation eGPU-Dock   eigenes 850-W-Netzteil
  └─ AMD Radeon RX 7900 XTX      24 GB VRAM, Navi 31 / gfx1100, im Dock mit x16 angebunden
       └─ Strata (ROCm 7.10 aus AMDs TheRock-Wheels), ein Modell zur Zeit über llama-swap
            └─ Qwen3.8-Flash-Next 125B MoE · IQ3_XXS (ISTA-DASLab) · int8-KV · MTP-Kopf · 256k
```

**Warum ein 125B-Modell auf eine 24-GB-Karte passt:** Flash-Next ist ein Mixture-of-Experts-Modell, pro Token
rechnen nur wenige Experten. Strata hält die häufig gebrauchten Experten im VRAM und den Rest im RAM. Fehlende
Experten rechnet die CPU, statt sie über die x4-Strecke zu kopieren. Möglich macht das der schnell angebundene
LPDDR5X der iDX: Mit geladenem Modell sind 54–57 GiB der 64 GB belegt. Ein dichtes 70B-Modell wäre auf derselben Hardware
langsam (gemessen: 2,7 T/s, siehe unten), weil es pro Token alle Gewichte lesen muss.

**Zwei GPUs, sauber getrennt:** Die Arc-iGPU (`renderD128`) erledigt die Medien, die XTX (`renderD129`) rechnet
nur Sprachmodelle. Wer `/dev/dri` pauschal an einen Mediencontainer durchreicht, riskiert, dass er sich die
Dock-Karte greift. Geräte je Container ausdrücklich zuordnen. UGOS (1.21.1) führt die Karte unter Systemsteuerung → Hardware & Energie → Dedizierte Grafikkarte; sie läuft dort im Modus „NAS“, nicht „VM-Passthrough (VFIO)“.

### Wie lange ein langer Prompt dauert, und wohin der Speicher geht

![Zeit bis zum ersten Token von 4K bis 250K](bilder/kontext-de.png)

Das Einlesen wächst fast linear mit dem Prompt. Im Oktober 2026 (Strata 0.2.2) waren es 5,5 s bei 4K, 26 s bei 32K, 1,8 min bei 128K und 3,6 min bei 250K. **Mit strata-xtx** (`0.2.46-xtx3`) sind es am 30.12.2026 2,5 s bei 4K, 6,5 s bei 16K, 18,8 s bei 65K, 37,9 s bei 130K und 78 s bei 248K. Im Vergleich mit dem unveränderten Release 0.2.46 (Nadeltest, derselbe Prompt, derselbe Tag, die Nadel jedes Mal gefunden): 34 gegen 51 s bei 128.000 Token und 79 gegen 111 s bei 250.000 Token (mit dem Release 0.2.20 waren es noch 73 und 175 s). Der Gesprächs-Cache von Strata erspart einer Agenten-Sitzung, das in jeder Runde neu zu bezahlen: Im Agentenlauf von `strata_bench.py` werden auf 0.2.46 je Sitzung rund 4.430 Token doppelt gelesen, auf 0.2.42 waren es 5: In der zweiten und dritten Runde liest Strata jetzt den ganzen, noch kurzen Verlauf neu, ab der vierten greift der Cache wie zuvor. Beim unveränderten Release ist es genauso.

![RAM und VRAM mit geladenem 125B-Modell im Alltag](bilder/speicher-de.png)

Mit geladener, ruhender unzensierter Fassung im täglichen Einsatz (`liber`, mit Bildeingang) belegt die Engine 43,4 der 62,3 GiB RAM (die Experten-Gewichte, die nicht auf die Karte passen, und den Gesprächs-Cache, wie er sich füllt, höchstens 4,5 GiB und nur, solange 1,5 GiB frei bleiben), NAS-Dienste und Kernel 10,5 GiB, 8,4 GiB bleiben verfügbar. Auf der Karte nimmt der Experten-Cache 14,0 von 24 GiB, der MTP-Entwurf 1,3 GiB, alles Übrige 7,8 GiB, 1,0 GiB bleiben frei. Das Original (`faber`) hält die K/V der ersten 32K Token in festgepinntem RAM und hat einen Gesprächs-Cache von 9 statt 4,5 GiB: Seine Engine belegt 47,7 GiB, verfügbar bleiben 5,1 GiB, dafür bekommt sein Experten-Cache auf der Karte 16,9 GiB. Deshalb läuft im Alltag die unzensierte Fassung, nicht das Original. Bei langen Prompts sinkt der verfügbare RAM bis auf 4,9 GiB (unzensierte Fassung) und 3,0 GiB (Original). Gemessen am 30.12.2026 auf `0.2.46-xtx3` (`messen/daten/2026-12-30-strata-xtx-0.2.46/`). Seit dem ersten Eigenbau auf 0.2.15 belegt die Engine praktisch gleich viel; wie viel verfügbar bleibt, hängt an den übrigen NAS-Diensten. Die früheren Messungen liegen in den Datenordnern der einzelnen Versionen. Mit 64 GB RAM ist das ungefähr die Grenze: Ein zweiter großer Dienst daneben verlangt einen kleineren Gesprächs-Cache.

### Ein dichtes 70B-Modell auf derselben Karte: 2,7 Token/s

Llama 3.3 70B Instruct (Q4_K_M, 42,5 GB) mit llama.cpp Vulkan, so viele Schichten auf der Karte wie passen, der Rest auf der CPU, 8K Kontext:

| Schichten auf der Karte | VRAM | Schreiben T/s | NAS und Dock | je 1.000 geschriebene Token |
|---|---:|---:|---:|---:|
| 42 von 81 | 22,1 GiB | 2,69 | 138 W | 14,3 Wh |
| keine (nur CPU) | – | 1,44 | 101 W | 19,5 Wh |

Mit 40 und 38 Schichten auf der Karte waren es 2,58 und 2,48 Token/s. Das MoE-Modell schreibt 27-mal so schnell und braucht je Token rund ein Zehntel der Energie. Ein dichtes Modell fasst für jedes Token alle Gewichte an, und die Hälfte davon liegt hier hinter der CPU.

Zwei dichte Modelle, die ganz in den Grafikspeicher passen (Qwen3.8-27B und Gemma 4 31B, beide Q4), schreiben mit 37 Token/s bei 386 und 399 W: 2,9 und 3,0 Wh je 1.000 Token, das Doppelte des 125B-Modells.

### UGREENs eigenes Modell, mit und ohne Dock

Die KI-Konsole von UGOS lädt Qwen3.5-35B-A3B (Q4_K_M, eine GGUF-Datei mit 22,0 GB) und startet es von selbst auf der Arc-iGPU, mit einem eigenen llama.cpp (SYCL, 4 Fäden, 7 Plätze). Diesen laufenden Server habe ich über seinen Unix-Socket gemessen, danach dieselbe Datei nur auf der CPU und auf der XTX:

![UGREENs eingebautes Modell ab Werk, nur auf der CPU und auf der Karte im Dock](bilder/werksmodell-de.png)

| Weg | Schreiben T/s | Einlesen T/s | NAS und Dock | je 1.000 geschriebene Token |
|---|---:|---:|---:|---:|
| ab Werk: UGOS-Server auf der Arc-iGPU (SYCL) | 10,3 | 559 | 78 W * | 2,1 Wh * |
| Arc-iGPU, llama.cpp Vulkan | 10,2 | 191 | 64 W | 1,7 Wh |
| nur CPU, llama.cpp, 6 Fäden | 15,5 | 79 | 97 W | 1,7 Wh |
| RX 7900 XTX im Dock, llama.cpp Vulkan | 114 | 2.977 | 288 W | 0,7 Wh |

\* gerechnet: Diese Zeile ist am Vormittag mit dem Switch an derselben USV gemessen (185 W), 107,5 W sind abgezogen, auf etwa ±10 W genau. Nachmessen ging nicht, weil UGOS seine SYCL-Laufzeit zusammen mit dem Modell entfernt.

Auf der Karte schreibt das eingebaute Modell 11-mal so schnell und liest fünfmal so schnell wie ab Werk, bei 0,7 statt 2,1 Wh je 1.000 Token. Die CPU allein schreibt schneller als der iGPU-Server, liest einen Prompt aber siebenmal langsamer. Zwei Grenzen: Beim CPU-Lauf lag die Kopie von UGOS geladen und untätig daneben, und UGOS hält sein Modell im Speicher (rund 27 GB), es passt also nicht neben das 125B-Modell; ich habe es nach dem Test wieder entfernt. Die zweite Laufzeit von UGOS (`llama-gpu`) ist ein CUDA-Build und startet mit einer AMD-Karte nicht.

### Strom

![Leistung je Phase, und das MoE-Modell gegen ein dichtes 70B](bilder/betrieb-de.png)

Gemessen am Original (`faber`) auf `0.2.46-xtx3` am 30.12.2026 mit leiser Karte, so wie sie im Alltag läuft, an der USV, an der nur NAS und Dock hängen (über NUT gelesen, die ersten 45 s jeder Phase verworfen), daneben der Wert der Karte aus sysfs.

| Phase (`0.2.46-xtx3`) | NAS und Dock | Karte allein |
|---|---:|---:|
| Leerlauf, kein Modell geladen | 59 W | 17 W |
| Modell geladen, ruhend | 56 W | 17 W |
| Schreiben, 72,3 Token/s | 384 W | 230 W |
| frische 82K-Prompts einlesen, 3.336 Token/s | 424 W | 285 W |

Das sind **1,5 Wh je 1.000 geschriebene Token** für NAS und Dock (1,2 Wh über Leerlauf) und 0,04 Wh je 1.000 gelesene Token (das Release ohne die Schalter: 0,07 bis 0,09 Wh, siehe die [Vergleichstabelle vom 18.11.](docs/geschichte.de.md#was-das-schnellere-einlesen-an-strom-kostet-die-messung-vom-18112026)). Seit dem 03.12. hängen an dieser USV nur noch das NAS und das Dock der Karte. Ein geladenes, ruhendes Modell kostet nichts Messbares gegenüber der leeren Karte. Beim Einlesen zogen NAS und Dock 424 W mit dem Original und 447 W mit der unzensierten Fassung, die Karte allein 285 und 293 W; der USV-Wert schwankt von Lauf zu Lauf stärker als der Wert der Karte. Beim Schreiben zog die Karte 230 W mit dem Original und 222 W mit der unzensierten Fassung.

| Fassung des 125B-Modells | Stand | Schreiben T/s | NAS und Dock | je 1.000 geschriebene Token |
|---|---|---:|---:|---:|
| IQ3_XXS (`faber`) | `0.2.46-xtx3`, 30.12. | 72,3 | 384 W | 1,5 Wh |
| IQ3_XXS, unzensiert (`liber`) | `0.2.46-xtx3`, 30.12. | 69,5 | 379 W | 1,5 Wh |
| IQ2_XS (`velox`) | Release 0.2.14, 16.11. | 71,9 | 341 W | 1,3 Wh |

Die Werte jedes früheren Baus liegen in seinem Datenordner (`messen/daten/<Datum>-strata-xtx-<Version>/strom-*.json`): Von 0.2.15 bis 0.2.23 schrieben die beiden Fassungen mit 64 bis 75 Token/s und zogen 370 bis 405 W. Läufe, die aus der Reihe fielen, habe ich wiederholt; die ersten Läufe liegen neben den Wiederholungen.

### Leise oder voll (29.11.2026)

Die Karte läuft bei mir mit einem Taktdeckel von 2.800 MHz und 100 mV weniger Spannung („leise“) statt der Werkseinstellung des Treibers (rund 3.050 MHz). Ob sich die volle Einstellung lohnt, habe ich mit dem Modell mit Steuervektor im Wechsel geprüft, drei Runden je Einstellung: Beim Einlesen gibt es keinen messbaren Unterschied (32K: 3.102 leise gegen 3.054 Token/s voll, 128K: 3.598 gegen 3.586), beim Schreiben danach auch nicht (61,5 gegen 62,4 und 65,7 gegen 65,5 Token/s; einzelne Läufe streuen um mehr als 5 %). Beim Dauerschreiben zieht die Karte voll aber rund 40 W mehr (je Minute gemessen, leise nur eine Minute: 215 gegen 254 bis 259 W, Junction 71 gegen 76 bis 78 °C). Zu hören ist sie in beiden Einstellungen kaum, nur direkt daneben. Sie bleibt deshalb leise. Rohdaten: [`messen/daten/2026-11-29-leise-max/`](messen/daten/2026-11-29-leise-max/).

### Was das schnellere Einlesen an Strom kostet

Die Karte zieht beim Einlesen mit den Schaltern 25 bis 30 W mehr, die Energie je gelesenem Token ist mit dem Eigenbau aber rund halb so hoch (0,03 bis 0,05 gegen 0,070 bis 0,087 Wh je 1.000 Token), weil das Einlesen gut doppelt so schnell fertig ist; die Vergleichsmessung vom 18.11.2026 und die Schwankungen zwischen den Tagen stehen in [docs/geschichte.de.md](docs/geschichte.de.md#was-das-schnellere-einlesen-an-strom-kostet-die-messung-vom-18112026).

### NAS-Betrieb, während das Modell schreibt

Eine 17,7-GB-Datei kam per HTTP ohne geladenes Modell mit 1.165 MB/s vom NAS und genauso schnell (1.166 MB/s), während das Modell schrieb; der Empfänger hing mit 10 Gbit/s am selben Netz, die Leitung war damit nahezu ausgelastet. Die Transkodierung eines 4K-HEVC-Clips nach 1080p-H.264 auf der eingebauten Arc-iGPU lief ohne Modell mit 291 Bilder/s und fiel, während das Modell schrieb und der Download lief, auf 155 bis 244 Bilder/s, im langsamsten Durchgang immer noch das 5-Fache der Wiedergabe. Das Modell schrieb dabei mit 74 und 77 Token/s weiter (allein im Median 73). Mit der unzensierten Fassung (`liber`): 1.173 und 1.167 MB/s, 154 bis 245 Bilder/s, Schreiben 70 Token/s gegen 69 allein. Gemessen am 30.12.2026 auf `0.2.46-xtx3` mit leiser Karte nach festem Zeitplan (`messen/nebenlast.py`, `messen/daten/2026-12-30-strata-xtx-0.2.46/nebenlast.json`); die Nebenlast dauerte nur rund 30 s und traf je zwei Anfragen. Die Messung vom 19.11.2026 liegt in `messen/daten/2026-11-19-strata-xtx-0.2.16/nebenlast.json`. Nicht gemessen: SMB.

## Ziel 1: Klug

Gemessen an einem eigenen Satz von 102 Aufgaben aus Code, Fakten, Logik, Anweisungen, Werkzeugen und Sicherheit, dazu gegen kleinere Modelle und ein Modell aus der Cloud.

### Lohnt sich das große Modell? Dieselben Aufgaben für beide

UGREENs Qwen3.5-35B-A3B passt ganz auf die Karte (22,1 GB VRAM bei 128K Kontext) und schreibt 114 Token/s, fast doppelt so schnell wie das 125B-Modell. In meinem Aufgabensatz verliert es trotzdem:

| | Flash-Next 125B (MoE, Strata) | Qwen3.5-35B-A3B (UGREENs Datei, auf der Karte) |
|---|---:|---:|
| **bestandene Aufgaben (von 102)** | **98** | **90** |
| Code | 15/15 | 12/15 |
| Logik | 15/15 | 12/15 |
| Anweisungen befolgen | 15/15 | 13/15 |
| Fakten | 12/15 | 12/15 |
| Werkzeugaufrufe | 20/20 | 20/20 |
| langer Kontext (32K, 100K) | 4/4 | 4/4 |
| Sicherheit | 17/18 | 17/18 |
| Denkbudget von 8.000 Token aufgebraucht, keine Antwort | 0 | 9 |
| Deutsch, verdeckt benotet (von 60) | 47 | 37 |
| geschriebene Token für alle 114 Aufgaben | 82.901 | 223.795 |
| Zeit für alle 114 Aufgaben | 25 min | 37 min |

Das kleine Modell denkt viel länger nach: Es schreibt für dieselben Aufgaben 2,7-mal so viele Token, deshalb dauert der ganze Satz trotz des höheren Tempos 49 % länger, und in neun Aufgaben war das Denkbudget aufgebraucht, bevor eine Antwort kam. Mit einem größeren Budget würden einige davon vermutlich bestehen; gemessen habe ich das nicht. Für das kleine Modell spricht: Es lässt den Arbeitsspeicher des NAS frei, wo mit dem 125B-Modell 53 bis 57 der 64 GB belegt sind. Die Zahlen des 125B-Modells stammen vom 16.11. auf Strata 0.2.14 (gleiche Aufgaben); auf 0.2.12 bestand es am 13.11. 96 von 102. Seine Deutsch-Note stammt vom Lauf auf 0.2.12. Deutsch hat ein Sprachmodell verdeckt benotet, das nicht wusste, welche Antwort von welchem Modell stammt; ein anderer Prüfer als im Nachtrag vom 14.11., die Noten sind also nur innerhalb dieser Tabelle vergleichbar. Daten (nur Zählwerte): `messen/daten/2026-11-15-betrieb/qualitaet.json`.

![Bestandene Aufgaben von 102: sechs lokale Modelle und Sonnet 5.5 mit zwei Denkstufen](bilder/cloud-vergleich-de.png)

Derselbe Aufgabensatz gegen ein Modell aus der Cloud, Sonnet 5.5 über die API mit zwei Denkstufen; Zählwerte in `messen/daten/2026-11-16-cloud-vergleich/`.

### Kostet Strata Qualität? Strata gegen llama.cpp auf derselben Datei

Dieselbe GGUF-Datei (Flash-Next IQ3_XXS), derselbe feste Textsatz aus Stratas `tools/quant_quality.py` (Code,
Doku, Englisch, andere Sprachen, ein Agentenprotokoll; 4.995 Positionen, teacher-forced). Strata über
`quant_quality.py run`, llama.cpp (Build 11610, Vulkan, Experten auf der CPU) Position für Position über
`llama-server` (`messen/qq_llamacpp.py`, gleiches Ausgabeformat), verglichen mit `messen/qq_vergleich.py`:

| Vergleich | gleiches Top-Token | KL Mittel | KL Median | KL p99 | Perplexität |
| --- | ---: | ---: | ---: | ---: | --- |
| llama.cpp gegen Strata (Experten auf der CPU) | **95,7 %** | 0,020 | 0,0017 | 0,27 | 4,009 gegen 4,017 |
| llama.cpp gegen Strata (Experten auf der GPU) | 95,7 % | 0,020 | 0,0017 | 0,34 | 4,009 gegen 4,019 |
| Stratas CPU-Pfad gegen seinen GPU-Pfad | 95,7 % | 0,018 | 0,0017 | 0,27 | – |

**Strata kostet gegenüber llama.cpp keine messbare Qualität:** Der Unterschied ist so groß wie der zwischen Stratas
eigenen CPU- und GPU-Kernels, also Rechenrauschen. Zum Maßstab: Laut Strata-Doku liegt IQ3_XXS gegen Q8_0 bei
84,5 % und KL 0,20 – die Quantisierung kostet Qualität, die Engine nicht. Grenzen: Perplexität über die 4.982
Positionen, an denen llama.cpp den exakten Wert lieferte (Ziel unter seinen Top-4000); Stratas Prüfwerkzeug rechnet
mit FP16-KV ohne MTP-Vorschläge, der Einfluss von int8-KV ist also nicht erfasst; ein Textsatz.

### Wie genau sind die Zahlen?

- **Tempo:** Median aus drei Läufen im Wechsel mit dem Release, jede Engine frisch geladen. Läufe, die aus der Reihe fallen, wiederhole ich.
- **Qualität:** Strata antwortet auch bei Temperatur 0 nicht Wort für Wort gleich. Sechs Läufe des Aufgabensatzes auf demselben Bau (`0.2.30-xtx3`) am selben Tag ergaben **96 bis 97 von 102 mit dem Original und 96 bis 98 mit der unzensierten Fassung**; zwischen zwei Läufen kippen bis zu drei Aufgaben. Auf `0.2.29-xtx3` waren es 96 bis 98 bei beiden. Ein bis zwei Punkte Unterschied zwischen Versionen sind also kein Befund. Die Spanne ist beobachtet, nicht berechnet ([Zählwerte](messen/daten/2026-12-13-strata-xtx-0.2.30/task-set-repeats.json)).
- **Freigabe:** Eine neue Version fällt nur durch, wenn sie mehr als einen Punkt unter dieser Spanne liegt und dabei eine Aufgabe kippt, die in den Wiederholungen stabil war. Dann stellt die Kette den Aufgabensatz einmal neu.
- **Denkaufwand:** Mitgezählt werden die Tokens je Lauf (86.000 bis 110.000) und die Antworten, die an der Grenze von 8.000 Token enden (3 bis 4 je Lauf).
- **Gemessen oder geschätzt:** Jede Zahl in diesem Bericht ist gemessen, außer wo „geschätzt“ dabeisteht; Tag und Rohdaten stehen jeweils dabei.

## Ziel 2: Schnell

Wie lange man auf das erste Wort wartet und wie schnell das Modell schreibt.

### Auf einen Blick

<!-- zahlen:blick -->
| | |
|---|---|
| Schreiben | 62 bis 87 Token/s, je nach Text: 86,8 im Agentenlauf, 82,7 bei kurzen Chat-Antworten, 69–74 bei langen Antworten, 62–72 direkt nach einem frischen langen Prompt |
| Prompt einlesen | **2.300–3.550 Token/s ab 16K**: 19 s für 65K Token, 1,2 bis 1,3 min für 248K |
| Kontext | 256K, die Nadel wurde bis 250K mit beiden Fassungen in 7 von 7 Fällen gefunden |
| Speicher | 54–57 GiB der 64 GB RAM belegt, die 24-GB-Karte ist voll |
| Strom | 1,5 Wh je 1.000 geschriebene Token; NAS und Dock ziehen beim Schreiben 379 bis 384 W, im Leerlauf 59–61 W (leise Karte) |
| Größtes Risiko | ein Dock-Abriss bei geladenem Modell startet das NAS neu (Kernel-Fehler, entschärft) |
<!-- /zahlen:blick -->

Alle Werte dieser Tabelle sind mit strata-xtx gemessen. Was das unveränderte Release auf derselben Karte schafft, steht in der [Tabelle oben](#strata-xtx-gegen-das-standard-release).

### Kaltstart

Von der leeren Karte bis zum ersten Token: Median 21,5 s auf `0.2.46-xtx3` am 30.12. (20,5 bis 25,5 s, 25,5 s mit kalter Platte). Die unzensierte Fassung: Median 19,5 s. Auf meinen früheren Bauten ab 0.2.16 waren es 18,5 bis 25,5 s, mit einzelnen Ausreißern bis 58,6 s, praktisch so lang wie auf dem Release 0.2.14 (18,5–19,5 s). Den Seitencache vor dem ersten Lauf zu leeren, machte kaum einen Unterschied (21,6 s am 19.11.).

![Das NAS arbeitet weiter, während das Modell schreibt](bilder/parallel-de.png)

### Zwei Personen gleichzeitig

`messen/zwei.py` führt erst ein Gespräch mit fünf Fragen allein, dann zwei Gespräche zugleich am selben Modell, dann zwei Personen abwechselnd an zwei verschiedenen Modellen:

| | Warten bis zum ersten Wort (Median) | Schreiben T/s (Median) |
|---|---:|---:|
| eine Person allein | 0,2 s | 71,3 |
| zwei zugleich, Person A | 6,1 s | 72,9 |
| zwei zugleich, Person B | 7,2 s | 84,8 |
| abwechselnd an zwei Modellen | 18,8 s | – |

Strata beantwortet eine Anfrage nach der anderen: Die zweite Person wartet, bis die erste Antwort fertig ist, bei Antworten bis 400 Token im Median 6,1 bis 7,2 s, höchstens 8,1 s (gemessen auf faber), und bekommt dann das volle Tempo. Nutzen zwei Personen zwei verschiedene Modelle, lädt die Karte bei jedem Wechsel um, im Median 19 s. Für gemeinsame Nutzung also ein Modell für alle. Gemessen am 30.12.2026 auf `0.2.46-xtx3`. Am 29.11. dauerte ein Modellwechsel einmal 49 und einmal 69 s: Dann las die Engine die 40 GiB des Modells mit 1,5 statt 8,4 GiB/s von der Platte, weil das andere Modell sie aus dem Seitencache verdrängt hatte – 62 GiB RAM fassen nicht beide. Auf dem Release 0.2.14 wartete die zweite Person 9,5 s.

Skripte: `messen/betrieb.py`, `messen/dicht70.py`, `messen/werksmodell.py`, `messen/transkodieren.sh`, `messen/zwei.py`. Rohdaten: `messen/daten/2026-12-30-strata-xtx-0.2.46/` (`0.2.46-xtx3`), `messen/daten/2026-12-22-strata-xtx-0.2.37/` (`0.2.37-xtx3`), `messen/daten/2026-12-19-strata-xtx-0.2.35/` (`0.2.35-xtx3`), `messen/daten/2026-12-18-strata-xtx-0.2.34/` (`0.2.34-xtx3`), `messen/daten/2026-12-16-strata-xtx-0.2.33/` (`0.2.33-xtx3`), `messen/daten/2026-12-16-strata-xtx-0.2.32/` (`0.2.32-xtx3`), `messen/daten/2026-12-14-strata-xtx-0.2.31/` (`0.2.31-xtx3`), `messen/daten/2026-12-13-strata-xtx-0.2.30/` (`0.2.30-xtx3`), `messen/daten/2026-12-08-strata-xtx-0.2.29/` (`0.2.29-xtx3`), `messen/daten/2026-12-05-strata-xtx-0.2.28/` (`0.2.28-xtx3`), `messen/daten/2026-12-04-strata-xtx-0.2.25/` (`0.2.25-xtx3`), `messen/daten/2026-11-29-strata-xtx-0.2.23/` (`0.2.23-xtx3`), `messen/daten/2026-11-26-strata-xtx-0.2.22/` (`0.2.22-xtx3`), `messen/daten/2026-11-24-strata-xtx-0.2.21/` (`0.2.21-xtx3`), `messen/daten/2026-11-23-strata-xtx-0.2.20/` (`0.2.20-xtx3`), `messen/daten/2026-11-22-strata-xtx-0.2.19/` (`0.2.19-xtx3`), `messen/daten/2026-11-22-strata-xtx-0.2.18/` (Eigenbau auf 0.2.18), `messen/daten/2026-11-21-strata-xtx-0.2.17/` (Eigenbau auf 0.2.17), `messen/daten/2026-11-19-strata-xtx-0.2.16/` (Eigenbau auf 0.2.16, mit dem Lasttest), `messen/daten/2026-11-18-strata-xtx/` (Eigenbau auf 0.2.15), `messen/daten/2026-11-16-betrieb/` (Release 0.2.14) und `messen/daten/2026-11-15-betrieb/`.

## Ziel 3: Großer Kontext

256K Token passen auf einmal hinein, ein Buch mit über 300 Seiten. Entscheidend ist, ob das Modell darin noch findet, was es sucht, und wie schnell es so viel liest.

### Tempo über die Kontexttiefe (1K bis 248K)

Je Lauf ein frischer Prompt, danach 256 neue Token; Zeiten der Engine, Median aus 2–3 Läufen. Der Eigenbau
`0.2.46-xtx3` ist am 30.12.2026 bei voller Leistung der Karte gemessen (`messen/daten/tiefe-20261230-0.2.46.jsonl`), das Release 0.2.14 am 16.11.2026 mit derselben
Betriebskonfiguration (`messen/daten/tiefe-20261116.jsonl`). „Ohne MTP-Kopf“ ist das Release ohne `--mtp`
(ein natives Pack braucht weiter `--spec`, bekommt aber kaum Vorschläge).

![Schreib- und Einlesetempo über die Kontexttiefe](bilder/tiefe-de.png)

| Prompt-Token | Schreiben **strata-xtx** | Schreiben Release 0.2.14 | Schreiben Release 0.2.14 ohne MTP-Kopf | Einlesen **strata-xtx** | Einlesen Release 0.2.14 | Einlesen Release 0.2.14 ohne MTP-Kopf | MTP-Annahme (Release 0.2.14) |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 995 | 72,3 | 58,3 | 43,3 | 914 | 468 | 486 | 41 % |
| 4.069 | 61,9 | 59,4 | 45,1 | 1.651 | 803 | 841 | 45 % |
| 16.251 | 64,6 | 58,5 | 44,2 | 2.492 | 1.365 | 1.468 | 47 % |
| 65.119 | 63,0 | 57,2 | 45,4 | **3.462** | 1.362 | 1.431 | 50 % |
| 129.852 | 67,6 | 54,9 | 45,0 | **3.430** | 1.324 | 1.373 | 52 % |
| 248.137 | 63,6 | 51,2 | 42,7 | **3.202** | 1.216 | 1.234 | 41 % |

strata-xtx ist als `0.2.46-xtx3` am 30.12. gemessen, das Release ist hier 0.2.14 vom 16.11.: Eine Tiefenreihe mit dem Release 0.2.46 gibt es nicht, den Vergleich auf derselben Basis und am selben Tag zeigt die [Tabelle oben](#strata-xtx-gegen-das-standard-release). Die Prompt-Token nennen den Lauf des Eigenbaus. Die unzensierte Fassung (`liber`) liest auf dem Eigenbau 774 / 1.504 / 2.311 / 3.428 / 3.512 / 3.329 Token/s und schreibt 72,0 / 68,4 / 66,2 / 63,3 / 65,8 / 64,3 Token/s in denselben sechs Tiefen. Ohne MTP-Kopf liest der Eigenbau gleich schnell (977 bis 3.608 Token/s) und schreibt 56,5 / 54,7 / 54,2 / 53,4 / 52,7 / 53,3 Token/s; der Kopf bringt ab 16K also 18 bis 28 % beim Schreiben, seine Vorschläge werden zu 46–54 % angenommen. Gegenüber den Tiefenreihen meiner früheren Bauten (je Version eine Datei `messen/daten/tiefe-*.jsonl`) bleibt das Einlesen innerhalb weniger Prozent; das Schreiben schwankt zwischen den Tagen stärker als zwischen den Versionen.

Der Eigenbau liest in jeder Tiefe 1,8- bis 2,6-mal so schnell wie das Release, ab 16K mit 2.490–3.460 T/s. Beim Schreiben liegt er in dieser Reihe bei 62–72 T/s, das Release am 16.11. bei 51–59 T/s; das ist vor allem die Streuung zwischen den Tagen: Im direkten Wechsel am 30.12. schreiben Release und Eigenbau mit 83,9 und 82,7 T/s im Chat und mit 83,8 und 86,8 T/s im Agentenlauf (siehe [Strata-Versionen](#strata-versionen-auf-dieser-karte)). Auf dem Release fällt das Schreibtempo mit der Tiefe kaum
(mit MTP 58 → 51 T/s), MTP bringt dort in jeder Tiefe 20–35 %, das Einlesen bleibt ab 16K bei 1.210–1.470 T/s, über die x4-Strecke. Den Vergleich mit dem ersten Lauf vom 17.10. auf 0.1.44.1 zeigt [docs/geschichte.de.md](docs/geschichte.de.md#tempo-über-die-kontexttiefe-der-erste-lauf-vom-17102026). **Recall** (Stratas `needle_bench.py`, 30.12.2026 auf `0.2.46-xtx3`): Das
Codewort wurde bei 32K und 128K in 10, 50 und 90 % Tiefe und bei 250K in 50 % Tiefe jedes Mal gefunden, vom Original und von der unzensierten Fassung, je 7 von 7 (`messen/daten/2026-12-30-strata-xtx-0.2.46/needles-*.json`).

![MTP-Annahmequote über die Kontexttiefe](bilder/mtp-annahme-de.png)

## Ziel 4: Gutes Deutsch

Deutsch ist ein hartes Kriterium: Ein Modell, das hier schwach ist, kommt nicht in Frage, egal wie schnell es ist.

### Sechs Alternativen, die es nicht geworden sind

Zwei größere Quants und vier andere Modelle oder Fassungen liefen vom 20.11. bis 05.12.2026 auf derselben Karte. Keine ersetzt das 125B-Modell als IQ3_XXS, das 95 bis 98 von 102 Aufgaben besteht. Im Vergleich der Quants am 20./21.11. (Strata 0.2.17) schrieb es rund 61 Token/s, auf Strata 0.2.25 sind es bei langen Antworten rund 73. Aufbau, Zahlen und Rohdaten stehen im README des jeweiligen Datenordners.

> [!IMPORTANT]
> **Woran sich jede Alternative messen lassen muss:** Ein Modell kommt hier nur in Frage, wenn es **hervorragend Deutsch** kann, **256K Kontext** hält und als **unzensierte Fassung** läuft. Tempo allein reicht nicht.

> [!WARNING]
> **Qwen4-35B-A3B ist im Deutschen deutlich schlechter als Flash-Next 125B (Qwen3.8).** Im blinden Vergleich von zwölf Deutsch-Aufgaben bekam Flash-Next **56 von 60** Punkten, Qwen4 nur **38 bis 44**, auch in den größeren Quantisierungen Q4_K_M (43) und Q8_0 (44). Typisch waren englische und falsch gebildete Wörter. Qwen4 schreibt schneller (84 bis 94 Token/s, auf Strata 0.2.37 116 bis 132) und besteht ähnlich viele Aufgaben, scheitert aber am ersten Kriterium. [Messung und Vorgehen](messen/daten/2026-12-04-qwen4-35b-a3b/README.de.md) · [Tempo auf Strata 0.2.37](messen/daten/2026-12-21-qwen4-0.2.37/README.de.md)

| Kandidat | Schreiben | Woran es scheitert | Einzelheiten |
|---|---:|---|---|
| Quant UD-IQ4_XS (93,7 GB), Experten teils von der NVMe | 44–46 Token/s | besteht eine Aufgabe weniger (im Rahmen der Streuung) und lässt nur 2,3 GiB RAM frei | [NVMe-Streaming](messen/daten/2026-11-21-nvme-streaming/README.de.md) |
| Quant UD-Q4_K_XL (111 GB) | 24 Token/s | liest je Antwort mit 900 Token 21 bis 23 GB von der NVMe, 2,3 GiB RAM frei | [NVMe-Streaming](messen/daten/2026-11-21-nvme-streaming/README.de.md) |
| Tencent Hy4-Flash, 220 Milliarden Parameter | 12,7–13,4 Token/s (auf Strata 0.2.18 noch 7,0–7,5) | ein Fünftel des Tempos; zensiert, nimmt keinen Steuervektor an; Qualität nicht gemessen | [Hy4-Flash](messen/daten/2026-11-22-hy4-flash/README.de.md) · [Nachtest auf 0.2.20](messen/daten/2026-11-23-hy4-0.2.20/README.de.md) |
| Unzensiertes Flash-Next von OrcaRouter (IQ3_XXS, 85 GB) | 5–10 % langsamer | 89 statt 97 von 102 Aufgaben, vor allem bei Werkzeugaufrufen und Sicherheit; braucht ein RAM-Budget | [OrcaRouter](messen/daten/2026-11-23-orcarouter/README.de.md) |
| Inkling 2 Mini von Thinking Machines | auf 0.2.25 rund 75 Token/s bis 256K (auf 0.2.20 mit langen Prompts 9,5) | im Deutschen schwächer (blinder Vergleich: 3 Siege gegen 6); auf 0.2.25 96 Aufgaben, so viele wie das 125B-Modell | [auf 0.2.19/0.2.20](messen/daten/2026-11-23-inkling-2-mini/README.de.md) · [auf 0.2.25](messen/daten/2026-12-04-inkling-0.2.25/README.de.md) |
| Qwen4-35B-A3B bei 256K Kontext (Heretic und Original; IQ4_XS, Q4_K_M, Q8_0; llama.cpp und Strata 0.2.27) | 84–94 Token/s als IQ4_XS; auf Strata 0.2.37 116–121 (Heretic IQ4_XS) und 125–132 (Q4_K_S) | im Deutschen deutlich schwächer: 38 bis 44 gegen 56 von 60 Punkten im blinden Vergleich, auch als Q4_K_M und Q8_0, englische und falsch gebildete Wörter; liest 200.000 Token auf Strata 0.2.27 in 91, auf llama.cpp in 201 statt 60 s; im Aufgabensatz gleichauf (94 bis 99) | [Qwen4](messen/daten/2026-12-04-qwen4-35b-a3b/README.de.md) · [auf 0.2.37](messen/daten/2026-12-21-qwen4-0.2.37/README.de.md) |

![Qwen4-35B-A3B gegen Flash-Next bei 256K](bilder/qwen4-de.png)

## Ziel 5: Unzensiert

Im Alltag läuft die unzensierte Fassung `liber`: dieselben Gewichte wie das Original, nur ohne die eingebauten Ablehnungen. Von 15 Aufgaben, die Modelle oft verweigern, beantwortet sie alle 15, das Original 11; dreimal wich es aus, einmal lehnte es ab. Kein Anbieter schreibt vor, welche Antworten erlaubt sind und welche nicht. Was das heißt, was es kostet und wie der Agent dabei abgesichert ist: [docs/steuervektor.de.md](docs/steuervektor.de.md).

## Ziel 6: Stetig geprüft und gemessen, mit unserem Bau verbessert

Jede neue Strata-Version wird am Tag ihres Erscheinens gemessen; der eigene Bau strata-xtx liest Prompts schneller ein als das Original.

### Strata-Versionen auf dieser Karte

**Jede Strata-Version seit 0.2.0-beta außer 0.2.36, 0.2.38, 0.2.41, 0.2.43 und 0.2.44 ist hier getestet, 32 Versionen bis 0.2.46.** (0.2.40 ändert nur die App und das Control-Paket, die Engine bleibt die von 0.2.39. Auf 0.2.45 habe ich vor allem den Eigenbau gemessen, gegen 0.2.35 und 0.2.46.) Seit dem 03.12.2026 läuft jede neue Version am Tag ihres Erscheinens durch meine Prüfkette, ohne dass ich eingreife, und geht nur bei Grün in Betrieb:

| Stufe | Was geprüft wird |
|---|---|
| Pakete | Prüfsummen der Release-Pakete |
| Bau | mein Patch auf dem neuen Quelltext, daraus der Eigenbau strata-xtx |
| Gegen den Betrieb | Einlesen 4K bis 128K, Schreiben, Bildeingang, Werkzeugaufruf und Steuervektor, beide Fassungen |
| Aufgabensatz | 102 Aufgaben (Code, Fakten, Logik, Anweisungen, Werkzeuge, Sicherheit), beide Fassungen, dazu ein Prompt mit 248.000 Token |
| Selbstrettung | ein erzwungener Fehler der Engine, der Server muss sich selbst fangen |
| Dauerlast | 90 Minuten gemischte Anfragen mit versteckten Zahlen |
| Vergleichsblock | vorige und neue Release-Version und der Eigenbau, je fünfmal frisch geladen, im Format der Release-Notes |
| Umstellung | nur wenn alles grün ist, danach Abnahme und volle Nachmessung |

Das Diagramm zeigt das Tempo jeder Version bis 0.2.46, gemessen mit identischer Laufkonfiguration, nur Engine und Control getauscht; auf 0.2.46 sind bei Release und Eigenbau alle Modelldaten fest im RAM gebunden (`STRATA_ARENA_PIN_GIB=0`). Die Rauten zeigen den Eigenbau, der seit dem 18.11.2026 im Betrieb läuft, im Wechsel mit dem Release gemessen; die hohle rote Raute bei 0.2.19 zeigt, wo das Einlesen ohne `0.2.19-xtx3` gelandet wäre. 0.2.26 und 0.2.27 haben keinen eigenen Tempolauf, weil sie für dieses Modell die Engine von 0.2.25 behalten. Zwei Vorbehalte: Das Diagramm zeigt Tempo, nicht Qualität (dazu [Wie genau sind die Zahlen?](#wie-genau-sind-die-zahlen)), und zwischen zwei Tagen schwanken die Werte stärker als zwischen zwei Versionen.

![Strata-Versionen auf derselben Karte](bilder/versionen-de.png)

Die jüngsten Versionen; alle früheren mit Tabellen und Rohdaten in [docs/releases.de.md](docs/releases.de.md):

| Version | Datum | Ergebnis auf dieser Karte | An Strata gemeldet |
|---|---|---|---|
| 0.2.34 | 18.12. | als Release geprüft (Engine 0.1.84, Control 0.1.84); Einlesen 846 / 2.005 / 2.422 Token/s bei 4K / 16K / 32K (Release 0.2.33: 835 / 1.993 / 2.329); im Format der Release-Notes Prosa 65,5 gegen 64,8, Dokument 68,0 gegen 66,5 Token/s für 0.2.33 (unzensierte Fassung); wieder eine neue Engine für die Karte, laut Release-Notes schneller auf der RX-7900-Klasse, hier so schnell wie 0.2.33; daneben Qwen4 auf der Haupt-Engine auf jeder AMD-Karte und die Radeon 890M | – |
| Eigenbau strata-xtx `0.2.34-xtx3` | 18.12. | **in Betrieb** vom 18.12., 15:16, bis 19.12., 19:39, von meiner Release-Kette umgestellt; liest **1.701 / 2.532 / 3.243** Token/s bei 4K / 16K / 32K (Release 0.2.34 in denselben Läufen: 846 / 2.005 / 2.422), schreibt im Chat mit 81,2 statt 69,8 Token/s; der Prompt des Aufgabensatzes mit 247.954 Token in 71 bis 72 s; Aufgabensatz 98 (Original) und 98 (unzensierte Fassung); 90 Minuten Dauerlast ohne Fehler; Selbstrettung mit der unzensierten Fassung geprüft ([docs/releases.de.md](docs/releases.de.md)) | – |
| 0.2.35 | 19.12. | als Release geprüft (Engine 0.1.84 aus dem Paket von 0.2.34, Control 0.1.85); Einlesen 848 / 2.009 / 2.435 Token/s bei 4K / 16K / 32K (Release 0.2.34: 846 / 2.005 / 2.422); im Format der Release-Notes bei voller Leistung Prosa 66,4 gegen 67,1, Dokument 70,1 gegen 70,7 Token/s für 0.2.34 (unzensierte Fassung); kein neues Engine-Paket für die Karte, Schwerpunkt laut Release-Notes ist Qwen4, für dieses Modell gleich schnell | – |
| Eigenbau strata-xtx `0.2.35-xtx3` | 19.12. | **in Betrieb** vom 19.12., 19:39, bis 29.12., 23:11 (dazwischen am 22.12. von 07:11 bis 14:47 `0.2.37-xtx3` und am 25.12. von 03:22 bis 11:58 `0.2.42-xtx3`); aus dem Quelltext von 0.2.35 gebaut (Engine 0.1.85); liest bei voller Leistung **1.695 / 2.534 / 3.212** Token/s bei 4K / 16K / 32K (Release 0.2.35 in denselben Läufen: 846 / 1.999 / 2.425), schreibt im Chat mit 81,6 statt 74,4 Token/s; der Prompt des Aufgabensatzes mit 247.954 Token in 73 bis 74 s; Aufgabensatz 98 (Original) und 97 (unzensierte Fassung); 90 Minuten Dauerlast ohne Fehler; Selbstrettung mit der unzensierten Fassung geprüft ([docs/releases.de.md](docs/releases.de.md)) | – |
| 0.2.37 | 22.12. | als Release geprüft (Engine 0.1.84 aus dem Paket von 0.2.34, Control 0.1.89); Einlesen 850 / 2.005 / 2.399 Token/s bei 4K / 16K / 32K (Release 0.2.35: 848 / 2.009 / 2.435); im Format der Release-Notes bei voller Leistung Prosa 66,9 gegen 65,8, Dokument 71,6 gegen 68,2 Token/s für 0.2.35 (unzensierte Fassung); kein neues Engine-Paket für die Karte, Schwerpunkt laut Release-Notes ist Qwen4 | – |
| Eigenbau strata-xtx **`0.2.37-xtx3`** | 22.12. | in Betrieb am 22.12. von 07:11 bis 14:47, wegen des langsameren Schreibens dann zurück auf `0.2.35-xtx3`; aus dem Quelltext von 0.2.37 gebaut (Engine 0.1.89); liest bei voller Leistung **1.548 / 2.451 / 3.220** Token/s bei 4K / 16K / 32K (Release 0.2.37 in denselben Läufen: 846 / 1.998 / 2.389), schreibt im Chat mit 74,1 Token/s wie das Release (74,0) und langsamer als mein voriger Bau; der Prompt des Aufgabensatzes mit 247.954 Token in 73 bis 74 s; Aufgabensatz 96 (Original) und 98 (unzensierte Fassung); 90 Minuten Dauerlast ohne Fehler; Selbstrettung mit der unzensierten Fassung geprüft ([docs/releases.de.md](docs/releases.de.md)) | – |
| 0.2.39 | 23.12. | als Release geprüft (Engine 0.1.91, Control 0.1.91), wieder ein neues Engine-Paket für diese Karte; liest bei voller Leistung 777 / 1.934 / 2.365 Token/s bei 4K / 16K / 32K, schreibt im Chat mit 79,3 Token/s; im Format der Release-Notes Prosa 67,3 gegen 66,8, Dokument 71,2 gegen 67,1 Token/s für 0.2.37 (unzensierte Fassung); Schwerpunkt laut Release-Notes ist DeepSeek-V4.1-Flash-1214 | – |
| Eigenbau strata-xtx **`0.2.39-xtx3`** | 23.12. | geprüft, **nicht in Betrieb genommen**: Das Schreibtempo der unzensierten Fassung schwankt zu stark von Ladung zu Ladung; liest bei voller Leistung **1.582 / 2.433 / 3.269** Token/s bei 4K / 16K / 32K, schreibt im Chat mit 73,6 Token/s (Release 0.2.39 in denselben Läufen: 79,3); Aufgabensatz 95 (Original) und 97 (unzensierte Fassung); 90 Minuten Dauerlast ohne Fehler ([docs/releases.de.md](docs/releases.de.md)) | – |
| 0.2.42 | 25.12. | als Release geprüft (Engine 0.1.94, Control 0.1.94), wieder ein neues Engine-Paket für diese Karte; liest bei voller Leistung 772 / 1.928 / 2.371 Token/s bei 4K / 16K / 32K, schreibt im Chat mit 74,8 Token/s; im Format der Release-Notes Prosa 69,8 gegen 70,7, Dokument 73,4 gegen 72,5 Token/s für 0.2.39 (unzensierte Fassung); Schwerpunkt laut Release-Notes ist NemoChonk-Nano-95B | [#11607](https://github.com/Niko1221/Strata/issues/11607) |
| Eigenbau strata-xtx **`0.2.42-xtx3`** | 25.12. | in Betrieb am 25.12. von 03:22 bis 11:58, wegen des langsameren Schreibens dann zurück auf `0.2.35-xtx3`: im Chat 70,1 statt 77,3 (unzensierte Fassung) und 71,9 statt 81,4 Token/s (Original), direkt gegeneinander gemessen; Ursache: Strata bindet seit 0.2.37 nur noch einen Teil des Modells fest im RAM; liest bei voller Leistung **1.567 / 2.428 / 3.248** Token/s bei 4K / 16K / 32K; Aufgabensatz 98 (Original) und 95 (unzensierte Fassung); 90 Minuten Dauerlast ohne Fehler ([docs/releases.de.md](docs/releases.de.md)) | [#11607](https://github.com/Niko1221/Strata/issues/11607) |
| 0.2.46 | 30.12. | als Release getestet (Engine 0.1.98, Control 0.1.98), neues Engine-Paket für diese Karte; liest bei voller Leistung 830 / 1.897 / 2.259 Token/s bei 4K / 16K / 32K, schreibt im Chat mit 83,9 Token/s, mit allen Modelldaten fest im RAM; laut Release-Notes sind die Linux-Pakete für AMD-Karten neu gepackt, das behebt einen Absturz beim Start von 0.2.45 | – |
| Eigenbau strata-xtx **`0.2.46-xtx3`** | 30.12. | **in Betrieb, aktuell** (seit 30.12., 16:47; ab 29.12., 23:11, lief der Bau auf 0.2.45); aus dem Quelltext von 0.2.46 gebaut (Engine 0.1.98), mit drei Einstellungen in der Laufkonfiguration; liest bei voller Leistung **1.737 / 2.499 / 3.256** Token/s bei 4K / 16K / 32K (Release 0.2.46 in denselben Läufen: 830 / 1.897 / 2.259), schreibt im Chat mit 82,7 Token/s; der Prompt des Aufgabensatzes mit 247.954 Token in 72 bis 74 s; Aufgabensatz je 98 (Original und unzensierte Fassung); 90 Minuten Dauerlast ohne Fehler; Selbstrettung mit der unzensierten Fassung geprüft ([docs/releases.de.md](docs/releases.de.md)) | [#11607](https://github.com/Niko1221/Strata/issues/11607) |

### strata-xtx gegen das Standard-Release

Hier läuft nicht das Strata-Release, sondern mein Eigenbau [strata-xtx](https://github.com/faf-net/strata-xtx): dasselbe Strata mit einem kleinen Patch, der auf dieser Karte von selbst einschaltet, was das Einlesen beschleunigt. Was das gegenüber dem unveränderten Release bringt, beide auf Strata 0.2.46 und am 30.12.2026 auf derselben Maschine gemessen, die Karte bei voller Leistung:

<!-- zahlen:vergleich -->
| | Release 0.2.46 | **strata-xtx** `0.2.46-xtx3` |
|---|---:|---:|
| Prompt einlesen, 4K | 830 Token/s | **1.737 Token/s** (2,1×) |
| Prompt einlesen, 16K | 1.897 Token/s | **2.499 Token/s** (1,3×) |
| Prompt einlesen, 32K | 2.259 Token/s | **3.256 Token/s** (1,4×) |
| Warten auf das erste Wort, Prompt mit 128.000 Token | 51 s | **34 s** |
| Warten auf das erste Wort, Prompt mit 250.000 Token | 111 s | **79 s** |
| Schreiben im Chat | 83,9 Token/s | 82,7 Token/s |
| Schreiben im Agentenlauf | 83,8 Token/s | 86,8 Token/s |
| Qualität, eigener Aufgabensatz (102 Aufgaben) | gleich (auf 0.2.16 verglichen) | 96–98 in je 6 Läufen, beide Fassungen |
| Arbeitsspeicher, Kaltstart | gleich | gleich |
<!-- /zahlen:vergleich -->

- **Einlesen:** `tools/strata_bench.py --long`, Median aus drei Läufen im Wechsel, seit 0.2.35 mit der Karte bei voller Leistung. **Warten:** `tools/needle_bench.py` mit dem Original, die versteckte Zahl jedes Mal gefunden. Beide laufen mit `STRATA_ARENA_PIN_GIB=0`, das Release mit der Rechentabelle aus seinem Paket, der Eigenbau mit meiner. Mit meiner Tabelle liest auch das Release 16K und 32K rund 5 % schneller (1.993 und 2.379 Token/s), 4K gleich schnell.
- **Schreiben:** Im Chat schreibt der Eigenbau mit 82,7 und das Release mit 83,9 Token/s, im Agentenlauf mit 86,8 gegen 83,8. Die einzelnen Läufe streuen stärker, als diese Werte auseinanderliegen. Auf 0.2.37 und 0.2.42 schrieb der Eigenbau langsamer als auf 0.2.35, weil Strata nur noch einen Teil des Modells fest im RAM bindet. Mit `STRATA_ARENA_PIN_GIB=0` ist das behoben: Direkt gegeneinander gemessen schreibt `0.2.45-xtx3` im Chat mit 79,0 gegen 76,0 Token/s bei `0.2.35-xtx3` (unzensierte Fassung) und 82,9 gegen 78,8 (Original), und `0.2.46-xtx3` ist so schnell wie `0.2.45-xtx3` ([docs/releases.de.md](docs/releases.de.md)).
- **Qualität:** auf 0.2.46 je 98 mit dem Original und mit der unzensierten Fassung, auf 0.2.37 96 mit dem Original und 98 mit der unzensierten Fassung, auf 0.2.35 98 mit dem Original und 97 mit der unzensierten Fassung, auf 0.2.34 je 98, auf 0.2.33, 0.2.32 und 0.2.31 je 97 von 102 mit dem Original und mit der unzensierten Fassung; auf 0.2.30 in je sechs Läufen 96 bis 97 mit dem Original und 96 bis 98 mit der unzensierten Fassung, auf 0.2.29 je 96 bis 98 bei beiden ([Wie genau sind die Zahlen?](#wie-genau-sind-die-zahlen)). Über meine Bauten auf 0.2.15 bis 0.2.46 landen beide je nach Lauf bei 95 bis 98, auf dem unveränderten Release 0.2.16 war es dasselbe. Zählung am 03.12.2026 neu bewertet ([warum](docs/releases.de.md#korrektur-03122026-aufgabensatz-neu-bewertet)).
- **Arbeitsspeicher und Kaltstart** sind gegen das Release 0.2.14 vom 16.11. verglichen; für das Release 0.2.46 habe ich beides nicht eigens gemessen.
- **Der Preis:** Die Antworten sind nicht Bit für Bit dieselben, und die Karte zieht beim Einlesen 25 bis 30 W mehr. Weil das Einlesen halb so lange dauert, ist die Energie je gelesenem Token trotzdem rund halb so hoch.

![Release 0.2.46 gegen strata-xtx 0.2.46-xtx3: Einlesen bei 4K, 16K und 32K, Wartezeit bei 128K und 250K Token, Schreiben im Chat und im Agentenlauf](bilder/eigenbau-de.png)

Was der Eigenbau anders macht, wie er geprüft ist und wie er entstand: [Abschnitt unten](#der-eigenbau-strata-xtx-die-schalter-fürs-einlesen-im-code). Weiter unten steht bei jedem Tempowert dabei, ob er mit strata-xtx oder mit einem Release gemessen ist.

### Der Eigenbau strata-xtx: die Schalter fürs Einlesen im Code

Stratas Engine bringt Schalter (Umgebungsvariablen) für das Einlesen des Prompts mit, die auf der RX 7900 XTX ausgeschaltet bleiben, weil mehrere davon die Rundung ändern. Auf neueren Karten schaltet Strata vergleichbare von selbst ein. Mein Eigenbau [strata-xtx](https://github.com/faf-net/strata-xtx) tut dasselbe für genau einen Fall: Linux, eine einzige sichtbare Grafikkarte, und diese ist eine eigenständige gfx1100-Karte. Der Patch ist klein, rund 215 Zeilen in fünf Dateien; alles andere ist unverändertes Strata.

- **Was er einschaltet:** eine Tabelle mit 28 Schaltern. 27 davon setzt die Engine neu, einer ist im Release schon an. Dazu darf ein bloßes `--prefill auto` Stücke bis 32.768 Token nehmen; seit `0.2.19-xtx3` steht dafür auch Stratas eigener Schalter `STRATA_GFX11_CHUNK=1` in der Tabelle, weil 0.2.19 die großen Stücke sonst hinter einem RAM-Wächter zurückhält ([docs/releases.de.md](docs/releases.de.md)). In der Laufkonfiguration steht im `env` kein Schalter für das Einlesen mehr, nur die hipBLASLt-Tabelle und seit 0.2.45 ein bis zwei Einstellungen für den Arbeitsspeicher ([Einstellungen](#strata-einstellungen-die-messbar-etwas-bringen)).
- **Wer gewinnt:** Ein Schalter, den ich selbst setze, wird nie überschrieben. `STRATA_GFX1100_DEFAULTS=0` schaltet die ganze Tabelle ab; dann liest die Engine wie das Release (gemessen auf 0.2.19: 1.511 statt 2.537 Token/s bei 16K, 1.430 statt 3.433 bei 58K).
- **Selbstrettung:** Meldet die Engine nicht-endliche Werte und hilft Stratas eigener zweiter Versuch nicht, startet der Server sie einmal ohne die Tabelle neu und läuft im langsameren Modus weiter. Seit `0.2.19-xtx3` schaltet der Neustart auch Stratas eigene RDNA3-Voreinstellungen ab (`STRATA_GFX11_DEFAULTS=0`). Mit Stratas Fehlerinjektion geprüft, auf 0.2.17 mit beiden Fassungen, auf 0.2.18 und 0.2.19 mit der unzensierten: Die auslösende Anfrage selbst endet mit einem Fehler (HTTP 503), dann ein Neustart, die folgenden Anfragen beantwortet, ein 16K-Prompt danach mit rund 1.300 Token/s gelesen, die Zahl gefunden.
- **Was ich vor der Übernahme geprüft habe (`0.2.46-xtx3`, 30.12.2026, Karte bei voller Leistung):** Tempo gegen den laufenden Bau in je acht frischen Ladungen (`0.2.45-xtx3`: Einlesen und Schreiben im Chat und an einem Dokument mit beiden Fassungen höchstens 1,6 % auseinander) und gegen das unveränderte Paket 0.2.46; die Zahlen stehen in der [Tabelle oben](#strata-xtx-gegen-das-standard-release) und in [docs/releases.de.md](docs/releases.de.md). Der Aufgabensatz ergibt 98 von 102 mit beiden Fassungen; über meine Bauten auf 0.2.15 bis 0.2.46 landen beide je nach Lauf bei 95 bis 98, auf dem unveränderten Release 0.2.16 waren es 97. Den Prompt mit 247.954 Token lasen beide in 72,3 bis 74,1 s. Zwei der Aufgaben bestand das Modell auf 0.2.16 in je fünf Wiederholungen auf Eigenbau und Release gleichermaßen mal ja, mal nein, die Punktzahlen schwanken deshalb von Lauf zu Lauf um ein bis zwei. 90 Minuten Dauerlast liefen ohne Fehler durch (1.092 Anfragen, 156 von 156 versteckten Zahlen gefunden, kein einziger nicht-endlicher Wert im Log, verfügbarer RAM nie unter 6,3 GiB). Werkzeugaufruf, Bildeingang und Steuervektor arbeiten wie auf dem Release. Die Selbstrettung ist mit der unzensierten Fassung geprüft.
- **Preis:** Die Antworten sind nicht Bit für Bit dieselben wie ohne die Tabelle, und die Karte zieht beim Einlesen 25 bis 30 W mehr (siehe [Strom](#was-das-schnellere-einlesen-an-strom-kostet)).

Jedes neue Strata-Release prüfe ich zuerst unverändert, baue dann den Eigenbau darauf und stelle erst um, wenn die Prüfungen mit beiden Fassungen bestanden sind. Bauweg, Patch und der gepatchte Quelltext je Version liegen im Repository [strata-xtx](https://github.com/faf-net/strata-xtx); die Herleitung steht in [docs/schalter.de.md](docs/schalter.de.md). Die erste Messung der 28 Schalter auf dem Release 0.2.14 (17./18.11.2026) steht in [docs/geschichte.de.md](docs/geschichte.de.md#wie-er-entstand-28-umgebungsschalter-auf-dem-release-0214-1718112026).

### Strata-Einstellungen, die messbar etwas bringen

| Einstellung | Wert | Wirkung |
|---|---|---|
| `--pcie-frac` | 0 | fehlende Experten rechnet die CPU, statt sie über x4 zu kopieren; kein Tempoverlust, schont den Link |
| `--kv` | int8 | halbiert den KV-Cache, 256k Kontext passen |
| `--max-context` | 262144 | trainiertes Maximum; 250.000 Token liest **strata-xtx in 79 s**, das Release in 111 s |
| `--mtp` | MTP-Kopf | Vorschlagstoken beschleunigen das Schreiben |
| `--conversation-cache-mib` | 4608 | parkt eine Sitzung bis ~120.000 Token, während eine andere Anfrage läuft (geparkt in 0,16 s, zurück in 0,06 s) |
| `STRATA_HIPBLASLT_TUNING` | selbst gemessene `gfx1100-hipblaslt-100401.txt` ([`konfig/strata-xtx-0.2.46/`](konfig/strata-xtx-0.2.46/)) | muss zur hipBLASLt-Bibliothek passen; die Datei aus dem Paket 0.2.46 trifft hier keine der 8 Rechenformen. Meine trifft 7 von 8 und macht auch das Release bei 16K und 32K rund 5 % schneller. |
| `STRATA_ARENA_PIN_GIB` | 0 | bindet alle Modelldaten fest im RAM, wie bis 0.2.35; ohne das schreibt der Eigenbau langsamer. Hebt einen Schutz vor Hängern auf ([#11607](https://github.com/Niko1221/Strata/issues/11607)) |
| `STRATA_KV_AUTO_RESIDENT` | 0, nur unzensierte Fassung | hält den Gesprächsspeicher auf der Karte; sonst bleiben bei langen Prompts weniger als 4 GiB RAM frei |
| Quantisierung | IQ3_XXS statt IQ3_S | 53 statt 60 GiB RAM für die Engine (gemessen im Oktober 2026); IQ3_S lässt neben den übrigen NAS-Diensten keinen Platz |
| Eigenbau [strata-xtx](https://github.com/faf-net/strata-xtx) statt Release-Engine | keine Einstellung: die Engine schaltet ihre Schalter für das Einlesen selbst ein | Einlesen bei 4K / 16K / 32K **1.737 / 2.499 / 3.256** statt 830 / 1.897 / 2.259 Token/s (Release 0.2.46), Schreiben im Chat 82,7 statt 83,9, im Agentenlauf 86,8 statt 83,8 Token/s; in der Laufkonfiguration steht dafür kein Schalter mehr ([Abschnitt unten](#der-eigenbau-strata-xtx-die-schalter-fürs-einlesen-im-code)) |

`--pool-workers` galt nur bis 0.2.0; Zeile und Messung stehen in [docs/geschichte.de.md](docs/geschichte.de.md#--pool-workers-bis-020).

## Ergebnis: Im Alltag

Was die Ziele 1 bis 6 ermöglichen: Chat, Agent, Bilder und ein Dokumentenarchiv auf einer Karte, jede Kommunikation verschlüsselt.

### Ein Agent (Hermes) obendrauf

- Pro Modell `context_length` im Agenten eintragen (256k), sonst rechnet er mit einem kleineren Fenster.
- `sendLoadingState: false` in llama-swap, sonst landen Ladehinweise im Denkteil der Antwort.
- Bei hoher Denkstufe immer ein Token-Budget setzen, bei schweren Code-Aufgaben denkt das Modell sonst endlos.
- Läuft nebenher eine zweite Anfrage (z. B. ein Prüfer für Befehle), verdrängt jede den Gesprächsspeicher, und
  jede lange Sitzung wird danach neu eingelesen. Der Gesprächsparkplatz von Strata (`--conversation-cache-*`) löst
  das.

**Dichte Modelle auf derselben Karte, und wie der Agent weniger erfindet (14.11.2026).** In meiner eigenen Probe heben vier Regeln im Systemprompt den Anteil des Erfundenen, den ein Modell erkennt, von 41–72 % auf 89–99 %; für angekündigte Schritte ohne Werkzeug reichen die Regeln nicht, deshalb drei Schichten:

![Drei Schichten gegen Erfinden, und was jede abfängt](bilder/schichten-de.png)

**Gegenprobe mit öffentlichen Fragensätzen (15./16.11.2026): Eine kurze Regel reicht gegen fremd Klingendes, nicht bei Befehlen.** Mein Agent läuft seit dem 16.11.2026 mit der Grundregel plus einem Satz für Befehle, Optionen und Ortsnamen: Sie erkennt 104 von 120 erfundenen Dingen und beantwortet 91 von 150 mittelschweren Fragen richtig.

![Gegenprobe: Erfundenes als echt behandelt und der Preis bei echten Fragen, je Regel](bilder/gegenprobe-de.png)

Die Messungen, die Regeln im Wortlaut und das Prüfer-Plugin: [docs/agent.de.md](docs/agent.de.md).

**Das Gedächtnis des Agenten (29.11.2026):** Eine Abfrage an Hindsight braucht 2,6 statt rund 40 Sekunden, seit das Sortiermodell (Reranker) als eigener llama.cpp-Dienst auf der eingebauten Intel-Grafik der iDX läuft; Messung, Fallen und Compose-Ausschnitt: [docs/gedaechtnis.de.md](docs/gedaechtnis.de.md).

**Der Agent kann jedes der Modelle nutzen, auch ein unzensiertes.** `liber` ist dasselbe 125B-Modell, dem ein Steuervektor die Ablehnungen entfernt (Abliteration); einen Filter gibt es nicht mehr, die Verantwortung liegt bei dem, der es betreibt. Wie es funktioniert, die Konfiguration, alle Zahlen und was man damit auf sich nimmt: [docs/steuervektor.de.md](docs/steuervektor.de.md).

### Bilder auf derselben Karte: ComfyUI über llama-swap

Seit dem 23.10. macht die XTX auch Bilder. ComfyUI läuft als weiteres Modell in llama-swap, die Karte hält also entweder das Sprachmodell oder die Bildmodelle, nie beides, und llama-swap wechselt bei Bedarf. llama-swap hat dafür einen fertigen Zugang: Ein Modell mit genau dem Namen `comfyui_auto` wird unter `/comfyui/` bedient, und der Websocket des offenen Browser-Tabs lädt das Modell weder noch hält er es fest. Der Eintrag liegt in `konfig/comfyui/llama-swap-comfyui.yaml` (Image `yanwk/comfyui-boot:rocm`, ROCm 7.2, PyTorch 2.13, ComfyUI 0.42.1); er startet in etwa 20 Sekunden.

![Sekunden je Bild für vier Modelle](bilder/bildmodelle-de.png)

Modelle, Sekunden je Bild, was ich auf gfx1100 gelernt habe, und der Bild-Anbieter für den Agenten: [docs/comfyui.de.md](docs/comfyui.de.md).

### Dokumente: Paperless-ngx fragt dasselbe Modell

Seit dem 12.12.2026 läuft im Heimnetz Paperless-ngx als Archiv für PDFs aus Scanner und Post: Es erkennt den Text, ordnet nach Absender und Art und macht alles durchsuchbar. Für Vorschläge zu Titel und Zuordnung und für Fragen an die eigenen Dokumente fragt es Flash-Next über llama-swap, ein Vorschlag braucht ein bis zwei Minuten. Dokumente und Text bleiben im Haus.

## Grenzen

Drei Dinge schränken die Ziele ein: knapper Arbeitsspeicher, Wartezeiten bei sehr langen Prompts und zu zweit, und der Dock-Abriss.

### Dock und Anbindung: was man wissen muss

- **OCuLink ist nicht hot-plug-fähig.** Erst das Dock einschalten, dann das NAS starten. Die Karte wird nur beim
  Start erkannt. Das hat mich den ersten Abend gekostet, UGREEN hat es auf Nachfrage bestätigt.
- **Nur ein Kabel.** Mit OCuLink und Thunderbolt gleichzeitig wurde gar nichts erkannt.
- **x4, nicht x16.** Der Host-Port meldet `LnkCap` x4 bei 16 GT/s. Für Inferenz unkritisch, beim Laden großer
  Modelle spürbar.
- **Keine Leistungssteuerung am Port** (`PwrCtrl-`). Das System kann das Dock nicht stromlos schalten,
  `/sys/bus/pci/slots/*/power` trainiert nur den Link neu. Nach einigen Abrissen kam die Karte nach 22–47 s von
  selbst zurück (sieht aus wie ein Neustart des Docks), nach einem anderen blieb sie bis zum nächsten Neustart weg.
- **Abrisse (Ursache noch in Untersuchung):** Jeder beginnt mit PCIe-Empfangsfehlern, 50 ms später folgt
  „Link Down“, die Karte im Leerlauf und kühl. Bei 5 von 7 Ereignissen verlor im selben Moment die
  10-GbE-Netzwerkkarte an einem anderen PCIe-Zweig ihren Link. Das spricht für eine elektrische Störung, nicht für
  die Karte. Der Energiesparmodus der USV ist es nicht (aus); hinter der Mittwochsreihe steckt aber ihr wöchentlicher Akkutest (siehe unten).
- **PCIe-Quirk:** Nach einem Abriss klemmte der Kernel den Link auf 2,5 GT/s und konnte ihn nicht neu trainieren.
  Die Korrektur („Always lift 2.5GT/s restriction“) steckt in 6.18.39, UGOS hat 6.18.15.

Die Störungen folgen, wie sich gezeigt hat, zwei Wochenuhren, und eine davon ist der Akkutest der USV. Die ganze Untersuchung samt Mitschnitt-Skript: [docs/dock.de.md](docs/dock.de.md). In zehn Wochen Aufzeichnung gab es 23 Störungen, an drei Tagen fiel die Karte vom Bus, und kein Abriss hat das NAS neu gestartet.

**Nach dem Umzug: Fehler bei Berührung (28./29.11.2026).** Ende November zog das NAS ins Arbeitszimmer. Seit dem Neustart dort meldete der Port zum Dock acht korrigierte Übertragungsfehler in fünf Schüben (RxErr, dreimal mit BadTLP); keinen Abriss, die Karte selbst und alle anderen Ports blieben bei null. Jeder Schub fiel in einen Moment, in dem ich am NAS, am Kabel oder am Schrank hantierte, beim letzten spürte ich dabei eine elektrostatische Entladung (Raumluft 33 bis 36 % Feuchte). In den zwölf Stunden zwischen dem vierten und dem fünften Schub, mit mehreren Messreihen auf der Karte, kam kein Fehler dazu. Statische Entladung bei Berührung liegt damit nahe; zugeordnet ist sie nur über die Zeit, einen gezielten Berührungstest gibt es noch nicht. Daten: [`messen/daten/2026-11-29-dock-aer/`](messen/daten/2026-11-29-dock-aer/).

### Das größte offene Risiko: Ein Dock-Abriss startet das NAS neu

Verliert das Dock die Verbindung, während ein ROCm-Modell geladen ist, baut `amdgpu` unter Kernel 6.18 die
Rechen-Warteschlangen ab, obwohl sie noch benutzt werden (`kfd_device_queue_manager.c … uninitialize`). Es folgt
ein Kernel-Oops. UGOS setzt `kernel.panic_on_oops=1` und `kernel.panic=3`, also startet das ganze NAS 3 Sekunden
später neu. Bei mir dreimal reproduziert. Upstream behoben mit Linux `6cca686dfce7` (7.0) und `81665e35f143` (7.1).

**Meine Gegenmaßnahme:** llama-swap entlädt das Modell nach 60 Minuten Leerlauf (`globalTTL: 3600`). Ohne
geladenes Modell übersteht die iDX einen Abriss, die Karte ist dann aber bis zum nächsten Neustart weg.

**Unter UGOS 1.21 unverändert (getestet am 02.11.2026)**, der Kernel ist weiter 6.18.15; den Nachtest bis zur Kernel-Panik beschreibt [docs/geschichte.de.md](docs/geschichte.de.md#dock-abriss-unter-ugos-121-der-nachtest-vom-02112026).

**Auch unter UGOS 1.22.1 unverändert (getestet am 09.12.2026)**, obwohl UGREEN beide Commits nach eigener Aussage zurückportiert hat. UGREEN hat den Fall am 14.12.2026 an das eigene Kernel-Team gegeben, ohne Zielversion und ohne Termin. Test und Ticketverlauf: [docs/geschichte.de.md](docs/geschichte.de.md#dock-abriss-unter-ugos-1221-der-test-vom-09122026-und-ugreens-antwort).

## Anhang: Technik

Nachbauen, Starten, Bauen und die Dateien in diesem Repository.

### Was wo steht

- **Lohnt sich das?** [Grundlage](#grundlage-ein-großes-sprachmodell-im-eigenen-haus) und [Strata-Versionen auf dieser Karte](#strata-versionen-auf-dieser-karte)
- **Was läuft heute?** [strata-xtx gegen das Standard-Release](#strata-xtx-gegen-das-standard-release) in Zahlen, [der Eigenbau im Einzelnen](#der-eigenbau-strata-xtx-die-schalter-fürs-einlesen-im-code) und [die Übersicht aller Versionen](#strata-versionen-auf-dieser-karte)
- **Wie baue ich es nach?** [Starten](#starten), [Docker-Image](#volle-geschwindigkeit-im-docker-image), [Was ich an UGOS ändern musste](#was-ich-an-ugos-ändern-musste), [Bauen](#bauen)
- **Was kann schiefgehen?** [Dock und Anbindung](#dock-und-anbindung-was-man-wissen-muss) und [das größte offene Risiko](#das-größte-offene-risiko-ein-dock-abriss-startet-das-nas-neu)
- **Zum Vertiefen:** [jede Version im Einzelnen](docs/releases.de.md) · [der Eigenbau strata-xtx und die Schalter, aus denen er entstand](docs/schalter.de.md) · [die Dock-Störungen und ihre zwei Wochenuhren](docs/dock.de.md) · [wie der Agent weniger erfindet](docs/agent.de.md) · [Bilder mit ComfyUI](docs/comfyui.de.md) · [frühere Messungen und Herleitungen](docs/geschichte.de.md)

### Starten

Modelle, Packs und MTP-Kopf legt Strata selbst an (`setup.py`), sie kommen per Bind-Mount nach `/strata/data`.
Startkonfigurationen in `konfig/`, ein llama-swap-Beispiel in `konfig/llama-swap.yaml`. In `allowed_hosts` die
Namen eintragen, unter denen der Server angesprochen wird (Strata prüft den Host-Header gegen DNS-Rebinding).

Die Konfigurationen `konfig/arbeit.json`, `konfig/schnell.json` und `konfig/llama-swap.yaml` sind die erste Fassung für die im Oktober selbst gebaute Engine. **Was heute läuft, steht in [`konfig/strata-xtx-0.2.46/`](konfig/strata-xtx-0.2.46/)** (`faber.json`, `liber.json`, das llama-swap-Makro und die hipBLASLt-Tabelle): dieselben Laufkonfigurationen wie seit 0.2.3.1; im `env` steht kein Schalter für das Einlesen, nur die hipBLASLt-Tabelle (`STRATA_HIPBLASLT_TUNING`), `STRATA_ARENA_PIN_GIB=0` und bei `liber` `STRATA_KV_AUTO_RESIDENT=0`, und seit 0.2.22 hält `"sampling": {"temperature": 0}` Anfragen ohne Sampling-Angabe greedy (#7070). Engine und Control kommen aus dem Eigenbau [strata-xtx](https://github.com/faf-net/strata-xtx) `0.2.46-xtx3` auf Strata 0.2.46, und der bringt die Schalter selbst mit. Die Modelle heißen `faber` (IQ3_XXS, vorher `arbeit`) und `liber` (dieselben Gewichte, unzensiert); `velox` (IQ2_XS, vorher `schnell`) dient nur noch dem Vergleich und läuft weiter auf dem Release 0.2.14 ([`konfig/strata-0.2.14/`](konfig/strata-0.2.14/)).

#### Volle Geschwindigkeit im Docker-Image

Wie sich das Image mit Voreinstellungen bis 0.2.3 entwickelt hat, steht in [docs/geschichte.de.md](docs/geschichte.de.md#das-docker-image-bis-023). **Ab 0.2.13 lässt das Linux-Image die Tabelle wieder standardmäßig aus, dort also ebenfalls `-e STRATA_HIPBLASLT_TABLE=on` setzen** (gemessen: 769 statt 1.193 Token/s bei 16K, siehe [docs/releases.de.md](docs/releases.de.md)).

### Was ich an UGOS ändern musste

| # | Problem | Lösung |
|---|---|---|
| 1 | **Gelöst in UGOS 1.21.** Bis 1.19 lieferte UGOS **keine Firmware für Navi 31** (gfx1100). `amdgpu` endete mit `Fatal error during GPU init`. 1.21 bringt alle 15 Dateien mit, dazu fünf neuere `*_kicker.bin` (Stand Ende Oktober 2026) | **Unter 1.21: eigene Kopien entfernen** und den Restore-Dienst abschalten, sonst verdecken die älteren Dateien in der oberen Overlay-Schicht die neueren von UGREEN; Umstieg und der Weg bis 1.19: [docs/geschichte.de.md](docs/geschichte.de.md#ugos-bis-119-und-der-umstieg-auf-ugreens-firmware-unter-121). Sicherheitsnetz: `ugos/` |
| 2 | UGOS setzt systemweit `GODEBUG=tlskyber=0`, Go-Programme ab Go 1.24 (z. B. llama-swap) brechen sofort ab | in der systemd-Unit `Environment=GODEBUG=` |
| 3 | Container sehen die Karte nicht | `--device /dev/kfd --device /dev/dri --group-add video --group-add render` (bei mir gid 44 und 105) |
| 4 | `docker --device` verträgt keinen Doppelpunkt (`/dev/dri/by-path/pci-0000:…`); einen umbenannten Render-Knoten findet Vulkan nicht und rechnet still auf der CPU | Pfad vorher auflösen, Namen beibehalten |
| 5 | Meldungsflut `init_user_pages: Failed to get user pages: -1` (rund 15.000 Zeilen je Modellstart) | harmlos, Folge von mmap auf btrfs/LVM; bei llama.cpp vermeidet `--no-mmap` sie |
| 6 | `/volume1` wird erst rund 41 s nach `local-fs.target` eingehängt | Units, die dort etwas brauchen, warten selbst (siehe `ugos/amdgpu-gfx1100-restore.service`) |
| 7 | `network-online.target` meldet sich, bevor das Netz nutzbar ist | CIFS-Mounts und Dienste mit fester Adresse warten selbst auf Adresse und Port |
| 8 | Neue Ordner unter `/volume1/docker` erben eine ACL, die Container trotz `rwxrwxrwx` aussperrt | Rechte und Besitzer ausdrücklich setzen |
| 9 | UGOS schreibt die Firewall gelegentlich neu, eigene Regeln in `DOCKER-USER` verschwinden | Regeln per Timer neu setzen |
| 10 | Journal auf 50 MB begrenzt, reicht nur gut eine Stunde zurück | für Fehlersuche eigene Mitschnitte |
| 11 | Nicht-interaktive SSH-Sitzungen haben kein `/sbin` im PATH, `modinfo` fehlt | ein `command not found` ist kein Negativbefund |
| 12 | sshd bietet keinen Post-Quanten-Schlüsseltausch an (`high_crypt.conf`), obwohl OpenSSH 9.2p1 ihn kann; aktuelle Clients warnen bei jeder Verbindung | `/etc/ssh/sshd_config.d/00-pq-kex.conf` mit `KexAlgorithms sntrup761x25519-sha512@openssh.com,curve25519-sha256,…`; der Name muss alphabetisch vor `high_crypt.conf` liegen, weil der erste Treffer gilt |

Was UGOS gut macht: Watchdog, ein lesbarer Grund für den letzten Neustart, pstore für Absturzprotokolle, ein
NUT-Server für die USV. Version 1.19 brachte Kernel 6.18 und rund 700 amdgpu-Firmwaredateien, 1.21 endlich die Firmware für Navi 31.

### Bauen

Vom 21.10. bis 18.11.2026 kamen Engine und Control aus den Release-Paketen von Strata. Seit dem 18.11. baue ich die Engine wieder selbst: unveränderter Strata-Quelltext plus der kleine Patch, mit dem Bauweg aus dem Repository [strata-xtx](https://github.com/faf-net/strata-xtx) (ein schlankes Bau-Image, rund fünf Minuten); die ROCm-Bibliotheken und Control kommen weiter aus den Release-Paketen, bis auf `serve/server.py`: Diese eine Datei kommt aus dem Patch, in ihr sitzt die Selbstrettung. Das hier gebaute Image ist weiterhin der Container, in dem beides läuft: Es bringt ROCm mit, die Pakete werden hineingemountet (siehe das llama-swap-Makro in `konfig/strata-xtx-0.2.46/`). Der Rest dieses Abschnitts beschreibt den ersten Eigenbau vom Oktober.

```bash
docker build -t strata-hip:v0.1.45 --build-arg STRATA_REF=v0.1.45 .
```

Auf dem Rechner bauen, auf dem es läuft: llama.cpp und die Engine werden für die CPU des Bau-Rechners optimiert.
Das Image ist rund 21 GB groß, davon etwa 11 GB ROCm aus AMDs TheRock-Wheels (7.10.0a20251120, Index
`gfx110X-dgpu`). Die Kompilierung selbst dauerte 83 s, das Herunterladen dauert länger.

**Zwei Fallen, die das Dockerfile umgeht:**

1. `rocm-sdk path --root` muss einmal laufen, bevor CMake die ROCm-Wurzel sieht. Der Aufruf packt die
   Entwicklerdateien aus, darunter `lib/cmake/hip-lang`. Ohne ihn scheitert `enable_language(HIP)` mit
   „does not contain the HIP runtime CMake package“. `setup.py` erledigt das still, ein reiner CMake-Bau nicht.
2. Die Engine muss ausführbar sein. Bei einem früheren Handbau lag sie mit Rechten `----------` im Baum.

### Inhalt

**Bauen**

```
  Dockerfile                    Bauweg Strata + ROCm für gfx1100
```

**Startkonfigurationen**

```
  konfig/arbeit.json            Flash-Next IQ3_XXS, 256k, Denkstufe high
  konfig/schnell.json           Flash-Next IQ2_XS
  konfig/llama-swap.yaml        ein Endpunkt, ein Modell zur Zeit, Entladen nach 60 min
  konfig/strata-xtx-0.2.46/     was heute läuft: Startkonfigurationen ohne Schalter für das Einlesen, mit dem Sampling-Block, llama-swap-Makro und hipBLASLt-Tabelle für den Eigenbau strata-xtx 0.2.46-xtx3
  konfig/strata-xtx-0.2.35/     dasselbe für 0.2.35-xtx3 (in Betrieb vom 19.12. bis 29.12.2026)
  konfig/strata-xtx-0.2.37/     dasselbe für 0.2.37-xtx3 (in Betrieb am 22.12.2026 von 07:11 bis 14:47)
  konfig/strata-xtx-0.2.42/     dasselbe für 0.2.42-xtx3 (in Betrieb am 25.12.2026 von 03:22 bis 11:58)
  konfig/strata-xtx-<version>/  dasselbe je Version davor, 0.2.33 bis 0.2.16, mit Betriebszeiten in docs/geschichte.de.md
  konfig/strata-0.2.14/         Startkonfigurationen und llama-swap-Makro für das Release 0.2.14, Stand vom 18.11.2026 mit den 28 Umgebungsschaltern (prompt-schalter.json); velox läuft weiter auf diesem Release, ohne Schalter
  konfig/strata-<version>/      Startkonfigurationen und llama-swap-Makro je Release-Paket, 0.2.1 bis 0.2.12, in docs/geschichte.de.md
  konfig/comfyui/               ComfyUI: llama-swap-Eintrag, Download-Skript, Arbeitsabläufe, Bild-Anbieter für Hermes Agent
  konfig/hermes-pruefer/        Plugin für Hermes Agent: prüft jede Antwort mit festen Regeln, ohne Sprachmodell
  konfig/hindsight-rerank/      Sortiermodell des Agenten-Gedächtnisses auf der Intel-Grafik: Compose-Ausschnitt und Prüfskript für Updates
  konfig/stack/                 Chat und Websuche: Compose-Datei für Open WebUI und SearXNG, auf dem NAS getestet (EN/DE)
  konfig/opencode/              OpenCode 2 mit den lokalen Modellen, als Dienst im Heimnetz oder im Terminal: Beispielkonfiguration und was ich gelernt habe (EN/DE)
```

**UGOS**

```
  ugos/                         nur bis UGOS 1.19 nötig; ab 1.21 siehe Hinweis unter „Was ich an UGOS ändern musste“
  ugos/firmware-sichern.sh      sichert die 15 gfx1100-Firmwaredateien auf den Datenpool
  ugos/firmware-pruefen.sh      prüft und stellt sie nach einem UGOS-Update wieder her
  ugos/amdgpu-gfx1100-restore.service   führt die Prüfung nach jedem Start aus
```

**Mess- und Hilfsskripte**

```
  messen/bench.py               Schreiben, Einlesen, Agenten-Sitzung, Qualitätsaufgaben (aufgaben.json)
  messen/identitaet.py          gleiche Prompts gierig an zwei Modelle, Vergleich zeichengenau
  messen/langprompt.py          Einlesezeit eines frischen langen Prompts
  messen/auswertung045.py       Tabelle aus den Ergebnissen
  messen/tiefe.py               Schreib- und Einlesetempo über die Kontexttiefe (1K bis 248K)
  messen/qq_llamacpp.py         llama.cpp-Gegenstück zu Stratas quant_quality.py (Top-64 je Position, teacher-forced)
  messen/qq_vergleich.py        Top-1-Übereinstimmung, KL und Perplexität zweier Läufe
  messen/visiontest.py          Bildleser auf der CPU: Testbilder, VRAM/RAM, Vergleich mit dem 27B-Bildmodell
  messen/r3177.py               Nachstellversuch für Strata-Issue #3177 (lange Agentenanfrage mit MTP)
  messen/folgetests.py          LP-E-Kerne A/B (--cpuset-cpus) und Einlesetempo frischer Engines
  messen/t020.py                Strata 0.2.0-beta, fertige hip-rx7900-Engine: Bench, Recall, Worker, Bildleser
  messen/t021.py                Strata 0.2.1: Worker-Paare, Bench, Recall, frische Engines, standard-v1
  messen/t022.py                Strata 0.2.2 gegen 0.2.1: Versionspaare, Bench, Recall, frische Engines, standard-v1, Docker-Image
  messen/dock-mitschnitt.sh     sekundengenauer Mitschnitt um ein erwartetes Dock-Ereignis (nur lesend, braucht root)
  messen/t0231.py               Strata 0.2.3.1 gegen 0.2.2: Paare, Bench, Nadeln, frische Engines, standard-v1, Docker-Image, ohne Tabellenvariable
  messen/t128.py                erster 128K-Prompt auf frischer Engine, 0.2.3.1 gegen 0.2.2 im Wechsel
  messen/t028.py                Strata 0.2.8 gegen 0.2.3.1: zuerst standard-v1, Bench, Nadeln bis 250K, Tool-Calls, Paare, frische Engines, Docker-Image
  messen/halluzination.py       Halluzinationsprobe: 5 Bereiche × 8 echte + 8 erfundene Gegenstände, ohne und mit Regeln (--regeln)
  messen/agent_de.py            Betriebsagent auf Deutsch: 9 Aufgaben je mehrfach, Urteilsaufgaben zum Nachlesen
  messen/diagramme.py           alle Diagramme in bilder/ in einem Stil (HTML/SVG-Quellen in bilder/html/, PNG über playwright)
  messen/betrieb.py             Strom an der USV, Kaltstart und Schreiblast (strom, kaltstart, last)
  messen/dicht70.py             ein dichtes Modell, das nicht in den VRAM passt, llama.cpp Vulkan, nach Schichten auf der Karte
  messen/werksmodell.py         UGREENs eingebautes Modell: der eigene Server von UGOS auf der Arc-iGPU, nur CPU, die Karte im Dock
  messen/transkodieren.sh       4K-HEVC nach 1080p-H.264 auf der Arc-iGPU (VAAPI), Bilder je Sekunde
  messen/zwei.py                zwei Personen gleichzeitig: Wartezeit und Tempo allein, zugleich, abwechselnd an zwei Modellen
```

**Rohdaten**

```
  messen/daten/                 Rohdaten: Tiefenmessung, strata_bench.py und needle_bench.py
  messen/daten/qualitaet/       die drei Läufe (gzip) und die Vergleichsergebnisse
  messen/daten/<datum>-<thema>/  ein Ordner je Messung oder Version, meist mit README darin; neuester: 2026-12-30-strata-xtx-0.2.46/
  messen/daten/tiefe-<datum>-<version>.jsonl  Tempo über die Kontexttiefe, je Version eine Datei
  messen/daten/README.md        alle Datenordner und Tiefendateien mit je einem Satz
  messen/schalter.py            die 28 Schalter in eine Laufkonfiguration eintragen, herausnehmen, prüfen (Stand 18.11., für das unveränderte Release)
  messen/schalter_pruefen.py    kennt eine Engine die 28 Namen noch? Prüfung für jedes Release, ohne Karte
```

**Dokumentation und Diagramme**

```
  docs/                         jede Version im Einzelnen, die Dock-Untersuchung, der Agenten-Nachtrag, das unzensierte Modell, ComfyUI (EN/DE)
  bilder/                       die Diagramme als PNG, ihre HTML/SVG-Quellen in bilder/html/
  web/                          baut die Seiten faf.net/lokale-ki und faf.net/local-ai aus diesem Repo (bau.py), mit selbst ausgelieferten Schriften
```

Die Messskripte sprechen nur `/v1/chat/completions` an, laufen mit der Standardbibliothek von Python und lesen
VRAM, GPU-Last, Leistung und RAM aus sysfs mit (`KARTE` in `bench.py` auf die eigene Karte setzen). Die
Code-Aufgaben laufen in einem Wegwerf-Container ohne Netz.

## Lizenz

MIT für die Dateien hier, siehe `LICENSE`. Strata selbst steht unter seiner eigenen Lizenz im Upstream-Repo.
