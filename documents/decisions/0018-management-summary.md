# 0018 — Management Summary: eine Seite nach dem Titel, nach fester Regel

## Ausgangslage

Ein Dokument für einen Auftraggeber umfasst schnell fünfzehn bis zwanzig Seiten. Was der
Auftraggeber selbst tun muss, steht dann erst am Schluss. Ein Beispiel: Er muss als Anbieter die
Ausnahme nach Art. 6 Abs. 3 dokumentieren und das System registrieren, und das steht in den
Bausteinen 22 und 29. Ein Leser im Management liest nur die erste Seite. Steht dort nichts davon,
erreicht ihn das Wichtigste nicht.

Die Seite ist ein optionales Feld der Zusammenstellung ([0009](0009-zusammenstellen.md)). Ihre
Auszüge folgen dem Einseiter ([0014](0014-einseiter.md)): wörtliche Inhaltsblöcke über
`inhaltsbloecke()` und `auszug()`, keine eigene Prosa. Sicht-, Leck- und Gate-Prüfung
([0009](0009-zusammenstellen.md)), Lesehilfe und Ausblenden
([0016](0016-markierungen-im-export.md)) und die drei Ausgabedateien
([0017](0017-html-pdf-und-druckbild.md)) gelten auch für diese Seite. Das YAML-Teilformat aus
[0002](0002-vorlage-kopf-und-zuordnung.md) gilt für das Feld: flache Schlüssel, einzeilige Listen.

## Entscheidung

1. **Optionales Feld der Zusammenstellung:** `zusammenfassung: ja | nein`. Ohne Feld gilt `nein`.
   Ein anderer Wert ist ein Aufruffehler (Exit 2) mit der Meldung
   `unbekannter Wert für zusammenfassung: <wert> (erlaubt: ja, nein)`. Mit `format: einseiter` ist
   `ja` ebenfalls ein Aufruffehler, denn der Einseiter ist selbst schon die eine Seite. Mit
   `format: vollstaendig` gilt das Feld wie sonst. In den Vorlagen
   `vorlage/zusammenstellungen/auftraggeber.yaml` und `endkunde.yaml` steht `zusammenfassung: ja`;
   `intern.yaml` setzt das Feld nicht. Ein Vorhaben übernimmt die Vorlagen beim Anlegen; ein schon
   angelegtes behält seine Zusammenstellungen.
2. **Die Seite steht nach dem Titel.** Sie beginnt mit der Überschrift `# Management Summary` und
   steht auf derselben Ebene wie die Bausteine. Darunter folgen höchstens fünf Punkte, je mit einer
   Überschrift `## <Punkt>`, in dieser Reihenfolge. Ein Punkt ohne Inhalt entfällt. Zeigt kein
   Punkt etwas, gibt es keine Seite. Die Lesehilfe ([0016](0016-markierungen-im-export.md)) kommt
   beim Schreiben zwischen Titel und Seite.
3. **Feste Auswahl, wörtlich.** Jeder Punkt zitiert Inhaltsblöcke ([0014](0014-einseiter.md)) aus
   einem Baustein der Zusammenstellung. Ein Block steht höchstens einmal auf der Seite.
   Tabellenzeilen erscheinen mit der Kopf- und der Trennzeile ihrer Tabelle.

   **Abschnittsregel:** Ein „Abschnitt X“ sind die Inhaltsblöcke zwischen der Überschrift X und der
   nächsten Überschrift gleicher oder höherer Ebene. Eine tiefere Überschrift gehört zum Abschnitt.
   Verglichen wird der Überschriftstext ohne `#`, ohne äußeren Leerraum, mit zusammengefasstem
   Leerraum und ohne Groß-/Kleinschreibung. Eine Überschrift in einem Codeblock zählt nicht. Fehlt
   der Abschnitt, gelten die ersten Inhaltsblöcke des ganzen Bausteins.

   | Punkt | Quelle | Regel | höchstens |
   |---|---|---|---|
   | Worum es geht | `01-zweck` | Abschnitte „Wer das Problem hat“ und „Woran man merkt, dass es gelöst ist“ | je zwei Blöcke |
   | Einordnung EU AI Act | `30-einordnung-kurz` | Blöcke, die mit `Vorläufige Klasse:` oder `Transparenzpflichten:` beginnen | alle |
   | Was zu tun ist | `22-offene-punkte` | Zeilen der ersten Tabelle mit der Kopfspalte `Wer klärt`, gefiltert nach Punkt 4 | fünf |
   | Termine | `09-zulieferungen` | Zeilen der ersten Tabelle mit der Kopfspalte `Datum`, deren Datum TT.MM.JJJJ ist, nach Jahr, Monat, Tag | fünf |
   | Größte Risiken | `18-risiken` | Abschnitt „Was das Vorhaben sicher scheitern ließe“ | zwei Blöcke |

   Fehlen in 01 beide Abschnitte, nimmt jeder Abschnitt die ersten Blöcke von 01. Weil kein Block
   doppelt steht, zeigt die Seite dann die ersten bis zu vier Blöcke von 01. Hat 22 keine Tabelle mit
   `Wer klärt`, gelten die Zeilen der ersten Tabelle ungefiltert. Hat 09 keine Spalte `Datum`, entfällt
   der Punkt. Bei gleichem Tag bleibt die Reihenfolge der Tabelle. Termine ohne Tag stehen nicht auf
   der Seite, etwa `[offen]`.
4. **Filter für den Auftraggeber.** Für die Sicht `auftraggeber` nimmt der Punkt „Was zu tun ist“
   nur die Zeilen, deren Zelle `Wer klärt` das Wort `Auftraggeber` oder einen Namen aus der Liste
   `auftraggeber: [..]` enthält. Verglichen wird als ganzes Wort, ohne Groß-/Kleinschreibung.
   „Wasserverband“ trifft „Wasserverband“, aber nicht „Wasserverbandsleitung“. Die Liste ist ein
   optionaler Schlüssel in `documents/vorhaben.yaml` (einzeilige Liste nach
   [0002](0002-vorlage-kopf-und-zuordnung.md)). Das Skript liest sie nur für die Seite in der Sicht
   `auftraggeber`. Ist sie dort keine Liste, ist das ein Aufruffehler. Fehlt die Datei, der
   Schlüssel oder die Spalte, oder hat die Ausgabe eine andere Sicht, gelten alle Zeilen. Andere
   Leser von `vorhaben.yaml` wie `scripts/vorschlag.py` übergehen den Schlüssel; eine Datei mit
   oder ohne Liste funktioniert dort gleich.
5. **Vor der Leckprüfung.** Die Seite kommt in das Dokument, bevor die Leckprüfung läuft. Sie wird also
   mit derselben Sicht-, Leck- und Gate-Prüfung geprüft wie alles andere. Ein interner Begriff in einer
   zitierten Zeile blockiert, und das Skript schreibt nichts. Zitiert wird nur aus Bausteinen der
   Zusammenstellung. Ein Baustein, der im Ordner liegt, aber nicht in `bausteine` steht, kommt nie auf
   die Seite. Die Befunde nennen die Quellstelle im Baustein, wie beim Einseiter.
6. **Seitenumbruch im HTML.** Nach der Seite beginnt im HTML und damit im PDF eine neue Druckseite:
   `ausgabe_html.dokument(text, stand, umbruch)` setzt nach den ersten `umbruch` Zeilen ein
   `<div class="seitenumbruch">` mit `break-after: page`. Das Skript zählt die Zeilen der Lesehilfe
   dabei mit (`fertige_zeilen`). Im Markdown gibt es keinen Umbruch und keine Markierung dafür. Das
   Markdown bleibt reiner Text, und ein Kommentar würde dort die Prüfung auf Kommentarreste auslösen.
   Das übrige Druckbild regelt [0017](0017-html-pdf-und-druckbild.md).
7. **Die Regel steht im Skript.** Quellbausteine, Abschnittsnamen, Spalten und Höchstmengen sind
   Konstanten in `scripts/zusammenstellen.py` (`compose_zusammenfassung`), nicht Felder der
   Zusammenstellung wie beim Einseiter. Der Einseiter ist ein Gestaltungsformat: Wer ihn anlegt,
   wählt Felder und Quellen. Die Management Summary ist eine Regel, die in jedem Vorhaben gleich
   antworten soll. Dürfte jede Zusammenstellung sie neu belegen, wäre das eine zweite Einseiter-Syntax
   mit Abschnitts- und Spaltenfiltern, und das YAML-Teilformat aus
   [0002](0002-vorlage-kopf-und-zuordnung.md) trägt keine verschachtelten Regeln. `auszug()` bekommt
   dafür die Kappung als Parameter. Für den Einseiter gilt der Standard `FELD_BLOECKE = 4`.
8. **Vorlagen.** `01-zweck` hat die Überschriften `## Wer das Problem hat` und
   `## Woran man merkt, dass es gelöst ist`, `18-risiken` die Überschrift
   `## Was das Vorhaben sicher scheitern ließe`, `22-offene-punkte` die Tabelle
   `| Punkt | Wer klärt | Folge, solange er offen bleibt |`. Ein Vorhaben ohne diese Überschriften
   bekommt über den Rückfall die ersten Blöcke. Der Skill `create` nennt in K1 die optionale Liste
   `auftraggeber`.

## Alternativen

- **Eine Zusammenfassung, die das Modell schreibt.** Verworfen: Was auf der ersten Seite steht, muss
  wörtlich in einem Baustein stehen und geprüft sein. Eine eigene Prosa wäre ein Text ohne Quelle,
  den keine Leckprüfung je an einem Baustein festmachen könnte.
- **Die Summary nach der Leckprüfung einfügen, wie Lesehilfe und Ausblenden.** Verworfen: Lesehilfe
  und Ausblenden fügen nur festen Text hinzu oder nehmen Markierungen weg. Die Summary stellt
  dagegen Zeilen neu zusammen, und eine Zusammenstellung kann einen Befund erzeugen, den die
  einzelnen Bausteine nicht haben. Ein Test beobachtet deshalb, dass die Leckprüfung das Dokument
  mit der Seite bekommt.
- **Den Namen des Auftraggebers aus `11-beteiligte` lesen.** Verworfen: 11 ist freier Text, eine
  Zuordnung daraus wäre geraten. Die Liste in `vorhaben.yaml` ist ausdrücklich.
- **Ein Kommentar `<!-- seitenumbruch -->` im Markdown.** Verworfen: Die Ausgabe darf keinen
  Kommentarrest tragen ([0009](0009-zusammenstellen.md)), und der Umbruch betrifft nur das
  Druckbild.
- **Quellen und Höchstmengen als Felder der Zusammenstellung, wie beim Einseiter.** Verworfen, siehe
  Punkt 7.

## Folgen

- `scripts/zusammenstellen.py`: Feld `zusammenfassung`, `compose_zusammenfassung`, `abschnitt`,
  `read_auftraggeber`, `bloecke_als_zeilen` (vom Einseiter mitgenutzt), `auszug(…, hoechstens)`,
  `fertige_zeilen`. `scripts/ausgabe_html.py`: Parameter `umbruch` und die CSS-Klasse
  `seitenumbruch`.
- Das Druckbild der Seite, etwa Abstände und ob sie wirklich auf eine Seite passt, ist nicht Teil
  dieser Entscheidung, sondern von [0017](0017-html-pdf-und-druckbild.md). Ob sie auf eine Seite
  passt, hängt am Inhalt.
- Weitere Punkte, etwa Zulieferungen mit „bis wann“, oder andere Höchstmengen wären eine Änderung
  dieser Entscheidung.
