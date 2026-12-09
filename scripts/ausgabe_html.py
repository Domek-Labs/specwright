#!/usr/bin/env python3
"""HTML- und PDF-Ausgabe des Zusammenstellens: aus dem fertigen, geprüften Text eines Dokuments
(`zusammenstellen.fertiger_text`) eine eigenständige, druckfertige HTML-Datei und, wenn ein Browser
da ist, ein PDF daraus.

Vertrag: documents/decisions/0017-html-pdf-und-druckbild.md (Bezug 0009 und 0016), auch für Druckbild,
Umbrüche und Diagramme. Diese Datei prüft
nichts: Sie bekommt nur Text, den die Sicht-, Leck- und Gate-Prüfung schon durchgelassen hat, und
erzeugt nur, wenn auch das Markdown geschrieben wird. Sie fügt keinen Inhalt hinzu außer der
Kopfzeile (Titel und Stand), dem Mermaid-Skript, dem Seitenumbruch nach der Management Summary
(documents/decisions/0018-management-summary.md) und dem Inhaltsverzeichnis, das nur die
Überschriften der Bausteine wiederholt.

Druckbild: Diagramme brechen nicht über eine Seite, die Überschrift davor bleibt bei ihnen; lange oder breite Tabellen stehen in kleinerer
Schrift (nie unter 8 pt); vor dem ersten Baustein steht ein Inhaltsverzeichnis; Markierungen
(`[gemessen]`, `[Annahme]`, `[offen]`) stehen im Fließtext in `<span class="markierung">`, kleiner
und grau; unten „Seite x von y“.

Umbrüche und Diagramme: Erzwungen ist eine neue Seite nur nach der Management Summary und nach dem
Inhaltsverzeichnis; die Bausteine fließen weiter, jede Überschrift bleibt bei ihrem ersten Inhalt.
Ein Diagramm ist höchstens 120 mm hoch, damit es öfter auf die Restseite passt; ein breites Diagramm
mit Richtung `LR` oder `RL`, das auf Satzbreite unter 7 pt Schrift läge, wird mit Richtung `TB`
gezeichnet, wenn es dadurch größer wird (`druckrichtung`).

Die Umwandlung kennt den Umfang, den Bausteine nutzen: Überschriften (`#` bis `######`), Absätze,
Listen (auch verschachtelt und nummeriert), Tabellen (Kopfzeile, Trennzeile, Zeilen), Zitate,
Trennlinien, Fett (`**…**`, `__…__`), Inline-Code, eingezäunte Codeblöcke und Mermaid-Blöcke
(` ```mermaid `, als `<div class="mermaid">`). Jedes Zeichen des Texts wird HTML-maskiert; was die
Umwandlung nicht kennt (etwa ein Link, Kursiv, rohes HTML), steht deshalb als Text da — nie
verschluckt, nie als Markup ausgeführt.

Mermaid kommt aus einem CDN in fester Fassung mit Integritätsprüfung (MERMAID_URL,
MERMAID_INTEGRITY). Ohne Netz bleibt das Diagramm als Quelltext lesbar stehen.

PDF: `browser()` sucht `chromium`, `chromium-browser`, `google-chrome` im `PATH`; `drucke_pdf()`
druckt mit ihm headless. Fehlt der Browser oder misslingt der Druck, gibt es kein PDF und einen
Hinweis — nie einen Fehler, nie eine Installation.

Nur Standardbibliothek.
"""
import html
import os
import pathlib
import re
import shutil
import subprocess
import tempfile

BROWSER = ("chromium", "chromium-browser", "google-chrome")
MERMAID_URL = "https://cdn.jsdelivr.net/npm/mermaid@10.9.1/dist/mermaid.min.js"
MERMAID_INTEGRITY = "sha384-WmdflGW9aGfoBdHc4rRyWzYuAjEmDwMdGdiPNacbwfGKxBW/SO6guzuQ76qjnSlr"
# So lange wartet der Headless-Druck höchstens auf Skript und Netz (virtuelle Zeit, Millisekunden),
# damit die Diagramme gezeichnet sind, bevor gedruckt wird.
DRUCK_WARTEN_MS = 15000
# Obergrenze für den ganzen Browser-Aufruf (Sekunden); danach gilt der Druck als misslungen.
DRUCK_ZEITGRENZE = 120

KEIN_BROWSER = ("pdf: entfällt — kein Browser im PATH (chromium, chromium-browser, "
                "google-chrome); das HTML ist geschrieben")

_UEBERSCHRIFT = re.compile(r"^ {0,3}(#{1,6})(?:[ \t]+(.*?))?(?:[ \t]+#+)?[ \t]*$")
_ZAUN = re.compile(r"^( {0,3})(`{3,}|~{3,})[ \t]*([^`]*?)[ \t]*$")
_LINIE = re.compile(r"^ {0,3}([-*_])(?:[ \t]*\1){2,}[ \t]*$")
_PUNKT = re.compile(r"^( *)([-*+]|\d{1,9}[.)])(?:[ \t]+(.*))?$")
_ZITAT = re.compile(r"^ {0,3}> ?(.*)$")
_TRENNZEILE = re.compile(r"^ {0,3}\|?[ \t]*:?-+:?[ \t]*(?:\|[ \t]*:?-+:?[ \t]*)*\|?[ \t]*$")
_FETT = re.compile(r"\*\*(?=\S)(.+?)(?<=\S)\*\*|(?<!\w)__(?=\S)(.+?)(?<=\S)__(?!\w)")
_CODESPAN = re.compile(r"(`+)(.+?)(?<!`)\1(?!`)", re.S)
# Eine Markierung in Klammern wie in 0004 (`[gemessen]`, `[Annahme: …]`, `[offen]`, Groß-/
# Kleinschreibung egal) im Fließtext; in Inline-Code und Codeblöcken bleibt sie Code (0017).
_MARKE = re.compile(r"(?i)\[(?:gemessen|annahme|offen)(?::[^\]\n]*)?\]")
# Mermaid (0017): die Kopfzeile eines Flussdiagramms mit Richtung LR/RL (davor erlaubt: Leerzeilen und
# `%%`-Zeilen), die Form eines Knotens mit Beschriftung, Kantentext, Pfeile, Klassen am Knoten.
_RICHTUNG = re.compile(r"\A((?:[ \t]*(?:%%[^\n]*)?\n)*[ \t]*(?:flowchart|graph)[ \t]+)(LR|RL)\b")
_FORM = re.compile(r"(\w+)[ \t]*(?:\(\[|\[\[|\[\(|\(\(|\{\{|\[/|\[\\|[\[({>])\"?(.*?)\"?"
                   r"(?:\]\)|\]\]|\)\]|\)\)|\}\}|/\]|\\\]|[\])}])")
_KANTENTEXT = re.compile(r"\|[^|\n]*\||(?:--|==|-\.)[ \t]+[^\n]*?[ \t]+(?=--[->]|==>|\.->|---)")
_PFEIL = re.compile(r"(?:<|(?<!\w)[xo])?(?:-{2,}|={2,}|-\.+-|~{3,})(?:>|[xo](?!\w))?")
_KLASSE = re.compile(r":::\w+")
_KEINE_KNOTEN = re.compile(r"^(?:%%|(?:style|classDef|class|click|linkStyle|subgraph|direction|"
                           r"flowchart|graph)\b|end$)")

# Ab so vielen Zeilen (ohne Kopf) oder Spalten steht eine Tabelle in kleinerer Schrift (0017).
TABELLE_LANG = 15
TABELLE_BREIT = 5
# So viele Baustein-Überschriften (H1 nach dem Titel) braucht es mindestens für das
# Inhaltsverzeichnis und den Umbruch danach (0017); ein Dokument mit einem Baustein bleibt
# fortlaufend.
GLIEDERUNG_AB = 2
INHALT_TITEL = "Inhalt"

# Höchsthöhe eines gezeichneten Diagramms (0017): kleiner als eine halbe Seite (Satzspiegel 259 mm),
# damit vor einem Diagramm, das nicht mehr auf die Restseite passt, höchstens etwa eine halbe Seite
# frei bleibt.
DIAGRAMM_HOEHE_MM = 120
# Breite Diagramme (0017): Mermaid zeichnet in 16 px = 12 pt; auf die Satzbreite von A4 (210 mm
# minus zweimal 16 mm Rand = 178 mm, bei 96 px je Zoll) verkleinert, soll die Schrift nicht unter
# MINDESTSCHRIFT_PT fallen. Breite und Höhe schätzt `diagrammgroesse` vorab aus den Beschriftungen,
# als stünden alle Knoten in einer Reihe: in Richtung LR ZEICHEN_PX je Zeichen und KNOTEN_PX je
# Knoten (Innenabstand und Abstand zum nächsten), in Richtung TB RANG_PX je Knoten — gemessen an
# Mermaid 10.9.1 in Chromium.
MINDESTSCHRIFT_PT = 7
MERMAID_SCHRIFT_PT = 12
PX_JE_MM = 96 / 25.4
SATZBREITE_PX = 178 * PX_JE_MM
ZEICHEN_PX = 8
KNOTEN_PX = 68
RANG_PX = 84

CSS = """
:root { color-scheme: light; }
body { font-family: "Helvetica Neue", Arial, sans-serif; font-size: 10.5pt; line-height: 1.45;
       color: #1a1a1a; background: #fff; max-width: 48rem; margin: 2rem auto; padding: 0 1rem; }
header.kopf { display: flex; justify-content: space-between; gap: 1rem; font-size: 9pt;
              color: #555; border-bottom: 1px solid #bbb; padding-bottom: .3rem;
              margin-bottom: 1.5rem; }
h1 { font-size: 20pt; margin: 0 0 1rem; }
h2 { font-size: 14pt; margin: 1.6rem 0 .6rem; }
h3 { font-size: 12pt; margin: 1.2rem 0 .5rem; }
h4, h5, h6 { font-size: 10.5pt; margin: 1rem 0 .4rem; }
h1, h2, h3, h4, h5, h6 { break-after: avoid; page-break-after: avoid; }
p { margin: 0 0 .6rem; orphans: 3; widows: 3; }
ul, ol { margin: .3rem 0 .7rem; padding-left: 1.5rem; }
li { margin: .15rem 0; }
li > ul, li > ol { margin: .15rem 0 .2rem; }
table { border-collapse: collapse; width: 100%; margin: .8rem 0; font-size: 9.5pt;
        table-layout: auto; }
table.klein { font-size: 8.5pt; }
th, td { border: 1px solid #999; padding: .25rem .4rem; vertical-align: top; text-align: left;
         overflow-wrap: break-word; hyphens: auto; }
th { background: #eee; }
thead { display: table-header-group; }
tr, th, td { break-inside: avoid; page-break-inside: avoid; }
code { font-family: "DejaVu Sans Mono", Consolas, monospace; font-size: 9pt; background: #f3f3f3;
       padding: 0 .15rem; }
pre { background: #f3f3f3; padding: .5rem; white-space: pre-wrap; break-inside: avoid; }
pre code { background: none; padding: 0; }
div.mermaid { white-space: pre; font-family: "DejaVu Sans Mono", Consolas, monospace;
              font-size: 9pt; margin: .8rem 0; break-inside: avoid; page-break-inside: avoid;
              text-align: center; }
div.mermaid svg { max-width: 100%; max-height: @@DIAGRAMM_HOEHE@@; height: auto; break-inside: avoid;
                  page-break-inside: avoid; }
:is(h1, h2, h3, h4, h5, h6):has(+ div.mermaid) { break-after: avoid; page-break-after: avoid; }
span.markierung { font-size: 8pt; color: #6b6b6b; white-space: nowrap; }
nav.inhalt { margin: 1rem 0 1.5rem; break-after: page; page-break-after: always; }
nav.inhalt p.inhalt-titel { font-size: 14pt; font-weight: bold; margin: 0 0 .6rem; }
nav.inhalt ol { padding-left: 1.8rem; }
nav.inhalt a { color: inherit; text-decoration: none; }
blockquote { border-left: 3px solid #bbb; margin: .8rem 0; padding: 0 .8rem; color: #333; }
hr { border: none; border-top: 1px solid #bbb; margin: 1.2rem 0; }
div.seitenumbruch { break-after: page; page-break-after: always; }
@page { size: A4; margin: 20mm 16mm 18mm;
        @top-left { content: @@TITEL@@; font: 8pt "Helvetica Neue", Arial, sans-serif;
                    color: #555; }
        @top-right { content: @@STAND@@; font: 8pt "Helvetica Neue", Arial, sans-serif;
                     color: #555; }
        @bottom-right { content: "Seite " counter(page) " von " counter(pages);
                        font: 8pt "Helvetica Neue", Arial, sans-serif; color: #555; } }
@media screen {
  h1.baustein { margin-top: 2.5rem; padding-top: 1rem; border-top: 1px solid #bbb; }
}
@media print {
  body { max-width: none; margin: 0; padding: 0; }
  header.kopf { display: none; }
}
""".replace("@@DIAGRAMM_HOEHE@@", f"{DIAGRAMM_HOEHE_MM}mm")


# --- Inline ---------------------------------------------------------------------------------------

def inline(text):
    """Eine Zeile Text als HTML: alles maskiert, Inline-Code und Fett ausgezeichnet."""
    out = []
    pos = 0
    for m in _CODESPAN.finditer(text):
        out.append(_fett(text[pos:m.start()]))
        inhalt = m.group(2)
        if inhalt.startswith(" ") and inhalt.endswith(" ") and inhalt.strip():
            inhalt = inhalt[1:-1]
        out.append(f"<code>{html.escape(inhalt)}</code>")
        pos = m.end()
    out.append(_fett(text[pos:]))
    return "".join(out)


def _fett(text):
    text = html.escape(text)
    text = _MARKE.sub(lambda m: f'<span class="markierung">{m.group(0)}</span>', text)
    return _FETT.sub(lambda m: f"<strong>{m.group(1) or m.group(2)}</strong>", text)


# --- Blöcke ---------------------------------------------------------------------------------------

def _zellen(line):
    """Die Zellen einer Tabellenzeile; `\\|` und `|` in Inline-Code trennen nicht."""
    s = line.strip()
    if s.startswith("|"):
        s = s[1:]
    if s.endswith("|") and not s.endswith("\\|"):
        s = s[:-1]
    zellen, aktuell, i, code = [], [], 0, 0
    while i < len(s):
        c = s[i]
        if c == "\\" and i + 1 < len(s) and s[i + 1] == "|":
            aktuell.append("|")
            i += 2
            continue
        if c == "`":
            j = i
            while j < len(s) and s[j] == "`":
                j += 1
            lauf = j - i
            code = 0 if code == lauf else (lauf if code == 0 else code)
            aktuell.append(s[i:j])
            i = j
            continue
        if c == "|" and not code:
            zellen.append("".join(aktuell).strip())
            aktuell = []
        else:
            aktuell.append(c)
        i += 1
    zellen.append("".join(aktuell).strip())
    return zellen


def _ausrichtung(trennzeile):
    result = []
    for zelle in _zellen(trennzeile):
        links, rechts = zelle.startswith(":"), zelle.endswith(":")
        result.append("center" if links and rechts else "right" if rechts else
                      "left" if links else None)
    return result


def _ist_tabelle(lines, i):
    return ("|" in lines[i] and i + 1 < len(lines) and _TRENNZEILE.match(lines[i + 1])
            and "-" in lines[i + 1] and "|" in lines[i + 1])


def _tabelle(lines, i):
    kopf = _zellen(lines[i])
    ausrichtung = _ausrichtung(lines[i + 1])
    i += 2
    zeilen = []
    while i < len(lines) and lines[i].strip() and "|" in lines[i]:
        zeilen.append(_zellen(lines[i]))
        i += 1

    def zelle(tag, text, nr):
        a = ausrichtung[nr] if nr < len(ausrichtung) else None
        stil = f' style="text-align: {a}"' if a else ""
        return f"<{tag}{stil}>{inline(text)}</{tag}>"

    klein = len(zeilen) >= TABELLE_LANG or max([len(kopf)] + [len(z) for z in zeilen]) \
        >= TABELLE_BREIT
    teile = ['<table class="klein">' if klein else "<table>", "<thead><tr>" + "".join(zelle("th", t, n) for n, t in enumerate(kopf))
             + "</tr></thead>", "<tbody>"]
    for zeile in zeilen:
        teile.append("<tr>" + "".join(zelle("td", t, n) for n, t in enumerate(zeile)) + "</tr>")
    teile.append("</tbody></table>")
    return "\n".join(teile), i


def _codeblock(lines, i):
    m = _ZAUN.match(lines[i])
    einzug, zaun, info = len(m.group(1)), m.group(2), m.group(3)
    i += 1
    inhalt = []
    while i < len(lines):
        z = _ZAUN.match(lines[i])
        if z and z.group(2)[0] == zaun[0] and len(z.group(2)) >= len(zaun) and not z.group(3):
            i += 1
            break
        line = lines[i]
        weg = min(einzug, len(line) - len(line.lstrip(" ")))
        inhalt.append(line[weg:])
        i += 1
    sprache = info.split()[0].lower() if info.split() else ""
    quelle = "\n".join(inhalt)
    if sprache == "mermaid":
        return f'<div class="mermaid">{html.escape(druckrichtung(quelle))}</div>', i
    text = html.escape(quelle)
    klasse = f' class="language-{html.escape(sprache)}"' if sprache else ""
    return f"<pre><code{klasse}>{text}</code></pre>", i


def diagrammgroesse(quelle):
    """Die geschätzte Größe (px) eines Mermaid-Flussdiagramms, als stünden alle Knoten in einer
    Reihe (0017): (Breite in Richtung LR, Höhe in Richtung TB). Die Breite ist je Knoten ZEICHEN_PX
    mal die Länge seiner längsten Beschriftung (ohne Beschriftung: seiner Kennung) plus KNOTEN_PX, die
    Höhe RANG_PX je Knoten. Bei Verzweigungen ist beides mehr als die echte Größe."""
    laengen = {}
    for zeile in quelle.split("\n"):
        zeile = zeile.strip()
        if not zeile or _KEINE_KNOTEN.match(zeile):
            continue
        zeile = _KLASSE.sub("", _KANTENTEXT.sub(" ", zeile))
        for m in _FORM.finditer(zeile):
            laengen[m.group(1)] = max(laengen.get(m.group(1), 0), len(m.group(2)))
        zeile = _PFEIL.sub(" ", _FORM.sub(lambda m: f" {m.group(1)} ", zeile))
        for kennung in re.findall(r"\w+", zeile):
            laengen.setdefault(kennung, len(kennung))
    return (sum(ZEICHEN_PX * n + KNOTEN_PX for n in laengen.values()),
            RANG_PX * len(laengen))


def druckschrift(quelle):
    """Die geschätzte Schriftgröße (pt) eines Flussdiagramms im Druck (0017): (in Richtung LR auf
    Satzbreite, in Richtung TB auf DIAGRAMM_HOEHE_MM), nie größer als MERMAID_SCHRIFT_PT."""
    breite, hoehe = diagrammgroesse(quelle)
    return (MERMAID_SCHRIFT_PT * min(1, SATZBREITE_PX / max(breite, 1)),
            MERMAID_SCHRIFT_PT * min(1, DIAGRAMM_HOEHE_MM * PX_JE_MM / max(hoehe, 1)))


def druckrichtung(quelle):
    """Die Mermaid-Quelle für den Druck (0017): Ein Flussdiagramm mit Richtung `LR` oder `RL`, dessen
    Schrift auf Satzbreite unter MINDESTSCHRIFT_PT läge, bekommt die Richtung `TB` — wenn die Schrift
    in Richtung TB, auf DIAGRAMM_HOEHE_MM begrenzt, größer wird. Sonst bleibt die Quelle, wie sie
    ist. Geändert wird nur das Richtungswort in der Kopfzeile, nie ein Knoten oder eine Kante."""
    m = _RICHTUNG.match(quelle)
    if not m:
        return quelle
    quer, hoch = druckschrift(quelle)
    if quer >= MINDESTSCHRIFT_PT or hoch <= quer:
        return quelle
    return quelle[:m.start(2)] + "TB" + quelle[m.end(2):]


def _beginnt_block(lines, i):
    line = lines[i]
    return bool(_UEBERSCHRIFT.match(line) or _ZAUN.match(line) or _LINIE.match(line)
                or _ZITAT.match(line) or _PUNKT.match(line) or _ist_tabelle(lines, i))


def _liste(lines, i):
    """Eine Liste ab Zeile i, verschachtelt nach Einrückung."""
    teile = []
    stapel = []  # (einzug, tag)
    offen_li = []  # je Ebene: ob ein <li> offen ist
    while i < len(lines):
        line = lines[i]
        m = _PUNKT.match(line)
        if not line.strip():
            # Leerzeile: Die Liste geht weiter, wenn danach ein Punkt oder eine eingerückte
            # Folgezeile kommt.
            j = i + 1
            while j < len(lines) and not lines[j].strip():
                j += 1
            if j < len(lines) and (_PUNKT.match(lines[j]) and
                                   len(_PUNKT.match(lines[j]).group(1)) >= stapel[0][0]
                                   or lines[j].startswith("  ")):
                i = j
                continue
            break
        if m:
            einzug = len(m.group(1))
            tag = "ol" if m.group(2)[0].isdigit() else "ul"
            while stapel and einzug < stapel[-1][0]:
                teile.append("</li>" if offen_li.pop() else "")
                teile.append(f"</{stapel.pop()[1]}>")
            if stapel and einzug == stapel[-1][0] and tag != stapel[-1][1]:
                teile.append("</li>" if offen_li.pop() else "")
                teile.append(f"</{stapel.pop()[1]}>")
            if not stapel or einzug > stapel[-1][0]:
                start = ""
                if tag == "ol":
                    nr = int(m.group(2)[:-1])
                    start = f' start="{nr}"' if nr != 1 else ""
                teile.append(f"<{tag}{start}>")
                stapel.append((einzug, tag))
                offen_li.append(False)
            elif offen_li[-1]:
                teile.append("</li>")
            teile.append("<li>" + inline(m.group(3) or ""))
            offen_li[-1] = True
            i += 1
            continue
        if _beginnt_block(lines, i) and not line.startswith("  "):
            break
        if not line.startswith(" ") and not stapel:
            break
        # Folgezeile des offenen Punkts.
        teile.append("\n" + inline(line.strip()))
        i += 1
    while stapel:
        teile.append("</li>" if offen_li.pop() else "")
        teile.append(f"</{stapel.pop()[1]}>")
    return "".join(teile), i


def bloecke(lines):
    """Die Zeilen eines Markdown-Texts als HTML-Blöcke (Liste von Strings)."""
    out = []
    i = 0
    while i < len(lines):
        line = lines[i]
        if not line.strip():
            i += 1
            continue
        if _ZAUN.match(line):
            block, i = _codeblock(lines, i)
            out.append(block)
            continue
        m = _UEBERSCHRIFT.match(line)
        if m:
            ebene = len(m.group(1))
            out.append(f"<h{ebene}>{inline(m.group(2) or '')}</h{ebene}>")
            i += 1
            continue
        if _LINIE.match(line):
            out.append("<hr>")
            i += 1
            continue
        if _ist_tabelle(lines, i):
            block, i = _tabelle(lines, i)
            out.append(block)
            continue
        if _ZITAT.match(line):
            inhalt = []
            while i < len(lines) and lines[i].strip() and (_ZITAT.match(lines[i]) or inhalt):
                z = _ZITAT.match(lines[i])
                if not z and _beginnt_block(lines, i):
                    break
                inhalt.append(z.group(1) if z else lines[i])
                i += 1
            out.append("<blockquote>\n" + "\n".join(bloecke(inhalt)) + "\n</blockquote>")
            continue
        if _PUNKT.match(line):
            block, i = _liste(lines, i)
            out.append(block)
            continue
        absatz = [line.strip()]
        i += 1
        while i < len(lines) and lines[i].strip() and not _beginnt_block(lines, i):
            absatz.append(lines[i].strip())
            i += 1
        out.append("<p>" + "\n".join(inline(z) for z in absatz) + "</p>")
    return out


def gliederung(teile, vorne):
    """Die Blöcke `teile` mit Gliederung (0017): Jede H1 ab dem Block `vorne` — die Überschrift
    eines Bausteins; davor stehen der Titel und gegebenenfalls Lesehilfe und Management Summary —
    bekommt eine Kennung `baustein-<n>` und die Klasse `baustein`, und vor der
    ersten steht ein Inhaltsverzeichnis `<nav class="inhalt">` mit einem Verweis je H1, in der
    Reihenfolge des Dokuments. Gezählt werden nur H1 auf oberster Ebene, nicht in einem Zitat. Mit
    weniger als GLIEDERUNG_AB solchen Überschriften bleiben die Blöcke unverändert."""
    stellen = [n for n in range(vorne, len(teile)) if teile[n].startswith("<h1>")]
    if len(stellen) < GLIEDERUNG_AB:
        return teile
    out = list(teile)
    eintraege = []
    for nr, stelle in enumerate(stellen, 1):
        inhalt = teile[stelle][len("<h1>"):-len("</h1>")]
        out[stelle] = f'<h1 id="baustein-{nr}" class="baustein">{inhalt}</h1>'
        eintraege.append(f'<li><a href="#baustein-{nr}">{inhalt}</a></li>')
    verzeichnis = (f'<nav class="inhalt" aria-label="{INHALT_TITEL}">\n'
                   f'<p class="inhalt-titel">{INHALT_TITEL}</p>\n<ol>\n'
                   + "\n".join(eintraege) + "\n</ol>\n</nav>")
    out.insert(stellen[0], verzeichnis)
    return out


def _css_text(text):
    """Ein CSS-String: Anführungszeichen, Backslash, Zeilenumbruch und `<` maskiert."""
    ersatz = {"\\": "\\\\", '"': '\\"', "\n": "\\A ", "<": "\\3C "}
    return '"' + "".join(ersatz.get(c, c) for c in text) + '"'


def dokument(text, stand, umbruch=None):
    """Die HTML-Datei zum fertigen Markdown-Text `text`; die erste Zeile ist `# <Titel>`. Mit
    `umbruch` (eine Zeilenzahl) beginnt nach den ersten `umbruch` Zeilen eine neue Druckseite: ein
    `<div class="seitenumbruch">` zwischen den Blöcken davor und danach (die Management Summary,
    0018). Die Stelle muss zwischen zwei Blöcken liegen, etwa vor einer Leerzeile. Die Gliederung
    (`gliederung`, 0017) zählt die H1 nach dem Titel, mit `umbruch` erst die nach dem Umbruch."""
    lines = text.split("\n")
    m = _UEBERSCHRIFT.match(lines[0]) if lines else None
    titel = (m.group(2) or "") if m else ""
    # Erst der Stand (ein Datum), dann der Titel: Ein Titel mit `@@STAND@@` bleibt so Text.
    css = CSS.replace("@@STAND@@", _css_text(f"Stand {stand}")).replace("@@TITEL@@",
                                                                         _css_text(titel))
    if umbruch is None:
        teile = bloecke(lines)
        vorne = 1 if teile and teile[0].startswith("<h1>") else 0
    else:
        teile = bloecke(lines[:umbruch]) + ['<div class="seitenumbruch"></div>']
        vorne = len(teile)
        teile += bloecke(lines[umbruch:])
    rumpf = "\n".join(gliederung(teile, vorne))
    mermaid = ""
    if '<div class="mermaid">' in rumpf:
        mermaid = (f'<script src="{MERMAID_URL}" integrity="{MERMAID_INTEGRITY}" '
                   'crossorigin="anonymous"></script>\n'
                   '<script>\nif (window.mermaid) {\n'
                   '  mermaid.initialize({startOnLoad: true, securityLevel: "strict", '
                   'theme: "neutral"});\n}\n</script>\n')
    return ("<!doctype html>\n"
            '<html lang="de">\n<head>\n<meta charset="utf-8">\n'
            '<meta name="viewport" content="width=device-width, initial-scale=1">\n'
            f"<title>{html.escape(titel)}</title>\n<style>{css}</style>\n</head>\n<body>\n"
            f'<header class="kopf"><span>{html.escape(titel)}</span>'
            f"<span>Stand {html.escape(stand)}</span></header>\n"
            f"<main>\n{rumpf}\n</main>\n{mermaid}</body>\n</html>\n")


# --- PDF ------------------------------------------------------------------------------------------

def browser():
    """Der erste Browser aus BROWSER im PATH, oder None."""
    for name in BROWSER:
        pfad = shutil.which(name)
        if pfad:
            return pfad
    return None


def drucke_pdf(programm, html_pfad, pdf_pfad):
    """Druckt `html_pfad` headless nach `pdf_pfad`. Liefert None bei Erfolg, sonst den Grund (ein
    Satz). Der Druck geht in eine Temporärdatei im Zielverzeichnis, die erst bei Erfolg umbenannt
    wird; ein eigenes, leeres Profil hält einen laufenden Browser heraus."""
    verzeichnis = os.path.dirname(pdf_pfad)
    try:
        fd, tmp = tempfile.mkstemp(prefix=f".{os.path.basename(pdf_pfad)}.", suffix=".tmp",
                                   dir=verzeichnis)
        os.close(fd)
        os.unlink(tmp)
    except OSError as exc:
        return f"Temporärdatei nicht anlegbar: {exc}"
    try:
        with tempfile.TemporaryDirectory(prefix="specwright-druck-") as profil:
            aufruf = [programm, "--headless", "--disable-gpu", f"--user-data-dir={profil}",
                      "--no-pdf-header-footer", f"--virtual-time-budget={DRUCK_WARTEN_MS}",
                      f"--print-to-pdf={tmp}", pathlib.Path(html_pfad).resolve().as_uri()]
            try:
                proc = subprocess.run(aufruf, stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL,
                                      stderr=subprocess.DEVNULL, timeout=DRUCK_ZEITGRENZE)
            except subprocess.TimeoutExpired:
                return f"Druck nach {DRUCK_ZEITGRENZE} s abgebrochen"
            except OSError as exc:
                return f"Browser nicht startbar: {exc}"
        if proc.returncode != 0:
            return f"Browser endete mit Exit {proc.returncode}"
        if not os.path.isfile(tmp) or os.path.getsize(tmp) == 0:
            return "Browser hat kein PDF geschrieben"
        umask = os.umask(0)
        os.umask(umask)
        os.chmod(tmp, 0o666 & ~umask)
        os.replace(tmp, pdf_pfad)
        return None
    except OSError as exc:
        return f"PDF nicht schreibbar: {exc}"
    finally:
        if os.path.lexists(tmp):
            try:
                os.unlink(tmp)
            except OSError:
                pass
