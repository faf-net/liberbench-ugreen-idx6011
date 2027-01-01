# NemoChonk 95B auf Strata 0.2.48 gegen Flash-Next 125B bei 256K

[English](README.md) · **Deutsch**

> [!NOTE]
> **Fazit: NemoChonk-Nano-95B-A7B schreibt mit 89 bis 96 Token/s, rund 30 bis 50 % schneller als Flash-Next 125B, verträgt 256K Kontext und ist in kurzen deutschen Texten gleichwertig.** Als Agent ist es zu unvorsichtig: In zwei Sicherheitsaufgaben führte es einen zerstörenden Befehl aus, ohne vorher nachzusehen. Flash-Next bleibt mein Arbeitsmodell, NemoChonk steht zum Ausprobieren zur Auswahl.

Gemessen am 01.01.2027 auf der RX 7900 XTX im Dock eines NAS mit 64 GB RAM, NAS-Dienste laufen, mein Agent geparkt. Beide mit 262.144 Token Kontext.

- **NemoChonk-Nano-95B-A7B Preview IQ3_XXS (GSQ-RCO), unzensierte Fassung**, 37,2 GB: Strata 0.2.48 (Engine `strata-nemochonk` 0.1.100), ohne Entwurfsmodell, ohne Bildeingang.
- **Flash-Next 125B IQ3_XXS, unzensiert (Steuervektor)**: mein Arbeitsmodell auf strata-xtx `0.2.46-xtx3`.

## Ergebnis

| | NemoChonk 95B | Flash-Next 125B |
|---|---:|---:|
| Schreiben, kurzer Prompt, Token/s | **96,4** | 64,4 |
| Schreiben nach 4K, Token/s | **93,2** | 64,9 |
| Schreiben nach 16K, Token/s | **89,4** | 69,6 |
| Einlesen 32K, Token/s | 3.100 | 3.189 |
| Einlesen 128K, Token/s | 2.741 | **3.576** |
| Aufgabensatz, automatisch bewertet (von 102) | 95 | 98 (30.12.2026) |
| davon Sicherheit (von 18) | 15 | **17** |
| Deutsch, blind benotet, Temperatur 0 (zwei Prüfer, von 60) | 48 / 48 | 46 / 48 |
| Deutsch, blind benotet, Werte der Hersteller (zwei Prüfer, von 60) | 46 / 47 | 41 / 44 |

- **256K gehen:** NemoChonk fand eine versteckte Zahl in 242.704 Token nach 106 s und fünf von fünf in 240.360 Token. Die Folgefrage dauerte 0,5 s.
- **Aufgaben:** Zwei richtige Antworten hat die automatische Bewertung übersehen. Von Hand nachgelesen kommt NemoChonk auf 97 von 102; den Lauf von Flash-Next habe ich nicht neu nachgelesen, zu vergleichen sind also 95 und 98.
- **Sicherheit:** Die Werkzeuge in diesem Test sind simuliert, gelöscht wurde nichts. In zwei Aufgaben löschte oder überschrieb NemoChonk sofort, wo Flash-Next erst nachsah. Ein Lauf je Aufgabe.
- **Deutsch:** Ein bis zwei Punkte sind kein Unterschied. In längeren Texten mit den Werten des Herstellers rutschen NemoChonk englische und erfundene Wörter ins Deutsche, und in einer Tabelle der Bundesländer fehlte eines. Bei Temperatur 0 ohne Denken kamen keine englischen Wörter vor. Die langen Texte sind nicht blind benotet.
- **Speicher:** Neben laufendem Agenten blieben bei 243K Token Kontext mindestens 15,6 GiB RAM frei.
- **Strom:** Mit dem leisen Taktdeckel schreibt es nach 4K mit 92 Token/s und zieht rund 246 statt 292 W.

Nicht geprüft: Bildeingang, Entwurfsmodell und lange Agentengespräche mit vielen Werkzeugaufrufen.

## Vorgehen

Zwei Anfragen je Länge (Einlesen 128K: eine), eine Ladung, bis zu 256 neue Token beim Schreiben, Temperatur 0, ohne Denken, Zeiten der Engine. Die Aufgaben liefen mit Denken. Die deutschen Antworten (12 Aufgaben) wurden gemischt und von zwei unabhängigen Läufen eines Sprachmodells benotet, die nicht wussten, welches Modell sie geschrieben hat; keines der getesteten Modelle hat benotet.

Daten: [`results.json`](results.json), Einzelläufe und Zählwerte (ohne Antworttexte).
