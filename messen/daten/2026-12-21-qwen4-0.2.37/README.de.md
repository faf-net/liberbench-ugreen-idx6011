# Qwen4-35B-A3B auf Strata 0.2.37 gegen Flash-Next 125B: Schreiben und Einlesen

[English](README.md) · **Deutsch**

> [!NOTE]
> **Fazit: Auf Strata 0.2.37 schreibt Qwen4-35B-A3B mit 116 bis 132 Token/s, rund doppelt so schnell wie Flash-Next 125B.** Das Deutsch habe ich hier nicht neu geprüft. Daran war Qwen4 am [4./5. Dezember](../2026-12-04-qwen4-35b-a3b/README.de.md) gescheitert (38 bis 44 gegen 56 von 60 Punkten, blind benotet), deshalb bleibt Flash-Next in Betrieb.

Gemessen am 21.12.2026 auf der RX 7900 XTX im Dock eines NAS mit 64 GB RAM, Karte bei voller Leistung, NAS-Dienste laufen, mein Agent geparkt. Alle mit 262.144 Token Kontext und K/V in 8 Bit.

- **Qwen4-35B-A3B Q4_K_S, unzensierte Fassung**: Strata 0.2.37 (Engine `strata-q4-lite` 0.1.89), mit Entwurfskopf (MTP) und Bildeingang auf dem Prozessor. Die K/V der ersten 32.768 Token liegen auf der Karte, der Rest im RAM.
- **Qwen4-35B-A3B Heretic IQ4_XS** (synthetic0x), dieselbe Datei wie am 4. Dezember: Strata 0.2.37, ohne Entwurfskopf, ohne Bildeingang.
- **Flash-Next 125B IQ3_XXS, unzensiert (Steuervektor)**: mein Arbeitsmodell auf strata-xtx `0.2.35-xtx3`.

## Ergebnis

| Median, Token/s | Qwen4 Q4_K_S | Qwen4 Heretic IQ4_XS | Flash-Next 125B |
|---|---:|---:|---:|
| Schreiben, kurzer Prompt | **131,6** | 120,6 | 65,2 |
| Schreiben nach 4K | **126,7** | 117,7 | 62,4 |
| Schreiben nach 16K | **124,7** | 115,8 | 64,5 |
| Einlesen 32K | 3.235 | **4.386** | 3.230 |
| Einlesen 128K | 3.084 | **4.284** | 3.542 |
| Versteckte Zahl bei 242K gefunden, Wartezeit | ja, 80 s | ja, 59 s | ja, 71 s |
| Auswahl aus dem Aufgabensatz: Code, Logik, Werkzeuge (von 20) | 18 | 20 | 20 |

- **Einlesen:** Heretic liest auf 0.2.37 lange Prompts schneller ein als Flash-Next. Am 4. Dezember auf Strata 0.2.27 war es noch umgekehrt.
- **Vergleich mit dem 4. Dezember:** Damals schrieb Heretic auf Strata 0.2.27 mit 86 bis 89 Token/s. Die Messverfahren sind nicht gleich, der Abstand ist also nur ein Anhalt.
- **Flash-Next in längeren Antworten:** Hier sind es nur 256 Token je Antwort. In längeren Chat-Antworten schreibt es mit bis zu 76 Token/s, siehe [README](../../../README.de.md).
- **Aufgaben:** ein Lauf je Modell und nur 20 der 102 Aufgaben. Für ein Urteil über die Qualität reicht das nicht.

## Vorgehen

Je Ladung zwei Anfragen je Länge (Einlesen 128K: eine), 256 neue Token beim Schreiben, Temperatur 0, ohne Denken, Zeiten der Engine. Heretic wurde dreimal frisch geladen, die beiden anderen je fünfmal. Einzelne Läufe, die aus der Reihe fielen, habe ich wiederholt und nicht in den Median genommen; in der Datei sind sie markiert. Die Aufgaben liefen mit Denken.

Daten: [`speed.json`](speed.json), alle Einzelläufe dieser drei Modelle, dazu Watt und Takt der Karte (ohne Antworttexte). Das Einlesen bei 4K steht nur dort, die Werte streuen bei Flash-Next für eine Angabe zu stark.
