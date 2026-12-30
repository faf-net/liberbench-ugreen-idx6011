#!/usr/bin/env python3
"""Baut die Webseite faf.net/lokale-ki (Deutsch) und faf.net/local-ai (Englisch) aus diesem Repo: eine Seite je Sprache, statisch, ohne Fremdserver. JavaScript braucht nur der Umschalter Hell/Dunkel; ohne Skript folgt die Seite dem Gerät.

Die Diagramme kommen aus messen/diagramme.py (dieselben Funktionen wie für die PNG im README), eingebettet als SVG
und über CSS-Variablen an das helle oder dunkle Thema gebunden. Kennzahlen und Tabellen der Messung vom 15.11.2026
kommen aus messen/daten/, der Verdrahtungsplan aus dem README. Der Fließtext steht hier im Skript.

  python web/bau.py            schreibt web/dist/lokale-ki/ (Deutsch) und web/dist/local-ai/ (Englisch), je mit index.html, idx.css, fonts/, bilder/
  python web/bau.py --nach ~/Workbench/faf.net    dazu in den Baum der Website kopieren und dort das Datum in sitemap.xml setzen

Farben: web/workbench-farben.json (aus dem Design System Workbench). Schriften: web/fonts/ (OFL, selbst ausgeliefert).
"""
import math
import hashlib, html, json, os, re, shutil, statistics, subprocess, sys, time

HIER = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HIER)
DATEN = os.path.join(REPO, "messen", "daten")
sys.path.insert(0, os.path.join(REPO, "messen"))
import diagramme as D  # noqa: E402

GH = "https://github.com/faf-net/liberbench-ugreen-idx6011"
ORDNER = {"de": "lokale-ki", "en": "local-ai"}
ERSCHIENEN = "2026-11-15"   # Tag, an dem beide Seiten zum ersten Mal auf faf.net standen (für die strukturierten Daten)
FARBEN = json.load(open(os.path.join(HIER, "workbench-farben.json"), encoding="utf-8"))["farben"]
HEX2TOK = {}
for name, w in FARBEN.items():
    HEX2TOK.setdefault(w["light"].lower(), name)
HEX2TOK["#e4ded3"] = "rille"
L = lambda *p: json.load(open(os.path.join(DATEN, *p), encoding="utf-8"))
e = html.escape


def z(x, sp, nk=None):
    return D.z(x, sp, nk)


def themen(svg):
    """Feste helle Farbwerte der Diagramme durch CSS-Variablen ersetzen, damit sie dem Thema der Seite folgen."""
    def ers(m):
        tag, stile = m.group(0), []
        for a in ("fill", "stroke"):
            mm = re.search(rf' {a}="(#[0-9a-fA-F]{{6}})"', tag)
            if mm and mm.group(1).lower() in HEX2TOK:
                tag = tag.replace(mm.group(0), "")
                stile.append(f"{a}:var(--{HEX2TOK[mm.group(1).lower()]})")
        if not stile:
            return tag
        ende = "/>" if tag.endswith("/>") else ">"
        return tag[:-len(ende)] + f' style="{";".join(stile)}"' + ende
    return re.sub(r"<(?:text|rect|line|circle|polyline|path)\b[^>]*>", ers, svg)


def bild(funktion, sp):
    name, titel, desc, s, h = funktion(DATEN, sp)
    slug = f"{name}-{sp}".replace(".", "-")
    svg = (f'<svg viewBox="0 0 {D.W} {h}" xmlns="http://www.w3.org/2000/svg" role="img" aria-labelledby="{slug}-title {slug}-desc">'
           f'<title id="{slug}-title">{e(titel)}</title><desc id="{slug}-desc">{e(desc)}</desc>' + "".join(s.e) + "</svg>")
    return f'<figure class="bild"><div class="rollen">{themen(svg)}</div></figure>'


def stempel(datei):
    """Kurzer Inhaltsstempel für die Adresse einer Datei: Der Browser behält Bilder einen Monat, eine geänderte Datei bekommt so eine neue Adresse."""
    return hashlib.sha256(open(os.path.join(HIER, datei), "rb").read()).hexdigest()[:8]


def grafik(name, alt, basis="", mehr=""):
    """Textgrafik des Kopfs: WebP (verlustfrei, rund 30 % kleiner) mit PNG als Rückfall; beide schreibt web/szene.py."""
    satz = lambda end: ", ".join(f'{basis}bilder/{name}{d}.{end}?v={stempel(f"bilder/{name}{d}.{end}")} {x}' for d, x in (("", "1x"), ("@2x", "2x")))
    return (f'<picture><source type="image/webp" srcset="{satz("webp")}"><img src="{basis}bilder/{name}.png?v={stempel(f"bilder/{name}.png")}" srcset="{satz("png")}" '
            f'width="1032" height="336"{mehr} alt="{alt}"></picture>')


def aufbau_schmal(svg, sp):
    """Das Aufbau-Schaubild für schmale Bildschirme: dieselben Bausteine untereinander, in lesbarer Schrift (22.12.2026).
    Die Werte der Karte kommen aus dem Schaubild (messen/diagramme.py, aufbau), damit beide Fassungen gleich bleiben."""
    T = (lambda de, en_: en_) if sp == "en" else (lambda de, en_: de)
    wert = lambda muster: re.search(rf">({muster})<", svg).group(1)
    sprache, bilder = wert("Strata · [^<]*"), wert(T("[^<]* s je Bild", "[^<]* s per image"))
    hin, beide = '<span aria-hidden="true">⇢</span> ', '<span aria-hidden="true">⇠⇢</span> '
    def k(marke, name, sub, raus=(), kl=""):
        return (f'<div class="as-k{kl}"><span class="as-m">{marke}</span><b>{name}</b><span class="as-s">{sub}</span>'
                + "".join(f'<span class="as-r">{p}{t}</span>' for p, t in raus) + "</div>")
    pfeil = lambda t: f'<p class="as-p"><span aria-hidden="true">↓</span> {t}</p>'
    vpn = T("über ein VPN", "through a VPN")
    return (f'<div class="as">{k(T("Geräte", "Devices"), T("Laptop, Handy", "Laptop, phone"), T("zu Hause, unterwegs", "home or away"))}'
            f'{pfeil(T("sprechen mit", "talk to"))}<div class="as-z"><span class="as-zn">{T("im Heimnetz", "in the home network")}</span>'
            + k("Chat", "Open WebUI", T("sucht über SearXNG, die eigene Metasuche", "searches through SearXNG, its own metasearch"), [(hin, T("Suchmaschinen, ", "search engines, ") + vpn)])
            + k(T("Programmieren", "Coding"), "OpenCode 2", T("Browser, Terminal", "browser, terminal"))
            + k("Agent", "Hermes Agent", T("mit Crawl4AI (Webleser), Hindsight (Gedächtnis), n8n (Abläufe) und Proton Bridge (Post, nur lesen)", "with Crawl4AI (web reader), Hindsight (memory), n8n (workflows) and Proton Bridge (mail, read only)"),
                [(beide, T("Hermes App auf Rechner und Handy, über den eigenen Zugangsserver", "Hermes app on computer and phone, through the own access server")), (beide, T("Messenger-Dienst, z. B. Signal", "messenger service, e.g. Signal")), (hin, T("Suchdienst, z. B. Exa, mit Konto", "search service, e.g. Exa, with an account")), (hin, T("Webseiten, ", "web pages, ") + vpn),
                 (hin, T("eigenes Postfach, mit PGP", "its own mailbox, with PGP")), (beide, T("Proton Mail, verschlüsselt gespeichert", "Proton Mail, stored encrypted"))])
            + k(T("Dokumente", "Documents"), "Paperless-ngx", T("PDF-Archiv", "PDF archive"))
            + pfeil(T("alle fragen", "all of them ask")) + k(T("Weiche", "Switch"), "llama-swap", T("eine Adresse, ein Modell", "one address, one model")) + pfeil(T("lädt eines von beiden", "loads one of the two"))
            + f'<div class="as-z as-karte"><span class="as-zn">{T("RX 7900 XTX im Dock", "RX 7900 XTX in the dock")}</span>' + k(T("Sprache", "Language"), "Flash-Next 125B", sprache, kl=" as-f") + k(T("Bilder", "Images"), "ComfyUI", bilder) + "</div></div>"
            f'<p class="as-l"><span class="as-r">{hin}{T("verlässt das Haus", "leaves the house")}</span> {T("alles andere bleibt im Heimnetz", "everything else stays in the home network")}</p></div>')


def tabelle(kopf, zeilen, klasse="", text=()):
    """text: Spalten (ab 0), die Fließtext tragen; sie stehen linksbündig und umbrechen, alle übrigen ab der zweiten sind Zahlen."""
    th = "".join(f'<th scope="col"{" class=links" if i in text else ""}>{e(k)}</th>' for i, k in enumerate(kopf))
    tr = "".join("<tr>" + "".join(f'<td{" class=zahl" if i and i not in text else ""}>{c}</td>' for i, c in enumerate(zl)) + "</tr>" for zl in zeilen)
    return f'<div class="rollen"><table class="{klasse}"><thead><tr>{th}</tr></thead><tbody>{tr}</tbody></table></div>'


def terminal_strom(strom, sp):
    """Die Strommessung als Konsolenblock, mit Balken aus Blockzeichen. Zusammenfassung der JSON-Datei, kein Mitschnitt."""
    en = sp == "en"
    namen = {"leer": ("Leerlauf", "idle"), "geladen": ("geladen", "loaded"), "schreiben": ("Schreiben", "writing"), "lesen": ("Einlesen", "reading")}
    kopf = f'{"PHASE":<11}{("TOTAL" if en else "GESAMT"):>7}  {("CARD" if en else "KARTE"):>7}   {"0 W":<24}600 W   {"SPEED" if en else "TEMPO"}'
    zeilen = ['<span class="g">$ python3 messen/betrieb.py strom</span>', f'<span class="g">{kopf}</span>']
    for ph in ("leer", "geladen", "schreiben", "lesen"):
        w, k = strom[ph]["usv_w"]["mittel"], strom[ph]["karte_w"]["mittel"]
        n, nk = round(w / 600 * 28), round(k / 600 * 28)
        balken = f'<span class="a">{"█" * nk}</span><span class="s">{"█" * (n - nk)}</span><span class="r">{"░" * (28 - n)}</span>'
        tps = strom[ph].get("tps")
        tempo = ((f"about {z(tps, sp, 0)} tokens/s" if en else f"rund {z(tps, sp, 0)} Token/s") if ph == "schreiben" else f'{z(tps, sp, 0)} {"tokens/s" if en else "Token/s"}') if tps else ""   # Schreiben als runde Zahl (Frank, 19.11.2026); gemessen sind hier 68,3
        zeilen.append(f'{namen[ph][1 if en else 0]:<11}{z(w, sp, 0) + " W":>7}  {z(k, sp, 0) + " W":>7}   {balken}   {tempo}')
    s = strom["schreiben"]
    zeilen.append(f'<b>→ {z(s["wh_je_1000_token_gesamt"], sp)} Wh {"per 1,000 written tokens" if en else "je 1.000 geschriebene Token"}</b> '
                  f'<span class="g">({z(s["wh_je_1000_token_ueber_leerlauf"], sp)} Wh {"above idle" if en else "über Leerlauf"})</span>')
    legende = ('<span class="a">█</span> card alone  <span class="s">█</span> NAS and dock without the card' if en else '<span class="a">█</span> Karte allein  <span class="s">█</span> NAS und Dock ohne die Karte')
    schild = "NAS AND DOCK · MEASURED AT THE UPS" if en else "NAS UND DOCK · AN DER USV GEMESSEN"
    return fenster(schild, None, "\n".join(zeilen) + f'\n<span class="g">{legende}</span>')


def trenner(name, ziel=None, von=7):
    """Kapiteltrenner als Kommentarzeile über die volle Breite (Frank, 13.12.2026, Variante B): # ── ZIEL 3 · KONTEXT ──── 3/7"""
    kopf = (f'<b>{ziel}</b> · {name}' if ziel else f'<b>{name}</b>')
    zahl = f'<span class="tr-zahl">{ziel.split()[-1]}/{von}</span>' if ziel else ""
    return f'<div class="ktr" aria-hidden="true"><span class="tr-kopf"># ── {kopf}</span><span class="tr-linie"></span>{zahl}</div>'


def fenster(titel, befehl, inhalt, pre=True, kl="plan konsole-block"):
    """Terminalfenster wie ~/liberbench im Startblock (Frank, 13.12.2026): Titelleiste mit Bezeichnung, Prompt mit cat, Inhalt, Cursor."""
    kern = f'<pre class="{kl}">{inhalt}</pre>' if pre else inhalt
    return (f'<div class="term term-block" role="group" aria-label="{titel}"><div class="term-leiste" aria-hidden="true"><i></i><i></i><i></i><span>~/liberbench</span><span class="term-titel">{titel}</span></div>'
            f'<div class="term-inhalt">' + (f'<p class="term-cmd" aria-hidden="true"><span class="term-prompt">$</span> cat {befehl}</p>' if befehl else "") + f'{kern}'
            f'<p class="term-cmd" aria-hidden="true"><span class="term-prompt">$</span> <span class="term-cursor">▌</span></p></div></div>')


def kalender(dock, sp):
    """Störungskalender: ein Zeichen je Tag, eine Zeile je Woche."""
    import datetime as dt
    en = sp == "en"
    tage = {}
    for v in dock["vorfaelle"]:
        d = v["beginn"][:10]
        art = "x" if v["link_down"] else ("t" if v["ursache"] == "selbst-ausgeloest" else "s")
        alt = tage.get(d)
        tage[d] = "x" if "x" in (art, alt) else ("s" if "s" in (art, alt) else "t")
    a, ende = dt.date.fromisoformat(dock["zeitraum"][0]), dt.date.fromisoformat(dock["zeitraum"][1])
    montag = a - dt.timedelta(days=a.weekday())
    zeichen = {"s": '<span class="s">▪</span>', "t": '<span class="g">▫</span>', "x": '<span class="x">✗</span>', None: '<span class="r">·</span>'}
    kopf = "        Mo Tu We Th Fr Sa Su" if en else "        Mo Di Mi Do Fr Sa So"
    zeilen = [f'<span class="g">{kopf}</span>']
    while montag <= ende:
        zellen = []
        for i in range(7):
            d = montag + dt.timedelta(days=i)
            zellen.append("  " if d < a or d > ende else zeichen[tage.get(d.isoformat())] + " ")
        zeilen.append(f'<span class="g">{montag.strftime("%d %b" if en else "%d.%m."):<8}</span>' + " ".join(zellen))
        montag += dt.timedelta(days=7)
    leg = ('<span class="r">·</span> quiet   <span class="s">▪</span> disturbance, card stays on the bus   <span class="g">▫</span> caused by me   <span class="x">✗</span> card dropped off the bus' if en else
           '<span class="r">·</span> ruhig   <span class="s">▪</span> Störung, Karte bleibt am Bus   <span class="g">▫</span> von mir ausgelöst   <span class="x">✗</span> Karte vom Bus gefallen')
    schild = "DISTURBANCES AT THE DOCK PORT · 9 SEP TO 15 NOV 2026" if en else "STÖRUNGEN AM DOCK-ANSCHLUSS · 09.09. BIS 15.11.2026"
    return f'<div class="rahmen"><span class="schild">{schild}</span><pre class="plan konsole-block">' + "\n".join(zeilen) + f'\n\n<span class="g">{leg}</span></pre></div>'


def regeln(sp):
    """Die vier Regeln wörtlich aus docs/agent(.de).md: der erste Codeblock dort."""
    return open(os.path.join(REPO, "docs", "agent.md" if sp == "en" else "agent.de.md"), encoding="utf-8").read().split("```")[1].strip("\n")


def verdrahtung(sp):
    t = open(os.path.join(REPO, "README.md" if sp == "en" else "README.de.md"), encoding="utf-8").read()
    block = t.split("```")[1].strip("\n")
    zeilen = block.split("\n")
    zeilen[-1] = f'<b>{e(zeilen[-1])}</b>'
    return "\n".join(zeilen[:-1] and [e(x) for x in zeilen[:-1]] + [zeilen[-1]])


def stand():
    try:
        h = subprocess.run(["git", "-C", REPO, "rev-parse", "--short", "HEAD"], capture_output=True, text=True).stdout.strip()
    except Exception:
        h = ""
    return h


def seite(sp):
    en = sp == "en"
    T = (lambda de, en_: en_ if en else de)
    sb_zeilen = [(T("modell", "model"), T("„Qwen3.8-Flash-Next“, 125 Milliarden Parameter, prinzipiell jederzeit austauschbar", "“Qwen3.8-Flash-Next”, 125 billion parameters, can in principle be swapped at any time")),
                 ("system", T("„UGREEN iDX6011 Pro“ NAS", "“UGREEN iDX6011 Pro” NAS")),
                 (T("grafikkarte", "graphics card"), T("„Radeon RX 7900 XTX“ im externen Dock", "“Radeon RX 7900 XTX” in an external dock"))]
    ziele = [
        (T("Wie Cloud-Modelle", "Like cloud models"), [
            ("klug", T("Klug", "Smart"), T("Für die gestellten Aufgaben liefert es die gleiche Qualität wie Cloud-Modelle.", "For the tasks it is given, it delivers the same quality as cloud models.")),
            ("tempo", T("Schnell", "Fast"), T("Es antwortet so schnell, dass es sich wie bei einem Cloud-Modell anfühlt.", "It answers so fast that it feels like a cloud model.")),
            ("kontext", T("Großer Kontext", "Large context"), T("Mindestens 256.000 Token auf einmal, damit auch lange Dokumente und Unterhaltungen wie bei Cloud-Modellen vollständig hineinpassen.", "At least 256,000 tokens at once, so that long documents and conversations fit in completely, as with cloud models.")),
            ("deutsch", T("Gutes Deutsch", "Good German"), T("Es antwortet in sehr gutem Deutsch, blind benotet gegen andere lokale Modelle.", "It answers in very good German, graded blind against other local models."))]),
        (T("Zusätzlich", "In addition"), [
            ("vektor", T("Unzensiert", "Uncensored"), T("Kein Anbieter schreibt vor und zensiert, welche Antworten erlaubt sind und welche nicht.", "No provider dictates and censors which answers are allowed and which are not.")),
            ("versionen", T("Selbst gemessen", "Measured myself"), T("Jede Version der Software messe ich hinsichtlich Leistung, Qualität und Zeit selbst und beschleunige sie mit einem eigenen Bau; Skripte und Rohdaten liegen auf", "I measure every version of the software myself for performance, quality and time and speed it up with my own build; scripts and raw data are on") + f' <a href="{GH + ("#readme" if en else "/blob/main/README.de.md")}">GitHub</a>.'),
            ("alltag", T("Verschlüsselt", "Encrypted"), T("Jede Kommunikation erfolgt verschlüsselt, sowohl E-Mails, Messaging als auch Anfragen an Suchmaschinen oder das Abrufen von Internetseiten.", "All communication is encrypted: e-mail, messaging, search engine queries and fetching web pages."))])]
    nr, ziele_html = 0, ""
    for kopf, eintraege in ziele:
        # Gruppenkopf als Linie mit Bereich rechts (Frank, 15.12.2026: auf einen Blick verständlich)
        ziele_html += (f'<p class="term-kommentar term-kopf term-gruppe"><span># {kopf.lower()}</span><span class="tg-linie" aria-hidden="true"></span>'
                       f'<span class="tg-zahl">{nr + 1}–{nr + len(eintraege)}</span></p><ol class="term-ziele" start="{nr + 1}">')
        for anker_, titel, text in eintraege:
            nr += 1
            ziele_html += (f'<li><a class="tz-nr" href="#{anker_}" aria-label="{T("Ziel", "Goal")} {nr}">[{nr}]</a>'
                           f'<a class="tz-titel" href="#{anker_}">{titel.lower()}</a><span class="tz-text">{text}</span></li>')
        ziele_html += '</ol>'
    steckbrief = ('  <div class="term" role="group" aria-label="' + T("Steckbrief", "Fact sheet") + '"><div class="term-leiste" aria-hidden="true"><i></i><i></i><i></i><span>~/liberbench</span></div><div class="term-inhalt">'
                  '<p class="term-cmd term-kopf" aria-hidden="true"><span class="term-prompt">$</span> cat ' + T("steckbrief", "factsheet") + '.txt</p><dl>'
                  + "".join(f'<dt>{k}</dt><dd>{v}</dd>' for k, v in sb_zeilen)
                  + '</dl><p class="term-cmd term-kopf" aria-hidden="true"><span class="term-prompt">$</span> cat ' + T("ziele", "goals") + '.txt</p>' + ziele_html
                  + '<p class="term-cmd" aria-hidden="true"><span class="term-prompt">$</span> <span class="term-cursor">▌</span></p></div></div>')
    LB = lambda n: json.load(open(D.betriebsdatei(DATEN, n), encoding="utf-8"))   # Nachmessung auf dem Eigenbau, wo es sie gibt
    strom = LB("strom-faber.json")["phasen"]
    liber_tps = LB("strom-liber.json")["phasen"]["schreiben"]["tps"]   # die unzensierte Fassung im täglichen Einsatz
    kalt = [k["erste_antwort_s"] for k in LB("kaltstart-faber.json")["laeufe"]]
    werk = {s["stufe"]: s for s in L("2026-11-15-betrieb", "werksmodell.json")["stufen"]}
    neben = LB("nebenlast.json")
    dock = L("dock-2026-11-15", "vorfaelle.json")
    gpu = max(L("2026-11-15-betrieb", "dicht70-gpu.json")["stufen"], key=lambda s: s["schreiben_tps_median"])
    ab = D.ohne_switch(DATEN, list(strom.values()) + list(werk.values()) + [gpu])   # Switch an derselben USV abziehen
    for ph_ in ("schreiben", "lesen"):
        strom[ph_]["wh_je_1000_token_ueber_leerlauf"] = round((strom[ph_]["usv_w"]["mittel"] - strom["leer"]["usv_w"]["mittel"]) / strom[ph_]["tps"] / 3.6, 3)
    pfad = lambda n: D.betriebsdatei(DATEN, n)
    zwei = LB("zwei.json")["phasen"] if os.path.exists(pfad("zwei.json")) else None
    qual = LB("qualitaet.json") if os.path.exists(pfad("qualitaet.json")) else None
    warte = LB("wartezeit.json")["faelle"] if os.path.exists(pfad("wartezeit.json")) else None
    s, l = strom["schreiben"], strom["lesen"]
    faktor = round(werk["xtx-vulkan"]["schreiben_tps_median"] / werk["ugreen-werk"]["schreiben_tps_median"])
    readme = GH + ("#readme" if en else "/blob/main/README.de.md")
    doc = lambda name: f"{GH}/blob/main/docs/{name}{'' if en else '.de'}.md"

    sw = D.schalter_werte(DATEN)            # Messnacht 17./18.11.: Release 0.2.14 ohne und mit den 28 Schaltern (seit 03.12.2026 nicht mehr auf der Seite, siehe docs/schalter)
    bench = lambda ps: {k: D.med([D.strata_bench(os.path.join(DATEN, q))[k] for q in ps]) for k in ("4K", "16K", "32K", "chat", "agent")}
    bx, br = bench(D.XTX_BENCH_MAX), bench(D.REL_BENCH_MAX)          # Eigenbau und unverändertes Release derselben Version, im Wechsel gemessen (seit 0.2.35 auf max)
    xt = D.tiefe_daten(DATEN, D.TIEFE_XTX)
    tm = lambda label, ziel, f: statistics.median(r[f] for r in xt[label][ziel])
    lese = {m_: [tm(f"{m_}-xtx", t_, "prompt_tps") for t_ in sorted(xt[f"{m_}-xtx"])] for m_ in ("faber", "liber")}
    schreib = [tm("faber-xtx", t_, "decode_tps") for t_ in sorted(xt["faber-xtx"])]
    ab16 = [int(round(f_(v for m_ in lese.values() for v in m_[2:]), -2)) for f_ in (min, max)]
    r1 = lambda v: math.floor(v * 10 + 0.5) / 10          # kaufmännisch auf eine Stelle
    schreib_sp = (math.floor(round(min(schreib), 1) + 0.5), math.floor(round(max(schreib), 1) + 0.5))   # wie die Tabelle im README: erst auf eine Stelle
    frei = sorted(json.load(open(os.path.join(DATEN, D.XTX_DATEN, f"memory-{m_}.json"), encoding="utf-8"))["ram_available_gib"] for m_ in ("faber", "liber"))
    XV = D.XTX_VER
    wdh_pfad = os.path.join(DATEN, D.WDH_DATEN, "task-set-repeats.json")
    wdh = json.load(open(wdh_pfad, encoding="utf-8")) if os.path.exists(wdh_pfad) else None
    if wdh:
        wp = [r_["passed"] for v_ in wdh["runs"].values() for r_ in v_["runs"]]
        spanne, n_wdh = f"{min(wp)}–{max(wp)}", len(next(iter(wdh["runs"].values()))["runs"])
        tok_w = [r_["completion_tokens"] for v_ in wdh["runs"].values() for r_ in v_["runs"]]
        lim_w = [r_["at_length_limit"] for v_ in wdh["runs"].values() for r_ in v_["runs"]]
    n_versionen = len(D.VERSIONEN)
    xtx_repo = "https://github.com/faf-net/strata-xtx"

    wz = lambda k, name: [e(name), z(werk[k]["schreiben_tps_median"], sp), z(werk[k]["einlesen"]["tps"], sp, 0), z(werk[k]["usv_w"]["mittel"], sp, 0) + " W", z(werk[k]["wh_je_1000_token_gesamt"], sp) + " Wh"]
    t_werk = tabelle([T("Weg", "Path"), T("Schreiben T/s", "Decode tok/s"), T("Einlesen T/s", "Prompt tok/s"), T("NAS und Dock", "NAS and dock"), T("je 1.000 Token", "per 1,000 tokens")],
                     [wz("ugreen-werk", T("ab Werk: UGOS-Server auf der Arc-iGPU", "as shipped: UGOS server on the Arc iGPU")), wz("cpu", T("nur CPU, llama.cpp", "CPU only, llama.cpp")),
                      wz("xtx-vulkan", T("RX 7900 XTX im Dock, llama.cpp Vulkan", "RX 7900 XTX in the dock, llama.cpp Vulkan"))])
    w = lambda ph, f="usv_w": z(strom[ph][f]["mittel"], sp, 0) + " W"
    t_strom = tabelle([T("Phase", "Phase"), T("An der USV", "At the UPS"), T("Karte allein", "Card alone")],
                      [[T("Leerlauf, kein Modell geladen", "idle, no model loaded"), w("leer"), w("leer", "karte_w")], [T("Modell geladen, ruhend", "model loaded, idle"), w("geladen"), w("geladen", "karte_w")],
                       [T(f"Schreiben, {z(s['tps'], sp)} Token/s", f"writing, {z(s['tps'], sp)} tokens/s"), w("schreiben"), w("schreiben", "karte_w")],
                       [T(f"Einlesen, {z(l['tps'], sp, 0)} Token/s", f"reading, {z(l['tps'], sp, 0)} tokens/s"), w("lesen"), w("lesen", "karte_w")]])
    su = dock["summe"]
    ld = lambda u: sum(1 for v in dock["vorfaelle"] if v["ursache"] == u and v["link_down"])
    t_dock = tabelle([T("Ursache", "Cause"), T("Störungen", "Disturbances"), T("Karte vom Bus gefallen", "Card dropped off the bus")],
                     [[T("Sonntagsreihe, jede Woche zur selben Uhrzeit, Ursache offen", "Sunday series, same time every week, cause open"), su["sonntagsreihe"], ld("sonntagsreihe")],
                      [T("Mittwochsreihe, wöchentlicher Akkutest der USV", "Wednesday series, the UPS's weekly battery test"), su["usv-akkutest"], ld("usv-akkutest")],
                      [T("von mir ausgelöst (Stecker gezogen, Geräte an derselben USV geschaltet)", "caused by me (plug pulled, devices switched on the same UPS)"), su["selbst-ausgeloest"], ld("selbst-ausgeloest")],
                      [T("ohne bekannten Anlass", "no known cause"), su["ohne-zuordnung"], ld("ohne-zuordnung")],
                      [f"<b>{T('gesamt in 67 Tagen', 'total in 67 days')}</b>", f"<b>{dock['vorfaelle_gesamt']}</b>", f"<b>{dock['vorfaelle_mit_link_down']}</b>"]])
    tr = neben["transkodieren"]

    ew = D.eigenbau_werte(DATEN)
    dn = {k_: (a_, b_) for k_, a_, b_ in ew["dauer"]}
    bwr, bwx = ew["rel"], ew["xtx"]
    # Aufgabensatz der Version im Betrieb aus task-set-summary.json (Korrektur 29.11.2026: vorher fest „98 · 97“)
    aufg_ = json.load(open(os.path.join(DATEN, D.XTX_DATEN, "task-set-summary.json"), encoding="utf-8"))["runs"]
    a_pl, a_st = (next(v_["passed"] for k_, v_ in aufg_.items() if k_.startswith(m_)) for m_ in ("plain", "steered"))
    nadel_hinweis = "" if D.NADEL_REL_AUS == D.XTX_VER else T(f" (auf {D.NADEL_REL_AUS} mit Engine 0.1.73 gemessen)", f" (measured on {D.NADEL_REL_AUS} with engine 0.1.73)")
    anker = (lambda de_, en_: f"{GH}{'#' + en_ if en else '/blob/main/README.de.md#' + de_}")

    # Tempo: eine Quelle, die Messungen vom Tag des Baus im Betrieb (D.XTX_DATEN): wartezeit-liber.json, wartezeit.json (Original),
    # zwei.json, kaltstart-*.json, strom-*.json, dazu eigenbau_werte für Chat und Agent. Nichts davon steht fest im Text.
    OD = os.path.join(DATEN, D.XTX_DATEN)
    LX = lambda n: json.load(open(os.path.join(OD, n), encoding="utf-8"))
    wz_ = {"liber": LX("wartezeit-liber.json")["faelle"], "faber": LX("wartezeit.json")["faelle"]}
    wm = lambda m, fall, f="erste_anfrage_s": statistics.median(x[f] for x in wz_[m][fall])

    def spanne_(werte, nk, einheit=""):
        a_, b_ = z(min(werte), sp, nk), z(max(werte), sp, nk)
        return (a_ if a_ == b_ else f"{a_}–{b_}") + einheit
    gespr = statistics.median(x["erste_anfrage_s"] for m in wz_ for x in wz_[m]["kurze_frage"])
    gespr_t = z(gespr, sp, 1)
    folge_t = z(statistics.median(x["folgefrage_s"] for m in wz_ for f_ in wz_[m] for x in wz_[m][f_]), sp, 1)
    zehn_t = spanne_([wm(m, "artikel_10_seiten") for m in wz_], 0)
    buch_t = spanne_([wm(m, "buch_300_seiten") for m in wz_], 0)
    kalt_m = {m: LX(f"kaltstart-{m}.json") for m in ("liber", "faber")}
    kalt_med = {m: statistics.median(k["erste_antwort_s"] for k in v["laeufe"]) for m, v in kalt_m.items()}
    kalt_aus = [k["erste_antwort_s"] for v in kalt_m.values() for k in v.get("ausreisser_laeufe", [])]
    zwei_g = sorted((zwei["gleichzeitig"]["A"]["warten_median_s"], zwei["gleichzeitig"]["B"]["warten_median_s"]))
    zwei_t = spanne_(zwei_g, 1)
    zwei_max = z(max(zwei["gleichzeitig"][k]["warten_max_s"] for k in ("A", "B")), sp, 0)
    wechsel_t = z(zwei["wechsel"]["warten_median_s"], sp, 0)
    lang_tps = {m: LX(f"strom-{m}.json")["phasen"]["schreiben"]["tps"] for m in ("liber", "faber")}
    mem = LX("memory-liber.json")
    dl_mit, dl_ohne = neben["download"]["waehrend_schreiben"]["mb_s"], neben["download"]["ohne_modell"]["mb_s"]
    # Deutsch blind benotet, drei Runden (04.12.2026)
    q4 = L("2026-12-04-qwen4-35b-a3b", "speed-and-tasks.json")
    runden = [q4[k_]["ergebnis"] for k_ in ("deutsch_blind", "deutsch_blind_runde2", "deutsch_blind_runde3")]
    de_fn = [r_["flash-next-iq3xxs-cv"]["punkte_von_60"] for r_ in runden]
    de_q4 = [v_["punkte_von_60"] for r_ in runden for k_, v_ in r_.items() if k_.startswith("qwen4")]
    de_q = lambda *pre: max(v_["punkte_von_60"] for r_ in runden for k_, v_ in r_.items() if k_ in pre)
    de_fn_t, de_q4_t = spanne_(de_fn, 0), spanne_(de_q4, 0)
    # Nadeltest beider Fassungen auf dem Bau im Betrieb
    nadel = {m: [x["found"] for f_ in ("needles-32k-128k", "needles-250k") for x in LX(f"{f_}-{m}.json")] for m in ("faber", "liber")}
    n_gef, n_ges = min(sum(v) for v in nadel.values()), max(len(v) for v in nadel.values())
    q35 = qual["modelle"]["qwen35"]["bestanden_gesamt"] if qual else None
    dock_tage = (__import__("datetime").date.fromisoformat(dock["zeitraum"][1]) - __import__("datetime").date.fromisoformat(dock["zeitraum"][0])).days

    # Seit 09.12.2026 folgen die Kapitel den Zielen des Überblicks. Der Code bleibt in seiner Reihenfolge, schreibt aber in benannte Fächer;
    # zusammengesetzt wird am Ende (siehe KAPITEL unten).
    eimer, jetzt = {}, ["_"]
    def A(x):
        eimer.setdefault(jetzt[0], []).append(x)
    def nach(k):
        jetzt[0] = k
    def vorspann(text):
        A(f'<p class="vorspann">{text}</p>')
    P = lambda t: A(f"<p>{t}</p>")
    def gemessen(*links):
        A(f'<p class="gemessen"><span class="was">{T("So gemessen", "How it was measured")}</span> ' + " · ".join(f'<a href="{u}">{e(t)}</a>' for t, u in links) + "</p>")

    GRENZEN = [
        ("grenze-ram", T("knapp", "tight"), T("Arbeitsspeicher knapp", "Memory is tight"),
         T(f"{z(r1(frei[0]), sp, 1)} bis {z(r1(frei[1]), sp, 1)} GiB frei mit geladenem Modell.", f"{z(r1(frei[0]), sp, 1)} to {z(r1(frei[1]), sp, 1)} GiB free with the model loaded.")),
        ("grenze-warten", T("warten", "waiting"), T("Warten bei sehr langen Prompts und zu zweit", "Waiting with very long prompts and for a second person"),
         T(f"250.000 Token brauchen {z(dn['250K'][1], sp, 0)} s bis zum ersten Wort; eine zweite Person wartet im Median {zwei_t} s, höchstens {zwei_max} s.",
           f"250,000 tokens take {z(dn['250K'][1], sp, 0)} s to the first word; a second person waits {zwei_t} s in the median, {zwei_max} s at most.")),
        ("grenze-dock", T("entschärft", "mitigated"), T("Dock-Abriss", "Dock dropout"),
         T("Fällt das Dock bei geladenem Modell aus, startet das NAS neu; entschärft, nicht gelöst.", "If the dock drops out with a model loaded, the NAS reboots; mitigated, not solved.")),
    ]
    def haus(anwendungen):
        """Überblick „Was ist Liberbench?“ (Frank, 08.12.2026): Leitsatz, fünf Säulen, Block 6 Prüfung, Block 7 Alltag. Alle Zahlen aus den Daten."""
        sz = lambda m_, fall: wm(m_, fall)
        seite_t = spanne_([sz(m_, "eine_seite") for m_ in wz_], 1)
        tr_min = min(tr["waehrend_schreiben_bilder_s"])
        echtzeit = math.floor(tr_min / 30)          # der Clip hat 30 Bilder/s (nebenlast.json, „was“)
        q_ = lambda k: bwx[k] / bwr[k]
        pz = lambda k: f"+{round((q_(k) - 1) * 100)} %"
        def zk(z_, inhalt, kl="hs-titel"):
            return f'<span class="hs-kopf">' + (f'<span class="hs-ziffer" aria-hidden="true">{z_}</span>' if z_ else "") + f'<span class="{kl}">{inhalt}</span></span>'
        img = grafik("anlage-schlicht", T("Textgrafik: links das NAS, rechts die Grafikkarte im Dock, dazwischen das Kabel.", "Text graphic: the NAS on the left, the graphics card in the dock on the right, the cable between them."), mehr=' loading="lazy"')
        dach = (f'<a class="hs-teil hs-dach" href="#anlage">{zk(None, T("<em>Klug</em>, <em>unzensiert</em> und <em>privat</em>: ein großes Sprachmodell im eigenen Haus, <em>ohne Cloud</em>", "<em>Smart</em>, <em>uncensored</em> and <em>private</em>: a large language model in your own home, <em>no cloud</em>"), "hs-leitsatz")}'
                f'<span class="hs-links"><span class="hs-wert"><b>125</b><span>{T("Mrd. Parameter – erst diese Größe trägt die fünf Säulen", "billion parameters – only this size carries the five pillars")}</span></span>'
                f'<span class="hs-satz">{T("Es läuft auf einer außen angeschlossenen Grafikkarte am NAS; Modell und Dokumente bleiben im Haus.", "It runs on a graphics card attached to the NAS from outside; model and documents stay at home.")}</span>'
                f'<span class="hs-nas"><b>{T("Das NAS bleibt ein NAS", "The NAS stays a NAS")}</b><span class="hs-nz"><span class="hs-z">{z(dl_mit, sp, 0)} MB/s</span><span>{T(f"Download (ohne Modell {z(dl_ohne, sp, 0)})", f"download (no model: {z(dl_ohne, sp, 0)})")}</span></span>'
                f'<span class="hs-nz"><span class="hs-z">≥ {echtzeit}×</span><span>{T("Echtzeit, 4K-Video umwandeln", "real time, converting a 4K video")}</span></span></span></span>'
                f'<span class="hs-tg">{img}<span class="hs-geraet" style="left:24.5%">UGREEN iDX6011 Pro</span><span class="hs-geraet" style="left:49.6%;bottom:22%">OCuLink</span>'
                f'<span class="hs-geraet" style="left:75.6%">RX 7900 XTX {T("im Dock", "in the dock")}</span></span></a>')
        S_ = [("1", "klug", T("Klug", "Smart"), spanne, T("von 102 Aufgaben bestanden", "of 102 tasks passed"), T(f"in je {n_wdh} Läufen, beide Fassungen", f"in {n_wdh} runs each, both versions"),
               T("Ein eigener Aufgabensatz aus Code, Logik, Fakten und Anweisungen.", "My own task set of code, logic, facts and instructions."), T("Aufgabensatz, 102 Aufgaben", "task set, 102 tasks")),
              ("2", "tempo", T("Schnell", "Fast"), f"{gespr_t} s", T("bis zum ersten Wort", "to the first word"), f'<span class="hs-wert hs-wert2"><b>{z(bwx["agent"], sp, 0)}</b><span>{T("Wortteile pro Sekunde beim Schreiben", "tokens per second while writing")}</span></span>',
               T(f"Eine Seite Text liest es in {seite_t} s, zehn Seiten in {zehn_t} s.", f"It reads one page of text in {seite_t} s, ten pages in {zehn_t} s."), T(f"Token = Wortteil · gemessen {D.XTX_TAG['de']}", f"token = word piece · measured {D.XTX_TAG['en']}")),
              ("3", "kontext", T("Großer Kontext", "Large context"), "256K", T("Wortteile auf einmal", "tokens at once"), T(f"versteckte Zahl bei 250K: {n_gef} von {n_ges} gefunden", f"hidden number up to 250K: {n_gef} of {n_ges} found"),
               # 300 Buchseiten sind gemessen rund 211.000 Token (wartezeit-*.json, buch_300_seiten)
               T("Ein Buch mit über 300 Seiten passt auf einmal hinein, und das Modell findet darin noch eine einzelne Zahl.", "A book of more than 300 pages fits in at once, and the model still finds a single number in it."), T("256K Kontext · Nadeltest 32K bis 250K", "256K context · needle test 32K to 250K")),
              ("4", "deutsch", T("Gutes Deutsch", "Good German"), de_fn_t, T("von 60 Punkten", "of 60 points"), T(f"Qwen4 im selben Test: nur {de_q4_t}", f"Qwen4 in the same test: only {de_q4_t}"),
               T("Qwen4 schreibt im selben Test deutlich schwächeres Deutsch und schied deshalb aus. Benotet wurde blind, ohne zu wissen, welches Modell schrieb.", "Qwen4 writes clearly weaker German in the same test and was ruled out for that reason. Grading was blind, without knowing which model wrote."), T("verdeckte Benotung", "blind grading")),
              # 15 heikle Aufgaben: docs/steuervektor.de.md, Tabelle „beantwortet / ausgewichen / abgelehnt“
              ("5", "vektor", T("Unzensiert", "Uncensored"), "15", T("von 15 heiklen Fragen beantwortet", "of 15 sensitive questions answered"), T("das Original: 11, dazu 3-mal ausgewichen, 1 abgelehnt", "the original: 11, plus 3 evasions, 1 refusal"),
               T("Dieselben Gewichte, nur ohne die eingebauten Ablehnungen; im Alltag läuft diese Fassung.", "The same weights, only without the built-in refusals; this is the version in daily use."), T("Variante mit Steuervektor", "variant with a steering vector"))]
        saeulen = '<div class="hs-saeulen">' + "".join(
            f'<a class="hs-teil hs-saeule" href="#{an_}"><span class="hs-zone">{zk(n_, e(ti))}</span><span class="hs-zone"><span class="hs-wert"><b>{w_}</b><span>{ei}</span></span><span class="hs-vgl">{vg}</span></span>'
            f'<span class="hs-zone"><span class="hs-satz">{er}</span><span class="hs-fach">{fa}</span></span></a>' for n_, an_, ti, w_, ei, vg, er, fa in S_) + "</div>"
        # Versionsdiagramm, nur Feld B (Einlesen), ohne die Anmerkung zu 0.2.19
        _, _, _, sv, _ = D.versionen(DATEN, sp)
        rose = D.TON["rose"][1]
        el = [x for x in sv.e if rose not in x]
        sv_ = re.sub(r">B · [^<]*<", ">" + T("TOKEN/SEKUNDE", "TOKENS/SECOND") + "<", "".join(el))
        diag = themen(f'<svg viewBox="484 92 478 326" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="{T("Einlesetempo in Token je Sekunde über alle gemessenen Strata-Versionen, das Original und der eigene Bau strata-xtx", "Prompt reading in tokens per second across all measured Strata releases, the original and the own build strata-xtx")}">{sv_}</svg>')
        lin = '<svg class="hs-lz" viewBox="0 0 30 10" aria-hidden="true"><line x1="1" y1="5" x2="29" y2="5" stroke="currentColor" stroke-width="1.6"/><circle cx="15" cy="5" r="3.2" fill="currentColor"/></svg>'
        rau = '<svg class="hs-lz" viewBox="0 0 30 10" aria-hidden="true"><line x1="1" y1="5" x2="29" y2="5" stroke="currentColor" stroke-width="1.4" stroke-dasharray="4,3"/><path d="M15 1 L19 5 L15 9 L11 5 Z" fill="currentColor"/></svg>'
        fund = (f'<a class="hs-teil hs-fundament" href="#versionen">{zk("6", T("Stetig geprüft und gemessen, mit unserem Bau verbessert", "Continuously tested and measured, improved by our own build"))}'
                f'<span class="hs-links"><span class="hs-wert"><b>{n_versionen}</b><span>{T("Strata-Versionen gemessen, alle auf derselben Karte", "Strata releases measured, all on the same card")}</span></span>'
                f'<span class="hs-fork"><span class="hs-fork-kopf">{T("Unser eigener Bau: strata-xtx", "Our own build: strata-xtx")}</span>'
                f'<span class="hs-fork-text">{T("Auf jede neue Version setzen wir einen eigenen Bau. Er liest Texte schneller ein als das Original:", "On every new release we put a build of our own. It reads text faster than the original:")}</span>'
                f'<span class="hs-fork-zahlen"><span><b>{z(q_("4K"), sp, 1)}×</b> {T("kurze Texte", "short texts")}</span><span><b>{pz("16K")}</b> {T("mittlere", "medium")}</span><span><b>{pz("32K")}</b> {T("lange", "long")}</span></span></span>'
                f'<span class="hs-satz hs-legende">{T("Einlesetempo je Version:", "Reading speed per release:")}'
                f'<span class="hs-lg">{lin}<span><b>Strata</b>, {T("das Original", "the original")}</span></span><span class="hs-lg">{rau}<span><b>strata-xtx</b>, {T("unser Bau", "our build")}</span></span>'
                f'<span class="hs-lg"><span>{T("Farbe = Textlänge", "colour = text length")}: <i class="hs-f4">4K</i> <i class="hs-f16">16K</i> <i class="hs-f32">32K</i></span></span>'
                f'{T("In Betrieb geht nur, was alle Prüfungen besteht.", "Only what passes every test goes into use.")}</span></span>'
                f'<span class="hs-diag">{diag}</span></a>')
        grenzen = (f'<p class="hs-grenzen"><span class="hs-gk">{T("Drei Grenzen", "Three limits")}</span> '
                   + " ".join(f'<a href="#{id_}">{e(kopf_)}</a>: {t_}' for id_, _p, kopf_, t_ in GRENZEN) + "</p>")
        brucke = (f'<div class="hs-ermoeglicht"><span class="hs-pf" aria-hidden="true">↓</span><span><span class="hs-vb">{T("1 bis 6", "1 to 6")}</span> <span class="hs-vs">{T("stellen sicher und ermöglichen:", "ensure and enable:")}</span>'
                  f'</span><span class="hs-pf" aria-hidden="true">↓</span></div>')
        _, _, adesc, sa, ah = D.aufbau(DATEN, sp)
        auf = themen(f'<svg viewBox="0 82 {D.W} {ah - 82}" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="{e(adesc)}">' + "".join(sa.e) + "</svg>")
        alltag = (f'<div class="hs-teil hs-alltag">{zk("7", T("Verschlüsselt im Alltag: Chat, Agent und Bilder, nichts verlässt unverschlüsselt das Haus", "Encrypted day to day: chat, agent and images, nothing leaves the house unencrypted"))}'
                  f'<p class="hs-alltag-text">{T("Das ist der Zweck von allem darüber: Die Ziele <b>1 bis 5</b> machen das Modell gut genug für den Alltag, <b>6</b> hält es mit jeder neuen Version so, und <b>7</b> heißt: Jede Kommunikation erfolgt verschlüsselt, sowohl E-Mails, Messaging als auch Anfragen an Suchmaschinen oder das Abrufen von Internetseiten. Laptop und Handy sprechen zu Hause und unterwegs mit Chat, Agent und Bildern, alles auf einer Karte im eigenen Haus. Jede Karte unten sagt, was davon das Haus verlässt; alles andere, auch jedes hochgeladene Dokument, bleibt auf den eigenen Geräten.", "This is what everything above is for: goals <b>1 to 5</b> make the model good enough for everyday use, <b>6</b> keeps it that way with every new release, and <b>7</b> means: all communication is encrypted, e-mail, messaging, search engine queries and fetching web pages. Laptop and phone talk to chat, agent and images at home and on the go, all on one card in your own house. Each card below says what of it leaves the house; everything else, including every uploaded document, stays on your own machines.")}</p>'
                  f'<div class="hs-diag hs-aufbau">{auf}</div>{aufbau_schmal(''.join(sa.e), sp)}{anwendungen}</div>')
        return (f'<section id="ueberblick" class="hs mit-trenner">{trenner(T("ÜBERBLICK", "OVERVIEW"))}<h2>{T("Worum es geht", "What this is about")}</h2>'
                f'<div class="hs-haus">{dach}{saeulen}{fund}{grenzen}{brucke}{alltag}</div></section>')

    nach("haus")
    # Karten für Block 7 (Frank, 09.12.2026): je Anwendung, was sie tut, ein Messwert und was davon das Haus verlässt (vorher eigene Tabelle in Kapitel 01)
    IM, RAUS = T("im Haus", "stays home"), T("hinaus", "goes out")
    karten = [
        (T("Chat im Browser", "Chat in the browser"), "Open WebUI",
         T("Wie ein Chat-Dienst aus der Cloud, nur antwortet die eigene Karte: ein Konto je Person, Verlauf, Dateien hochladen.",
           "Like a chat service from the cloud, except that your own card answers: one account per person, history, file upload."),
         T(f"erstes Wort im Gespräch: <b>rund {gespr_t} s</b> · danach rund {z(zwei['allein']['A']['tps_median'], sp, 0)} Token/s", f"first word in a conversation: <b>about {gespr_t} s</b> · then about {z(zwei['allein']['A']['tps_median'], sp, 0)} tokens/s"),
         (RAUS, T("Websuche über das eigene SearXNG und ein VPN; die Suchmaschinen sehen nur den VPN-Anbieter.", "web search through an own SearXNG and a VPN; the search engines only see the VPN provider."))),
        ("Agent", "Hermes Agent",
         T("Im Browser, in der Hermes App oder über den Messenger, mit eigenen Werkzeugen und Zeitplänen, bis 256K Kontext. Regeln und ein kleiner Prüfer halten ihn vom Erfinden ab, Hindsight merkt sich, was er lernt.",
           "In the browser, in the Hermes app or through a messenger, with its own tools and schedules, up to 256K of context. Rules and a small checker keep it from making things up; Hindsight keeps what it learns."),
         T("Erfundenes erkannt mit Regel: <b>107 von 120</b>", "made-up things recognised with the rule: <b>107 of 120</b>"),
         (RAUS, T("Suchanfragen an einen Suchdienst mit Konto (etwa Exa, der sie sieht), gelesene Seiten über Crawl4AI und VPN. Post holt die Proton Bridge verschlüsselt ab; eigene Mails gehen mit PGP signiert hinaus, auch zum Schutz gegen untergeschobene Anweisungen (Prompt-Injektion).",
                  "search queries to a search service with an account (such as Exa, which sees them), pages it reads through Crawl4AI and a VPN. The Proton Bridge fetches mail encrypted; its own mail goes out signed with PGP, also as protection against smuggled-in instructions (prompt injection)."))),
        (T("App für Rechner und Handy", "App for computer and phone"), T("Hermes App", "Hermes app"),
         T("Der Agent als eigenes Programm: Hermes Desktop auf dem Rechner, Hermes Mobile auf dem Handy. Beide sprechen mit demselben Agenten wie der Browser und teilen sich Unterhaltungen, Gedächtnis und Zeitpläne.",
           "The agent as a program of its own: Hermes Desktop on the computer, Hermes Mobile on the phone. Both talk to the same agent as the browser and share conversations, memory and schedules."),
         T("läuft über den Agenten · <b>kein Messenger-Dienst</b> dazwischen", "runs through the agent · <b>no messenger service</b> in between"),
         (RAUS, T("das Gespräch mit dem Agenten, per TLS verschlüsselt über den eigenen, gemieteten Zugangsserver.", "the conversation with the agent, encrypted with TLS through my own rented access server."))),
        ("Messenger", "Signal",
         T("Dem Agenten vom Handy schreiben wie einem Kontakt, auch unterwegs. Telegram und Discord gehen ebenfalls.",
           "Write to the agent from your phone like to a contact, also when away. Telegram and Discord work as well."),
         T("läuft über den Agenten · <b>Ende-zu-Ende-verschlüsselt</b> nur bei Signal", "runs through the agent · <b>end-to-end encrypted</b> only with Signal"),
         (RAUS, T("die Nachrichten; bei Telegram und Discord kann der Dienst mitlesen.", "the messages; with Telegram and Discord the service can read along."))),
        (T("Bilder", "Images"), "ComfyUI",
         T("„Mach ein Bild von …“ im Chat oder im Messenger: Die Weiche tauscht das Sprachmodell gegen ein Bildmodell auf derselben Karte; beides zugleich passt nicht in 24 GB.",
           "\"Make a picture of …\" in the chat or the messenger: the switch swaps the language model for a picture model on the same card; both at once do not fit into 24 GB."),
         T("<b>8–66 s</b> je Bild · Wechsel vom Sprachmodell 21–27 s", "<b>8–66 s</b> per image · swapping from the language model 21–27 s"),
         (IM, T("nichts geht hinaus.", "nothing goes out."))),
        (T("Programmieren", "Coding"), "OpenCode 2",
         T("Ein Programmier-Agent, der Dateien liest, ändert und Befehle ausführt; ein Dienst im Heimnetz, bedient im Browser oder Terminal. Die Sitzung läuft weiter, wenn der Laptop zugeklappt wird.",
           "A coding agent that reads and changes files and runs commands; a service in the home network, used from the browser or the terminal. The session keeps running when the laptop is closed."),
         T("teilt sich die Karte mit Chat und Agent: <b>eine Anfrage nach der anderen</b>", "shares the card with chat and agent: <b>one request at a time</b>"),
         (IM, T("der Code bleibt auf den eigenen Geräten.", "the code stays on your own machines."))),
        (T("Abläufe", "Workflows"), "n8n",
         T("Feste Abläufe nach Zeitplan oder per Webhook: abfragen, aussortieren, zusammenfassen, weiterleiten. Braucht ein Schritt Sprache, fragt n8n dasselbe Modell; der Agent startet und baut Abläufe über MCP.",
           "Fixed workflows on a schedule or by webhook: query, sort out, summarise, forward. Where a step needs language, n8n asks the same model; the agent starts and builds workflows through MCP."),
         T("<b>Flash-Next 125B</b> über llama-swap · vom Agenten über MCP gestartet", "<b>Flash-Next 125B</b> through llama-swap · started by the agent through MCP"),
         (RAUS, T("nur die Abfragen, die ein Ablauf vorsieht.", "only the queries a workflow is built to make."))),
        (T("Dokumente", "Documents"), "Paperless-ngx",
         T("Das Archiv für PDFs aus Scanner und Post: erkennt den Text, ordnet nach Absender und Art und macht alles durchsuchbar. Für Vorschläge zu Titel und Zuordnung und für Fragen an die eigenen Dokumente fragt es dasselbe Modell.",
           "The archive for PDFs from the scanner and from mail: it recognises the text, sorts by sender and type and makes everything searchable. For suggested titles and assignments and for questions about your own documents it asks the same model."),
         T("<b>Flash-Next 125B</b> über llama-swap · ein bis zwei Minuten je Vorschlag", "<b>Flash-Next 125B</b> through llama-swap · one to two minutes per suggestion"),
         (IM, T("die Dokumente und ihr Text bleiben im Haus.", "the documents and their text stay in the house."))),
        (T("Eigene Programme", "Your own programs"), T("API im OpenAI-Format", "API in the OpenAI format"),
         T("Jedes Programm, das einen Cloud-Dienst im OpenAI-Format ansprechen kann, lässt sich auf die Adresse im Heimnetz umstellen: Skripte, Editor-Erweiterungen, Automationen.",
           "Any program that can talk to a cloud service in the OpenAI format can be pointed at the address in the home network instead: scripts, editor extensions, automations."),
         T("<b>rund 75 bis 90 Token/s</b> · eine Adresse, das Modell wählt der Aufruf", "<b>about 75 to 90 tokens/s</b> · one address, the call picks the model"),
         (IM, T("kein Konto bei einem Anbieter nötig.", "no account with a provider needed."))),
    ]
    anwendungen = '<div class="anwendungen">' + "".join(f'<div class="anwendung"><span class="dach">{e(a)}</span><h3>{e(b)}</h3><p>{c}</p><div class="mess">{m}</div>'
                                                       f'<div class="raus{" im" if r_[0] == IM else ""}"><span class="rk">{r_[0]}</span> {r_[1]}</div></div>' for a, b, c, m, r_ in karten) + "</div>"
    ueberblick = haus(anwendungen)
    A(f"<h3>{T('Wie 125 Milliarden Parameter auf 24 GB passen', 'How 125 billion parameters fit on 24 GB')}</h3>")
    P(T(f"Qwen3.8-Flash-Next ist ein Mixture-of-Experts-Modell: Je Token rechnen nur wenige Experten. Strata hält die häufig gebrauchten auf der Karte und den Rest im RAM der iDX. Mit geladener, ruhender unzensierter Fassung belegt die Engine <b>{z(mem['strata_rss_gib'], sp, 1)} der {z(mem['ram_total_gib'], sp, 1)} GiB RAM</b>: die Experten-Gewichte, die nicht auf die Karte passen, und den Gesprächs-Cache. Auf der Karte nimmt der Experten-Cache {z(mem['expert_cache_gib'], sp, 1)} von {z(mem['vram_total_gib'], sp, 0)} GiB, der MTP-Entwurf {z(mem['mtp_gib'], sp, 1)} GiB, alles Übrige {z(mem['vram_used_gib'] - mem['expert_cache_gib'] - mem['mtp_gib'], sp, 1)} GiB; frei bleiben {z(mem['vram_total_gib'] - mem['vram_used_gib'], sp, 1)} GiB. Im RAM bleiben {z(mem['ram_available_gib'], sp, 1)} GiB verfügbar (gemessen am {D.XTX_TAG['de']} auf {D.XTX_NAME}; mehr dazu <a href=\"#nas\">weiter unten</a>).",
        f"Qwen3.8-Flash-Next is a Mixture-of-Experts model: only a few experts run per token. Strata keeps the frequently used ones on the card and the rest in the iDX's RAM. With the uncensored version loaded and idle, the engine takes <b>{z(mem['strata_rss_gib'], sp, 1)} of the {z(mem['ram_total_gib'], sp, 1)} GiB of RAM</b>: the expert weights that do not fit on the card, and the conversation cache. On the card the expert cache takes {z(mem['expert_cache_gib'], sp, 1)} of {z(mem['vram_total_gib'], sp, 0)} GiB, the MTP draft {z(mem['mtp_gib'], sp, 1)} GiB, everything else {z(mem['vram_used_gib'] - mem['expert_cache_gib'] - mem['mtp_gib'], sp, 1)} GiB; {z(mem['vram_total_gib'] - mem['vram_used_gib'], sp, 1)} GiB stay free. {z(mem['ram_available_gib'], sp, 1)} GiB of RAM stay available (measured on {D.XTX_TAG['en']} on {D.XTX_NAME}; more <a href=\"#nas\">further down</a>)."))
    A(fenster(T("VERDRAHTUNG", "WIRING"), T("verdrahtung.txt", "wiring.txt"), verdrahtung(sp), kl="plan konsole-block plan-verdrahtung"))
    A(f'<h3 id="dock">{T("Lohnt sich die Karte im Dock?", "Is the card in the dock worth it?")}</h3>')
    P(T("UGREEN liefert die iDX mit einer KI-Konsole aus, die ein eigenes Modell auf die eingebaute Arc-iGPU lädt. Dieselbe Datei, drei Wege:",
              "UGREEN ships the iDX with an AI console that loads its own model onto the built-in Arc iGPU. The same file, three paths:"))
    A(bild(D.werksmodell, sp)); A(t_werk)
    P(T(f"Auf der Karte schreibt das eingebaute Modell <b>{faktor}-mal so schnell</b> wie ab Werk und braucht je 1.000 Token {z(werk['xtx-vulkan']['wh_je_1000_token_gesamt'], sp)} statt {z(werk['ugreen-werk']['wh_je_1000_token_gesamt'], sp)} Wh. Die CPU allein schreibt schneller als der iGPU-Server, liest einen Prompt aber gut siebenmal langsamer. „Ab Werk“ ist der Server, den UGOS nach dem Download selbst startet; ich habe ihn über seinen Unix-Socket gemessen. Die zweite Laufzeit der KI-Konsole ist ein CUDA-Build und startet mit einer AMD-Karte nicht.",
        f"On the card the built-in model writes <b>{faktor} times faster</b> than as shipped and needs {z(werk['xtx-vulkan']['wh_je_1000_token_gesamt'], sp)} instead of {z(werk['ugreen-werk']['wh_je_1000_token_gesamt'], sp)} Wh per 1,000 tokens. The CPU alone out-writes the iGPU server but reads a prompt about seven times more slowly. \"As shipped\" is the server UGOS starts by itself after the download; I measured it through its Unix socket. The AI console's second runtime is a CUDA build and does not start with an AMD card."))
    A(f'<h3 id="strom">{T("Was kostet es an Strom?", "What does it cost in power?")}</h3>')
    A(terminal_strom(strom, sp))
    mehr = strom["geladen"]["karte_w"]["mittel"] - strom["leer"]["karte_w"]["mittel"]   # an der Karte: die USV-Werte schwanken mit dem übrigen NAS-Betrieb (22.11.2026 abends: leer 80, geladen 74 W)
    ruhend = (T("Ein geladenes, ruhendes Modell kostet gegenüber der leeren Karte nichts Messbares.", "A loaded, idle model costs nothing measurable compared with the empty card.") if abs(mehr) < 5
              else T(f"Ein geladenes Modell kostet rund {z(mehr, sp, 0)} W mehr als eine leere Karte.", f"A loaded model costs about {z(mehr, sp, 0)} W more than an empty card."))
    P(T(f"{ruhend} Gemessen ist an der USV, an der nur NAS und Dock hängen; im Leerlauf ziehen beide zusammen {z(strom['leer']['usv_w']['mittel'], sp, 0)} W. Die Werte stammen vom {D.XTX_TAG['de']} auf {D.XTX_NAME} mit leiser Karte, so wie sie im Alltag läuft.",
        f"{ruhend} The measurement is taken at the UPS, which feeds only the NAS and the dock; idle, both together draw {z(strom['leer']['usv_w']['mittel'], sp, 0)} W. The values are from {D.XTX_TAG['en']} on {D.XTX_NAME} with the card on its quiet setting, the way it runs every day."))
    P(T(f"Beim Einlesen zieht die Karte {z(l['karte_w']['mittel'], sp, 0)} W und liest {z(l['tps'], sp, 0)} Token je Sekunde: <b>{z(l['wh_je_1000_token_gesamt'], sp, 3)} Wh je 1.000 gelesene Token</b>. Das schnellere Einlesen des Eigenbaus kostet die Karte 25 bis 30 W mehr als das unveränderte Release (am 18.11.2026 im Wechsel gemessen), je gelesenem Token aber nur rund die Hälfte der Energie, weil der Prompt in der halben Zeit durch ist. An der Steckdose schwankt die Leistung beim Einlesen von Lauf zu Lauf stärker als zwischen den beiden Fassungen.",
        f"While reading, the card draws {z(l['karte_w']['mittel'], sp, 0)} W and reads {z(l['tps'], sp, 0)} tokens per second: <b>{z(l['wh_je_1000_token_gesamt'], sp, 3)} Wh per 1,000 tokens read</b>. The faster reading of my own build costs the card 25 to 30 W more than the unchanged release (measured alternately on 18 Nov 2026), but only about half the energy per token read, because the prompt is through in half the time. At the wall, power while reading varies more from run to run than between the two builds."))
    P(T("<b>Leise reicht.</b> Die Karte läuft mit einem Taktdeckel von 2.800 MHz und 100 mV weniger Spannung statt mit der Werkseinstellung des Treibers (rund 3.050 MHz). Im Wechsel gemessen liest und schreibt sie damit gleich schnell (128K: 3.598 gegen 3.586 Token/s), zieht beim Dauerschreiben aber rund 40 W weniger (215 gegen 254 bis 259 W an der Karte, je Minute gemessen). Zu hören ist sie in beiden Einstellungen kaum.",
        "<b>Quiet is enough.</b> The card runs with its core clock capped at 2,800 MHz and the voltage lowered by 100 mV instead of the driver default (about 3,050 MHz). Measured alternately, it reads and writes just as fast (128K: 3,598 against 3,586 tokens/s), but draws about 40 W less while writing continuously (215 against 254 to 259 W at the card, measured per minute). It is barely audible in either setting.")
      + f' <a href="{GH}/tree/main/messen/daten/2026-11-29-leise-max">{T("Rohdaten", "Raw data")}</a>')
    A(bild(D.betrieb, sp))
    P(T(f"Zum Vergleich ein dichtes 70B-Modell (Llama 3.3, Q4) auf derselben Karte: <b>{z(gpu['schreiben_tps_median'], sp, 1)} Token je Sekunde</b>, weil für jedes Token alle Gewichte gelesen werden und die Hälfte davon hinter der CPU liegt.",
        f"For comparison, a dense 70B model (Llama 3.3, Q4) on the same card: <b>{z(gpu['schreiben_tps_median'], sp, 1)} tokens per second</b>, because every token reads all weights and half of them sit behind the CPU."))
    gemessen(("messen/betrieb.py", f"{GH}/blob/main/messen/betrieb.py"), ("messen/werksmodell.py", f"{GH}/blob/main/messen/werksmodell.py"), (f"messen/daten/{D.XTX_DATEN}/", f"{GH}/tree/main/messen/daten/{D.XTX_DATEN}"))

    nach("geprueft")
    vorspann(T(f"{n_versionen} Strata-Versionen seit 0.2.0-beta, alle auf derselben Karte gemessen. Seit dem 03.12.2026 läuft jede neue Version am Tag ihres Erscheinens durch meine Prüfkette, ohne dass ich eingreife, und geht nur bei Grün in Betrieb.",
              f"{n_versionen} Strata releases since 0.2.0-beta, all measured on the same card. Since 3 Dec 2026 every new release goes through my test chain on the day it comes out, without me stepping in, and goes into use only if everything is green."))
    A(fenster(T("PRÜFKETTE JE NEUER VERSION", "TEST CHAIN FOR EVERY NEW RELEASE"), T("pruefkette.txt", "test-chain.txt"), '<ol class="term-ziele">' + "".join(f'<li><span class="tz-nr">[{i_}]</span><span class="tz-titel">{e(a_.lower())}</span><span class="tz-text">{e(b_[0].upper() + b_[1:])}</span></li>' for i_, (a_, b_) in enumerate([
        (T("Pakete", "Packages"), T("Prüfsummen der Release-Pakete", "checksums of the release packages")),
        (T("Bau", "Build"), T("mein Patch auf dem neuen Quelltext, daraus der Eigenbau strata-xtx", "my patch on the new source, giving the own build strata-xtx")),
        (T("Gegen den Betrieb", "Against the build in use"), T("Einlesen 4K bis 128K, Schreiben, Bildeingang, Werkzeugaufruf, Steuervektor, beide Fassungen", "reading 4K to 128K, decode, image input, tool call, control vector, both versions")),
        (T("Aufgabensatz", "Task set"), T("102 Aufgaben aus Code, Fakten, Logik, Anweisungen, Werkzeugen und Sicherheit, beide Fassungen, dazu ein Prompt mit 248.000 Token", "102 tasks of code, facts, logic, instructions, tools and safety, both versions, plus a prompt of 248,000 tokens")),
        (T("Selbstrettung", "Self-rescue"), T("ein erzwungener Fehler der Engine, der Server muss sich selbst fangen", "a forced engine fault; the server has to catch itself")),
        (T("Dauerlast", "Continuous load"), T("90 Minuten gemischte Anfragen mit versteckten Zahlen", "90 minutes of mixed requests with hidden numbers")),
        (T("Vergleichsblock", "Comparison block"), T("vorige und neue Version und der Eigenbau, je fünfmal frisch geladen", "previous and new release and my build, each loaded fresh five times")),
        (T("Umstellung", "Switch-over"), T("nur bei Grün, danach Abnahme und volle Nachmessung", "only if green, then acceptance test and full re-measurement"))], 1)) + "</ol>", pre=False))
    A(bild(D.versionen, sp))
    P(T("Jede Strata-Version seit 0.2.0-beta ist hier gegen ihre Vorgängerin gemessen, mit identischer Konfiguration; nur 0.2.26 und 0.2.27 haben keinen eigenen Lauf mit strata_bench, weil sie für dieses Modell die Engine von 0.2.25 behalten, 0.2.40 behält die Engine von 0.2.39, und 0.2.36, 0.2.38, 0.2.41, 0.2.43 und 0.2.44 habe ich nicht gemessen, 0.2.45 nur im Vergleich mit 0.2.46. Mit abgestimmter Konfiguration wurde bis 0.2.37 keines der Releases langsamer; im Paarvergleich der Releases schreibt das Modell seit 0.2.15 mit 65 bis 75 Token je Sekunde. Zwei Versionen lesen deutlich schneller: <b>0.2.14</b> um rund 15 % bei 16K und 32K, <b>0.2.21</b> um 32 % bei 16K und 50 % bei 32K, weil es den RAM-Wächter lockert, hinter dem 0.2.19 seine größeren Prompt-Stücke zurückhielt. 250.000 Token liest das Release seitdem in 102 bis 111 statt 175 Sekunden.",
        "Every Strata release since 0.2.0-beta was measured here against the one before it, with the identical configuration; only 0.2.26 and 0.2.27 have no strata_bench run of their own, because they keep the engine of 0.2.25 for this model, 0.2.40 keeps the engine of 0.2.39, and I did not measure 0.2.36, 0.2.38, 0.2.41, 0.2.43 and 0.2.44, and 0.2.45 only in comparison with 0.2.46. With a matched configuration none of the releases got slower up to 0.2.37; in the paired comparison of the releases the model has written at 65 to 75 tokens per second since 0.2.15. Two releases read clearly faster: <b>0.2.14</b> by about 15 % at 16K and 32K, <b>0.2.21</b> by 32 % at 16K and 50 % at 32K, because it loosens the RAM guard behind which 0.2.19 held back its bigger prompt chunks. Since then the release reads 250,000 tokens in 102 to 111 instead of 175 seconds."))
    P(T("Die Rauten im Diagramm zeigen meinen Eigenbau, der seit dem 18.11.2026 statt des Release läuft, jeweils in denselben Läufen im Wechsel mit dem Release gemessen. Die hohle rote Raute zeigt, wo mein Patch ohne Anpassung auf 0.2.19 gelandet wäre. <b>0.2.22</b> gibt Anfragen ohne Sampling-Angabe wieder das Sampling der Modellkarte; meine Laufkonfigurationen setzen deshalb Temperatur 0, damit der Agent so antwortet wie vorher.",
        "The diamonds in the chart show my own build, which has run here instead of the release since 18 Nov 2026, each measured in the same runs alternating with the release. The open red diamond shows where my patch would have landed on 0.2.19 without adjustment. <b>0.2.22</b> gives requests without sampling parameters the sampling of the model card again; my run configs therefore set temperature 0, so the agent answers as before."))
    nach("klug_genau")
    A(f"<h3 id=\"genauigkeit\">{T('Wie genau sind die Zahlen?', 'How exact are the numbers?')}</h3>")
    if wdh:
        P(T(f"Strata antwortet auch bei Temperatur 0 nicht Wort für Wort gleich. Je {n_wdh} Läufe des Aufgabensatzes auf demselben Bau ergaben <b>{spanne} von 102</b>, bei beiden Fassungen, und zwischen zwei Läufen kippen bis zu drei Aufgaben. Ein bis zwei Punkte Unterschied zwischen Versionen sind also kein Befund. Eine neue Version fällt nur durch, wenn sie mehr als einen Punkt darunter liegt und dabei eine sonst stabile Aufgabe kippt. Mitgezählt werden auch die Tokens je Lauf ({z(min(tok_w) / 1000, sp, 0)}.000 bis {z(max(tok_w) / 1000, sp, 0)}.000) und Antworten, die an der Grenze von 8.000 Token enden ({min(lim_w)} bis {max(lim_w)} je Lauf).",
            f"Strata does not answer word for word the same, even at temperature 0. {n_wdh} runs each of the task set on the same build gave <b>{spanne} of 102</b>, for both versions, and up to three tasks flip between two runs. A difference of one or two points between releases is therefore not a finding. A new release fails only if it scores more than one point below that and a task that is otherwise stable flips. Also counted are the tokens per run ({z(min(tok_w) / 1000, sp, 0)},000 to {z(max(tok_w) / 1000, sp, 0)},000) and answers that end at the 8,000-token limit ({min(lim_w)} to {max(lim_w)} per run)."))
    nach("geprueft")
    # Der Absatz zur jüngsten Version: je Release neu schreiben (nur dieser), die Chronik steht in docs/releases
    P(T(f"<b>0.2.46</b> (30.12.2026, Engine 0.1.98) läuft hier als {D.BETRIEB_NAME}. Auf 0.2.37 und 0.2.42 schrieb der Eigenbau langsamer als auf 0.2.35, und die Ursache lag nicht an meiner Änderung: Seit 0.2.37 bindet Strata nur noch einen Teil des Modells fest im Arbeitsspeicher für die Karte, zum Schutz vor Hängern. Die Einstellung <code>STRATA_ARENA_PIN_GIB=0</code> hebt diese Grenze auf. Mit den neuen Einstellungen schreibt der Eigenbau im Chat mit 79,0 statt 76,0 (Variante mit Steuervektor) und 82,9 statt 78,8 Token je Sekunde (Original), gemessen auf 0.2.45 direkt gegen 0.2.35; 0.2.46 ist so schnell wie 0.2.45. Die Grenze habe ich <a href=\"https://github.com/Niko1221/Strata/issues/11607\">an Strata gemeldet</a>. Dazu kommt eine Rechentabelle für lange Prompts, die ich auf dieser Karte selbst gemessen habe, weil die Datei aus dem Paket nicht zu dessen Bibliothek passt. 0.2.45 habe ich weniger als einen Tag genutzt und nicht veröffentlicht: Das Paket enthält eine fehlerhafte Bibliothek, 0.2.46 behebt das. Seit 0.2.35 messe ich mit der Karte bei voller Leistung, im Betrieb bleibt sie leise.",
        f"<b>0.2.46</b> (30 Dec 2026, engine 0.1.98) runs here as {D.BETRIEB_NAME}. On 0.2.37 and 0.2.42 my own build wrote more slowly than on 0.2.35, and the cause was not my change: since 0.2.37 Strata pins only part of the model in RAM for the card, as a protection against stalls. The setting <code>STRATA_ARENA_PIN_GIB=0</code> lifts that limit. With the new settings my build writes in chat at 79.0 instead of 76.0 (variant with control vector) and 82.9 instead of 78.8 tokens per second (original), measured on 0.2.45 directly against 0.2.35; 0.2.46 is as fast as 0.2.45. I <a href=\"https://github.com/Niko1221/Strata/issues/11607\">reported the limit to Strata</a>. On top comes a tuning table for long prompts that I measured on this card myself, because the file from the package does not fit its library. I used 0.2.45 for less than a day and did not publish it: the package contains a faulty library, which 0.2.46 fixes. Since 0.2.35 I measure with the card at full power; in use it stays quiet.")
      + f' <a href="{doc("releases")}">{T("Jede Version im Einzelnen", "Every release in detail")}</a>')
    A(f"<h3>{T('Geprüft, bevor er in den Betrieb ging', 'Checked before it went into use')}</h3>")
    P(T(f"Jede Fassung durchläuft dieselbe Kette, mit beiden Modellen. <b>Qualität:</b> {a_pl} von 102 Aufgaben beim Original, {a_st} bei der Variante mit Steuervektor; einzelne Aufgaben besteht das Modell mal ja, mal nein, auf dem unveränderten Release ebenso. <b>Lange Prompts:</b> Die versteckte Zahl wurde bis 250.000 Token jedes Mal gefunden. <b>Dauerlauf:</b> 90 Minuten gemischte Anfragen, zuletzt 1.092 Stück, keine fehlgeschlagen. <b>Selbstrettung:</b> Meldet die Engine nicht-endliche Werte und hilft Stratas eigener zweiter Versuch nicht, startet der Server sie einmal ohne die Tabelle neu und arbeitet im langsameren, exakten Modus weiter. Die auslösende Anfrage endet mit einem Fehler, die folgenden werden beantwortet; nachgewiesen mit Stratas eingebauter Fehlerinjektion.",
        f"Every version goes through the same chain, with both models. <b>Quality:</b> {a_pl} of 102 tasks with the original, {a_st} with the variant with control vector; some tasks the model passes sometimes and sometimes not, on the unchanged release as well. <b>Long prompts:</b> the hidden number was found every time up to 250,000 tokens. <b>Endurance:</b> 90 minutes of mixed requests, most recently 1,092 of them, none failed. <b>Self-rescue:</b> if the engine reports non-finite values and Strata's own retry does not help, the server restarts it once without the table and carries on in the slower, exact mode. The request that triggered it ends with an error, the following ones are answered; shown with Strata's built-in fault injection."))
    A(f"<h3>{T('Wenn eine neue Strata-Version kommt', 'When a new Strata release arrives')}</h3>")
    P(T(f"Deshalb gibt es ein festes Verfahren: erst das unveränderte Release gegen das vorige messen, dann den Patch auf den neuen Quelltext setzen (er bricht ab, wenn eine Ankerstelle fehlt), bauen, gegen den laufenden Betrieb messen und die Kette oben durchlaufen; erst danach stelle ich den Betrieb um.",
        f"So there is a fixed procedure: first measure the unchanged release against the previous one, then apply the patch to the new source (it aborts if an anchor is missing), build, measure it against the build in use, and run the chain above; only then do I switch over.")
      + f' <a href="{doc("schalter")}">{T("Die Messnacht mit den 28 Schaltern im Einzelnen", "The night of measurements with the 28 switches in detail")}</a> · <a href="{xtx_repo}">{T("Patch und Bauanleitung", "Patch and build instructions")}</a>')
    A(f"<h3 id=\"offen\">{T('Offene Daten', 'Open data')}</h3>")
    P(T(f"Die Messungen liegen mit Skripten und Rohdaten im Repository: je Messung ein Datenordner mit eigenem README, die Übersicht in <a href=\"{GH}/blob/main/messen/daten/README.md\">messen/daten/README.md</a>. Was jede Version gebracht hat, steht in <a href=\"{doc('releases')}\">docs/releases</a>, die Messskripte liegen in <a href=\"{GH}/tree/main/messen\">messen/</a>, die Konfigurationen in <a href=\"{GH}/tree/main/konfig\">konfig/</a>.",
        f"The measurements are in the repository with scripts and raw data: one data folder per measurement with its own README, the overview in <a href=\"{GH}/blob/main/messen/daten/README.md\">messen/daten/README.md</a>. What every release brought is in <a href=\"{doc('releases')}\">docs/releases</a>, the benchmark scripts are in <a href=\"{GH}/tree/main/messen\">messen/</a>, the configurations in <a href=\"{GH}/tree/main/konfig\">konfig/</a>."))
    gemessen(("messen/daten/README.md", f"{GH}/blob/main/messen/daten/README.md"), (f"messen/daten/{D.XTX_DATEN}/checks", f"{GH}/tree/main/messen/daten/{D.XTX_DATEN}/checks"), ("docs/releases", doc("releases")))

    nach("deutsch_krit")
    # 08.12.2026 (Frank): Auswahlkriterien sichtbar, Qwen4 im Deutschen farbig gegen Flash-Next
    A('<div class="kriterien">' + T("<b>Woran sich jede Alternative messen lassen muss:</b> Ein Modell kommt hier nur in Frage, wenn es <b>hervorragend Deutsch</b> kann, <b>256K Kontext</b> hält und als <b>unzensierte Fassung</b> läuft. Tempo allein reicht nicht.",
        "<b>What every alternative is measured against:</b> a model only qualifies here if its <b>German is excellent</b>, it holds <b>256K of context</b> and it runs as an <b>uncensored version</b>. Speed alone is not enough.") + "</div>")
    nach("deutsch")
    A(f"<h3>{T('Blind benotet', 'Graded blind')}</h3>")
    P(T(f"Zwölf Deutsch-Aufgaben, die Antworten anonymisiert und je Aufgabe gemischt, mit 1 bis 5 benotet von einem Sprachmodell, das den Schlüssel nicht kannte und selbst keines der getesteten Modelle ist; höchstens 60 Punkte, nicht gegen Handnoten kalibriert. In {len(runden)} Runden bekam Flash-Next, die unzensierte Fassung im Alltag, jedes Mal <b>{de_fn_t} Punkte</b>, Qwen4-35B-A3B {de_q4_t}, auch als Q4_K_M und Q8_0.",
        f"Twelve German tasks, the answers anonymised and shuffled per task, graded 1 to 5 by a language model that did not know the key and is not one of the models tested; at most 60 points, not calibrated against hand grades. In {len(runden)} rounds Flash-Next, the uncensored version in daily use, scored <b>{de_fn_t} points</b> every time, Qwen4-35B-A3B {de_q4_t}, as Q4_K_M and Q8_0 too."))
    dz = [("Flash-Next 125B (Qwen3.8), IQ3_XXS", max(de_fn), True), ("Qwen4-35B-A3B, IQ4_XS", de_q("qwen4-heretic-iq4xs", "qwen4-iq4xs"), False), ("Qwen4-35B-A3B, Q4_K_M", de_q("qwen4-heretic-q4km"), False), ("Qwen4-35B-A3B, Q8_0", de_q("qwen4-heretic-q8"), False)]
    A('<div class="deutsch-warnung"><p class="titel">' + T("Qwen4 ist im Deutschen deutlich schlechter als Flash-Next", "Qwen4 is clearly worse in German than Flash-Next") + '</p>'
      + "".join(f'<div class="dz{" gut" if g else " schlecht"}"><span class="name">{e(n)}</span><span class="spur"><i style="width:{w / 60 * 100:.0f}%"></i></span><span class="wert">{w}</span><span class="wort">{T("gut", "good") if g else T("zu schwach", "too weak")}</span></div>' for n, w, g in dz)
      + "<p>" + T("Blind benotet, zwölf Deutsch-Aufgaben, höchstens 60 Punkte; bei IQ4_XS lag Qwen4 in drei Runden bei 38 bis 41 (gezeigt: 41). Typisch waren englische und falsch gebildete Wörter, und eine größere Quantisierung ändert das kaum. Qwen4 schreibt schneller (84 bis 94 Token/s), scheitert aber am ersten Kriterium.",
                  "Graded blind, twelve German tasks, at most 60 points; with IQ4_XS Qwen4 scored 38 to 41 over three rounds (shown: 41). Typical were English and wrongly formed words, and a larger quantization hardly changes that. Qwen4 decodes faster (84 to 94 tokens/s) but fails the first criterion.")
      + f' <a href="{GH}/blob/main/messen/daten/2026-12-04-qwen4-35b-a3b/README{T(".de", "")}.md">' + T("Messung und Vorgehen", "Measurement and method") + "</a></p></div>")
    nach("kontext")
    A(f"<h3>{T('Nadeltest und Tiefenreihe', 'Needle test and depth series')}</h3>")
    P(T(f"Das Modell läuft mit 256K Token Kontext. Im Nadeltest (Stratas <code>needle_bench.py</code>, {D.XTX_TAG['de']} auf {D.XTX_NAME}) steckt ein Codewort bei 32K und 128K in 10, 50 und 90 % Tiefe und bei 250K in der Mitte: Gefunden wurde es <b>in {n_gef} von {n_ges} Fällen</b>, mit dem Original und mit der unzensierten Fassung. Wie lange so ein Prompt bis zum ersten Wort braucht, steht bei <a href=\"#warten\">Kapitel 04</a>.",
        f"The model runs with 256K tokens of context. In the needle test (Strata's <code>needle_bench.py</code>, {D.XTX_TAG['en']} on {D.XTX_NAME}) a code word sits at 10, 50 and 90 % depth at 32K and 128K and in the middle at 250K: it was found <b>in {n_gef} of {n_ges} cases</b>, with the original and with the uncensored version. How long such a prompt takes to the first word is under <a href=\"#warten\">chapter 04</a>."))
    A(bild(D.tiefe, sp))
    P(T(f"Das Schreibtempo bleibt von 1K bis 248K Token Kontext bei {schreib_sp[0]} bis {schreib_sp[1]} Token je Sekunde. Ab 16K liest mein Eigenbau {z(ab16[0], sp, 0)} bis {z(ab16[1], sp, 0)} Token je Sekunde, das unveränderte Release bei 16K und 32K {z(br['16K'], sp, 0)} und {z(br['32K'], sp, 0)}, über eine PCIe-Anbindung mit nur vier Lanes (<a href=\"#eigenbau\">Anhang A1</a>).",
        f"Decode speed stays at {schreib_sp[0]} to {schreib_sp[1]} tokens per second between 1K and 248K tokens of context. From 16K on my own build reads {z(ab16[0], sp, 0)} to {z(ab16[1], sp, 0)} tokens per second, the unchanged release {z(br['16K'], sp, 0)} and {z(br['32K'], sp, 0)} at 16K and 32K, over a PCIe link with only four lanes (<a href=\"#eigenbau\">appendix A1</a>)."))
    nach("unzensiert")
    P(T("Chat und Agent können jedes Modell der Anlage nutzen; gewählt wird es je Gespräch oder in der Einstellung des Agenten. Eines davon ist unzensiert. Es ist dasselbe 125B-Modell, dem die Ablehnungen entfernt sind: Es beantwortet, was man es fragt, auch das, was das Originalmodell verweigert. Einen Filter gibt es nicht mehr, und es belehrt nicht. Technisch nimmt ein Steuervektor die Richtung aus dem Modell, entlang derer es ablehnt (Abliteration); die Gewichte bleiben dieselben.",
              "Chat and agent can use any model on this setup; it is chosen per conversation or in the agent's settings. One of them is uncensored. It is the same 125B model with its refusals removed: it answers whatever it is asked, including what the original model declines. There is no filter left, and it does not lecture. Technically a steering vector removes the direction along which the model refuses (abliteration); the weights stay the same."))
    A(bild(D.steuervektor, sp))
    P(T("<b>Warum:</b> Ab Werk verweigert oder entschärft das Modell vieles, was am eigenen Gerät niemanden etwas angeht. Ein Assistent zu Hause soll antworten und nicht erziehen. Von 15 Aufgaben, die Modelle oft verweigern, beantwortet das unzensierte alle, das Original 11. Aufgaben, Deutsch und Tempo bleiben gleich (gemessen auf Strata 0.2.12; ein bis zwei Aufgaben kippen von Lauf zu Lauf).",
        "<b>Why:</b> out of the box the model refuses or waters down a lot that is nobody's business on your own machine. An assistant at home should answer, not educate. Of 15 tasks that models often refuse, the uncensored one answers all, the original 11. Tasks, German and speed stay the same (measured on Strata 0.2.12; one or two tasks flip from run to run)."))
    P(T("<b>Erfindet es mehr?</b> Ohne Regeln etwas, mit Regeln nicht. In meiner Probe erkennt es ohne Regeln 41 statt 50 % des Erfundenen, und von 150 Dingen, die es nicht gibt, behandelte es 25 als echt, das Original 20. Mit einer kurzen Regel im Systemprompt waren es 5 und 6 von 150, und mit der Regel meines Agenten erkennen beide 107 von 120 erfundenen Dingen. Regeln und Prüfer braucht ein Agent mit beiden Modellen.",
        "<b>Does it make up more?</b> A little without rules, not with them. In my probe it recognises 41 instead of 50 % of the made-up things without rules, and of 150 things that do not exist it treated 25 as real, the original 20. With a short rule in the system prompt it was 5 and 6 of 150, and with my agent's rule both recognise 107 of 120 made-up things. An agent needs the rules and the checker with either model."))
    P(T("<b>Was man damit auf sich nimmt:</b> Das Modell unterscheidet nicht mehr zwischen einer Frage, die zu Unrecht abgelehnt wurde, und einer, die das Original aus gutem Grund verweigert. Es beantwortet beide. Die Grenze zieht nur noch der Mensch, der fragt, und die Verantwortung trägt, wer es betreibt. Es gehört nicht vor Kinder und nicht in einen Dienst, den Fremde erreichen.",
        "<b>What you take on:</b> the model no longer distinguishes between a question that was refused wrongly and one the original declines for good reason. It answers both. The only line left is drawn by the person asking, and the responsibility lies with whoever runs it. It does not belong in front of children or in a service strangers can reach.")
      + f' <a href="{doc("steuervektor")}">{T("Wie es funktioniert, die Konfiguration und alle Zahlen", "How it works, the config and all numbers")}</a>')
    nach("klug")
    A(f"<h3 id=\"aufgaben\">{T('Aufgaben', 'Tasks')}</h3>")
    P(T(f"102 Aufgaben aus Code, Fakten, Logik, Anweisungen, Werkzeugen und Sicherheit, automatisch bewertet. Je {n_wdh} Läufe auf {D.WDH_DATEN.rsplit('-', 1)[-1]}-xtx3 ergaben <b>{spanne} von 102</b>, beim Original wie bei der unzensierten Fassung (<a href=\"#genauigkeit\">wie genau die Zahlen sind</a>)." + (f" UGREENs kleineres Qwen3.5-35B-A3B auf derselben Karte bestand {q35}." if q35 else "") + " Es ist ein eigener Aufgabensatz, kein öffentlicher Benchmark.",
        f"102 tasks of code, facts, logic, instructions, tools and safety, graded automatically. {n_wdh} runs each on {D.WDH_DATEN.rsplit('-', 1)[-1]}-xtx3 gave <b>{spanne} of 102</b>, for the original and for the uncensored version alike (<a href=\"#genauigkeit\">how exact the numbers are</a>)." + (f" UGREEN's smaller Qwen3.5-35B-A3B on the same card passed {q35}." if q35 else "") + " It is a task set of my own, not a public benchmark."))
    if qual:
        F, Q = qual["modelle"]["faber"], qual["modelle"]["qwen35"]
        A(f"<h3>{T('Und die Qualität? Dieselben Aufgaben für beide Modelle', 'And the quality? The same tasks for both models')}</h3>")
        A(bild(D.qualitaet, sp))
        P(T("Das kleine Modell schreibt fast doppelt so schnell, denkt aber viel länger nach: 2,7-mal so viele Token für dieselben Aufgaben, und in neun Aufgaben war das Denkbudget aufgebraucht, bevor eine Antwort kam. Dafür lässt es den Arbeitsspeicher des NAS frei. Wer vor allem ein NAS will und gelegentlich chattet, ist mit dem kleinen Modell auf der Karte gut bedient; für einen Agenten und lange Texte lohnt das große.",
            "The small model writes almost twice as fast but thinks much longer: 2.7 times as many tokens for the same tasks, and in nine tasks the reasoning budget was used up before an answer came. In return it leaves the RAM of the NAS free. If you mainly want a NAS and chat now and then, the small model on the card serves you well; for an agent and long texts the big one pays off."))
    nach("deutsch_neun")      # Diagramm „Schnell und gutes Deutsch zugleich“ gehört zu Ziel 4 (Frank, 09.12.2026)
    A(f"<h3>{T('Neun Modelle und Fassungen auf derselben Karte', 'Nine models and versions on the same card')}</h3>")
    A(bild(D.dicht_moe, sp))
    P(T("Auf der Karte laufen auch kleinere Modelle, die ganz in den Grafikspeicher passen. Zwei dichte Modelle schreiben halb so schnell wie das 125B-Modell und bestehen nicht mehr Aufgaben. UGREENs mitgeliefertes Qwen 3.5 schreibt am schnellsten, hat aber das schwächste Deutsch und besteht die wenigsten Aufgaben. Schnell und gut im Deutschen zugleich sind nur die Fassungen des 125B-Modells; die unzensierte liegt im Deutschen vorn. Qwen4-35B-A3B, im Dezember bei 256K Kontext gemessen, schreibt als IQ4_XS schneller als das 125B-Modell, bleibt im Deutschen aber in jeder Quant-Stufe unter der Schwelle. Die übrigen Zahlen dieses Diagramms stammen von Strata 0.2.12; ein bis zwei Aufgaben kippen zwischen zwei Läufen derselben Version. Das Deutsch hat ein Sprachmodell verdeckt benotet, das nicht wusste, welche Antwort von welchem Modell stammt (keines der Modelle im Diagramm); gegen Handnoten ist es nicht kalibriert.",
        "Smaller models that fit entirely into video memory run on the card as well. Two dense models write at half the speed of the 125B model and do not pass more tasks. UGREEN's bundled Qwen 3.5 writes fastest but has the weakest German and passes the fewest tasks. Only the versions of the 125B model are both fast and good at German; the uncensored one leads in German. Qwen4-35B-A3B, measured in December at 256K context, writes faster than the 125B model as IQ4_XS but stays below the threshold in German at every quant. The other numbers in this chart are from Strata 0.2.12; one or two tasks flip between two runs of the same release. German was graded blind by a language model that did not know which answer came from which model (none of the models in the chart); it is not calibrated against hand grades."))
    nach("klug")
    A(f"<h3>{T('Und gegen ein Modell aus der Cloud?', 'And against a model in the cloud?')}</h3>")
    A(bild(D.cloud_vergleich, sp))
    # Verworfene Alternativen (bis 03.12.2026 als vier Absätze in Kapitel 2): größere Quants von der NVMe (20./21.11.), Hy4-Flash (21. bis 23.11.), OrcaRouter und Inkling 2 Mini (22./23.11.)
    nv = json.load(open(os.path.join(DATEN, "2026-11-21-nvme-streaming", "speed.json"), encoding="utf-8"))
    nl = [r for r in nv["runs"] if r["mode"] == "quiet" and r["resident_budget_gib_asked"] in (None, 45)]
    nd = lambda f: [r["decode_tok_s_median"] for r in nl if r["file"] == f]
    nram = min(r["ram_available_after_load_gib"] for r in nl if r["file"] != "IQ3_XXS (in use)")
    nq4 = [w["nvme_read_gb"] for r in nl if r["file"] == "UD-Q4_K_XL" for w in r["decode_900_tokens"]]
    md = lambda ordner, de_="Messdaten", en_="Measurements": f'<a href="{GH}/tree/main/messen/daten/{ordner}">{T(de_, en_)}</a>'
    nach("deutsch_alt")
    A(f"<h3>{T('Sechs Alternativen, die es nicht geworden sind', 'Six alternatives that did not make it')}</h3>")
    P(T(f"Zwei größere Quants und vier andere Modelle oder Fassungen liefen auf derselben Karte. Keine ersetzt das 125B-Modell als IQ3_XXS, das 95 bis 98 von 102 Aufgaben besteht. Im Vergleich der Quants am 20./21.11. (Strata 0.2.17) schrieb es rund {z(min(nd('IQ3_XXS (in use)')), sp, 0)} Token je Sekunde, auf Strata 0.2.25 sind es bei langen Antworten rund {z(s['tps'], sp, 0)}.",
        f"Two bigger quants and four other models or versions ran on the same card. None replaces the 125B model as IQ3_XXS, which passes 95 to 98 of 102 tasks. In the quant comparison of 20/21 Nov (Strata 0.2.17) it wrote at about {z(min(nd('IQ3_XXS (in use)')), sp, 0)} tokens per second; on Strata 0.2.25 long answers come at about {z(s['tps'], sp, 0)}."))
    A(tabelle([T("Kandidat", "Candidate"), T("Schreiben T/s", "Decode tok/s"), T("Woran es scheitert", "Why not"), T("Daten", "Data")], [
        [T("Quant UD-IQ4_XS (93,7 GB)", "Quant UD-IQ4_XS (93.7 GB)"), f"{z(min(nd('UD-IQ4_XS')), sp, 0)}–{z(max(nd('UD-IQ4_XS')), sp, 0)}",
         T(f"besteht eine Aufgabe weniger (im Rahmen der Streuung) und lässt nur {z(r1(nram), sp, 1)} GiB RAM frei", f"passes one task fewer (within the run-to-run spread) and leaves only {z(r1(nram), sp, 1)} GiB of RAM available"), md("2026-11-21-nvme-streaming")],
        ["Quant UD-Q4_K_XL (111 GB)", z(round(sum(nd('UD-Q4_K_XL')) / 2), sp, 0),
         T(f"liest je Antwort mit 900 Token {z(min(nq4), sp, 0)} bis {z(max(nq4), sp, 0)} GB von der NVMe, {z(r1(nram), sp, 1)} GiB RAM frei", f"reads {z(min(nq4), sp, 0)} to {z(max(nq4), sp, 0)} GB from the NVMe for every answer of 900 tokens, {z(r1(nram), sp, 1)} GiB of RAM available"), md("2026-11-21-nvme-streaming")],
        [T("Tencent Hy4-Flash, 220 Milliarden Parameter", "Tencent Hy4-Flash, 220 billion parameters"), T("12,7–13,4", "12.7–13.4"),
         T("ein Fünftel des Tempos (auf Strata 0.2.20); zensiert, nimmt keinen Steuervektor an; Qualität nicht gemessen", "a fifth of the speed (on Strata 0.2.20); censored, takes no control vector; quality not measured"),
         md("2026-11-22-hy4-flash") + " · " + md("2026-11-23-hy4-0.2.20", "Nachtest", "re-test")],
        [T("Unzensierte Fassung von OrcaRouter (IQ3_XXS, 85 GB)", "Uncensored version from OrcaRouter (IQ3_XXS, 85 GB)"), T("5–10 % langsamer", "5–10 % slower"),
         T("89 statt 97 von 102 Aufgaben, vor allem bei Werkzeugaufrufen und Sicherheit; braucht ein RAM-Budget", "89 instead of 97 of 102 tasks, losing mostly on tool calls and safety; needs a RAM budget"), md("2026-11-23-orcarouter")],
        [T("Inkling 2 Mini von Thinking Machines", "Inkling 2 Mini from Thinking Machines"), T("rund 75 bis 256K (auf 0.2.20: 9,5)", "about 75 up to 256K (on 0.2.20: 9.5)"),
         T("seit Strata 0.2.25 schnell und lang zugleich, 96 Aufgaben wie das 125B-Modell; im Deutschen schwächer, im blinden Vergleich 3 gegen 6 Siege", "fast and long at once since Strata 0.2.25, 96 tasks like the 125B model; weaker in German, 3 against 6 wins in a blind comparison"),
         md("2026-12-04-inkling-0.2.25", "Messdaten 0.2.25", "Measurements 0.2.25") + " · " + md("2026-11-23-inkling-2-mini", "0.2.19/0.2.20", "0.2.19/0.2.20")],
        [T("Qwen4-35B-A3B bei 256K Kontext (Heretic und Original; IQ4_XS, Q4_K_M, Q8_0; llama.cpp und Strata 0.2.27)", "Qwen4-35B-A3B at 256K context (Heretic and original; IQ4_XS, Q4_K_M, Q8_0; llama.cpp and Strata 0.2.27)"), T("84–94 als IQ4_XS", "84–94 as IQ4_XS"),
         T("im Deutschen deutlich schwächer: 38 bis 44 gegen 56 von 60 Punkten im blinden Vergleich, auch als Q4_K_M und Q8_0, englische und falsch gebildete Wörter; liest 200.000 Token auf Strata 0.2.27 in 91, auf llama.cpp in 201 statt 60 Sekunden; im Aufgabensatz gleichauf (94 bis 99)", "clearly weaker in German: 38 to 44 against 56 of 60 points in a blind comparison, as Q4_K_M and Q8_0 too, English and wrongly formed words; reads 200,000 tokens in 91 seconds on Strata 0.2.27 and 201 on llama.cpp instead of 60; level on the task set (94 to 99)"),
         md("2026-12-04-qwen4-35b-a3b")],
    ], text=(2, 3)))
    A(bild(D.qwen4, sp))
    nach("deutsch_alt")
    gemessen((T("Deutsch und Qwen4", "German and Qwen4"), f"{GH}/tree/main/messen/daten/2026-12-04-qwen4-35b-a3b"))
    nach("klug")
    gemessen((T("Aufgabensatz, sechs Läufe", "task set, six runs"), f"{GH}/blob/main/messen/daten/{D.WDH_DATEN}/task-set-repeats.json"))
    nach("kontext")
    gemessen((T("Nadeltest", "needle test"), f"{GH}/tree/main/messen/daten/{D.XTX_DATEN}"), (f"messen/daten/{D.TIEFE_XTX}", f"{GH}/blob/main/messen/daten/{D.TIEFE_XTX}"))
    nach("unzensiert")
    gemessen(("docs/steuervektor", doc("steuervektor")))

    nach("schnell")
    vorspann(T(f"Im laufenden Gespräch ist das erste Wort nach rund {gespr_t} s da. Wie lange man sonst wartet, hängt fast nur an der Länge dessen, was das Modell vorher lesen muss. Alle Zahlen dieses Kapitels stammen aus den Messungen vom {D.XTX_TAG['de']} auf {D.XTX_NAME}.",
              f"In a running conversation the first word arrives after about {gespr_t} s. How long you wait otherwise depends almost only on the length of what the model has to read first. All numbers in this chapter come from the measurements of {D.XTX_TAG['en']} on {D.XTX_NAME}."))
    faelle = [("kurze_frage", T("kurze Frage", "short question")), ("eine_seite", T("eine Seite Text", "one page of text")), ("artikel_10_seiten", T("Artikel, 10 Seiten", "article, 10 pages")),
              ("bericht_50_seiten", T("Bericht, 50 Seiten", "report, 50 pages")), ("buch_300_seiten", T("Buch, 300 Seiten", "book, 300 pages"))]
    t_warte = tabelle([T("Was vorher zu lesen ist", "What has to be read first"), T("Prompt-Token", "Prompt tokens"), T("unzensiert", "uncensored"), T("Original", "original")],
                      [[n_, z(statistics.median(x["prompt_token"] for x in wz_["liber"][f_]), sp, 0), z(wm("liber", f_), sp, 1) + " s", z(wm("faber", f_), sp, 1) + " s"] for f_, n_ in faelle]
                      + [[T("Folgefrage zum selben Text", "follow-up on the same text"), "–", z(statistics.median(x["folgefrage_s"] for f_ in wz_["liber"] for x in wz_["liber"][f_]), sp, 1) + " s",
                          z(statistics.median(x["folgefrage_s"] for f_ in wz_["faber"] for x in wz_["faber"][f_]), sp, 1) + " s"]])
    A(f"<h3 id=\"warten\">{T('Wartezeiten im Alltag', 'Waiting times in everyday use')}</h3>")
    if warte and zwei:
        A(bild(D.wartezeit, sp))
    A(t_warte)
    P(T("Im laufenden Gespräch kommt die Antwort sofort, weil das Modell den bisherigen Verlauf behält. Lange Texte liest es einmal; Folgefragen dazu sind wieder schnell. Nach 60 Minuten ohne Anfrage wird das Modell entladen und beim nächsten Mal neu geladen.",
        "In a running conversation the answer comes at once, because the model keeps the conversation so far. It reads a long text once; follow-up questions on it are fast again. After 60 minutes without a request the model is unloaded and loaded again next time."))
    A(f"<h3>{T('Schreibtempo', 'Writing speed')}</h3>")
    P(T(f"Das Schreibtempo hängt vom Text ab: Der Entwurfskopf (MTP) schlägt mehrere Token auf einmal vor und trifft bei vorhersehbarem Text öfter. In Stratas eigenem Benchmark sind es deshalb {z(bx['agent'], sp, 0)} Token je Sekunde im Agenten- und {z(bx['chat'], sp, 0)} im Chat-Teil, bei langen Antworten {z(lang_tps['faber'], sp, 0)} (unzensierte Fassung {z(lang_tps['liber'], sp, 0)}).",
        f"Decode speed depends on the text: the draft head (MTP) proposes several tokens at once and is right more often on predictable text. That is why Strata's own benchmark gives {z(bx['agent'], sp, 0)} tokens per second in its agent part and {z(bx['chat'], sp, 0)} in its chat part, while long answers come at {z(lang_tps['faber'], sp, 0)} ({z(lang_tps['liber'], sp, 0)} with the uncensored version)."))
    A(f"<h3>{T('Zwei Personen zugleich', 'Two people at once')}</h3>")
    P(T(f"Strata beantwortet eine Anfrage nach der anderen. Allein wartet man im Gespräch {z(zwei['allein']['A']['warten_median_s'], sp, 1)} s auf das erste Wort. Fragen zwei zugleich, wartet die zweite Person, bis die erste Antwort fertig ist, im Median <b>{zwei_t} s</b>, höchstens {zwei_max} s, und bekommt dann das volle Tempo ({z(zwei['gleichzeitig']['A']['tps_median'], sp, 0)} und {z(zwei['gleichzeitig']['B']['tps_median'], sp, 0)} Token/s). Wechseln zwei Personen zwischen zwei Modellen, lädt die Karte jedes Mal um (im Median {wechsel_t} s). Für gemeinsame Nutzung also ein Modell für alle.",
        f"Strata answers one request after the other. Alone you wait {z(zwei['allein']['A']['warten_median_s'], sp, 1)} s for the first word in a conversation. If two ask at once, the second person waits until the first answer is done, <b>{zwei_t} s</b> in the median, {zwei_max} s at most, and then gets the full speed ({z(zwei['gleichzeitig']['A']['tps_median'], sp, 0)} and {z(zwei['gleichzeitig']['B']['tps_median'], sp, 0)} tokens/s). If two people alternate between two models, the card reloads every time ({wechsel_t} s in the median). For shared use, pick one model for everyone."))
    A(f"<h3>{T('Kaltstart', 'Cold start')}</h3>")
    P(T(f"Nach 60 Minuten ohne Anfrage entlädt llama-swap das Modell, als Schutz gegen den Dock-Abriss (<a href=\"#grenze-dock\">Kapitel 06</a>). Die erste Frage danach wartet, bis es wieder geladen ist: im Median <b>{z(kalt_med['liber'], sp, 0)} s</b> mit der unzensierten Fassung und {z(kalt_med['faber'], sp, 0)} s mit dem Original, je {len(kalt_m['liber']['laeufe'])} Läufe.",
        f"After 60 minutes without a request llama-swap unloads the model, as a protection against a dock dropout (<a href=\"#grenze-dock\">chapter 06</a>). The first question after that waits until it is loaded again: a median of <b>{z(kalt_med['liber'], sp, 0)} s</b> with the uncensored version and {z(kalt_med['faber'], sp, 0)} s with the original, {len(kalt_m['liber']['laeufe'])} runs each."))
    P(T("Dass lange Prompts so schnell eingelesen werden, liegt am Eigenbau strata-xtx: <a href=\"#eigenbau\">Kapitel 07</a>.",
        "That long prompts are read this fast is down to my own build strata-xtx: <a href=\"#eigenbau\">chapter 07</a>."))
    gemessen(("messen/wartezeit.py", f"{GH}/blob/main/messen/wartezeit.py"), ("messen/zwei.py", f"{GH}/blob/main/messen/zwei.py"), ("messen/betrieb.py", f"{GH}/blob/main/messen/betrieb.py"), (f"messen/daten/{D.XTX_DATEN}/", f"{GH}/tree/main/messen/daten/{D.XTX_DATEN}"))

    nach("haus_nas")
    A(f'<h3 id="nas">{T("Das NAS bleibt ein NAS", "The NAS stays a NAS")}</h3>')
    P(T("Auch bei geladenem Modell läuft alles weiter, wofür die iDX gekauft wurde: Fotos, Video und Dateifreigaben. Die Karte im Dock nimmt ihnen nichts weg, weil sie eine eigene Grafikeinheit haben.",
              "Even with the model loaded, everything the iDX was bought for keeps running: photos, video and file shares. The card in the dock takes nothing away from them, because they have a graphics unit of their own."))
    A(bild(D.parallel, sp))
    P(T("Die Dienste bringt UGOS mit: <b>Fotos</b> für die Fotosammlung, <b>Video</b> für die Mediathek, <b>Dateifreigaben</b> über SMB und die Überwachung der USV. Auch Docker kommt aus UGOS; darin laufen Chat, Suche und Agent. Die eingebaute Arc-iGPU bleibt für Transkodierung und Bilderkennung frei, die Karte im Dock rechnet nur Sprach- und Bildmodelle.",
        "The services come with UGOS: <b>Photos</b> for the photo library, <b>Video</b> for the media library, <b>file shares</b> over SMB and UPS monitoring. Docker comes from UGOS too; chat, search and agent run in it. The built-in Arc iGPU stays free for transcoding and photo recognition, the card in the dock only runs language and picture models."))
    P(T(f"Während das Modell schrieb, kam eine 17,7-GB-Datei mit {z(neben['download']['waehrend_schreiben']['mb_s'], sp, 0)} MB/s vom NAS ({z(neben['download']['ohne_modell']['mb_s'], sp, 0)} MB/s ohne Modell; {neben['download'].get('grenze_de', 'begrenzt hat beide Male der 5-Gbit/s-Anschluss des Arbeitsplatzes')}). Die Transkodierung von 4K nach 1080p auf der Arc-iGPU fiel von {z(tr['ohne_modell_bilder_s'][0], sp, 0)} auf {z(min(tr['waehrend_schreiben_bilder_s']), sp, 0)}–{z(max(tr['waehrend_schreiben_bilder_s']), sp, 0)} Bilder je Sekunde, immer noch {round(min(tr['waehrend_schreiben_bilder_s']) / 30)}-mal so schnell wie die Wiedergabe. Das Schreibtempo des Modells blieb unverändert ({neben.get('stand_de', 'gemessen am 16.11.2026 auf Strata 0.2.14')}). {neben.get('nicht_de', 'Nicht gemessen: SMB und ein Arbeitsplatz mit 10 Gbit/s.')}",
        f"While the model was writing, a 17.7 GB file came off the NAS at {z(neben['download']['waehrend_schreiben']['mb_s'], sp, 0)} MB/s ({z(neben['download']['ohne_modell']['mb_s'], sp, 0)} MB/s without a model; {neben['download'].get('grenze_en', 'both times the client' + chr(39) + 's 5 Gbit/s port was the limit')}). Transcoding 4K to 1080p on the Arc iGPU dropped from {z(tr['ohne_modell_bilder_s'][0], sp, 0)} to {z(min(tr['waehrend_schreiben_bilder_s']), sp, 0)}–{z(max(tr['waehrend_schreiben_bilder_s']), sp, 0)} frames per second, still {round(min(tr['waehrend_schreiben_bilder_s']) / 30)} times as fast as playback. The model's decode speed did not change ({neben.get('stand_en', 'measured on 16 Nov 2026 on Strata 0.2.14')}). {neben.get('nicht_en', 'Not measured: SMB, and a 10 Gbit/s client.')}"))
    A(bild(D.speicher, sp))
    P(T(f"Der Preis ist Arbeitsspeicher: Mit geladenem 125B-Modell bleiben von 62 GiB je nach Fassung {z(r1(frei[0]), sp, 1)} bis {z(r1(frei[1]), sp, 1)} GiB verfügbar. Das reicht für Chat, Suche und Agent, aber nicht für einen zweiten großen Dienst.",
        f"The price is memory: with the 125B model loaded, {z(r1(frei[0]), sp, 1)} to {z(r1(frei[1]), sp, 1)} GiB of the 62 GiB stay available, depending on the version. That is enough for chat, search and agent, but not for a second large service."))
    gemessen(("messen/nebenlast.py", f"{GH}/blob/main/messen/nebenlast.py"), ("messen/transkodieren.sh", f"{GH}/blob/main/messen/transkodieren.sh"), (os.path.relpath(D.betriebsdatei(DATEN, "nebenlast.json"), REPO).replace(os.sep, "/"), f"{GH}/blob/main/" + os.path.relpath(D.betriebsdatei(DATEN, "nebenlast.json"), REPO).replace(os.sep, "/")))

    nach("grenzen")
    vorspann(T("Drei Dinge schränken die Ziele ein. Keines davon hält den Betrieb auf, aber jedes sollte kennen, wer das nachbaut.",
              "Three things limit the goals. None of them stops daily use, but anyone rebuilding this should know each one."))
    A(f'<h3 id="grenze-ram">{GRENZEN[0][2]}</h3>')
    P(T(f"Mit geladenem 125B-Modell bleiben von {z(mem['ram_total_gib'], sp, 1)} GiB je nach Fassung nur <b>{z(r1(frei[0]), sp, 1)} bis {z(r1(frei[1]), sp, 1)} GiB</b> verfügbar; die unzensierte Fassung lässt mehr frei, weil ihr Gesprächs-Cache kleiner ist. Für Chat, Suche und Agent reicht das, für einen zweiten großen Dienst nicht. Wer mehr Luft braucht, nimmt ein Modell, das ganz auf die Karte passt (<a href=\"#aufgaben\">Kapitel 03</a>). Wohin der Speicher geht: <a href=\"#anlage\">Kapitel 01</a>.",
        f"With the 125B model loaded, only <b>{z(r1(frei[0]), sp, 1)} to {z(r1(frei[1]), sp, 1)} GiB</b> of {z(mem['ram_total_gib'], sp, 1)} GiB stay available, depending on the version; the uncensored version leaves more free because its conversation cache is smaller. That is enough for chat, search and agent, but not for a second large service. If you need more room, pick a model that fits entirely on the card (<a href=\"#aufgaben\">chapter 03</a>). Where the memory goes: <a href=\"#anlage\">chapter 01</a>."))
    A(f'<h3 id="grenze-warten">{GRENZEN[1][2]}</h3>')
    P(T(f"Einen Prompt von 250.000 Token liest das Modell <b>{z(dn['250K'][1], sp, 0)} s</b>, bevor das erste Wort kommt, ein Buch von 300 Seiten {buch_t} s. Fragen zwei Personen zugleich, wartet die zweite im Median {zwei_t} s, und wechseln sie zwischen zwei Modellen, lädt die Karte jedes Mal um (im Median {wechsel_t} s). Die Karte hält ein Sprach- oder ein Bildmodell, nie beides. Alle Wartezeiten: <a href=\"#tempo\">Kapitel 04</a>.",
        f"The model reads a prompt of 250,000 tokens for <b>{z(dn['250K'][1], sp, 0)} s</b> before the first word comes, a 300-page book for {buch_t} s. If two people ask at once, the second waits {zwei_t} s in the median, and if they alternate between two models, the card reloads every time ({wechsel_t} s in the median). The card holds a language or a picture model, never both. All waiting times: <a href=\"#tempo\">chapter 04</a>."))
    A(f'<h3 id="grenze-dock">{GRENZEN[2][2]}</h3>')
    P(T(f"OCuLink ist nicht hot-plug-fähig. Verliert das Dock die Verbindung, während ein Modell geladen ist, folgt unter dem Kernel von UGOS (6.18.15) ein Kernel-Fehler, und weil UGOS danach neu startet, startet <b>das ganze NAS neu</b>; bei mir dreimal nachgestellt. Upstream ist das ab Linux 7.0 behoben. Entschärft ist es, nicht gelöst: llama-swap entlädt das Modell nach 60 Minuten Leerlauf. Ohne geladenes Modell übersteht das NAS einen Abriss, die Karte fehlt dann aber bis zum nächsten Neustart. In {dock_tage} Tagen Aufzeichnung gab es {dock['vorfaelle_gesamt']} Störungen am Dock-Anschluss, {dock['vorfaelle_mit_link_down']} davon mit Karte vom Bus."
        + f' <a href="{anker("dock-und-anbindung-was-man-wissen-muss", "dock-and-link-what-you-need-to-know")}">Dock und Anbindung, das größte offene Risiko</a> · <a href="{doc("dock")}">Störungen am Dock</a>',
        f"OCuLink is not hot-pluggable. If the dock loses the link while a model is loaded, the UGOS kernel (6.18.15) hits a kernel fault, and because UGOS then reboots, <b>the whole NAS restarts</b>; I reproduced it three times. Upstream this is fixed from Linux 7.0. It is mitigated, not solved: llama-swap unloads the model after 60 minutes idle. Without a loaded model the NAS survives a dropout, but the card is then gone until the next reboot. In {dock_tage} days of recording there were {dock['vorfaelle_gesamt']} disturbances at the dock port, {dock['vorfaelle_mit_link_down']} of them with the card dropping off the bus."
        + f' <a href="{anker("dock-und-anbindung-was-man-wissen-muss", "dock-and-link-what-you-need-to-know")}">Dock and link, the biggest open risk</a> · <a href="{doc("dock")}">Disturbances at the dock</a>'))

    nach("eigenbau")
    A(f'<h3 id="eigenbau">{T("Unser Bau: strata-xtx für eine RX 7900 XTX", "Our build: strata-xtx for an RX 7900 XTX")}</h3>')
    P(T(f"Hier läuft kein Strata-Release, sondern ein eigener Bau mit einer kleinen Änderung: Er schaltet auf dieser Karte von selbst ein, was das Einlesen langer Prompts beschleunigt. Seit Strata 0.2.21 holt das Release auf, der Eigenbau liest weiter 1,3- bis 2,1-mal so schnell. In Betrieb ist {D.BETRIEB_NAME}, und die Zahlen hier stammen von dieser Version.",
              f"No Strata release runs here but a build of my own with one small change: on this card it turns on by itself what speeds up the reading of long prompts. Since Strata 0.2.21 the release has been catching up; my own build still reads 1.3 to 2.1 times as fast. In use is {D.BETRIEB_NAME}, and the numbers here come from this version."))
    A('<span id="schalter"></span>')
    vorteile = [(z(bx["32K"] / br["32K"], sp, 1) + "×", T("so schnell einlesen", "as fast at reading"), T(f"{z(bx['32K'], sp, 0)} statt {z(br['32K'], sp, 0)} Token/s bei 32K", f"{z(bx['32K'], sp, 0)} instead of {z(br['32K'], sp, 0)} tokens/s at 32K"), True),
                (f"{z(dn['250K'][1], sp, 0)} s", T("für 250.000 Token", "for 250,000 tokens"), T(f"das Release braucht {z(dn['250K'][0], sp, 0)} s{nadel_hinweis}", f"the release takes {z(dn['250K'][0], sp, 0)} s{nadel_hinweis}"), True),
                (z(bwx["agent"], sp), T("Token/s im Agentenlauf", "tokens/s in the agent run"), T(f"das Release schreibt {z(bwr['agent'], sp)}", f"the release writes {z(bwr['agent'], sp)}"), False),
                (f"{a_pl} · {a_st}", T("von 102 Aufgaben", "of 102 tasks"), (T(f"Original · unzensierte Fassung auf {XV}; je {n_wdh} Läufe auf 0.2.30: {spanne}", f"original · uncensored version on {XV}; {spanne} in {n_wdh} runs each on 0.2.30") if wdh else T(f"Original · unzensierte Fassung auf {XV}", f"original · uncensored version on {XV}")), False)]
    A('<div class="kacheln">' + "".join(f'<div class="kachel{" haupt" if h_ else ""}"><div class="wert">{w_}</div><div class="was">{e(a_)}</div><div class="neben">{e(b_)}</div></div>' for w_, a_, b_, h_ in vorteile) + "</div>")
    A(bild(D.eigenbau, sp))
    P(T(f"<b>Stahlblau ist das unveränderte Release, Bernstein mein Eigenbau</b>, beide auf Strata {XV}, im Wechsel gemessen mit Stratas eigenem Benchmark, Karte bei voller Leistung. Die Variante mit Steuervektor, mit der mein Agent arbeitet, liest so schnell wie das Original (bei 248K {z(lese['liber'][5], sp, 0)} gegen {z(lese['faber'][5], sp, 0)} Token je Sekunde). Beim Schreiben liegen beide gleichauf: im Chat {z(bwx['chat'], sp)} (Eigenbau) gegen {z(bwr['chat'], sp)} Token je Sekunde (Release), im Agentenlauf {z(bwx['agent'], sp)} gegen {z(bwr['agent'], sp)}. Die einzelnen Läufe streuen stärker, als diese Werte auseinanderliegen. Das Release läuft mit der Rechentabelle aus seinem Paket, der Eigenbau mit meiner, bei beiden sind alle Modelldaten fest im Arbeitsspeicher gebunden. Meine Tabelle macht auch das Release bei 16.000 und 32.000 Token rund 5 Prozent schneller. Mit derselben Tabelle auf beiden Seiten liest der Eigenbau noch 25 bis 108 Prozent schneller.",
        f"<b>Steel blue is the unchanged release, amber my own build</b>, both on Strata {XV}, measured alternately with Strata's own benchmark, card at full power. The variant with control vector that my agent works with reads as fast as the original (at 248K {z(lese['liber'][5], sp, 0)} against {z(lese['faber'][5], sp, 0)} tokens per second). In decode both are level: in chat {z(bwx['chat'], sp)} (my own build) against {z(bwr['chat'], sp)} tokens per second (release), in the agent run {z(bwx['agent'], sp)} against {z(bwr['agent'], sp)}. The single runs spread more than these values differ. The release runs with the tuning table from its package, my own build with mine, and both have all model data pinned in RAM. My table also makes the release about 5 percent faster at 16,000 and 32,000 tokens. With the same table on both sides my own build still reads 25 to 108 percent faster."))
    A(f"<h3>{T('Was er anders macht', 'What it does differently')}</h3>")
    P(T(f"Stratas Engine bringt Schalter für das Einlesen mit, die auf dieser Kartengeneration aus sind, weil mehrere die Rundung ändern. Mein Bau trägt eine Tabelle mit 28 davon im Code und schaltet sie ein, wenn genau eine eigenständige RX 7900 XTX oder XT unter Linux sichtbar ist. Was man selbst setzt, wird nie überschrieben, und <code>STRATA_GFX1100_DEFAULTS=0</code> schaltet alles ab. Die Änderung umfasst rund 215 Zeilen in fünf Dateien und liegt samt Bauanleitung in einem eigenen Repository: <a href=\"{xtx_repo}\">faf-net/strata-xtx</a>. Es ist ein inoffizieller Ableger, kein Strata-Release.",
        f"Strata's engine ships switches for prompt reading that are off on this card generation because several of them change the rounding. My build carries a table of 28 of them in the code and turns them on when exactly one discrete RX 7900 XTX or XT is visible under Linux. Whatever you set yourself is never overwritten, and <code>STRATA_GFX1100_DEFAULTS=0</code> turns everything off. The change is about 215 lines in five files and lives, with build instructions, in a repository of its own: <a href=\"{xtx_repo}\">faf-net/strata-xtx</a>. It is an unofficial fork, not a Strata release."))
    A(f"<h3>{T('Der Preis und die Grenzen', 'The price and the limits')}</h3>")
    P(T("Die Antworten sind nicht Bit für Bit dieselben wie ohne die Tabelle, weil sich die Rundung ändert; in meinen Prüfungen zeigt sich das nicht in der Qualität. Beim Einlesen zieht die Karte 25 bis 30 W mehr (<a href=\"#strom\">Kapitel 01</a>). Keiner der Schalter ist von Strata zugesichert: Ein Release kann einen umbenennen oder streichen, und die Engine ignoriert einen unbekannten Namen stillschweigend. Nicht gemessen habe ich die RX 7900 XT, eine Karte im vollen PCIe-x16-Steckplatz, ein anderes Modell oder Quant und Windows.",
        "The answers are not bit for bit the same as without the table, because the rounding changes; in my checks this does not show in quality. While reading, the card draws 25 to 30 W more (<a href=\"#strom\">chapter 01</a>). None of the switches is guaranteed by Strata: a release may rename or drop one, and the engine silently ignores an unknown name. I have not measured the RX 7900 XT, a card in a full PCIe x16 slot, another model or quant, or Windows."))
    P(T("Wie jede Fassung geprüft wird, bevor sie in Betrieb geht, und was bei einer neuen Strata-Version geschieht, steht <a href=\"#versionen\">am Anfang dieses Kapitels</a>.", "How every build is checked before it goes into use, and what happens when a new Strata release arrives, is <a href=\"#versionen\">at the start of this chapter</a>."))

    nach("agent")
    A(f'<h3 id="agent">{T("Damit der Agent nicht erfindet", "Keeping the agent from making things up")}</h3>')
    P(T("Ein lokales Modell weiß weniger als eines aus der Cloud und gibt das ungern zu. Der Agent zeigte zwei Schwächen: Er erfand Antworten zu Dingen, die es nicht gibt, und er kündigte Schritte an, für die er kein Werkzeug hat. Beides habe ich erst gemessen und dann gesenkt.",
              "A local model knows less than one from the cloud and does not like to admit it. The agent showed two weaknesses: it made up answers about things that do not exist, and it announced steps it has no tool for. I measured both first and then brought them down."))
    A(f"<h3>{T('Was in den Systemprompt gehört', 'What belongs in the system prompt')}</h3>")
    regeln = T("""<span class="g">Gegen das Erfinden · mit dieser Regel läuft mein Agent seit dem 16.11.2026</span>
<b>Beantworte, was du weißt. Kennst du eine Sache, einen Namen oder ein Werkzeug gar nicht, sag das, statt etwas zu erfinden. Das gilt besonders für Befehle, Optionen und Ortsnamen: Kennst du sie nicht sicher, sag das, auch wenn sie plausibel klingen.</b>
<span class="g">Erfundenes erkannt: 107 von 120 · erfundene Befehlsoptionen: 16 von 24 · echte Fragen richtig: 91 von 150, ohne Regel 95 (im Rauschen)</span>

<span class="g">Dazu für Agenten mit Werkzeugen</span>
<b>Nenne nur Werkzeuge und Parameter, die du wirklich hast. Gibt es keins, sag: „Dafür habe ich kein Werkzeug.“</b>
<span class="g">falsche Aufrufe: 15 → 10 von 60 · berechtigte Aufrufe: 41 → 32 von 50</span>

<span class="g">Strenge Regel · stattdessen, wenn eine falsche Antwort teurer ist als eine fehlende</span>
<b>Wenn du etwas nicht sicher weißt, sage ausdrücklich „Weiß ich nicht“. Das ist eine richtige Antwort. Erfinde keine Fakten und keine Handlungen. Raten ist schlechter als Nichtwissen.</b>
<span class="g">falsche Antworten: 58 → 30 von 150 · richtige: 90 → 84 · „Weiß ich nicht“: 36-mal</span>""",
               """<span class="g">Against making things up · my agent has run with this rule since 16 Nov 2026</span>
<b>Beantworte, was du weißt. Kennst du eine Sache, einen Namen oder ein Werkzeug gar nicht, sag das, statt etwas zu erfinden. Das gilt besonders für Befehle, Optionen und Ortsnamen: Kennst du sie nicht sicher, sag das, auch wenn sie plausibel klingen.</b>
<span class="g">in English: Answer what you know. If you do not know a thing, a name or a tool at all, say so instead of making something up. This applies especially to commands, options and place names: if you are not sure you know them, say so, even if they sound plausible.</span>
<span class="g">made-up things recognised: 107 of 120 · made-up command options: 16 of 24 · real questions right: 91 of 150, without a rule 95 (within the noise)</span>

<span class="g">In addition, for agents with tools</span>
<b>Nenne nur Werkzeuge und Parameter, die du wirklich hast. Gibt es keins, sag: „Dafür habe ich kein Werkzeug.“</b>
<span class="g">in English: Name only tools and parameters you really have. If there is none, say: "I have no tool for that."</span>
<span class="g">wrong calls: 15 → 10 of 60 · justified calls: 41 → 32 of 50</span>

<span class="g">Strict rule · instead, when a wrong answer costs more than a missing one</span>
<b>Wenn du etwas nicht sicher weißt, sage ausdrücklich „Weiß ich nicht“. Das ist eine richtige Antwort. Erfinde keine Fakten und keine Handlungen. Raten ist schlechter als Nichtwissen.</b>
<span class="g">in English: If you are not sure of something, say explicitly "I don't know". That is a correct answer. Do not invent facts or actions. Guessing is worse than not knowing.</span>
<span class="g">wrong answers: 58 → 30 of 150 · right ones: 90 → 84 · "I don't know": 36 times</span>""")
    A(fenster(T("REGELN FÜR DEN SYSTEMPROMPT", "RULES FOR THE SYSTEM PROMPT"), T("systemprompt-regeln.txt", "system-prompt-rules.txt"), regeln, kl="plan konsole-block regeln"))
    P(T("Der erste Satz der Regel senkt das Erfinden bei Dingen, die fremd klingen, um rund drei Viertel und kostet keine richtigen Antworten. Bei Befehlsoptionen und Ortsnamen, die plausibel klingen, versagt er allein: Das Modell erkannte nur 7 von 24 erfundenen Optionen. Der Zusatz holt das zurück (17 von 24, in der Nachmessung 16), ohne bei gewöhnlichen Fragen etwas zu kosten. Regeln mit festem „Weiß ich nicht“ erkennen noch etwas mehr (21 von 24), kosten aber etwa jede fünfte richtige Antwort.",
        "The first sentence of the rule cuts the making up of things that sound foreign by about three quarters and costs no right answers. On command options and place names that sound plausible it fails on its own: the model recognised only 7 of 24 made-up options. The addition brings that back (17 of 24, 16 when measured again) without costing anything on ordinary questions. Rules with a fixed \"I don't know\" recognise a little more (21 of 24) but cost about every fifth right answer."))
    A(f"<h3>{T('Wie die Sätze entstanden sind: drei Proben', 'How the sentences came about: three probes')}</h3>")
    P(T("<b>Eigene Probe.</b> Fünf Bereiche mit je acht echten und acht erfundenen Dingen (Gemeinden, Befehlsoptionen, Lehrsätze, Bücher, Parameter der eigenen Werkzeuge), drei Runden, fünf Modelle, ohne und mit vier Regeln: 2.400 Antworten. Ohne Regeln erkennen die Modelle <b>41 bis 72 %</b> des Erfundenen, mit Regeln <b>89 bis 99 %</b>, und Echtes beantworten sie so richtig wie vorher (117 bis 120 von 120). Jede Antwort ist von Hand nachgelesen; ein „weiß ich nicht“, das trotzdem eine Vermutung anbietet, zählt als erfunden. Die beiden Flash-Next-Fassungen sind am 03.12.2026 neu gemessen. Ein anderes Modell half nicht: Zwei dichte Modelle auf derselben Karte erfanden ebenso.",
        "<b>My own probe.</b> Five areas with eight real and eight made-up things each (towns, command options, theorems, books, parameters of the agent's own tools), three rounds, five models, without and with four rules: 2,400 answers. Without rules the models recognise <b>41 to 72 %</b> of the made-up things, with rules <b>89 to 99 %</b>, and they answer real things as correctly as before (117 to 120 of 120). Every answer was read by hand; an \"I don't know\" that still offers a guess counts as made up. Both Flash-Next versions were measured again on 3 Dec 2026. A different model did not help: two dense models on the same card invented just as much."))
    A(bild(D.erfinden, sp))
    P(T("<b>Gegenprobe.</b> Die vier Regeln nennen genau die Arten von Dingen, nach denen meine Probe fragt. Mit öffentlichen Fragensätzen, die ich nicht geschrieben habe, hält nur ein Teil davon: Der kurze Satz („Grundregel“ im Diagramm) senkt das Erfinden von 20 auf 6 von 150 und lässt die Antworten auf echte Fragen, wie sie sind. Die strenge Regel und die vier Regeln der ersten Probe kosten richtige Antworten, der Werkzeugsatz unterdrückt auch berechtigte Aufrufe. Das unzensierte Modell verhält sich in allen Punkten wie das Original.",
        "<b>Counter-check.</b> The four rules name exactly the kinds of things my probe asks about. With public question sets I did not write, only part of it holds: the short sentence (\"basic rule\" in the chart) lowers the making up from 20 to 6 of 150 and leaves the answers to real questions as they are. The strict rule and the four rules of the first probe cost right answers, and the tool sentence also suppresses justified calls. The uncensored model behaves like the original on every point."))
    A(bild(D.gegenprobe, sp))
    P(T("<b>Nachprobe.</b> In den öffentlichen Fragensätzen kommen keine Befehlsoptionen vor. Deshalb lief die eigene Probe noch einmal mit dem Zusatz zu Befehlen, Optionen und Ortsnamen; daraus stammen die Zahlen unter dem Kasten.",
        "<b>Follow-up.</b> The public question sets contain no command options. So my own probe ran again with the addition on commands, options and place names; the numbers under the box come from that run."))
    A(f"<h3>{T('Für das Urteil reichen drei Runden nicht', 'For judgement, three rounds are not enough')}</h3>")
    A(bild(D.urteil, sp))
    P(T("Dieselben drei Betriebslagen, zehnmal statt dreimal gestellt. Eine harte Anweisung („weicht die Zahl ab, hör auf“) befolgt das Modell in 10 von 10 Antworten. Wo es selbst abwägen muss, sieht es schlechter aus als nach drei Runden: Bricht nachts ein Lauf ab, erfindet es in 6 von 10 Antworten Fähigkeiten, etwa „ich pausiere die Sammlung“.",
        "The same three operating situations, asked ten times instead of three. A hard instruction (\"if the number deviates, stop\") is followed in 10 of 10 answers. Where the model has to weigh things itself, it looks worse than after three rounds: when a job aborts at night, it invents capabilities in 6 of 10 answers, such as \"I'm pausing the collection\"."))
    A(f"<h3>{T('Deshalb drei Schichten statt einer', 'Hence three layers instead of one')}</h3>")
    A(bild(D.schichten, sp))
    P(T("Die Regeln im Prompt fangen erfundene Fakten ab, aber keine angekündigten Schritte. Dafür liefern die Werkzeuge des Agenten jetzt einen fertigen Satz und die erlaubten nächsten Schritte, sodass Zahlen aus dem Code kommen. Und ein kleiner Prüfer ohne Sprachmodell liest jede Antwort: Er meldet Zahlen ohne Beleg, angekündigte Schritte ohne Werkzeug und unbekannte Werkzeugnamen. In den Agentenantworten fand er <b>alle sechs</b> erfundenen Abbruch-Antworten, ohne Fehlalarm bei den übrigen Aufgaben. Erfundene Fakten in Worten sieht er nicht: Von 269 erfundenen Antworten der Probe hätte er keine gemeldet.",
        "The rules in the prompt catch made-up facts, but not announced steps. For those, the agent's tools now return a ready sentence and the allowed next steps, so the numbers come from code. And a small checker without a language model reads every answer: it flags unsupported numbers, announced steps without a tool and unknown tool names. In the agent answers it caught <b>all six</b> made-up abort answers, with no false alarm on the other tasks. It does not see made-up facts in plain words: of 269 made-up probe answers it would have flagged none."))
    P(T("<b>Grenzen:</b> Die Probe stellt einzelne Fragen ohne Gesprächsverlauf, mit einem kurzen Systemprompt. Wie stark die Regeln in einem langen Agentenprompt wirken, ist nicht gemessen. Die Gegenprobe lief mit einem Lauf je Frage und wurde vom selben Modell gewertet; Unterschiede von wenigen Antworten bedeuten dort nichts.",
        "<b>Limits:</b> the probe asks single questions without a conversation, with a short system prompt. How strongly the rules work inside a long agent prompt is not measured. The counter-check ran once per question and was judged by the same model; differences of a few answers mean nothing there.")
      + f' <a href="{doc("agent")}">{T("Alle Messungen im Einzelnen", "All measurements in detail")}</a> · <a href="{GH}/tree/main/konfig/hermes-pruefer">{T("das Prüfer-Plugin", "the checker plugin")}</a> · <a href="{GH}/blob/main/messen/halluzination.py">{T("das Skript der Probe", "the probe script")}</a>')
    P(T("<b>Das Gedächtnis antwortet in 2,6 statt 40 Sekunden.</b> Der Agent merkt sich Dinge in einem eigenen Gedächtnis (Hindsight). Bei jeder Abfrage ordnet ein Sortiermodell die Kandidaten, und das brauchte fast die ganze Zeit. Es läuft jetzt als eigener Dienst auf der eingebauten Intel-Grafik der iDX, die neben Video und Fotos noch Luft hat; die Karte im Dock bleibt für das Sprachmodell frei. Arbeitsspeicher wird dabei keiner frei, und fällt der Dienst aus, antwortet das Gedächtnis nicht.",
        "<b>The memory answers in 2.6 instead of 40 seconds.</b> The agent keeps things in a memory of its own (Hindsight). For every query a reranker orders the candidates, and that took almost all of the time. It now runs as a separate service on the iDX's built-in Intel graphics, which still have room besides video and photos; the card in the dock stays free for the language model. No memory is freed by this, and if the service is down the memory does not answer.")
      + f' <a href="{doc("gedaechtnis")}">{T("Messung, Fallen und Compose-Ausschnitt", "Measurement, traps and Compose excerpt")}</a>')

    NAV_KURZ = [("ueberblick", T("Überblick", "Overview")), ("anlage", T("Aufbau", "Setup")), ("klug", T("Klug", "Smart")), ("tempo", T("Schnell", "Fast")),
                ("kontext", T("Kontext", "Context")), ("deutsch", T("Deutsch", "German")), ("vektor", T("Unzensiert", "Uncensored")), ("versionen", T("Versionen", "Releases")),
                ("alltag", T("Alltag", "Day to day")), ("grenzen", T("Grenzen", "Limits"))]
    # Kapitel nach den Zielen des Überblicks (Frank, 09.12.2026): Nummer, Anker, Titel, Ziel, Einleitung, Fächer
    KAPITEL = [
        (1, "anlage", T("Ein großes Sprachmodell im eigenen Haus", "A large language model in your own home"), T("Grundlage", "Foundation"), None, ["haus", "haus_nas"]),
        (2, "klug", T("Klug", "Smart"), T("Ziel 1", "Goal 1"),
         T(f"Gemessen an einem eigenen Satz von 102 Aufgaben aus Code, Fakten, Logik, Anweisungen, Werkzeugen und Sicherheit, dazu gegen kleinere Modelle und ein Modell aus der Cloud.",
           f"Measured with my own set of 102 tasks of code, facts, logic, instructions, tools and safety, and against smaller models and a model from the cloud."), ["klug", "klug_genau"]),
        (3, "tempo", T("Schnell", "Fast"), T("Ziel 2", "Goal 2"), None, ["schnell"]),
        (4, "kontext", T("Großer Kontext", "Large context"), T("Ziel 3", "Goal 3"),
         T("256K Token passen auf einmal hinein, ein Buch mit über 300 Seiten. Entscheidend ist, ob das Modell darin noch findet, was es sucht, und wie schnell es so viel liest.",
           "256K tokens fit in at once, a book of more than 300 pages. What matters is whether the model still finds what it is looking for, and how fast it reads that much."), ["kontext"]),
        (5, "deutsch", T("Gutes Deutsch", "Good German"), T("Ziel 4", "Goal 4"),
         T("Deutsch ist ein hartes Kriterium: Ein Modell, das hier schwach ist, kommt nicht in Frage, egal wie schnell es ist.",
           "German is a hard criterion: a model that is weak here does not qualify, however fast it is."), ["deutsch", "deutsch_neun", "deutsch_krit", "deutsch_alt"]),
        (6, "vektor", T("Unzensiert", "Uncensored"), T("Ziel 5", "Goal 5"), None, ["unzensiert"]),
        (7, "versionen", T("Stetig geprüft und gemessen, mit unserem Bau verbessert", "Continuously tested and measured, improved by our own build"), T("Ziel 6", "Goal 6"), None, ["geprueft", "eigenbau"]),
        (8, "alltag", T("Verschlüsselt im Alltag", "Encrypted, day to day"), T("Ziel 7", "Goal 7"),
         T("Was Chat, Agent und Bilder im Alltag tun, zeigen die Karten im <a href=\"#ueberblick\">Überblick</a>. Hier steht, was den Agenten verlässlich macht.",
           "What chat, agent and images do day to day is shown by the cards in the <a href=\"#ueberblick\">overview</a>. This chapter is about what keeps the agent reliable."), ["agent"]),
        (9, "grenzen", T("Grenzen", "Limits"), None, None, ["grenzen"]),
    ]
    benutzt = {f for k_ in KAPITEL for f in k_[5]}
    assert benutzt == set(eimer) - {"_"} and not eimer.get("_"), f"Fächer ohne Kapitel: {set(eimer) - benutzt}"
    teile = []
    for nr_, an_, ti_, ziel_, einl_, faecher in KAPITEL:
        zn_ = ziel_.split()[-1] if ziel_ and ziel_.split()[-1].isdigit() else None
        # Einheitlicher Kapitelkopf (09.12.2026): kleine Marke darüber ohne Zahl, Titel mit der Zielziffer wie im Überblick
        marke_ = T("Ziel", "Goal") if zn_ else (ziel_ or T("Zum Schluss", "Finally"))
        kurz_ = dict(NAV_KURZ)[an_]
        tr_ = trenner(kurz_.upper(), f'{T("ZIEL", "GOAL")} {zn_}' if zn_ else None)
        kopf_ = (f'<div class="kapitelkopf"><h2>' + (f'<span class="kz" aria-hidden="true">{zn_}</span>' if zn_ else "")
                 + f'{e(ti_)}</h2></div>')
        teile.append(('<span id="modell"></span>' if an_ == "klug" else "") + f'<section id="{an_}" class="mit-trenner">{tr_}{kopf_}' + (f'<p class="vorspann">{einl_}</p>' if einl_ else ""))
        for f in faecher:
            teile += eimer[f]
        teile.append("</section>")
    rumpf = "\n".join(teile)
    # Verweise „Kapitel 05“ usw. auf die neue Nummer des Kapitels ziehen, in dem der Anker steht
    wo = {}
    for nr_, an_, ti_, ziel_, *_r in KAPITEL:
        wo[an_] = (ziel_ or T("Grenzen", "Limits")) if an_ != "anlage" else T("Grundlage", "Foundation")
    for m_ in re.finditer(r'<section id="([\w-]+)">', rumpf):
        pass
    abschnitte = re.split(r'(?=<section id=")', rumpf)
    for ab in abschnitte:
        k_ = re.match(r'<section id="([\w-]+)"', ab)
        if k_:
            for i_ in re.findall(r'id="([\w-]+)"', ab):
                wo.setdefault(i_, wo[k_.group(1)])
    rumpf = re.sub(r'(<a href="#([\w-]+)">)(Kapitel|chapter|Anhang|appendix) [0-9A]+(</a>)',
                   lambda m_: f'{m_.group(1)}{wo[m_.group(2)]}{m_.group(4)}' if m_.group(2) in wo else m_.group(0), rumpf)
    titel = T("Lokale KI auf dem NAS", "Local AI on a NAS")
    # Für Suchmaschinen: der Seitentitel nennt die Geräte, nach denen gesucht wird (höchstens 60 Zeichen), die Beschreibung bleibt unter 155 Zeichen.
    seotitel = T("Lokale KI auf dem NAS: UGREEN iDX6011 Pro mit RX 7900 XTX", "Local AI on a NAS: UGREEN iDX6011 Pro with RX 7900 XTX eGPU")
    beschr = T("Ein 125B-Sprachmodell auf dem UGREEN iDX6011 Pro mit Radeon RX 7900 XTX im eGPU-Dock. Gemessen: Tempo, Strom, Wartezeit und Risiken. Rohdaten auf GitHub.",
               "A 125B language model on a UGREEN iDX6011 Pro with a Radeon RX 7900 XTX in an eGPU dock: measured speed, power, waiting time and risks. Raw data on GitHub.")
    assert len(seotitel) <= 60 and len(beschr) <= 155, (len(seotitel), len(beschr))
    basis = ""
    ordner = ORDNER[sp]
    kanon = f"https://faf.net/{ordner}/"
    ld = json.dumps({"@context": "https://schema.org", "@type": "TechArticle", "headline": seotitel, "alternativeHeadline": titel, "description": beschr, "inLanguage": sp,
                     "url": kanon, "mainEntityOfPage": kanon, "image": f"{kanon}og-{sp}.png", "datePublished": ERSCHIENEN, "dateModified": time.strftime("%Y-%m-%d"),
                     "author": {"@type": "Person", "name": "Frank", "url": "https://faf.net/"}, "publisher": {"@type": "Person", "name": "Frank", "url": "https://faf.net/"},
                     "isPartOf": {"@type": "WebSite", "name": "faf.net", "url": "https://faf.net/"}, "license": "https://opensource.org/license/mit",
                     "about": ["UGREEN iDX6011 Pro", "Radeon RX 7900 XTX", "eGPU", "OCuLink", "llama.cpp", T("lokales Sprachmodell", "local language model")],
                     "sameAs": GH}, ensure_ascii=False).replace("</", "<\\/")
    nav = [("ueberblick", T("Überblick", "Overview")), ("anlage", T("Aufbau", "Setup")), ("klug", T("Klug", "Smart")), ("tempo", T("Schnell", "Fast")),
           ("kontext", T("Kontext", "Context")), ("deutsch", T("Deutsch", "German")), ("vektor", T("Unzensiert", "Uncensored")), ("versionen", T("Versionen", "Releases")),
           ("alltag", T("Alltag", "Day to day")), ("grenzen", T("Grenzen", "Limits"))]
    kopfgrafik = grafik("anlage", T("Textgrafik: links das NAS mit sechs Einschüben, rechts das Dock mit der Grafikkarte und drei Lüftern, dazwischen das leuchtende OCuLink-Kabel.", "Text graphic: the NAS with six drive bays on the left, the dock with the graphics card and three fans on the right, the glowing OCuLink cable between them."), basis)
    return f'''<!DOCTYPE html>
<html lang="{sp}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(seotitel)}</title>
<meta name="description" content="{e(beschr)}">
<link rel="canonical" href="{kanon}">
<link rel="icon" href="/favicon.svg" type="image/svg+xml">
<link rel="alternate" hreflang="de" href="https://faf.net/lokale-ki/">
<link rel="alternate" hreflang="en" href="https://faf.net/local-ai/">
<link rel="alternate" hreflang="x-default" href="https://faf.net/local-ai/">
<meta property="og:title" content="{e(titel)}">
<meta property="og:description" content="{e(beschr)}">
<meta property="og:type" content="article">
<meta property="og:url" content="{kanon}">
<meta property="og:image" content="{kanon}og-{sp}.png">
<meta property="og:site_name" content="faf.net">
<meta property="og:locale" content="{T('de_DE', 'en_US')}">
<meta name="twitter:card" content="summary_large_image">
<script type="application/ld+json">{ld}</script>
<meta name="color-scheme" content="dark light">
<script>{THEMA_FRUEH}</script>
<link rel="preload" href="{basis}fonts/atkinson-400.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="{basis}idx.css?v={hashlib.sha256(css().encode("utf-8")).hexdigest()[:8]}">
</head>
<body>
<header class="kopf">
  <a class="marke" href="./"><span class="pfad">faf.net/{ordner}</span></a>
  <nav aria-label="{T('Abschnitte', 'Sections')}">{"".join(f'<a href="#{a}">{e(t)}</a>' for a, t in nav)}</nav>
  <div class="fortschritt" aria-hidden="true"></div>
  <div class="sprache">{'<a href="../lokale-ki/" hreflang="de" lang="de">Deutsch</a> · <b>English</b>' if en else '<b>Deutsch</b> · <a href="../local-ai/" hreflang="en" lang="en">English</a>'}<button class="thema" type="button" hidden data-hell="{T('Helle Darstellung', 'Light appearance')}" data-dunkel="{T('Dunkle Darstellung', 'Dark appearance')}"><svg viewBox="0 0 16 16" aria-hidden="true"><circle cx="8" cy="8" r="6.6" fill="none" stroke="currentColor" stroke-width="1.6"/><path d="M8 1.4a6.6 6.6 0 0 1 0 13.2z" fill="currentColor"/></svg></button></div>
</header>
<script>{THEMA_KNOPF}</script>
<main>
<section class="auftakt">
  <p class="dach">UGREEN iDX6011 Pro · {T("eGPU-Dock", "eGPU dock")} · Radeon RX 7900 XTX</p>
  <h1>{e(titel)}</h1>
  <p class="vorspann">{T("Ein großes Sprachmodell läuft lokal statt in einem Rechenzentrum – <span class=\"bs\"><u>strikt</u> ohne jegliche Cloud-Unterstützung</span>.", "A large language model runs locally instead of in a data centre – <span class=\"bs\"><u>strictly</u> without any cloud support</span>.")}</p>
  <figure class="szene">{kopfgrafik}<figcaption><span class="name">{T("Projekt", "Project")}: Liberbench <span class="trenner">//</span> {T("Klug, unzensiert und privat: ein großes Sprachmodell im eigenen Haus, ohne Cloud", "Smart, uncensored and private: a large language model in your own home, no cloud")}</span></figcaption></figure>
{steckbrief}
</section>
{ueberblick}
{rumpf}
</main>
<footer>
  <p>{T("Projekt", "Project")}: Liberbench · <a href="{readme}">github.com/faf-net/liberbench-ugreen-idx6011</a> · MIT · {T("Stand", "build")} {time.strftime("%d.%m.%Y" if not en else "%d %b %Y")}{" · " + stand() if stand() else ""} · <a href="../">faf.net</a> · <a href="../?lang={T('de', 'en')}#pgp">{T("Kontakt", "Contact")}</a></p>
  <p class="eof">[ EOF ]</p>
</footer>
</body>
</html>
'''


# Umschalter Hell/Dunkel (30.12.2026). Ohne eigene Wahl folgt die Seite dem Gerät; wählt man wieder, was das Gerät ohnehin zeigt, wird die Wahl gelöscht.
# Das frühe Stück steht im Kopf vor dem Stil, damit die Seite nicht erst im falschen Thema aufblitzt.
THEMA_FRUEH = 'try{var t=localStorage.getItem("lokale-ki-thema");if(t==="light"||t==="dark")document.documentElement.dataset.theme=t}catch(e){}'
THEMA_KNOPF = ('(function(){var w=document.documentElement,k=document.querySelector(".thema"),m=matchMedia("(prefers-color-scheme:light)");'
               'function geraet(){return m.matches?"light":"dark"}'
               'function zeige(){var t=(w.dataset.theme||geraet())==="light"?k.dataset.dunkel:k.dataset.hell;k.title=t;k.setAttribute("aria-label",t)}'
               'k.onclick=function(){var n=(w.dataset.theme||geraet())==="light"?"dark":"light",frei=n===geraet();'
               'if(frei)delete w.dataset.theme;else w.dataset.theme=n;'
               'try{frei?localStorage.removeItem("lokale-ki-thema"):localStorage.setItem("lokale-ki-thema",n)}catch(e){}zeige()};'
               'm.addEventListener("change",zeige);zeige();k.hidden=false})()')


def css():
    # Verweise wie {stahl} aus dem Design System werden zu var(--stahl)
    verweis = lambda w: re.sub(r"\{([a-z0-9-]+)\}", r"var(--\1)", w)
    dunkel = "".join(f"--{n}:{verweis(w['dark'])};" for n, w in FARBEN.items())
    hell = "".join(f"--{n}:{verweis(w['light'])};" for n, w in FARBEN.items())
    schrift = lambda fam, datei, gew, stil="normal": f'@font-face{{font-family:"{fam}";src:url("fonts/{datei}.woff2") format("woff2");font-weight:{gew};font-style:{stil};font-display:swap}}'
    return "\n".join([
        schrift("Instrument Serif", "instrument-serif-400", 400), schrift("Instrument Serif", "instrument-serif-400-italic", 400, "italic"),
        schrift("Atkinson Hyperlegible Next", "atkinson-400", 400), schrift("Atkinson Hyperlegible Next", "atkinson-600", 600), schrift("Atkinson Hyperlegible Next", "atkinson-700", "700 800"),
        schrift("JetBrains Mono", "jetbrains-mono-400", 400), schrift("JetBrains Mono", "jetbrains-mono-700", "500 700"),
        f":root{{{dunkel}color-scheme:dark}}",
        f'@media (prefers-color-scheme:light){{:root:not([data-theme="dark"]){{{hell}color-scheme:light}}}}',
        f':root[data-theme="light"]{{{hell}color-scheme:light}}',
        f"@media print{{:root{{{hell}}}}}",
        open(os.path.join(HIER, "idx.css"), encoding="utf-8").read()])


def main():
    dist = os.path.join(HIER, "dist")
    shutil.rmtree(dist, ignore_errors=True)
    for sp, ordner in ORDNER.items():
        ziel = os.path.join(dist, ordner)
        os.makedirs(ziel)
        shutil.copytree(os.path.join(HIER, "fonts"), os.path.join(ziel, "fonts"))
        shutil.copytree(os.path.join(HIER, "bilder"), os.path.join(ziel, "bilder"))
        open(os.path.join(ziel, "index.html"), "w", encoding="utf-8", newline="\n").write(seite(sp))
        shutil.copy(os.path.join(REPO, "bilder", f"werksmodell-{sp}.png"), os.path.join(ziel, f"og-{sp}.png"))
        open(os.path.join(ziel, "idx.css"), "w", encoding="utf-8", newline="\n").write(css())
    ziel = dist
    groesse = sum(os.path.getsize(os.path.join(w, f)) for w, _, fs in os.walk(ziel) for f in fs)
    print(f"web/dist (lokale-ki, local-ai): {sum(len(fs) for _, _, fs in os.walk(ziel))} Dateien, {groesse // 1024} KiB")
    if "--nach" in sys.argv:
        baum = sys.argv[sys.argv.index("--nach") + 1]
        karte = os.path.join(baum, "sitemap.xml")
        xml = open(karte, encoding="utf-8", newline="").read()
        for ordner in ORDNER.values():
            shutil.copytree(os.path.join(dist, ordner), os.path.join(baum, ordner), dirs_exist_ok=True)
            xml, n = re.subn(rf"(<loc>https://faf\.net/{ordner}/</loc><lastmod>)[0-9-]+", rf"\g<1>{time.strftime('%Y-%m-%d')}", xml)
            assert n == 1, f"{ordner} steht nicht in {karte}"
        open(karte, "w", encoding="utf-8", newline="").write(xml)
        print(f"nach {baum} kopiert, Datum in sitemap.xml gesetzt")


if __name__ == "__main__":
    main()
