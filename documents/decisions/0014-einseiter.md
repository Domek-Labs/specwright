# 0014 — Einseiter, Baustein 28, Leitfragen in eigener Sicht und der Begriff EVR

## Ausgangslage

Für Kickoff und Statusrunde mit Lenkungskreis und Auftraggeber braucht es das Vorhaben auf einer
Seite — aus denselben Bausteinen wie die ganze Fassung, nicht als zweiter Text daneben. Dafür
braucht es einen Ort für Einführung und Akzeptanz, Leitfragen nach dem Nutzen je Gruppe, nach den
Kompetenzen je Rolle und nach den laufenden Kosten, und eine Ausgabe auf einer Seite.

Der Katalog ist specwrights eigener: Jede Leitfrage fragt nach der Falle, die sie verhindert, oder
nach dem Baustein, den sie füllt. Eine Frage, die so allgemein formuliert ist, dass jeder
Projektleitfaden sie stellen könnte, liegt zu nah an fremden Fragenkatalogen. Und die Wertekette
braucht einen Namen für die prüfbare Anforderung, die aus einem Wert folgt.

Blöcke und IDs der Leitfragen: [0003](0003-bloecke-und-ids.md); Messung der Nähe zu fremden
Unterlagen: [0021](0021-leckpruefung-und-naehe.md). Die Zusammenstellung selbst:
[0009](0009-zusammenstellen.md).

## Entscheidung

1. **Baustein `28-einfuehrung-akzeptanz`.** Eigene Datei nach [0001](0001-bausteine-statt-sichten.md),
   Kopf nach [0002](0002-vorlage-kopf-und-zuordnung.md), `sichten: [intern, auftraggeber]`,
   Leitfragen U12 und U14. Er hält fest, wer das Ergebnis annehmen muss, woran sich früh und
   messbar zeigt, dass es nicht angenommen wird, welche Kompetenzen fehlen und wie sie aufgebaut
   werden, und welche Widerstände absehbar sind. Er steht in `intern.yaml` und
   `auftraggeber.yaml`, nicht in `endkunde.yaml`: Wie die Organisation des Kunden ein Ergebnis
   aufnimmt, ist Sache dessen, der es einführt. W9 (Nutzen je Gruppe) fließt in `02-nutzer`; U12
   (Kompetenz je Rolle) in `11-beteiligte` und `28-einfuehrung-akzeptanz`; U13 (laufende Kosten,
   welcher Posten dominiert, eigene Zeit eingeschlossen) in `14-betrieb-uebergabe` und
   `21-aufwand-kalkulation`; U14 (wer annehmen muss, woran man früh merkt, dass es nicht
   angenommen wird, welche Widerstände) in `28-einfuehrung-akzeptanz`.

2. **Die laufenden Kosten stehen in 14, nicht in 21.** 21 ist nur intern; was dort steht, erreicht
   den Auftraggeber nie, und Stundensatz, Marge und Kalkulation sind dort richtig aufgehoben. Was der
   Betrieb kostet, muss der Auftraggeber aber kennen. In 14 steht deshalb, was laufend anfällt und
   welcher Posten der größte ist, in 21 nur, wie es kalkuliert ist.

3. **Format `einseiter`.** Eine Zusammenstellung mit `format: einseiter` gibt statt der ganzen
   Bausteine eine Seite aus. Sie nennt in `felder: [<name>, …]` die Feldnamen und je Name einen
   Schlüssel `feld_a`, `feld_b`, … (in der Reihenfolge des Alphabets) mit den Bausteinen des Felds.
   Feldnamen und Zuordnung stehen nur in der YAML, nicht im Code. Die Ausgabe ist `# <titel>`, dann
   je Feld in der Reihenfolge von `felder` eine Überschrift `## <name>` und darunter die Blöcke des
   Felds. Die Regel dafür:
   1. **Die Einheit ist der Markdown-Block, nicht die Zeile.** Ein Block ist ein Absatz
      (aufeinanderfolgende nicht leere Zeilen außerhalb von Listen und Tabellen), ein Listenpunkt mit
      seinen Folgezeilen, ein Zitat (Zeilen mit `>`) oder eine Tabellenzeile. Je Feld werden aus den
      zugeordneten Bausteinen, in der angegebenen Reihenfolge, die ersten **höchstens vier
      Inhaltsblöcke** genommen. Ein Block steht auf der Seite auf einer Zeile: seine Zeilen ohne
      Leerraum am Rand, mit einem Leerzeichen verbunden, bei einem Zitat ohne das `>` am Anfang der
      Folgezeilen. Die Wörter bleiben, wie sie in der vollen Zusammenstellung stünden, also ohne
      Kommentare, sonst unverändert. **Grund:** Die Bausteine sind weich umbrochen, ein Satz läuft
      über mehrere Zeilen. Mit der Zeile als Einheit endeten Absätze auf der Seite mitten im Satz
      („… und tippt den Stand von Hand“), und die Seite wäre für einen Lenkungskreis nicht lesbar.
      Ein Block endet dort, wo der Verfasser ihn enden ließ.
   2. Kein Inhaltsblock sind: Überschriften, auch ein Absatz mit `===` oder `---` darunter;
      Kommentare; Kopf- und Trennzeile einer Tabelle; Tabellenzeilen, deren Zellen alle leer sind
      (leer nach der Leer-Regel aus [0005](0005-gates-tabellen-und-glossar.md): leer, `—`, `–`,
      `-`, `…`, `offen`); Blöcke, die nur `[offen]` oder `[offen: …]` sind. Dazu Codeblöcke samt
      Zaun und Trennlinien wie `---`, `***` oder `___`. Ein Auszug aus einem Codeblock, etwa aus
      einem Ablaufdiagramm, ließe den Zaun offen und machte den Rest der Seite zu Code. Ebenfalls
      kein Inhaltsblock ist ein Block außerhalb einer Tabelle, der auf `:` endet, nach Entfernen
      von Leerraum am Ende: Eine Einleitung wie „Durchführbare Prüfungen bei der Abnahme:“ sagt
      ohne das, was folgt, nichts. Eine Tabellenzeile wird nach Punkt 3 immer ganz übernommen,
      auch wenn sie auf `:` endet.
   3. Tabellenzeilen werden ganz übernommen. Steht eine Tabellenzeile auf der Seite, stehen Kopf- und
      Trennzeile ihrer Tabelle davor; sie zählen nicht als Block. Ohne Kopf wäre die Zeile keine
      Tabelle mehr, und die Ausnahme der Spalte `Rang` vom Gate `zahl`, die nur neben einer Spalte
      `Wert` gilt ([0008](0008-werte-im-system.md)), fiele weg.
   4. Nichts wird umformuliert, kein Block gekürzt, kein Wort geändert. Weil das Gate `zahl` je Zeile
      der Quelle prüft, steht jede Markierung in derselben Quellzeile wie ihre Zahl und damit im
      selben Block.
   5. Hat kein zugeordneter Baustein einen Inhaltsblock, steht im Feld genau `[offen]`.
   6. Zwischen zwei Blöcken, die in der Quelle nicht direkt untereinander stehen (anderer Absatz,
      anderer Baustein, andere Tabelle), steht eine Leerzeile, damit Liste, Absatz und Tabelle getrennt
      bleiben; aufeinanderfolgende Listenpunkte bleiben eine Liste.
   7. **Kein Block steht zweimal auf der Seite.** Ein Inhaltsblock, dessen Text (Leerraum
      zusammengefasst) schon in einem früheren Feld oder weiter oben im selben Feld steht, wird
      übersprungen; das Feld füllt mit den nächsten Inhaltsblöcken auf. Doppelt heißt gleicher Text,
      gleich aus welchem Baustein und wie umbrochen. Kopf- und Trennzeile einer Tabelle gelten nicht
      als doppelt: Zeigen zwei Felder Zeilen derselben Tabelle, steht der Kopf in beiden. Bleibt für
      ein Feld nichts Neues, steht dort `[offen]` (Punkt 5). Die Felder werden in der Reihenfolge von
      `felder` gefüllt; ein früheres Feld hat also Vorrang.

   **Kein Modell.** Ein Modell, das verdichtet, formuliert um, und genau das soll in einer Fassung
   für den Kunden nicht passieren: Eine Zahl verliert ihre Markierung, eine Annahme wird zur
   Feststellung, ein Satz sagt etwas, das in keinem Baustein steht. Eine feste Regel im Skript gibt
   bei denselben Bausteinen dieselbe Seite und lässt sich prüfen: Jeder Block der Seite steht, bis auf
   den Umbruch, so in einem zugeordneten Baustein.

4. **Prüfung beim Einseiter.** Sicht-, Leck- und Gate-Prüfung aus [0009](0009-zusammenstellen.md)
   und [0010](0010-hooks-und-intern.md) gelten für jeden Baustein aus `bausteine` **ganz**, wie in
   einer Zusammenstellung derselben Bausteine — auch für Zeilen, die nicht auf die Seite kommen.
   Dazu laufen `zahl`, `verlauf`, `glossar`, Kommentarrest und interne Begriffe auf der Seite
   selbst, also auch auf Titel und Feldnamen. Der Einseiter ist eine Kundensicht
   (`sicht: auftraggeber`): Ein Gate-Befund in einem seiner Bausteine verhindert das Schreiben, wie
   bei jeder Sicht außer `intern` ([0010](0010-hooks-und-intern.md)). Ein nur interner Baustein
   (19, 21, 23, 25, 27) in einem Feld ist ein Befund `sicht:`.

5. **Aufruffehler beim Einseiter**, Exit 2 mit Meldung, nichts geschrieben: unbekanntes `format`;
   `felder` fehlt oder ist leer; mehr als 26 Namen; ein `feld_…` fehlt, gehört zu keinem Namen, ist
   leer, nennt einen Baustein doppelt oder einen, der nicht in `bausteine` steht; `felder` oder
   `feld_…` ohne `format: einseiter`.

6. **Dateiname nach der Zusammenstellung.** Die Ausgabe heißt `<name>-<datum>.md`, `<name>` ist der
   Dateiname der Zusammenstellung ohne `.yaml` — nicht die Sicht. Sonst überschriebe der Einseiter
   mit `sicht: auftraggeber` die Auftraggeber-Fassung desselben Tages. Für die drei
   Standard-Zusammenstellungen ist der Name zugleich die Sicht. HTML und PDF tragen denselben Namen
   ([0017](0017-html-pdf-und-druckbild.md)).

7. **Der Einseiter der Vorlage.** `vorlage/zusammenstellungen/einseiter.yaml`, Titel „Vorhaben auf
   einer Seite“, `sicht: auftraggeber`, `format: einseiter`, elf Felder. Jedes Feld ist eine Frage,
   die ein Lenkungskreis an das Vorhaben stellt, und zeigt die Bausteine, die sie ausführlich
   beantworten — die Felder folgen den Bausteinen, nicht einer fremden Vorlage:

   | Feld | Bausteine | warum dieses Feld |
   |---|---|---|
   | Zweck und Grenzen | 01, 03 | wofür es gebaut wird und was ausdrücklich nicht dazugehört |
   | Beteiligte und Betroffene | 11, 02 | wer mitarbeitet, wer nur die Folgen spürt |
   | Ablauf und Daten | 05, 16 | was im Betrieb geschieht und womit |
   | Lösungsweg | 12, 17 | wie es gebaut wird |
   | Werte und Anforderungen | 24, 26 | die Wertekette bis zur prüfbaren Anforderung |
   | Abnahme | 06 | woran „fertig“ gezeigt wird |
   | Was schiefgehen kann | 18 | Risiken mit Gegenmaßnahme |
   | Termine und Zulieferungen | 09 | was fest ist und wer bis wann liefert |
   | Betrieb und laufende Kosten | 14 | was nach der Übergabe läuft und kostet |
   | Annahme im Betrieb | 28 | ob das Ergebnis angenommen wird |
   | Einordnung EU AI Act | 30 | die Kurzfassung aus [0015](0015-einordnung-ai-act.md) |

   Höchstens zwölf Felder: Mehr passt nicht auf eine Seite, die ein Lenkungskreis in einer Sitzung
   liest. Die Zuordnung steht auch als Tabelle in [konzept.md](../konzept.md), Abschnitt 5; ein Test
   hält Tabelle und YAML gleich. `anlegen.py` kopiert den Einseiter wie die übrigen
   Zusammenstellungen in jedes Vorhaben; `vorschlag.py` schlägt ihn nicht vor, der Skill **export**
   bietet ihn unter den übrigen an.

8. **Leitfragen in eigener Sicht.** Die Leitfragen W3, W5, W8, W9, G1, G3, G5, G6, G7, G10, U1, U5
   und U7 fragen nach der Falle, die sie verhindern, oder nach dem Baustein, den sie füllen — etwa
   W3 nach der naheliegenden Erweiterung, die schriftlich ausgeschlossen wird, G5 nach dem Schritt,
   der sich nicht zurücknehmen lässt, und wer ihn freigibt, U7 nach der Stelle, an der jemand seine
   eigene Arbeit prüft. Gemessen wird mit `werkzeug/naehe.py` gegen eine lokale, nicht öffentliche
   Referenz ([0021](0021-leckpruefung-und-naehe.md)). Für diese Leitfragen gilt eine strengere
   Grenze als die Schwelle des Werkzeugs: Verhältnis unter 0,50 und Stammüberdeckung unter 0,40.
   Dieselbe Grenze gilt für die Kommentarzeilen `<ID>: …` dieser Leitfragen in
   `vorlage/bausteine/` und ihren Kopien im Beispielvorhaben: Sie werden mit denselben Maßen
   gemessen, und eine, die eine der beiden Grenzen erreicht, wird im Blickwinkel des Katalogs neu
   formuliert, auf ihren Baustein zugeschnitten.

9. **Reihenfolge und IDs sind fest.** Die Blöcke stehen in der Reihenfolge K, Warum, Gestaltung,
   Umsetzung ([0003](0003-bloecke-und-ids.md)); eine neue Formulierung ändert weder die Reihenfolge
   innerhalb eines Blocks noch eine ID. **Grund:** Gefragt wird nicht in Katalogreihenfolge,
   sondern Baustein für Baustein — der Skill **create** stellt die Leitfragen aus dem Kopf des
   Bausteins, an dem er gerade arbeitet. Die Reihenfolge im Katalog bestimmt damit keinen Ablauf.
   Die IDs sind dagegen Schlüssel in jedem Bausteinkopf, in Beispielen, Tests und den Vorschlägen
   bestehender Vorhaben; eine neue Zählung bräche diese Verweise und brächte nichts, was die
   eigenen Formulierungen nicht schon leisten.

10. **Der Begriff EVR, mit Quelle.** Die prüfbare Anforderung, die aus einem Wert folgt, heißt
    `EVR`. Der Begriff „ethical value requirement (EVR)“ ist in der Norm IEEE Std 7000-2021, „IEEE
    Standard Model Process for Addressing Ethical Concerns during System Design“, definiert, nach
    der veröffentlichten Zusammenfassung von Sarah Spiekermann und Till Winkler, „Value-based
    Engineering with IEEE 7000“, IEEE Technology and Society Magazine, 2022: Sie gibt die
    Definition wörtlich wieder und nennt dafür S. 18 der Norm. Das Glossar nennt die Norm als
    Quelle und führt sie als eigene Zeile, damit die Jahreszahl im Namen nicht als unmarkierte Zahl
    gilt ([0004](0004-gates-aufruf-und-ausnahmen.md)). specwright beschreibt die Kette in eigenen
    Worten: Wert mit Rang in 24, je Wert die Anforderungen in 26 mit Bedrohung, Gegenmaßnahme,
    Kennzahl, Messweg, `gehalten durch` und `Schaden` ([0008](0008-werte-im-system.md)). Das Gate
    heißt `evr-vollstaendig`.

## Alternativen

- **Verdichtung durch das Modell.** Verworfen, siehe Punkt 3: Umformulieren ist genau der Fehler,
  den die Kundensicht ausschließen soll, und das Ergebnis ließe sich nicht gegen die Bausteine
  prüfen.
- **Erste vier Zeilen statt Blöcke.** Verworfen, siehe Punkt 3.1: Weil die Bausteine weich
  umbrochen sind, endeten Absätze auf der Seite mitten im Satz.
- **Erste vier Sätze statt Blöcke.** Verworfen: Wo ein Satz endet, ist bei Abkürzungen, Zahlen und
  Listen nicht sicher zu erkennen; ein Block ist durch Leerzeile, Listenzeichen und Tabellenstrich
  eindeutig begrenzt.
- **Ein eigener Abschnitt je Baustein für den Einseiter.** Verworfen: Dieselbe Tatsache stünde
  zweimal im Baustein — einmal ausführlich, einmal für die Seite — und die beiden liefen
  auseinander.
- **Nur den Auszug prüfen.** Verworfen: Ein Fehler in einer Zeile, die gerade nicht auf der Seite
  steht, käme beim nächsten Zeilenwechsel ohne Prüfung heraus; die Kundenfassung derselben
  Bausteine blockierte ihn ohnehin.
- **Tabellenzeilen ohne Kopf.** Verworfen, siehe Punkt 3.3.
- **Feste Felder im Code.** Verworfen: Ein anderer Einseiter, etwa für eine Statusrunde mit
  weniger Feldern, wäre dann eine Codeänderung statt einer YAML-Datei.
- **Schlüssel `feld-1` oder `feld_1`.** Verworfen: Das YAML-Teilformat aus
  [0002](0002-vorlage-kopf-und-zuordnung.md) kennt nur Schlüssel aus Kleinbuchstaben und `_`;
  Buchstaben als Endung kommen ohne Änderung daran aus.
- **Dateiname mit Sicht und Name.** Verworfen: Bei den Standard-Zusammenstellungen hieße die Datei
  dann `auftraggeber-auftraggeber-<datum>.md`, und die schlichten Namen der Standard-Fassungen
  gingen verloren.
- **Laufende Kosten in 21.** Verworfen, siehe Punkt 2.
- **Doppelte Zeilen zulassen.** Verworfen: Nennen zwei Felder denselben Baustein, stünde dieselbe
  Tabelle zweimal auf einer Seite, die ein Lenkungskreis liest.
- **Zeilen, die nur auf ein nicht übernommenes Diagramm oder einen Codeblock verweisen, auslassen.**
  Verworfen, weil es sich nicht verlässlich mechanisch erkennen lässt: Ein Verweis wie „dieses
  Diagramm“ oder „oben“ ist nur über eine Wortliste zu finden. Die träfe auch Sätze, die ein Diagramm
  nur erwähnen („den Ablauf als Diagramm bestätigen lassen“), und verfehlte jede andere Formulierung.
  Ebenso wenig taugt „der erste Block nach einem Codeblock“: Im Beispiel 12 ist er eine
  eigenständige Aussage. Ein solcher Satz steht deshalb auf der Seite, wenn er zu den ersten Blöcken
  gehört; die Abhilfe liegt im Baustein (Folgen).
- **Den Begriff EVR durch ein eigenes Wort ersetzen.** Verworfen: Der Begriff ist in einer
  öffentlichen Norm definiert, und wer die Norm kennt, findet die Kette wieder. Ein eigenes Wort
  hätte Gate, Spaltennamen und jedes bestehende Vorhaben umbenannt, ohne etwas zu klären.
- **Die Blöcke neu ordnen und die IDs neu zählen.** Verworfen, siehe Punkt 9.
- **Alle Leitfragen neu formulieren.** Verworfen: Was die Messung nicht in die Nähe einer fremden
  Unterlage rückt und schon nach Falle oder Baustein fragt, bleibt, wie es ist; jede Änderung am
  Wortlaut ändert Kommentare, Beispiele und Tests mit.

## Folgen

- Was auf die Seite soll, steht am Anfang eines Bausteins. Die Regel nimmt die ersten Blöcke, nicht
  die wichtigsten; im Beispielvorhaben stehen deshalb die laufenden Kosten in 14 vor der Tabelle der
  Arbeitsschritte und der Nutzen je Gruppe in 02 als erste Tabelle.
- Ein Block steht ganz auf der Seite, auch ein langer. Ein Absatz über zehn Zeilen nimmt einen der
  vier Plätze und füllt die Seite entsprechend; wer eine knappe Seite will, schreibt den Anfang des
  Bausteins in kurzen Absätzen oder Listenpunkten. Der Einseiter ist ein Auszug, keine
  Zusammenfassung; das Ganze steht in der Auftraggeber-Fassung.
- Ein Block, der auf der Seite steht, steht dort auf einer Zeile. Ein harter Zeilenumbruch innerhalb
  eines Absatzes geht dabei verloren.
- Nennen zwei Felder denselben Baustein, zeigt das spätere die Blöcke danach; steht dort nichts
  mehr, kommt sein nächster Baustein an die Reihe. Welche Blöcke ein Feld zeigt, hängt damit auch
  von den Feldern davor ab.
- Nur ein Block, der auf `:` endet, fällt weg. Eine Zeile mitten in einem Absatz oder Listenpunkt,
  die zufällig an einem Doppelpunkt umbrochen ist, ändert daran nichts.
- Ein Satz, der sich auf ein Diagramm oder einen Codeblock bezieht („dieses Diagramm“), steht ohne
  das Diagramm auf der Seite. Im Baustein so schreiben, dass der Satz allein trägt — im Beispiel 05
  „Den Ablauf als Diagramm hat der Generalunternehmer noch nicht bestätigt“.
- Eine eigene Zusammenstellung eines Vorhabens, etwa `rueckfragen.yaml` mit `sicht: auftraggeber`,
  heißt in der Ausgabe `rueckfragen-<datum>.md`.
- Excel-, Word- und PowerPoint-Ausgabe und ein Einseiter für den Endkunden gibt es nicht. HTML und
  PDF entstehen für den Einseiter wie für jede Zusammenstellung aus demselben geprüften Text
  ([0017](0017-html-pdf-und-druckbild.md)).
- `anlegen.py` überschreibt nichts: Hat ein Vorhaben schon eine eigene Zusammenstellung für eine
  Seite, bleibt sie; wer den Einseiter der Vorlage will, kopiert `einseiter.yaml` aus der Vorlage.
- Die Einträge `Einseiter` und `IEEE Std 7000-2021` stehen in `vorlage/glossar.md`. Ein Glossar,
  das ein Vorhaben schon hat, bekommt sie nicht von selbst.
