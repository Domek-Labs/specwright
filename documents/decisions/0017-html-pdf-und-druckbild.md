# 0017 — HTML und PDF neben dem Markdown, mit festem Druckbild

## Ausgangslage

Ein Dokument aus [0009](0009-zusammenstellen.md) ist Markdown. Für die Weitergabe an einen
Auftraggeber braucht es ein PDF, und Ablaufdiagramme sind im Markdown für den Leser nur Quelltext.
Ohne eigenen Weg entsteht das PDF von Hand: Markdown-Renderer und Mermaid aus einem CDN in einer
HTML-Hülle, gedruckt mit `chromium --headless`.

Ein langes Dokument ist im Druck schwer zu lesen, wenn das Druckbild nicht geregelt ist:
Diagramme springen über eine Seite, es gibt kein Verzeichnis, Bausteine laufen ineinander, und die
Markierungen stehen so groß wie der Text daneben. Erzwungene Umbrüche helfen nur an wenigen Stellen:
Beginnt jeder Baustein auf einer neuen Seite, lassen kurze Bausteine den Rest ihrer Seite leer und
die Seitenzahl verdoppelt sich fast. Ein Diagramm, das nicht über eine Seite bricht und bis zu einer
ganzen Seite hoch sein darf, springt samt Überschrift auf die nächste Seite, sobald es nicht
auf die Restseite passt, und lässt davor bis zu einer ganzen Seite leer. Ein breites Diagramm
(`flowchart LR`) druckt auf Seitenbreite sehr klein.

Das Druckbild ändert nur `scripts/ausgabe_html.py`, nie das Markdown.

## Entscheidung

1. **Drei Dateien, ein Text.** `scripts/zusammenstellen.py` schreibt neben `<name>-<datum>.md`
   ([0014](0014-einseiter.md)) die Datei `<name>-<datum>.html` und, wenn ein Browser da ist,
   `<name>-<datum>.pdf`. Alle drei entstehen aus genau dem Text, den `fertiger_text`
   ([0016](0016-markierungen-im-export.md)) liefert — nach Sicht-, Leck- und Gate-Prüfung, mit
   Lesehilfe oder ausgeblendeten Markierungen. Blockiert die Prüfung, entsteht keine der drei
   (Exit 1). stdout nennt bei Exit 0 je geschriebene Datei ihren Pfad auf einer Zeile, in der
   Reihenfolge Markdown, HTML, PDF.
2. **Die HTML-Datei ist eigenständig und druckfertig.** Sie trägt ihr CSS selbst: Druck auf A4,
   Kopfzeile mit Titel und Stand (das Datum der Ausgabe) auf jeder Seite, Seitenzahl unten,
   Tabellen mit Rahmen, kein Seitenumbruch in einer Tabellenzeile, Tabellenkopf auf jeder Seite
   wiederholt (`thead` mit `display: table-header-group`). Am Bildschirm steht die Kopfzeile einmal
   über dem Dokument.
3. **Eigene Umwandlung, nur Standardbibliothek.** `scripts/ausgabe_html.py` wandelt den Umfang um,
   den Bausteine nutzen: Überschriften, Absätze, Listen (verschachtelt, nummeriert), Tabellen,
   Zitate, Trennlinien, Fett, Inline-Code, eingezäunte Codeblöcke und Mermaid-Blöcke. Jedes Zeichen
   wird HTML-maskiert, bevor Markup dazukommt. Was die Umwandlung nicht kennt — ein Link, Kursiv,
   rohes HTML —, steht deshalb als Text da: nie verschluckt, nie als Markup ausgeführt. Ein Test
   prüft das an der vollen Fassung des Beispielvorhabens Wort für Wort.
4. **Mermaid aus einem CDN in fester Fassung.** Ein Block ` ```mermaid ` wird
   `<div class="mermaid">` mit dem maskierten Quelltext. Nur wenn das Dokument einen solchen Block
   hat, lädt die Seite `https://cdn.jsdelivr.net/npm/mermaid@10.9.1/dist/mermaid.min.js` mit
   Integritätsprüfung (`integrity="sha384-…"`, der Wert steht in `MERMAID_INTEGRITY`). Ändert
   jemand die Datei am CDN, lädt der Browser sie nicht.
5. **Ohne Netz bleibt das Diagramm lesbar.** Lädt das Skript nicht, steht im `div` der Quelltext des
   Diagramms in fester Breite, Zeile für Zeile — so lesbar wie im Markdown, nicht verschluckt.
6. **PDF nur mit vorhandenem Browser.** Das Skript sucht `chromium`, `chromium-browser` und
   `google-chrome` im `PATH`, in dieser Reihenfolge, und druckt mit dem ersten headless
   (`--print-to-pdf`). Es wartet auf das Zeichnen der Diagramme über `--virtual-time-budget`
   (15 s virtuelle Zeit) und nutzt ein eigenes, leeres Profil, damit ein laufender Browser nicht
   betroffen ist; der ganze Aufruf hat eine Obergrenze von 120 s. Fehlt der Browser, bleibt es beim
   HTML mit dem Hinweis `zusammenstellen.py: pdf: entfällt — kein Browser im PATH …` auf stderr.
   Misslingt der Druck, steht der Grund im Hinweis. Beides ist kein Fehler: Exit und Markdown/HTML
   ändern sich nicht, installiert wird nichts. Ein PDF desselben Namens aus einem vorigen Lauf
   wird in diesem Fall entfernt, mit Hinweis — es passt nicht zum neuen Markdown.
7. **Diagramme bleiben auf einer Seite und sind höchstens 120 mm hoch.** Das gezeichnete Diagramm
   (das SVG, das Mermaid erst im Browser in `div.mermaid` einsetzt) hat eine eigene Regel
   `div.mermaid svg` mit `break-inside: avoid`, `max-height: 120mm` (`DIAGRAMM_HOEHE_MM`),
   `max-width: 100%` und `height: auto`. Ein Diagramm, das höher gezeichnet würde, wird deshalb mit
   gleichem Seitenverhältnis kleiner; geteilt wird es nie. Der Satzspiegel von A4 ist 259 mm hoch
   (297 mm minus 20 mm oben und 18 mm unten). Springt ein Diagramm, weil es nicht auf die
   Restseite passt, bleiben davor höchstens 120 mm plus seine Überschrift frei, also etwa eine halbe
   Seite statt bis zu einer ganzen.
8. **Breite Diagramme werden von oben nach unten gezeichnet.** Ein Flussdiagramm (`flowchart` oder
   `graph`) mit Richtung `LR` oder `RL`, dessen Schrift auf Satzbreite (178 mm) unter 7 pt
   (`MINDESTSCHRIFT_PT`) läge, bekommt im HTML die Richtung `TB` — aber nur, wenn die Schrift in
   Richtung `TB`, auf 120 mm Höhe begrenzt, dadurch größer wird (`druckrichtung`). Geändert wird
   allein das Richtungswort in der Kopfzeile; Knoten, Beschriftungen und Kanten bleiben Zeichen für
   Zeichen dieselben. Ein Unterdiagramm mit eigener `direction` bleibt, wie es ist.

   Die Größe schätzt das Skript vorab aus der Quelle (`diagrammgroesse`), als stünden alle Knoten in
   einer Reihe: in Richtung `LR` 8 px je Zeichen der längsten Beschriftung eines Knotens plus 68 px je
   Knoten, in Richtung `TB` 84 px je Knoten. Mermaid zeichnet in 16 px (12 pt). Die Werte sind an
   Mermaid 10.9.1 in Chromium gemessen: zehn Knoten in einer Reihe 1271 px breit und 832 px hoch, zwei
   Knoten mit 1 und 40 Zeichen 408 px breit; geschätzt 1336 px, 840 px und 424 px. Bei Verzweigungen
   ist die Schätzung größer als das echte Diagramm; gedreht wird dann eher zu früh als zu spät, und auf
   einer Hochformatseite ist `TB` die Richtung mit mehr Platz.

   Im Beispielvorhaben: Der „Lösungsüberblick“ (sieben Knoten, lange Beschriftungen) läge in `LR`
   bei etwa 5 pt, in `TB` bei etwa 9 pt. Eine Kette aus zehn Knoten mit kurzen Wörtern steigt nur von
   etwa 6,0 pt auf 6,5 pt; eine Kette aus 26 Knoten würde in `TB` kleiner und bleibt deshalb in `LR`.
9. **Tabellen.** Die Spaltenbreiten bestimmt der Inhalt (`table-layout: auto`); ein langes Wort bricht
   in der Zelle um (`overflow-wrap: break-word`, Silbentrennung nach `lang="de"`). Eine Tabelle mit
   mindestens 15 Zeilen (ohne Kopf, `TABELLE_LANG`) oder mindestens 5 Spalten (`TABELLE_BREIT`) bekommt
   die Klasse `klein` und steht in 8,5 pt statt 9,5 pt. Keine Schrift im Druckbild ist kleiner als
   8 pt; ein Test prüft das an allen Größen im CSS.
10. **Gliederung: Umbrüche nur nach Management Summary und Inhaltsverzeichnis.** Die erste H1 ist der
    Titel des Dokuments. Mit Management Summary ([0018](0018-management-summary.md)) zählen erst die
    H1 nach deren Seitenumbruch, ohne sie alle H1 nach dem Titel; das sind die Überschriften der
    Bausteine. Jede davon bekommt eine Kennung `baustein-<n>` und die Klasse `baustein` (Verweisziel
    im Verzeichnis, Trennlinie am Bildschirm), aber keinen Umbruch: Die Bausteine fließen. Gezählt
    werden nur H1 auf oberster Ebene, nicht in einem Zitat oder Codeblock. Eine neue Seite erzwingen
    genau zwei Regeln: `div.seitenumbruch` nach der Management Summary und `nav.inhalt` mit
    `break-after: page` nach dem Inhaltsverzeichnis.
11. **Überschriften bleiben bei ihrem Inhalt.** Jede Überschrift `h1` bis `h6` hat
    `break-after: avoid`. Die Überschrift unmittelbar vor einem Diagramm hält zusätzlich eine eigene
    Regel `:is(h1, …, h6):has(+ div.mermaid)` mit `break-after: avoid` bei ihm. Steht ein Absatz
    zwischen Überschrift und Diagramm, greift nur die allgemeine Regel. Keine Überschrift steht
    allein am Seitenende.
12. **Inhaltsverzeichnis.** Vor der ersten Baustein-H1 steht `<nav class="inhalt">` mit der
    Überschrift „Inhalt“ und einem nummerierten Verweis je Baustein-H1 auf deren Kennung, in der
    Reihenfolge der Zusammenstellung. Mit Management Summary steht es nach deren Umbruch auf einer
    eigenen Seite, ohne sie auf der ersten Seite unter Titel und Lesehilfe; danach beginnt in beiden
    Fällen eine neue Seite. Es wiederholt nur die Überschriften und fügt keinen eigenen Text hinzu
    außer dem Wort „Inhalt“. Seitenzahlen im Verzeichnis gibt es nicht: Chromium kennt
    `target-counter()` nicht. Im PDF sind die Einträge anklickbare Verweise.

    Hat ein Dokument weniger als zwei Baustein-H1 (`GLIEDERUNG_AB`), etwa ein Einseiter oder eine
    Zusammenstellung aus einem Baustein, gibt es weder Verzeichnis noch den Umbruch danach: Ein
    Verzeichnis mit einem Eintrag sagt nichts, und ein Einseiter soll eine Seite bleiben.
13. **Markierungen dezent.** Im Fließtext steht jede Markierung in Klammern — `[gemessen]`,
    `[Annahme]`, `[offen]`, auch mit Rest wie `[Annahme: …]`, Groß-/Kleinschreibung egal — in
    `<span class="markierung">`, in 8 pt und grau. Das gilt für die Form, die `fertiger_text` bei
    `markierungen: zeigen` ([0016](0016-markierungen-im-export.md)) stehen lässt, auch in
    Tabellenzellen, Listen und der Lesehilfe. In eingezäunten Codeblöcken, in Mermaid-Diagrammen und
    in Inline-Code bleibt die Klammer Code: Das ist dieselbe Grenze wie in den Gates
    ([0004](0004-gates-aufruf-und-ausnahmen.md)), und Inline-Code ist schon vom Text abgesetzt. Bei
    `ausblenden` gibt es nichts zu gestalten.
14. **Lesbarkeit.** Grundschrift 10,5 pt mit Zeilenhöhe 1,45. Absätze mit Abstand darunter und ohne
    einzelne Zeilen am Seitenrand (`orphans`/`widows` 3), Listen eingerückt und mit Abstand davor und
    danach. Codeblöcke und `div.mermaid` haben `break-inside: avoid`.
15. **Kopf- und Fußzeile über CSS `@page`.** Oben links der Titel, oben rechts „Stand <Datum>“, unten
    rechts „Seite x von y“ (`"Seite " counter(page) " von " counter(pages)`), in 8 pt in der Schrift
    des Dokuments. Gedruckt wird mit `chromium --headless --print-to-pdf` und
    `--no-pdf-header-footer`: Chromium setzt dann seine eigene Kopf- und Fußzeile (Dateipfad, Datum)
    nicht und druckt die `@page`-Randfelder, die das Dokument selbst trägt. Die Randfelder wirken in
    jedem Browser, der sie kennt, auch beim Drucken von Hand.

## Alternativen

- **Mermaid in die HTML-Datei einbetten.** Verworfen: rund 3,3 MB Skript in jeder Ausgabe und im
  Repository, nur damit die Diagramme auch ohne Netz gezeichnet werden. Ohne Netz bleibt der
  Quelltext lesbar (Punkt 5), und für das PDF ist der Rechner mit Browser in der Regel online.
- **Mermaid ohne feste Fassung (`mermaid@10` oder `latest`).** Verworfen: Das Dokument sähe je nach
  Tag anders aus, und eine Integritätsprüfung ist nur mit fester Fassung möglich.
- **Ein Markdown-Paket (`markdown`, `mistune`).** Verworfen: AGENTS.md lässt nur die
  Standardbibliothek zu; das Plugin muss in jedem Projektordner laufen, ohne dass dort etwas
  installiert wird.
- **Eine PDF-Bibliothek oder ein Browser als Abhängigkeit.** Verworfen aus demselben Grund. Wer
  kein PDF bekommt, druckt das HTML aus jedem Browser selbst.
- **HTML aus den Bausteinen statt aus dem fertigen Text.** Verworfen: Dann gäbe es zwei Wege zum
  Inhalt, und Lesehilfe, Ausblenden und Einseiter-Auszug müssten zweimal stimmen
  ([0016](0016-markierungen-im-export.md)).
- **Die Diagrammhöhe im Skript messen und das Diagramm vorab verkleinern.** Verworfen: Die Größe
  entsteht erst im Browser, wenn Mermaid zeichnet; das Skript kennt sie nicht. `max-height` auf dem
  SVG wirkt genau dann.
- **Ein Skript im Browser, das den Rest der Seite misst und das Diagramm passend verkleinert**,
  etwa „auf die Restseite verkleinern, solange mindestens 60 % der Breite bleiben“. Verworfen:
  Weder CSS noch ein Skript im Browser kennt beim Drucken den Platz, der auf einer Seite noch frei
  ist; Chromium stellt Seitengrenzen keinem Skript zur Verfügung, und die Messung wäre eine eigene
  Nachbildung des Seitenumbruchs. Die feste Höchsthöhe (Punkt 7) ist der nächstbeste Weg.
- **Höchsthöhe 225 mm** (Satzspiegel abzüglich Platz für die Überschrift). Verworfen: Ein Diagramm
  dieser Höhe, das nicht auf die Restseite passt, lässt davor bis zu einer ganzen Seite leer.
- **Höchsthöhe 135 mm.** Verworfen: Im Probedruck mit dem Beispielvorhaben blieb vor dem
  „Lösungsüberblick“ gut die Hälfte einer Seite leer; mit 120 mm passte er auf die Restseite.
- **Breites Diagramm in voller Seitenbreite ohne Randabzug.** Verworfen: Das gewinnt nur die 32 mm
  der beiden Seitenränder (18 %) — aus 5 pt würden etwa 6 pt — und das Diagramm liefe in die
  Randfelder mit Kopf- und Fußzeile (Punkt 15).
- **Breites Diagramm um 90° gedreht oder auf einer Querformatseite.** Verworfen: Der Leser muss das
  Blatt drehen, und eine benannte Querformatseite (`@page quer`) zwingt vor und nach dem Diagramm
  einen Umbruch — genau die Umbrüche, die Punkt 10 vermeidet.
- **Jeden Baustein auf einer neuen Seite beginnen** (`break-before: page` je Baustein-H1), auch mit
  zusammengefassten kurzen Bausteinen. Verworfen: Kurze Bausteine lassen den Rest ihrer Seite leer,
  die Seitenzahl verdoppelt sich fast, und das Druckbild kennt die Länge eines Bausteins auf der
  Seite nicht.
- **Neue Seite für einen Baustein nur, wenn weniger als ein Viertel der Seite frei ist.** Verworfen:
  lässt sich in CSS nicht ausdrücken.
- **`break-before: page` für jede H1 außer der ersten, ohne Ausnahme.** Verworfen: Die Management
  Summary ist eine H1 und stünde dann allein auf Seite 2, der Titel allein auf Seite 1. Die Summary
  hat ihren eigenen Umbruch danach ([0018](0018-management-summary.md)).
- **Die Markierungen schon im Markdown umschreiben.** Verworfen: Das Markdown bleibt reiner Text;
  die Gestaltung betrifft nur das Druckbild.
- **Ein Verzeichnis mit Seitenzahlen über einen zweiten Druckdurchgang.** Verworfen: doppelte
  Druckzeit und ein PDF-Parser ohne Fremdpaket; die Verweise im PDF ersetzen das Blättern.
- **Kopf- und Fußzeile über die DevTools-Schnittstelle** (`Page.printToPDF` mit `headerTemplate`).
  Verworfen: Das verlangt eine Verbindung zum Browser über eine Schnittstelle, die die Kommandozeile
  nicht bietet — dafür bräuchte es ein Fremdpaket oder eigenen WebSocket-Code, und das HTML druckte
  aus einem anderen Browser ohne Fußzeile.

## Folgen

- Jede Ausgabe hat zwei oder drei Dateien. Ohne Browser steht in jedem Lauf mit Exit 0 der
  PDF-Hinweis auf stderr; der Skill `export` gibt ihn unverändert wieder und zählt ihn nicht als
  Warnung.
- `scripts/ausgabe_html.py`: CSS, `gliederung()`, die Klasse `klein` für Tabellen, `span.markierung`
  in `inline()`, `diagrammgroesse`, `druckschrift`, `druckrichtung` und die Konstanten
  `TABELLE_LANG`, `TABELLE_BREIT`, `GLIEDERUNG_AB`, `INHALT_TITEL`, `DIAGRAMM_HOEHE_MM`,
  `MINDESTSCHRIFT_PT` und die Schätzwerte für Diagramme. Das Druckbild ändert
  `scripts/zusammenstellen.py` nicht.
- Das HTML hat Text, der nicht im Markdown steht: das Wort „Inhalt“ und die Überschriften der
  Bausteine ein zweites Mal im Verzeichnis, und bei einem gedrehten Diagramm `TB` statt `LR` oder
  `RL`. Der Test „nichts wird verschluckt“ (Punkt 3) lässt das Verzeichnis und das Richtungswort
  deshalb beim Wortvergleich aus.
- Die Tests hängen nicht davon ab, ob ein Browser installiert ist: Sie rufen das Skript mit einem
  `PATH` ohne Browser auf, und die PDF-Tests legen eine Attrappe in den `PATH`, die an den
  übergebenen `--print-to-pdf`-Pfad schreibt. Die Tests prüfen das erzeugte HTML (Regeln,
  Verzeichnis, Klassen); den echten Druck mit gezeichneten Diagrammen und ob Chromium die Regeln
  einhält, prüft niemand automatisch — das bleibt ein Handtest.
- Die Kopfzeile in jeder Druckseite nutzt Randfelder von `@page` (`@top-left`, `@top-right`); ältere
  Browser ohne diese Randfelder drucken ohne Kopfzeile, der Inhalt bleibt gleich.
- Ein Diagramm, das höher als 120 mm gezeichnet würde, wird lesbar nur so weit, wie die
  Verkleinerung es zulässt; unter 7 pt fällt eine Kette aus zehn kurzen Knoten auch gedreht. Das ist
  der Preis für die kleinere Lücke. Ein so langes Diagramm gehört in mehrere kleinere geteilt — das
  entscheidet der Baustein, nicht das Druckbild.
- Ob die Management Summary auf eine Seite passt, hängt am Inhalt
  ([0018](0018-management-summary.md)) und ist nicht Teil dieser Entscheidung. Im Handtest mit dem
  Beispielvorhaben läuft sie auf eine zweite Seite über.
- Probedruck mit Chromium, Beispielvorhaben mit einem zusätzlichen `flowchart LR` aus zehn Knoten
  (drei Diagramme): Fassung für den Auftraggeber 12 Seiten gegen 28 mit Umbruch je Baustein,
  vollständige Fassung 10 gegen 31. Kein Diagramm geteilt, keine leere halbe Seite vor einem
  Diagramm. Leer bleiben nur die Reste der Seiten vor den beiden erzwungenen Umbrüchen.
