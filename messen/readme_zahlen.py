#!/usr/bin/env python3
"""Zahlentabellen im README aus den Messdaten erzeugen, damit sie bei jedem Release ohne Handarbeit stimmen.

  python3 messen/readme_zahlen.py            schreibt die Blöcke in README.de.md und README.md
  python3 messen/readme_zahlen.py --pruefen  vergleicht nur; Exit 1, wenn ein Block nicht zu den Daten passt

Erzeugt werden nur Tabellen, kein Fließtext. Jeder Block steht zwischen <!-- zahlen:NAME --> und <!-- /zahlen:NAME -->:
  vergleich   strata-xtx gegen das unveränderte Release derselben Version
  blick       die Zeilen „Auf einen Blick“
  ziele       die sechs Ziele im Abschnitt „Worum es geht“ (seit 08.12.2026, wie der Überblick auf faf.net)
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
    rep = json.load(open(os.path.join(DATEN, D.WDH_DATEN, "task-set-repeats.json"), encoding="utf-8"))
    td = D.tiefe_daten(DATEN, D.TIEFE_XTX)
    tiefe = {m: {k: {"dec": med([r["decode_tps"] for r in v]), "pre": med([r["prompt_tps"] for r in v]),
                     "s": med([r["prompt_token"] / r["prompt_tps"] for r in v])} for k, v in td[f"{m}-xtx"].items()} for m in ("faber", "liber")}
    strom = {m: json.load(open(D.betriebsdatei(DATEN, f"strom-{m}.json"), encoding="utf-8"))["phasen"] for m in ("faber", "liber")}   # seit 0.2.35 die letzte leise Messung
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
    lang = sorted(lade(f"strom-{m}.json")["phasen"]["schreiben"]["tps"] for m in ("faber", "liber"))   # Tempo vom Bau im Betrieb, die Leistung unten bleibt die letzte leise Messung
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
        T(f"| Strom | {spanne(*wh, n=1, sep=' bis ')} Wh je 1.000 geschriebene Token; NAS und Dock ziehen beim Schreiben {spanne(*usv, sep=' bis ')} W, im Leerlauf {spanne(*leer)} W (leise Karte) |",
          f"| Power | {spanne(*wh, n=1, sep=' to ')} Wh per 1,000 tokens written; NAS and dock draw {spanne(*usv, sep=' to ')} W while writing, {spanne(*leer)} W idle (card on its quiet setting) |"),
        T("| Größtes Risiko | ein Dock-Abriss bei geladenem Modell startet das NAS neu (Kernel-Fehler, entschärft) |",
          "| Biggest risk | a dock dropout with a model loaded reboots the NAS (kernel bug, mitigated) |"),
    ])
    ziele = ziele_block(sp, T, w, rep)
    return {"vergleich": vergleich, "blick": blick, "ziele": ziele}


def ziele_block(sp, T, w, rep):
    """Die Ziele 1 bis 6 als Tabelle, dieselben Quellen wie web/bau.py (haus)."""
    xtx, rel = w["xtx"], w["rel"]
    wz = {m: lade(f"wartezeit{'-liber' if m == 'liber' else ''}.json")["faelle"] for m in ("liber", "faber")}
    wm = lambda m, fall: med([x["erste_anfrage_s"] for x in wz[m][fall]])
    gespr = statistics.median(x["erste_anfrage_s"] for m in wz for x in wz[m]["kurze_frage"])
    sp_ = lambda werte, n: z(min(werte), sp, n) if z(min(werte), sp, n) == z(max(werte), sp, n) else f"{z(min(werte), sp, n)}–{z(max(werte), sp, n)}"
    seite = sp_([wm(m, "eine_seite") for m in wz], 1)
    zehn = sp_([wm(m, "artikel_10_seiten") for m in wz], 0)
    nadel = {m: [x["found"] for f in ("needles-32k-128k", "needles-250k") for x in lade(f"{f}-{m}.json")] for m in ("faber", "liber")}
    n_gef, n_ges = min(sum(v) for v in nadel.values()), max(len(v) for v in nadel.values())
    q4 = json.load(open(os.path.join(DATEN, "2026-12-04-qwen4-35b-a3b", "speed-and-tasks.json"), encoding="utf-8"))
    runden = [q4[k]["ergebnis"] for k in ("deutsch_blind", "deutsch_blind_runde2", "deutsch_blind_runde3")]
    de_fn = sp_([r["flash-next-iq3xxs-cv"]["punkte_von_60"] for r in runden], 0)
    de_q4 = [v["punkte_von_60"] for r in runden for k, v in r.items() if k.startswith("qwen4")]
    if rep:
        P = [r["passed"] for v in rep["runs"].values() for r in v["runs"]]
        n_wdh = len(next(iter(rep["runs"].values()))["runs"])
        klug = T(f"**{min(P)}–{max(P)}** von 102 Aufgaben bestanden, in je {n_wdh} Läufen, beide Fassungen", f"**{min(P)}–{max(P)}** of 102 tasks passed, in {n_wdh} runs each, both versions")
    else:
        P = [v["passed"] for v in lade("task-set-summary.json")["runs"].values()]
        klug = T(f"**{min(P)}–{max(P)}** von 102 Aufgaben bestanden", f"**{min(P)}–{max(P)}** of 102 tasks passed")
    q = lambda k: xtx[k] / rel[k]
    pz = lambda k: f"+{round((q(k) - 1) * 100)} %"
    anker = (lambda de, en: en) if sp == "en" else (lambda de, en: de)
    zeilen = [T("| | Ziel | gemessen | kurz erklärt | ausführlich |", "| | Goal | measured | in short | in detail |"), "|---|---|---|---|---|",
        T(f"| 1 | **Klug** | {klug} | eigener Aufgabensatz aus Code, Logik, Fakten und Anweisungen | [Wie genau sind die Zahlen?](#wie-genau-sind-die-zahlen) |",
          f"| 1 | **Smart** | {klug} | my own task set of code, logic, facts and instructions | [How exact are the numbers?](#how-exact-are-the-numbers) |"),
        T(f"| 2 | **Schnell** | **{z(gespr, sp, 1)} s** bis zum ersten Wort, danach bis **{z(xtx['agent'], sp, 0)} Token/s** | eine Seite Text in {seite} s, zehn Seiten in {zehn} s | [Auf einen Blick](#auf-einen-blick), [Zwei Personen gleichzeitig](#zwei-personen-gleichzeitig) |",
          f"| 2 | **Fast** | **{z(gespr, sp, 1)} s** to the first word, then up to **{z(xtx['agent'], sp, 0)} tokens/s** | one page of text in {seite} s, ten pages in {zehn} s | [At a glance](#at-a-glance), [Two people at the same time](#two-people-at-the-same-time) |"),
        # 300 Buchseiten sind gemessen rund 211.000 Token (wartezeit-*.json, buch_300_seiten)
        T(f"| 3 | **Großer Kontext** | **256K** Token; die versteckte Zahl bis 250K {n_gef} von {n_ges} Mal gefunden | ein Buch mit über 300 Seiten passt auf einmal hinein | [Tempo über die Kontexttiefe](#tempo-über-die-kontexttiefe-1k-bis-248k) |",
          f"| 3 | **Large context** | **256K** tokens; the hidden number found {n_gef} of {n_ges} times up to 250K | a book of more than 300 pages fits in at once | [Throughput vs context depth](#throughput-vs-context-depth-1k-to-248k) |"),
        T(f"| 4 | **Gutes Deutsch** | **{de_fn}** von 60 Punkten, blind benotet | Qwen4 kam im selben Test nur auf {min(de_q4)} bis {max(de_q4)} und schied deshalb aus | [Sechs Alternativen](#sechs-alternativen-die-es-nicht-geworden-sind) |",
          f"| 4 | **Good German** | **{de_fn}** of 60 points, graded blind | Qwen4 reached only {min(de_q4)} to {max(de_q4)} in the same test and was ruled out for that reason | [Six alternatives](#six-alternatives-that-did-not-make-it) |"),
        # 15 heikle Aufgaben: docs/steuervektor.de.md, Tabelle „beantwortet / ausgewichen / abgelehnt“
        T("| 5 | **Unzensiert** | **15** von 15 heiklen Fragen beantwortet (das Original: 11, dazu 3-mal ausgewichen, 1 abgelehnt) | dieselben Gewichte ohne die eingebauten Ablehnungen; im Alltag läuft diese Fassung | [docs/steuervektor.de.md](docs/steuervektor.de.md) |",
          "| 5 | **Uncensored** | **15** of 15 sensitive questions answered (the original: 11, plus 3 evasions, 1 refusal) | the same weights without the built-in refusals; this is the version in daily use | [docs/steuervektor.md](docs/steuervektor.md) |"),
        T(f"| 6 | **Stetig geprüft und gemessen, mit unserem Bau verbessert** | **{len(D.VERSIONEN)}** Strata-Versionen, alle auf derselben Karte; strata-xtx liest kurze Texte {z(q('4K'), sp, 1)}-mal so schnell ein wie das Original, mittlere {pz('16K')}, lange {pz('32K')} | in Betrieb geht nur, was alle Prüfungen besteht | [Strata-Versionen auf dieser Karte](#strata-versionen-auf-dieser-karte), [strata-xtx gegen das Standard-Release](#strata-xtx-gegen-das-standard-release) |",
          f"| 6 | **Continuously tested and measured, improved by our own build** | **{len(D.VERSIONEN)}** Strata releases, all on the same card; strata-xtx reads short texts {z(q('4K'), sp, 1)} times as fast as the original, medium ones {pz('16K')}, long ones {pz('32K')} | only what passes every test goes into use | [Strata releases on this card](#strata-releases-on-this-card), [strata-xtx against the standard release](#strata-xtx-against-the-standard-release) |")]
    nb = json.load(open(D.betriebsdatei(DATEN, "nebenlast.json"), encoding="utf-8"))
    dl_mit, dl_ohne = nb["download"]["waehrend_schreiben"]["mb_s"], nb["download"]["ohne_modell"]["mb_s"]
    echt = int(min(nb["transkodieren"]["waehrend_schreiben_bilder_s"]) // 30)        # der Clip hat 30 Bilder/s
    gleich = abs(dl_mit / dl_ohne - 1) < 0.01                                        # unter 1 %: „unverändert“ statt zweier fast gleicher Zahlen
    tempo = (T(f"unverändert mit rund {z(dl_ohne, sp, 0)} MB/s vom NAS", f"off the NAS at about {z(dl_ohne, sp, 0)} MB/s, the same as without it") if gleich
             else T(f"mit {z(dl_mit, sp, 0)} statt {z(dl_ohne, sp, 0)} MB/s vom NAS", f"off the NAS at {z(dl_mit, sp, 0)} instead of {z(dl_ohne, sp, 0)} MB/s"))
    zeilen += ["", T(f"**Das NAS bleibt ein NAS:** Während das Modell schreibt, kommen Dateien {tempo}, und ein 4K-Video wird nebenbei mit mindestens {echt}-facher Echtzeit umgewandelt ([NAS-Betrieb, während das Modell schreibt](#nas-betrieb-während-das-modell-schreibt)).",
                     f"**The NAS stays a NAS:** while the model writes, files come {tempo}, and a 4K video is converted alongside at least {echt} times faster than real time ([The NAS at work while the model writes](#the-nas-at-work-while-the-model-writes)).")]
    return "\n".join(zeilen)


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
