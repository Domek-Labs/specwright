# 0004 — Gates: Aufruf, Markierungssyntax, Ausnahmen, Listenformat

Drei Fallen aus [konzept.md](../konzept.md), Abschnitt 6, lassen sich mechanisch erkennen: eine
unmarkierte Zahl, Verlaufsspuren im übergabefähigen Text und rechtliche Aussagen ohne Rechtsstand.
`scripts/gates.py` blockiert sie — Gates 1, 2 und 6 aus Abschnitt 7 (`zahl`, `verlauf`, `recht`).
Dazu legt dieses Dokument den Aufruf fest, der für alle Gates in `scripts/gates.py` gilt. Skills und
Bausteinautoren schreiben gegen die folgenden Festlegungen.

Das Gate `zahl` braucht feste Ausnahmen, sonst blockiert es Ziffern, die keine Menge sind:
Kapitelnummern, Daten, Rechtsverweise, Kennungen. Dazu gehören auch Systemnamen mit Ziffer wie
`Bitrix24` oder `n8n`, die in einem Vorhaben in fast jedem Baustein stehen; eine Markierung
`[Annahme]`, `[gemessen]` oder `[offen]` wäre dort sachlich falsch. Und ein Vorgang, unter dem eine
dokumentierte Lücke geschlossen werden soll (`#123`), ist ein Verweis, keine Messung.

## Entscheidung

1. **Aufruf.** `python3 scripts/gates.py <gate> [--spuren <datei>] [--glossar <datei>] <pfad>...`
   - `<gate>` ist eins der zwölf Gates in `GATES` (`zahl`, `verlauf`, `recht`, `glossar`,
     `messweg`, `fallback`, `bias`, `termin`, `evr-vollstaendig`, `gehalten-durch`,
     `rangfolge-vollstaendig`, `einordnung`) oder `alle`, das sie nacheinander ausführt
     ([0011](0011-gespraech-und-befehle.md)).
   - Ein Pfad ist eine Datei oder ein Verzeichnis; bei einem Verzeichnis alle `*.md` darunter,
     rekursiv, in sortierter Reihenfolge.
   - Je Befund eine Zeile `datei:zeile: <gate>: <zeilentext>` auf stdout. Die Zeilennummer bezieht
     sich immer auf die Originaldatei.
   - Exit **0** kein Befund, **1** mindestens ein Befund, **2** Aufruffehler (kein oder unbekanntes
     Gate, kein Pfad, Pfad fehlt, Datei nicht lesbar oder nicht UTF-8, Phrasenliste leer oder nicht
     lesbar, Option ohne Datei oder an einem Gate, für das sie nicht gilt) mit Meldung auf stderr.
   - `--spuren` gilt nur für `verlauf`, `--glossar` nur für `glossar`
     ([0005](0005-gates-tabellen-und-glossar.md)); `alle` nimmt beide an und reicht jede an ihr
     Gate weiter, `--glossar` dazu an `zahl` (Punkt 5).
   - „Blockiert“ heißt: Exit 1 und eine Befundzeile an der richtigen Zeile.

2. **Was geprüft wird.** Der Dateitext ohne YAML-Kopf (eine Zeile `---` als erste Zeile bis zur
   nächsten Zeile `---`; ohne schließende Zeile gibt es keinen Kopf). `zahl` und `recht` lassen
   zusätzlich HTML-Kommentare (`<!-- … -->`, auch innerhalb einer Zeile und mehrzeilig) und
   eingezäunte Codeblöcke (` ``` ` oder `~~~`) aus — dort stehen die Leitfragen. `verlauf` prüft
   alles außer dem YAML-Kopf, auch Kommentare: Eine Verlaufsspur im Kommentar ist ebenso eine Spur.

3. **zahl — Markierungssyntax.** Jede Ziffernfolge (auch mit `.` oder `,` darin, z. B. `3.1`,
   `1.000`, `2,5`) braucht in **derselben Zeile** eine Markierung: `[gemessen]`, `[Annahme]` oder
   `[offen]`, alternativ in Backticks (`` `Annahme` ``). Groß-/Kleinschreibung ist egal; das Wort
   muss die Klammer ganz füllen — `[Annahmen]` oder ein „offen“ im Fließtext zählen nicht. Eine
   Markierung deckt alle Zahlen ihrer Zeile; eine Tabellenzeile ist eine Zeile.

4. **zahl — Ausnahmen** (keine Markierung nötig), als Muster:

   | Ausnahme | Muster | Beispiel |
   |---|---|---|
   | Nummer am Anfang eines Überschriftentexts | `^ {0,3}#{1,6}[ \t]+\d+(\.\d+)*\.?`, danach Leerraum oder Zeilenende | `## 3.1 Ziele` |
   | Datum | `TT.MM.JJJJ` (zweistellig, zweistellig, vierstellig) oder `JJJJ-MM-TT` | `05.03.2027` |
   | Kapitelverweis | `Kapitel`, `Abschnitt` oder `siehe` (Groß-/Kleinschreibung egal), dann `\d+(\.\d+)*` | `siehe 3.1` |
   | Rechtsverweis | `Art.`, `§` oder `§§`, `Abs.`, `Nr.`, `lit.`, dann `\d+` mit optionalem Kleinbuchstaben | `Art. 50`, `§ 3a` |
   | Bausteinkennung | `(?<![\w.,-])\d{2}-[a-z][a-z0-9-]*(?![\w-])` — **und** `vorlage/bausteine/<kennung>.md` existiert | `05-ablauf` |
   | Kürzel | `\b[A-Z]+\d+[A-Z0-9]*\b` — beginnt mit einem Großbuchstaben | `A6`, `L12`, `K3`, `B2B` |
   | Listennummer | am Zeilenanfang `\d+.` oder `\d+)`, **gefolgt von Leerraum** | `1. `, `2) ` |
   | Name aus dem Glossar | jede verbindliche Schreibweise mit Ziffer, als `(?<!\w)<name>(?!\w)`, exakte Groß-/Kleinschreibung (Punkt 5) | `Bitrix24`, `n8n` |
   | Vorgang im Vermerk | `#<zahl>` oder Issue-URL (`…/issues/<zahl>`) innerhalb eines Vermerks `[offen: …]` (Punkt 6) | `[offen: code (Sperre, #123)]` |

   Dazu kommen die Ausnahmen in den festen Tabellen der Bausteine 24, 26 und 27 — eine Zelle der
   Spalte `Rang`, die nur eine ganze Zahl enthält, und eine Kennung wie `EVR-01` am Anfang der
   Spalten `EVR` und `Wert` —, festgelegt in [0008](0008-werte-im-system.md).

   Alles andere zählt, ausdrücklich auch `3.1 Mio.`, `10 Anfragen`, `10GB` (das Kürzel muss mit
   einem Großbuchstaben beginnen) und `1.000 Nutzer` am Zeilenanfang (nach `1.` folgt kein
   Leerraum). Ausgenommen sind immer nur die Zeichen, die ein Muster trifft; eine weitere Zahl in
   derselben Zeile braucht weiterhin eine Markierung.

   **Bausteinkennung, vollständig:** Ein Treffer des Musters ist nur ausgenommen, wenn die Datei
   `vorlage/bausteine/<kennung>.md` existiert — relativ zum Repo-Wurzelverzeichnis des Skripts,
   also dem Elternordner von `scripts/` (nicht zum Arbeitsverzeichnis und nicht zur geprüften
   Datei). Gültig sind damit genau die Kennungen der Vorlage (`01-zweck` … `30-einordnung-kurz`).
   `10-fach`, `24-stündige`, `12-monatige`, `30-prozentig` oder eine erfundene Kennung wie
   `99-beispiel` zählen als Zahl. Ein neuer Baustein in `vorlage/bausteine/` ist ohne Codeänderung
   ausgenommen.

5. **zahl — Namen aus dem Glossar.** Ausgenommen ist jede verbindliche Schreibweise mit Ziffer aus
   der Spalte „verbindliche Schreibweise“ der Glossartabellen, die das Gate `glossar` liest;
   umschließende Hervorhebung (`**…**`, `` `…` ``) wird entfernt. Der Name zählt nur als ganzes
   Wort in exakter Schreibweise: `Bitrix240`, `XBitrix24` und `bitrix24` sind nicht der Name und
   zählen. `Bitrix24 mit 3 Pipelines` blockiert wegen der `3`. Eine Fehlform aus der Spalte
   „falsche Schreibweisen“ ist keine Ausnahme — dort meldet ohnehin das Gate `glossar`.
   - **Welches Glossar:** je geprüfter Datei dasselbe wie beim Gate `glossar`, die nächste
     `glossar.md` im Verzeichnis der Datei oder darüber
     ([0005](0005-gates-tabellen-und-glossar.md), Punkt 7). In `gates.py alle` gilt ein angegebenes
     `--glossar <datei>` auch für `zahl`; `zahl` allein sucht.
   - **Ohne Glossar:** Ist keins auffindbar, gelten nur die übrigen Ausnahmen — ohne Hinweis und
     ohne Aufruffehler für `zahl`. Ist es nicht lesbar oder fehlt ihm die Tabelle, gibt es
     ebenfalls keine Namen; den Aufruffehler meldet das Gate `glossar`, `zahl` prüft dann nur
     strenger.
   - **Export:** `scripts/zusammenstellen.py` nimmt für `zahl` die Namen aus `<D>/glossar.md`, also
     aus dem Glossar, das es auch für die Schreibweisen liest ([0009](0009-zusammenstellen.md)).
     Sonst ginge ein Baustein durch `gates.py alle` und blockierte im Export.

6. **zahl — Vorgang im Vermerk.** Ein Vorgang (`#<zahl>`, Issue-URL) innerhalb eines Vermerks
   `[offen: …]` ist für `zahl` keine Zahl: Er ist ein Verweis, keine Messung, und ohne die Ausnahme
   hielte `zahl` den Export an, den `gehalten-durch` für eine dokumentierte Lücke durchlässt
   ([0008](0008-werte-im-system.md)). Eine andere Zahl im selben Vermerk
   (`[offen: code (3 Tage, #123)]`) und ein `#123` außerhalb eines Vermerks bleiben Befunde. Die
   Ausnahme hängt am Vermerk, nicht an Baustein oder Spalte, weil `zusammenstellen.py` den fertigen
   Text ohne Kopf prüft.

7. **verlauf — Listenformat.** Die Phrasen stehen in `scripts/verlaufsspuren.txt`: eine Phrase je
   Zeile, führender und folgender Leerraum wird entfernt, Leerzeilen und Zeilen mit `#` am Anfang
   werden ignoriert. Eine Zeile wird blockiert, wenn sie eine Phrase als Teilstring enthält
   (Groß-/Kleinschreibung egal). Erweitern heißt: eine Zeile eintragen — keine Codeänderung.
   Die eingecheckte Datei neben dem Skript ist die **Standardquelle**. Der Parameter
   `--spuren <datei>` (nur für `verlauf`) ersetzt sie für einen Aufruf; die Selbsttests belegen
   damit und mit einer Kopie von Skript und Liste, dass eine neue Phrase ohne Codeänderung greift.
   Inhalt der Liste: „Korrektur vom“, „entschieden am“, „zuvor stand“, „ursprünglich“, „neu
   begründet“, „bisher nicht“, „Stand vorher“.

8. **recht.** Ein Absatz (Block zwischen Leerzeilen, nach dem Ausblenden aus Punkt 2) mit `DSGVO`,
   `AI Act`, `Rechtsgrundlage` oder einem Rechtsverweis (`Art.` oder `§`, gefolgt von einer Zahl)
   verlangt, dass **dieselbe Datei** sowohl `Rechtsstand <Datum>` (Datum wie in Punkt 4, durch
   Leerraum getrennt) als auch „keine Rechtsberatung“ (Groß-/Kleinschreibung egal) enthält — beides
   im geprüften Text, nicht in einem Kommentar. Fehlt eins, ist der Befund die erste Auslöser-Zeile
   jedes betroffenen Absatzes. Datum und Rechtsverweis sind vom Zahlen-Gate ausgenommen
   (Punkt 4) — sonst könnte kein Absatz das Recht-Gate erfüllen. Dieselben Muster für Rechtsstand
   und Hinweis nutzt das Gate `einordnung` ([0015](0015-einordnung-ai-act.md)).

9. **Die Vorlage besteht die Gates.** `tests/test_gates_teil1.py` prüft `zahl`, `verlauf`, `recht`
   und `einordnung` gegen `vorlage/`, `tests/test_gates_teil2.py` alle zwölf.

## Alternativen

- **Markierung als bloßes Wort im Satz.** Verworfen: „offen“ oder „Annahme“ steht oft im Fließtext,
  ohne eine Zahl zu markieren; das Gate würde still durchlassen.
- **Ausnahmen als Ermessen („Kapitelnummern, IDs“).** Verworfen: Ein Skript kann `3.1` als
  Kapitelnummer nicht von `3.1 Mio.` unterscheiden, wenn die Regel kein Muster ist.
- **Bausteinkennung als bloßes Muster `NN-slug`.** Verworfen: `10-fach`, `24-stündige` und
  `12-monatige` gingen unmarkiert durch — genau die Mengenangaben, die das Gate fangen soll.
- **Bausteinkennung aus dem `baustein:`-Feld der geprüften Datei oder ihrer Nachbarn.** Verworfen:
  Das Ergebnis hinge davon ab, welche Dateien zufällig mitgeprüft werden.
- **Kürzel-Muster ohne führenden Großbuchstaben (`\w*\d+\w*`) oder erweitert um Kleinbuchstaben mit
  Ziffer.** Verworfen: `10GB`, `10gb` oder `3x` gingen durch.
- **Eine eigene Namensliste neben dem Glossar.** Verworfen: Das Glossar führt die Systemnamen schon
  (K3); eine zweite Liste liefe auseinander.
- **Einen Namen aus dem Glossar auch als Teil eines längeren Worts ausnehmen.** Verworfen:
  `Bitrix240` wäre dann ausgenommen, und eine Menge, die an einem Namen hängt, ginge unmarkiert
  durch.
- **`#<zahl>` überall vom Gate `zahl` ausnehmen.** Verworfen: Außerhalb eines Vermerks kann `#123`
  auch eine Rangangabe oder Menge sein; die Ausnahme bleibt eng.
- **Phrasenliste im Code.** Verworfen: Jede neue Spur aus einem Durchlauf bräuchte eine
  Codeänderung samt Test.
- **Rechtsstand je Absatz statt je Datei.** Verworfen: Ein Baustein hat einen Rechtsstand; ihn an
  jeden Absatz zu schreiben ist Wiederholung, die auseinanderläuft.
- **Kommentare auch für `zahl`/`recht` prüfen.** Verworfen: Dort stehen die Leitfragen der Vorlage;
  sie gehen nicht in die Ausgabe.

## Folgen

- Bausteine markieren jede Zahl, die kein Muster aus Punkt 4 ist; der Skill create setzt die
  Markierung beim Ausfüllen, und create und check rufen die Gates auf, statt selbst zu entscheiden.
- Ein Systemname mit Ziffer wird ins Glossar eingetragen, nicht markiert. Wer einen Namen ins
  Glossar schreibt, um eine Zahl durchzulassen, sieht das im Glossar selbst — dort steht, was er
  bedeutet. Ändert sich das Glossar, ändert sich das Ergebnis von `zahl` für die Dateien darunter.
- Eine neue Ausnahme oder ein neues Markierungswort ändert diesen Vertrag; dieses Dokument wird
  dann angepasst.
- Tabellen und Glossar regelt [0005](0005-gates-tabellen-und-glossar.md), die übrigen Gates
  [0006](0006-bias-pruefung.md) (`bias`), [0007](0007-termine.md) (`termin`),
  [0008](0008-werte-im-system.md) (`evr-vollstaendig`, `gehalten-durch`,
  `rangfolge-vollstaendig`) und [0015](0015-einordnung-ai-act.md) (`einordnung`); Gate 3 aus
  Abschnitt 7 prüft das Zusammenstellen ([0009](0009-zusammenstellen.md)).
- `tests/test_gates_teil1.py` prüft Aufruf, Markierungen, Ausnahmen, Listenformat und `recht`,
  `tests/test_gates_glossar_namen.py` die Namen aus dem Glossar, `tests/test_gates_teil3.py` den
  Vorgang im Vermerk, `tests/test_zusammenstellen.py` beides im Export.
