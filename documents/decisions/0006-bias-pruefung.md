# 0006 — Bias-Prüfung: Leitfrage U9 und Gate `bias`

Bei der Modellwahl fragt U1 nach Modell, Fallback und Umschaltung, aber nicht danach, ob das Modell
bei den Themen, die für den Anwendungsfall zählen, einseitig antwortet. W4 (Folgen eines Fehlers),
G4 (Bestätigungsschleifen) und G8 (Rückschritte durch eine Änderung) decken das nicht ab. Eine
solche Schieflage fällt meist erst auf, wenn sie Menschen schon benachteiligt hat, und ein
Fallback-Modell kann anders einseitig sein als das Hauptmodell. Das Konzept verlangt, eine prüfbare
Falle im Code zu prüfen ([konzept.md](../konzept.md), Abschnitt 1, Grundsatz) — daher eine
Leitfrage und ein Gate.

## Entscheidung

1. **Leitfrage U9** im Block Umsetzung, fließt in SDD 3 und 6: *Bei welchen Themen dieses
   Anwendungsfalls könnte das Modell einseitig antworten? Mit welchen Fällen wird das vor der Wahl
   geprüft, und gilt das Ergebnis auch für den Fallback?* U9 gehört zu `14-betrieb-uebergabe` und
   `17-komponenten`; beide tragen sie im Kopf (`leitfragen:`) und als bausteinbezogene Fassung im
   Kommentar. Der Kommentar zu G8 in 14 nennt, dass die Prüffälle aus U9 vor jeder Änderung
   mitlaufen, gegen Hauptmodell und Fallback.

2. **Spalte `Bias-Prüfung`.** Die Modelltabellen in 14 und 17 haben die festen Spalten
   `Arbeitsschritt | Modell | Fallback | Bias-Prüfung | Umschaltung`. Die Kommentarzeile über der
   Tabelle nennt die Gates `fallback` und `bias`.

3. **Gate `bias`** in `scripts/gates.py`. Es wirkt in denselben Bausteinen wie `fallback`
   (bestimmt über `baustein:` im Kopf; auf einer Vorschlagsdatei ohne Kopf über ihren Dateinamen,
   [0019](0019-schaetzmodus.md)) und nutzt dieselbe Tabellenlogik (`check_pflichtspalte`,
   [0005](0005-gates-tabellen-und-glossar.md)). Befunde im Format
   `datei:zeile: bias: <grund>: <zeile>`, Exit 0/1/2 wie bei den übrigen Gates:
   - Tabelle mit Spalte `Modell`, aber ohne Spalte `Bias-Prüfung` → `Spalte Bias-Prüfung fehlt`
     an der Kopfzeile.
   - Zeile mit Modell und leerer `Bias-Prüfung` (Leer-Regel aus
     [0005](0005-gates-tabellen-und-glossar.md), also auch `offen`, `—`) → `Bias-Prüfung fehlt`.
   - **Ausnahme „nicht relevant, weil …“.** Steht „nicht relevant“ irgendwo in der Zelle
     (Groß-/Kleinschreibung egal, zwischen den Wörtern beliebiger Leerraum, auch ein geschütztes oder
     unsichtbares Leerzeichen, oder ein Bindestrich), braucht jedes Vorkommen danach — bis zum
     nächsten Vorkommen oder zum Zellende — das Wort „weil“ und mindestens ein weiteres Wort;
     schließende Hervorhebung zählt nicht als Wort. Fehlt das → `Begründung fehlt`. Was davor
     steht — Hervorhebung, Anführungszeichen, Zitatzeichen, Text —, spielt keine Rolle: Eine Liste
     erlaubter Vorzeichen wäre nie vollständig. „nicht relevant, weil nur Zählernummern gelesen
     werden“ geht durch; „nicht relevant“, „**nicht relevant**“, „«nicht relevant»“, „Merkmal X:
     nicht relevant“, „Nicht relevant, weil“, „_nicht relevant, weil_“ und „Merkmal X: nicht
     relevant; Merkmal Y: nicht relevant, weil …“ blockieren. Gewollt streng: Auch ein Satz wie
     „Herkunft ist nicht relevant für das Ergebnis“ ohne „weil“ blockiert.
   - Zeilen ohne Modell (leere Zelle oder `—`) werden nicht geprüft.

4. **`alle` und Zusammenstellen.** `bias` steht in `GATES` direkt hinter `fallback` und läuft in
   `alle` mit ([0011](0011-gespraech-und-befehle.md)). `scripts/zusammenstellen.py` prüft `bias` je
   Baustein wie `messweg` und `fallback` ([0009](0009-zusammenstellen.md)).

5. **Gespräch.** `skills/create/SKILL.md`, Abschnitt „Was im Gespräch gilt“, fragt bei U9 nach
   konkreten Themen und Prüffällen und fragt bei einem unbegründeten „nicht relevant“ nach. Die
   Regel selbst hält das Gate, nicht der Skilltext.

## Alternativen

- **Eine Leitfrage ohne Gate.** Verworfen: Die Antwort ließe sich überspringen, ohne dass etwas
  blockiert. Genau diese Art Lücke soll nach dem Grundsatz im Code geprüft werden; eine fehlende
  Spalte oder ein leerer Eintrag ist mechanisch erkennbar.
- **Die Spalte im Gate `fallback` mitprüfen.** Verworfen: Ein Befund `fallback` für eine fehlende
  Bias-Prüfung führte in die falsche Richtung, und wer ein Gate gezielt aufruft oder einen Befund
  zuordnet, könnte die beiden nicht trennen. Ein eigenes Gate kostet eine Funktion, die
  `check_pflichtspalte` mitbenutzt.
- **„nicht relevant“ ganz verbieten.** Verworfen: Es gibt Schritte, in denen ein Modell nur
  Ziffern abschreibt; dort wäre eine erzwungene Prüfung Aufwand ohne Gegenwert. Die Begründung
  macht die Ausnahme sichtbar und überprüfbar.

## Folgen

- **Ein Vorhaben, dessen Modelltabellen in 14 oder 17 die Spalte nicht haben, bekommt Befunde**
  (`Spalte Bias-Prüfung fehlt`), bis die Spalte nachgetragen und gefüllt ist. Das ist gewollt:
  Eine Modellwahl ohne Bias-Prüfung soll nicht still weiterlaufen.
- Das Gate prüft nur, dass eine Bias-Prüfung dasteht und eine Ausnahme begründet ist — nicht, ob
  die Prüffälle gut genug sind. Das bleibt Sache des Gesprächs und der Durchsicht.
- Das Plugin führt keine Liste geschützter Merkmale und keinen Bias-Benchmark; welche Themen zählen,
  ergibt sich aus dem Vorhaben.
- `tests/test_gates_teil2.py` prüft das Gate, `tests/test_create.py` den Lauf in `alle`,
  `tests/test_zusammenstellen.py` das Zusammenstellen, `tests/test_vorlage.py` U9 in Katalog,
  Zuordnung und den Köpfen von 14 und 17.
