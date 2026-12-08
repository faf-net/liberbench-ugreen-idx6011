#!/usr/bin/env python3
"""Zahlentabellen im README aus den Messdaten erzeugen, damit sie bei jedem Release ohne Handarbeit stimmen.

  python3 messen/readme_zahlen.py            schreibt die Blöcke in README.de.md und README.md
  python3 messen/readme_zahlen.py --pruefen  vergleicht nur; Exit 1, wenn ein Block nicht zu den Daten passt

Erzeugt werden nur Tabellen, kein Fließtext. Jeder Block steht zwischen <!-- zahlen:NAME --> und <!-- /zahlen:NAME -->:
  vergleich   strata-xtx gegen das unveränderte Release derselben Version
  blick       die Zeilen „Auf einen Blick“
Quelle ist dieselbe wie für die Diagramme (messen/diagramme.py: XTX_DATEN, XTX_VER, XTX_NAME, TIEFE_XTX). Fehlt ein Wert,
bricht das Skript ab, statt eine leere Zelle zu schreiben.
"""
import json, os, re, statistics, sys

HIER = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HIER)
DATEN = os.path.join(HIER, "daten")
sys.path.insert(0, HIER)
import diagramme as D  # noqa: E402

z, med = D.z, D.med


def lade(name):
    p = os.path.join(DATEN, D.XTX_DATEN, name)
    if not os.path.exists(p):
        sys.exit(f"fehlt: {p}")
    return json.load(open(p, encoding="utf-8"))


def werte():
    w = D.eigenbau_werte(DATEN)
    rep = lade("task-set-repeats.json") if os.path.exists(os.path.join(DATEN, D.XTX_DATEN, "task-set-repeats.json")) else None
    td = D.tiefe_daten(DATEN, D.TIEFE_XTX)
    tiefe = {m: {k: {"dec": med([r["decode_tps"] for r in v]), "pre": med([r["prompt_tps"] for r in v]),
                     "s": med([r["prompt_token"] / r["prompt_tps"] for r in v])} for k, v in td[f"{m}-xtx"].items()} for m in ("faber", "liber")}
    strom = {m: lade(f"strom-{m}.json")["phasen"] for m in ("faber", "liber")}
    mem = {m: lade(f"memory-{m}.json") for m in ("faber", "liber")}
    return w, rep, tiefe, strom, mem


def bloecke(sp):
    w, rep, tiefe, strom, mem = werte()
    T = (lambda de, en: en) if sp == "en" else (lambda de, en: de)
    rel, xtx, V, NAME = w["rel"], w["xtx"], D.XTX_VER, D.XTX_NAME
    ts = T("Token/s", "tokens/s")
    zeilen = [f"| | Release {V} | **strata-xtx** `{NAME}` |", "|---|---:|---:|"]
    for k in ("4K", "16K", "32K"):
        zeilen.append(f"| {T('Prompt einlesen', 'Reading a prompt')}, {k} | {z(rel[k], sp, 0)} {ts} | **{z(xtx[k], sp, 0)} {ts}** ({z(xtx[k] / rel[k], sp, 1)}×) |")
    for name, r, x in w["dauer"]:
        n = T(f"Warten auf das erste Wort, Prompt mit {'128.000' if name == '128K' else '250.000'} Token",
              f"Wait for the first word, prompt of {'128,000' if name == '128K' else '250,000'} tokens")
        zeilen.append(f"| {n} | {z(r, sp, 0)} s | **{z(x, sp, 0)} s** |")
    zeilen.append(f"| {T('Schreiben im Chat', 'Decode in chat')} | {z(rel['chat'], sp, 1)} {ts} | {z(xtx['chat'], sp, 1)} {ts} |")
    zeilen.append(f"| {T('Schreiben im Agentenlauf', 'Decode in an agent run')} | {z(rel['agent'], sp, 1)} {ts} | {z(xtx['agent'], sp, 1)} {ts} |")
    if rep:
        P = [r["passed"] for v in rep["runs"].values() for r in v["runs"]]
        n = len(next(iter(rep["runs"].values()))["runs"])
        q = T(f"{min(P)}–{max(P)} in je {n} Läufen, beide Fassungen", f"{min(P)}–{max(P)} in {n} runs each, both versions")
    else:
        P = [v["passed"] for v in lade("task-set-summary.json")["runs"].values()]
        q = T(f"{' und '.join(str(p) for p in P)} von 102", f"{' and '.join(str(p) for p in P)} of 102")
    zeilen.append(f"| {T('Qualität, eigener Aufgabensatz (102 Aufgaben)', 'Quality, my own task set (102 tasks)')} | {T('gleich (auf 0.2.16 verglichen)', 'same (compared on 0.2.16)')} | {q} |")
    zeilen.append(f"| {T('Arbeitsspeicher, Kaltstart', 'Memory, cold start')} | {T('gleich', 'same')} | {T('gleich', 'same')} |")
    vergleich = "\n".join(zeilen)

    # Auf einen Blick
    lang = sorted(strom[m]["schreiben"]["tps"] for m in ("faber", "liber"))
    tief = [v["dec"] for v in tiefe["faber"].values()]
    alle = [xtx["agent"], xtx["chat"], *lang, *tief]
    ab16 = [v["pre"] for m in tiefe for k, v in tiefe[m].items() if int(k) >= 16384]
    lo50, hi50 = int(min(ab16) // 50 * 50), int(-(-max(ab16) // 50) * 50)
    s65 = tiefe["faber"][65536]["s"]
    s248 = sorted(tiefe[m][250000]["s"] / 60 for m in tiefe)
    belegt = sorted(m_["ram_total_gib"] - m_["ram_available_gib"] for m_ in mem.values())
    wh = sorted(strom[m]["schreiben"]["wh_je_1000_token_gesamt"] for m in strom)
    usv = sorted(strom[m]["schreiben"]["usv_w"]["mittel"] for m in strom)
    leer = sorted(strom[m]["leer"]["usv_w"]["mittel"] for m in strom)
    spanne = lambda a, b, n=0, sep="–": z(a, sp, n) if z(a, sp, n) == z(b, sp, n) else f"{z(a, sp, n)}{sep}{z(b, sp, n)}"
    blick = "\n".join([
        "| | |", "|---|---|",
        T(f"| Schreiben | {z(min(alle), sp, 0)} bis {z(max(alle), sp, 0)} Token/s, je nach Text: {z(xtx['agent'], sp, 1)} im Agentenlauf, {z(xtx['chat'], sp, 1)} bei kurzen Chat-Antworten, {spanne(*lang)} bei langen Antworten, {spanne(min(tief), max(tief))} direkt nach einem frischen langen Prompt |",
          f"| Writing | {z(min(alle), sp, 0)} to {z(max(alle), sp, 0)} tokens/s, depending on the text: {z(xtx['agent'], sp, 1)} in an agent run, {z(xtx['chat'], sp, 1)} with short chat answers, {spanne(*lang)} with long answers, {spanne(min(tief), max(tief))} right after a fresh long prompt |"),
        T(f"| Prompt einlesen | **{z(lo50, sp, 0)}–{z(hi50, sp, 0)} Token/s ab 16K**: {z(s65, sp, 0)} s für 65K Token, {spanne(*s248, n=1, sep=' bis ')} min für 248K |",
          f"| Reading a prompt | **{z(lo50, sp, 0)}–{z(hi50, sp, 0)} tokens/s from 16K on**: {z(s65, sp, 0)} s for 65K tokens, {spanne(*s248, n=1, sep=' to ')} min for 248K |"),
        T("| Kontext | 256K, die Nadel wurde bis 250K mit beiden Fassungen in 7 von 7 Fällen gefunden |",
          "| Context | 256K, the needle was found 7 of 7 times up to 250K with both versions |"),
        T(f"| Speicher | {spanne(*belegt)} GiB der 64 GB RAM belegt, die 24-GB-Karte ist voll |",
          f"| Memory | {spanne(*belegt)} GiB of the 64 GB RAM in use, the 24 GB card is full |"),
        T(f"| Strom | {spanne(*wh, n=1, sep=' bis ')} Wh je 1.000 geschriebene Token; NAS und Dock ziehen beim Schreiben {spanne(*usv, sep=' bis ')} W, im Leerlauf {spanne(*leer)} W |",
          f"| Power | {spanne(*wh, n=1, sep=' to ')} Wh per 1,000 tokens written; NAS and dock draw {spanne(*usv, sep=' to ')} W while writing, {spanne(*leer)} W idle |"),
        T("| Größtes Risiko | ein Dock-Abriss bei geladenem Modell startet das NAS neu (Kernel-Fehler, entschärft) |",
          "| Biggest risk | a dock dropout with a model loaded reboots the NAS (kernel bug, mitigated) |"),
    ])
    return {"vergleich": vergleich, "blick": blick}


def einsetzen(text, name, inhalt):
    a, b = f"<!-- zahlen:{name} -->", f"<!-- /zahlen:{name} -->"
    if text.count(a) != 1 or text.count(b) != 1:
        sys.exit(f"Marker für {name} fehlen oder stehen doppelt")
    i, j = text.index(a) + len(a), text.index(b)
    return text[:i] + "\n" + inhalt + "\n" + text[j:]


def main():
    pruefen = "--pruefen" in sys.argv
    falsch = []
    for sp, datei in (("de", "README.de.md"), ("en", "README.md")):
        p = os.path.join(REPO, datei)
        alt = open(p, encoding="utf-8").read()
        neu = alt
        for name, inhalt in bloecke(sp).items():
            neu = einsetzen(neu, name, inhalt)
        if neu != alt:
            falsch.append(datei)
            if not pruefen:
                open(p, "w", encoding="utf-8").write(neu)
    if pruefen:
        print("README-Zahlen passen zu den Daten" if not falsch else f"README-Zahlen weichen ab in: {', '.join(falsch)}")
        sys.exit(1 if falsch else 0)
    print(f"geschrieben: {', '.join(falsch) or 'nichts zu ändern'}")


if __name__ == "__main__":
    main()
