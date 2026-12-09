# 0016 — Markierungen im Export: Lesehilfe oder Ausblenden

Ein Export aus dem Modus Bestand trägt schnell Hunderte Markierungen `[gemessen]`, `[Annahme]` und
`[offen]`. Sie stehen dort, weil [0012](0012-bestand-und-eingangsdokumente.md) jede Aussage über
das System so kennzeichnet, und sie sind ehrlich. Für den Auftraggeber liest sich das Dokument damit
unruhig, und ohne Erklärung weiß er nicht, was sie bedeuten; die Erklärung müsste von Hand neben
das Dokument geschrieben werden.

Die Markierungen selbst und ihre Bedeutung legen [0004](0004-gates-aufruf-und-ausnahmen.md) und
[0012](0012-bestand-und-eingangsdokumente.md) fest. Diese Entscheidung regelt nur, was im fertigen
Dokument aus ihnen wird: ein Feld der Zusammenstellung und ein letzter Schritt des Zusammenstellens
([0009](0009-zusammenstellen.md)) nach der Leckprüfung.

## Entscheidung

1. **Optionales Feld der Zusammenstellung:** `markierungen: zeigen | ausblenden`, ohne Feld
   `zeigen`. Ein anderer Wert ist ein Aufruffehler (Exit 2) mit der Meldung `unbekannter Wert für
   markierungen: <wert> (erlaubt: zeigen, ausblenden)`. Die Vorlagen unter
   `vorlage/zusammenstellungen/` setzen das Feld nicht.
2. **`zeigen`:** Die Markierungen bleiben, wie sie in den Bausteinen stehen. Unter dem Titel steht
   eine Lesehilfe: die Zeile `Lesehilfe zu den Markierungen:` und je Markierung, die im Dokument
   vorkommt, ein Listenpunkt, in dieser Reihenfolge:
   - `[gemessen] — im Code oder in den Projektdokumenten belegt`
   - `[Annahme] — Aussage aus dem Gespräch, nicht durch eine Datei belegt`
   - `[offen] — noch zu klären`

   Kommt außerhalb von Codeblöcken keine Markierung vor, gibt es keine Lesehilfe. Als Vorkommen
   zählen die Formen aus [0004](0004-gates-aufruf-und-ausnahmen.md) (`[gemessen]`, `[Annahme]`,
   `[offen]`, Groß-/Kleinschreibung egal, auch in Backticks) und die Form mit Doppelpunkt
   (`[offen: Tag bestätigen]`, `[Annahme: …]`, [0007](0007-termine.md)).
3. **`ausblenden`:** `[gemessen]` und `[Annahme]` (auch in Backticks, `` `Annahme` `` wie
   `` `[Annahme]` `` samt den Backticks) entfallen außerhalb von Codeblöcken (Folgen) samt dem
   Leerraum, den sie hinterlassen: kein Leerzeichen vor einem Satzzeichen oder am Zeilenende, keins
   doppelt zwischen zwei Wörtern, die Einrückung am Zeilenanfang bleibt, eine Klammer, die nur die
   Markierung enthielt, entfällt mit. `[offen]` wird zum Wort `offen`, so geschrieben wie in der
   Klammer: Es ist Inhalt („noch nicht geklärt“), keine Herkunft. Bei der Form mit Doppelpunkt
   bleibt der Text: `[offen: Tag bestätigen]` wird `offen: Tag bestätigen`,
   `[Annahme: laut Gespräch]` wird `(laut Gespräch)`. Eine Lesehilfe gibt es nicht. Ein Wort, das
   die Klammer nicht ganz füllt (`[Annahmen]`), ist keine Markierung und bleibt
   ([0004](0004-gates-aufruf-und-ausnahmen.md)).
4. **Zuletzt, auf dem geprüften Text, in jedem Format.** Lesehilfe und Ausblenden wirken nach der
   Sicht-, Leck- und Gate-Prüfung auf das fertige Dokument, unmittelbar vor dem Schreiben — auch beim
   Einseiter ([0014](0014-einseiter.md)), dort auf die Seite (das leere Feld zeigt dann `offen`
   statt `[offen]`), und bei `vollstaendig` ([0015](0015-einordnung-ai-act.md)). Die Leckprüfung
   sieht den Text mit Markierungen; das Ausblenden kann darum keinen Befund verdecken und keinen
   erzeugen, den die Prüfung nicht gesehen hätte. Blockiert die Prüfung, wird nichts geschrieben.
5. **Die Regel steht im Skript**, in `fertiger_text` in `scripts/zusammenstellen.py`: eine Funktion,
   die aus dem geprüften Dokument den Text macht, der geschrieben wird. HTML und PDF gehen von
   demselben Text aus ([0017](0017-html-pdf-und-druckbild.md)), damit Lesehilfe und Ausblenden
   nicht ein zweites Mal entstehen. `skills/export/SKILL.md` sagt nur, wo das Feld steht, und ändert
   die Zusammenstellung nicht selbst.

## Alternativen

- **Die Markierungen in den Bausteinen entfernen oder abschwächen.** Verworfen: Sie sind der Beleg
  aus [0012](0012-bestand-und-eingangsdokumente.md), und das Gate `zahl`
  ([0004](0004-gates-aufruf-und-ausnahmen.md)) braucht sie. Das Dokument ist eine Ausgabe, der
  Baustein die Quelle.
- **Ausblenden als Standard für `auftraggeber` und `endkunde`.** Verworfen: Ob der Leser die
  Herkunft sehen soll, entscheidet der Mensch je Zusammenstellung, nicht die Sicht. Der Standard
  ist das ehrliche Dokument, mit Erklärung.
- **Markierungen ohne Lesehilfe stehen lassen.** Verworfen: Der Leser weiß nicht, was sie bedeuten,
  und die Erklärung müsste jedes Mal von Hand dazukommen.
- **Auch `[offen]` entfernen.** Verworfen: Ein ausgeblendetes `[offen]` machte aus „der Termin ist
  [offen]“ einen Satz ohne Aussage, oder ein leeres Feld im Einseiter verschwände ganz.
- **Ausblenden vor der Leckprüfung.** Verworfen: Dann prüfte die Leckprüfung einen anderen Text, als
  die Bausteine hergeben; jede Änderung am Ausblenden wäre auch eine an der Prüfung.
- **Die Lesehilfe immer mit allen drei Sätzen.** Verworfen: Ein Satz zu einer Markierung, die nicht
  vorkommt, erklärt nichts und lässt den Leser danach suchen.

## Folgen

- Jede Ausgabe mit Markierungen hat unter dem Titel die Lesehilfe — auch der Einseiter, sobald ein
  Feld `[offen]` zeigt. Wer das Dokument wörtlich mit den Bausteinen vergleicht, sieht dort Zeilen,
  die in keinem Baustein stehen.
- Nach [0012](0012-bestand-und-eingangsdokumente.md) trägt auch eine nur erschlossene Aussage
  `[Annahme]`. Der Satz der Lesehilfe bleibt für sie richtig in dem, worauf es dem Leser ankommt:
  keine Datei belegt sie.
- Mit `ausblenden` sieht der Leser nicht, was belegt ist und was nicht. Das ist gewollt und steht
  in der Zusammenstellung, also im Vorhaben nachvollziehbar; die Bausteine behalten die
  Markierungen.
- **Eingezäunte Codeblöcke bleiben unverändert**, samt Zaunzeilen, und eine Markierung darin
  zählt für die Lesehilfe nicht. Die Zaunregel ist die der Gates (`gates.visible_lines`,
  [0004](0004-gates-aufruf-und-ausnahmen.md)): Dort ist ein Codeblock kein Fließtext, `zahl` sieht
  eine Markierung darin nicht, und [0012](0012-bestand-und-eingangsdokumente.md) hält fest, dass
  das Zusammenstellen Code nicht still ändern darf. In einem Mermaid-Diagramm ist `B[offen]` ein
  Knoten — ausgeblendet würde daraus ein neuer Knoten `Boffen` und das Diagramm ein anderes.
