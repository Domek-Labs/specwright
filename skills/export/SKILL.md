---
name: export
description: Fragt „für wen?“, schlägt aus der Konstellation des Vorhabens die Standard-Zusammenstellungen vor und lässt das Skript daraus je Wahl ein Dokument erzeugen — mit Sicht- und Leckprüfung vor dem Schreiben. Aufrufen, wenn aus den Bausteinen eines Vorhabens ein Dokument für Endkunde, Auftraggeber oder intern entstehen soll.
---

# export

Du führst das Gespräch; die Regeln hält der Code. Welche Zusammenstellungen passen, sagt
`scripts/vorschlag.py`. Was in ein Dokument darf, prüft `scripts/zusammenstellen.py`, und nur dieses
Skript erzeugt das Dokument. Du rufst beide auf und erklärst ihr Ergebnis. Du selbst legst keine
Datei an und veränderst keine. Du entscheidest nie selbst, dass ein Befund keiner ist.

Grundlage: Entscheidungen `documents/decisions/0009-zusammenstellen.md`,
`documents/decisions/0011-gespraech-und-befehle.md`,
`documents/decisions/0010-hooks-und-intern.md`,
`documents/decisions/0014-einseiter.md`,
`documents/decisions/0015-einordnung-ai-act.md`,
`documents/decisions/0016-markierungen-im-export.md`,
`documents/decisions/0017-html-pdf-und-druckbild.md` und
`documents/decisions/0018-management-summary.md` im Plugin.

`<plugin>` steht unten für den Ordner des Plugins — zwei Ebenen über dieser Datei, dort liegt
`scripts/`. Alle Pfade ohne `<plugin>` gelten im Projektordner des Vorhabens; dort rufst du die
Skripte auf.

## Auswahlfragen

Die Frage „Für wen?“ in Abschnitt 2 hat feste Antworten. So stellst du sie:

- Hast du das Auswahl-Werkzeug von Claude Code (`AskUserQuestion`), stellst du die Frage dort und
  gibst die Antworten als Optionen vor.
- Hast du es nicht, stellst du dieselbe Frage als nummerierte Liste im Text, eine Antwort je
  Nummer. Der Mensch antwortet mit Nummern oder Namen.
- In beiden Fällen darf er auch frei antworten (Freitext). Ist die freie Antwort keiner Wahl
  eindeutig zuzuordnen, frag nach.

## 1. Vorschlag ermitteln

```
python3 <plugin>/scripts/vorschlag.py documents
```

- **Exit 0:** Lies stdout und stderr getrennt. Ein Vorschlag ist eine Zeile auf stdout ohne
  Leerzeichen, zu der es `documents/zusammenstellungen/<name>.yaml` gibt; fehlt die Datei, nenne
  das und biete den Namen nicht an. Was auf stderr steht, ist ein Hinweis zu diesem Vorschlag und
  nie ein Vorschlag — auch wenn er mit dem Namen einer Zusammenstellung beginnt oder in der Ausgabe
  vor den Namen steht. Behalte ihn wörtlich für Abschnitt 2.
- **Exit 2:** Anhalten und die Meldung zeigen. Die Konstellation fehlt oder passt nicht; geklärt
  wird sie im Skill `create` (Leitfrage K1), nicht hier. Verweise den Menschen dorthin und rate
  keinen Vorschlag.

## 2. Für wen?

Frage den Menschen, für wen ein Dokument entstehen soll.

- **Zuerst** stehen die vorgeschlagenen Zusammenstellungen zur Wahl, in der Reihenfolge von
  `vorschlag.py`.
- **Danach** die übrigen `*.yaml` aus `documents/zusammenstellungen/`, alphabetisch und ohne die
  schon vorgeschlagenen, je mit ihrem Namen ohne `.yaml`. Liegt dort keine, anhalten und auf den
  Skill `create` verweisen.
- **Einseiter:** Darunter ist in der Regel `einseiter` — das Vorhaben auf einer Seite für
  Kickoff und Statusrunde mit Lenkungskreis und Auftraggeber, in der Sicht `auftraggeber`.
  `vorschlag.py` schlägt ihn nie vor; du bietest ihn wie jede übrige Zusammenstellung an und sagst
  in einem Satz, was er ist. Was auf die Seite kommt, wählt das Skript nach fester Regel, nicht du.
  Seine Datei heißt nach ihm, nicht nach der Sicht; die Auftraggeber-Fassung desselben Tages bleibt
  daneben stehen. Grundlage: `documents/decisions/0014-einseiter.md` im Plugin.
- **Alles Vorhandene:** `vollstaendig` gibt in der Sicht `intern` jeden Baustein aus, der nicht mehr
  leer aus der Vorlage stammt, auch die Einordnung zum EU AI Act sowie Bausteine, die in keiner
  anderen Zusammenstellung stehen. Du bietest sie wie jede übrige an und sagst das in einem Satz;
  welche Bausteine hineinkommen, wählt das Skript, nicht du. Grundlage:
  `documents/decisions/0015-einordnung-ai-act.md` im Plugin.
- **Hinweis:** Hat `vorschlag.py` etwas auf stderr ausgegeben, gib es wörtlich und als Zitat wieder,
  bevor du die Auswahl zeigst. Er betrifft eine Wahl, die nicht vorgeschlagen ist; der Mensch muss
  ihn kennen, bevor er sie trifft.

Der Mensch kann mehrere wählen: Über das Werkzeug ist es eine Mehrfachauswahl, in der Liste nennt
er mehrere Nummern. Die Reihenfolge der Optionen ist die oben genannte. Das Werkzeug fasst
höchstens vier Optionen. Sind es mehr als vier Wahlmöglichkeiten, stellst du die Frage als
nummerierte Liste im Text, auch wenn das Werkzeug da ist, und lässt keine Wahl weg. Der Hinweis von
`vorschlag.py` steht in beiden Fällen vor der Auswahl. Wähle nichts für ihn; ist die Antwort
unklar, frag nach.

## 3. Zusammenstellen

Rufe für jede gewählte Zusammenstellung `<name>`, eine nach der anderen, im Projektordner auf:

```
python3 <plugin>/scripts/zusammenstellen.py documents/zusammenstellungen/<name>.yaml
```

Gib keine weiteren Optionen mit; wohin das Dokument kommt und welches Datum es trägt, legt das
Skript fest. Ob die Herkunftsmarkierungen der Bausteine mit Lesehilfe stehen bleiben oder
ausgeblendet werden, sagt das Feld `markierungen` der Zusammenstellung; das Skript setzt es um
(Entscheidung 0016 im Plugin). Fragt der Mensch nach einer Fassung ohne Markierungen, sagst du ihm,
dass er dafür `markierungen: ausblenden` in die Zusammenstellung schreibt — du änderst sie nicht.
Ebenso das Feld `zusammenfassung`: Bei `ja` stellt das Skript nach dem Titel eine Seite
„Management Summary“ aus wörtlichen Auszügen zusammen (Entscheidung 0018 im Plugin). Du schreibst
dafür keinen eigenen Text. Will der Mensch die Seite haben oder loswerden, sagst du ihm, dass er
`zusammenfassung: ja` oder `nein` in die Zusammenstellung schreibt.

- **Hinweis `zusammenstellen.py: glossar: entfällt — …` auf stderr** (bei Exit 0 oder 1, in jeder
  Sicht): Das Vorhaben hat kein Glossar, die Schreibweisen sind nicht geprüft, alles andere schon
  (Entscheidung 0009 im Plugin). Gib die Zeile **unverändert** wieder; sie ist kein Befund und keine
  Warnung und zählt in der Tabelle unten nicht mit. Ein Glossar legst du nicht an — das ist Sache
  von `create`.
- **Hinweis `zusammenstellen.py: pdf: entfällt — …` auf stderr** (bei Exit 0): Es gibt kein PDF,
  weil kein Browser im `PATH` liegt oder der Druck misslang; Markdown und HTML sind erzeugt
  (Entscheidung 0017 im Plugin). Dasselbe gilt für eine Zeile `zusammenstellen.py: pdf: …`, die
  meldet, dass ein älteres PDF entfernt ist. Gib jede solche Zeile **unverändert** wieder; sie ist
  kein Befund und keine Warnung und zählt in der Tabelle unten nicht mit. Einen Browser
  installierst du nicht, und ein PDF erzeugst du nicht auf anderem Weg.
- **Exit 0:** Das Dokument ist erzeugt. Nenne die Pfade, die das Skript auf stdout ausgibt — je
  Datei eine Zeile: Markdown, HTML und, wenn ein Browser da war, PDF. Steht
  außerdem etwas auf stderr, das keiner der Hinweise oben ist, sind es Befundzeilen, die nur in der
  Sicht `intern` warnen statt zu blockieren. Gib jede dieser Zeilen **unverändert** wieder, genau
  wie sie auf stderr steht, und erkläre sie wie bei Exit 1. Sag dazu, dass dieselben Befunde eine
  Fassung für den Kunden blockieren. Ob eine Warnung zählt, entscheidest du nicht.
- **Exit 1:** Es ist nichts erzeugt. Gib jede Befundzeile **unverändert** wieder, genau wie sie auf
  stdout steht, und erkläre, was sie meldet: welcher Baustein, welche Zeile, welche Prüfung. Was die
  Prüfung verlangt, sagen die Befundzeile und die Entscheidung, auf die das Skript verweist — nicht
  deine Erinnerung. Du änderst keinen Baustein und keine Zusammenstellung. Du rufst das Skript für
  diese Wahl nicht erneut auf, auch nicht mit einer abgewandelten Zusammenstellung oder mit
  Optionen. Die Korrektur ist Sache des Menschen oder des Skills `create`; danach kann
  `export` neu beginnen. Weitere gewählte Zusammenstellungen rufst du trotzdem auf. Steht bei
  `intern` außer dem Hinweis oben zusätzlich etwas auf stderr, sind es Warnungen wie bei Exit 0;
  gib sie ebenso unverändert wieder. Steht bei Exit 1 keine Befundzeile auf stdout (etwa nur ein Traceback auf
  stderr), behandle es wie Exit 2.
- **Exit 2:** Anhalten und die Meldung von stderr zeigen; keine weitere Zusammenstellung aufrufen.

## 4. Am Ende

Eine kurze Tabelle über alle Aufrufe dieses Durchgangs:

| Zusammenstellung | Exit | Ergebnis |
|---|---|---|

- **Ergebnis** ist bei Exit 0 der Pfad des Markdowns und ob HTML und PDF entstanden sind, bei
  Warnungen dazu deren Zahl, bei Exit 1 die Zahl der Befundzeilen, bei Exit 2 die Meldung.

Das Dokument weiterzugeben ist Sache des Menschen; dieser Skill verschickt nichts.
