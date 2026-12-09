# 0005 — Gates: Tabellenerkennung, Leer-Regel, Glossarsuche, Schreibweisenregel

Drei weitere Fallen aus [konzept.md](../konzept.md), Abschnitt 6, sind mechanisch prüfbar: ein
Systemname, der durchgehend falsch geschrieben wird, eine Kennzahl ohne Messweg und ein
KI-Arbeitsschritt ohne Fallback. `scripts/gates.py` blockiert sie als Gates 4, 5 und 7 aus
Abschnitt 7 (`glossar`, `messweg`, `fallback`). Aufruf, Exit-Codes, Pfadauflösung und Ausblendung
gelten wie in [0004](0004-gates-aufruf-und-ausnahmen.md). Skills und Bausteinautoren schreiben
gegen die folgenden Festlegungen; Tabellenerkennung und Leer-Regel nutzen auch die Gates `bias`
([0006](0006-bias-pruefung.md)), `termin` ([0007](0007-termine.md)) sowie `evr-vollstaendig`,
`gehalten-durch` und `rangfolge-vollstaendig` ([0008](0008-werte-im-system.md)).

Das Glossar eines Vorhabens legt `scripts/anlegen.py` an, zusammen mit allen Bausteinvorlagen. Ein
Skill, der nur einzelne Bausteine schreibt — etwa classify an einem bestehenden System, die
Bausteine 29 und 30 —, läuft ohne diesen Schritt; dann gibt es kein Glossar. Ein Lauf von
`gates.py alle` darf daran nicht scheitern, wenn die geschriebenen Bausteine sonst korrekt sind.

## Entscheidung

1. **Aufruf.** `python3 scripts/gates.py <glossar|messweg|fallback> [--glossar <datei>] <pfad>...`
   — Pfade, Ausgabe `datei:zeile: <gate>: <text>`, Exit 0/1/2 und Fehlermeldung auf stderr wie in
   [0004](0004-gates-aufruf-und-ausnahmen.md), Punkt 1. `--glossar` gilt nur für `glossar` und
   `alle` (sonst Exit 2), wie `--spuren` nur für `verlauf`. Alle drei Gates blenden YAML-Kopf,
   HTML-Kommentare und eingezäunte Codeblöcke aus (0004, Punkt 2, wie `zahl` und `recht`): Eine
   Tabelle oder ein Name in einer Leitfrage zählt nicht.

2. **Tabellenerkennung.** Eine Tabellenzeile beginnt — nach höchstens drei Leerzeichen, wie ein
   Codezaun — mit `|`. Eine Tabelle ist ein Block aufeinanderfolgender Tabellenzeilen, dessen erste
   Zeile die Kopfzeile und dessen zweite Zeile eine Trennzeile ist (jede Zelle nur `-`, mit `:` am
   Rand erlaubt: `|---|`, `|:---:|`). Ein Block ohne Trennzeile ist keine Tabelle. Zellen trennt
   `|`, nicht aber `\|`; der Rand-`|` am Zeilenanfang und -ende gehört zu keiner Zelle. Eine Spalte
   wird über ihren Kopftext gefunden: getrimmt, Groß-/Kleinschreibung egal, sonst **gleich**
   (`Kennzahl (Einheit)` ist nicht `Kennzahl`). Gibt es mehrere gleichnamige Spalten, zählt die
   erste. Fehlt einer Datenzeile eine Zelle, ist sie leer.

3. **Leer-Regel.** Eine Zelle ist leer, wenn sie nach Trimmen leer ist oder genau `—`, `–`, `-`,
   `…` oder `offen` enthält. `offen` gilt unabhängig von Groß-/Kleinschreibung und auch in der
   Markierungsform aus 0004 (`[offen]`, `` `offen` ``) — „offen“ ist kein Messweg und kein
   Fallback, gleich wie es geschrieben ist. Ein HTML-Kommentar in einer Zelle ist ausgeblendet; eine
   Zelle, die nur einen Kommentar enthält, ist leer. Jeder andere Text ist nicht leer — ob er
   sinnvoll ist, prüft kein Gate. Was in der Spalte `gehalten durch` zusätzlich gilt, regelt
   [0008](0008-werte-im-system.md).

4. **Baustein einer Datei.** Der Wert des Felds `baustein:` im YAML-Kopf, gelesen wie YAML: ein
   Kommentar (`#` am Wertanfang oder nach Leerraum) wird abgeschnitten, umschließende
   Anführungszeichen werden entfernt — `24-wertekette # Werte` und `"24-wertekette"` sind
   `24-wertekette`; `24-wertekette#x` ist es nicht. **Nicht** der Dateiname — so gilt es auch in
   Vorhaben, deren Dateien anders heißen. Ohne Kopf oder ohne Feld prüfen `messweg` und `fallback`
   die Datei nicht (Exit 0). `baustein:` außerhalb des Kopfs zählt nicht. Einzige Ausnahme: Eine
   Vorschlagsdatei ohne Kopf in einem Ordner `vorschlaege/`, die wie ein Baustein der Vorlage
   heißt, prüfen `fallback` und `bias` mit dem Dateinamen als Baustein
   ([0019](0019-schaetzmodus.md)).

5. **messweg.** Nur in Bausteinen `06-abnahme`, `24-wertekette` und `26-werte-im-system`. Jede
   Tabelle mit Spalte `Kennzahl` braucht eine Spalte `Messweg`; fehlt sie, ist der Befund die
   Kopfzeile (`Spalte Messweg fehlt: <zeilentext>`), und die Datenzeilen dieser Tabelle werden nicht
   einzeln gemeldet. Sonst ist jede Datenzeile mit nicht-leerer `Kennzahl` und leerem `Messweg` ein
   Befund (`Messweg fehlt: <zeilentext>`). Eine Zeile mit leerer `Kennzahl` ist kein Befund.

6. **fallback.** Nur in Bausteinen `14-betrieb-uebergabe` und `17-komponenten`; wie Punkt 5 mit
   `Modell` statt `Kennzahl` und `Fallback` statt `Messweg`. Eine Zeile mit nicht-leerem `Modell`
   ist ein KI-Arbeitsschritt. Jeder nicht-leere Fallback besteht, ausdrücklich auch
   „anhalten statt umschalten“; ob der Fallback ein echtes Modell ist, prüft das Gate nicht.

7. **Glossarsuche.** Mit `--glossar <datei>` gilt diese Datei für alle geprüften Dateien. Ohne:
   je geprüfter Datei die erste `glossar.md` in ihrem Verzeichnis oder einem Elternverzeichnis
   (die nächste gewinnt). Ist die Datei nicht lesbar oder hat sie keine Tabelle (Punkt 2) mit den
   Spalten `verbindliche Schreibweise` und `falsche Schreibweisen` → Exit 2, ohne Befundausgabe.
   Die Fehlformen einer Zeile stehen durch Komma getrennt und werden getrimmt; eine leere Fehlform
   (Punkt 3, etwa `—`) wird nicht gesucht. Die Glossardatei, die für eine Datei gilt, wird selbst
   nicht geprüft (sie enthält die Fehlformen ja absichtlich). Dasselbe Glossar liefert dem Gate
   `zahl` die Namen mit Ziffer ([0004](0004-gates-aufruf-und-ausnahmen.md), Punkt 5).

8. **Kein Glossar in `alle`.** Findet `gates.py alle` ohne `--glossar` zu einer Datei keine
   `glossar.md`, entfällt für diese Datei das Gate `glossar`. Ein Hinweis auf stderr nennt es:
   `gates.py: glossar: entfällt — kein Glossar gefunden (…)`, eine Zeile je Aufruf, mit der ersten
   betroffenen Datei und der Zahl weiterer. Der Hinweis ist kein Aufruffehler; Befunde und Exit der
   übrigen Gates bleiben, wie sie sind. Dateien, zu denen ein Glossar gefunden wird, prüft das Gate
   wie in Punkt 7. Die Regel steht im Skript (`resolve_glossare` und `run` in `scripts/gates.py`),
   nicht im Skilltext; `skills/classify/SKILL.md` hält bei Exit 2 an und muss dafür nichts wissen.

9. **Ausdrücklich bleibt streng.** `gates.py glossar <pfad>` ohne auffindbares Glossar ist Exit 2
   („kein Glossar gefunden“). Ein angegebenes `--glossar <datei>`, das fehlt oder nicht lesbar ist,
   ist Exit 2 — auch in `alle`. Wer ein Glossar nennt oder das Gate einzeln aufruft, will es
   geprüft haben.

10. **Schreibweisenregel.** Jede Fehlform wird als **ganzes Wort mit exakter Groß-/Kleinschreibung**
    gesucht: kein Wortzeichen (Buchstabe, Ziffer, `_`) unmittelbar davor oder danach, als Muster
    `(?<!\w)<fehlform>(?!\w)`. Nicht `\b`, weil eine Fehlform wie `Muster-CRM` selbst
    Nicht-Wortzeichen enthält. Exakt, weil sonst die Fehlform `MUSTERCRM` die verbindliche Form
    `MusterCRM` träfe. `Muster-CRM-Anbindung` und `(Muster-CRM)` sind Befunde, `XMuster-CRM` und
    `MUSTERCRM2` nicht. Je Zeile und Fehlform ein Befund, Text: `<fehlform> → <verbindliche
    Schreibweise>`.

11. **Hook nach dem Schreiben.** Er ruft `gates.run` wie `gates.py alle` auf, ohne Liste für
    Hinweise ([0010](0010-hooks-und-intern.md)). Ohne Glossar ist ein sonst sauberer Baustein dort
    Exit 0 ohne Ausgabe, ein Befund eines anderen Gates Exit 2. Stdout und stderr erreichen Claude
    bei Exit 0 nicht; ein Hinweis dort wäre unsichtbar.

12. **Vorlage.** `06-abnahme` und `24-wertekette` enthalten eine leere Tabelle
    `| Kennzahl | Zielwert | Messweg |`, `14-betrieb-uebergabe` und `17-komponenten` eine leere
    Tabelle `| Arbeitsschritt | Modell | Fallback | Bias-Prüfung | Umschaltung |` (nur Kopf- und
    Trennzeile); die feste Tabelle von `26-werte-im-system` legt
    [0008](0008-werte-im-system.md) fest. `vorlage/` besteht alle zwölf Gates;
    `tests/test_gates_teil2.py` prüft das.

## Alternativen

- **Baustein aus dem Dateinamen.** Verworfen: In einem Vorhaben kann die Datei anders heißen; der
  Kopf ist nach [0002](0002-vorlage-kopf-und-zuordnung.md) die verbindliche Kennung.
- **Fehlform ohne Groß-/Kleinschreibung suchen.** Verworfen: Die Fehlform `MUSTERCRM` träfe dann
  jedes korrekte `MusterCRM`.
- **Fehlform als Teilstring oder mit `\b`.** Verworfen: Teilstring trifft `XMuster-CRM`; `\b`
  versagt an Fehlformen, die mit einem Nicht-Wortzeichen beginnen oder enden.
- **Spalte über „enthält“ statt Gleichheit finden.** Verworfen: `Messweg (alt)` oder
  `Kein Messweg` würden als Messweg-Spalte zählen und das Gate still erfüllen.
- **Nur genau `offen` als leer.** Verworfen: `Offen` und `[offen]` sind dieselbe Aussage und hätten
  das Gate erfüllt.
- **Fallback auf ein echtes Modell prüfen.** Verworfen: Ob „anhalten statt umschalten“ oder ein
  Ersatzmodell passt, ist eine inhaltliche Entscheidung — sie bleibt beim Menschen und beim Skill
  check.
- **Glossar nur fest unter `vorlage/glossar.md`.** Verworfen: Im Vorhaben liegt das Glossar beim
  Vorhaben; die Suche aufwärts findet es ohne Parameter.
- **Jeder schreibende Skill legt ein fehlendes Glossar an**, wie `anlegen.py` es mit allen Vorlagen
  tut. Verworfen: Das hieße ein neuer Aufrufweg in classify und jedem anderen schreibenden Skill,
  also Änderungen an mehreren Stellen. Und an einem bestehenden System läge danach ein Glossar mit
  der Beispielzeile der Vorlage, das wie echte Projektdaten aussieht.
- **Fehlendes Glossar in `alle` als Aufruffehler (Exit 2).** Verworfen: Ein Skill, der bei Exit 2
  anhält, hielte bei korrekt geschriebenen Bausteinen an, nur weil kein Glossar angelegt ist.
- **Das Gate auch beim Einzelaufruf entfallen lassen.** Verworfen, siehe Punkt 9: Wer
  `gates.py glossar` ausdrücklich aufruft, bekäme sonst ein stilles Exit 0 für eine Prüfung, die
  nie lief.

## Folgen

- Bausteine 06, 24 und 26 führen Kennzahlen in einer Tabelle mit Spalte `Messweg`, Bausteine 14
  und 17 KI-Arbeitsschritte in einer Tabelle mit Spalte `Fallback`. Eine Kennzahl im Fließtext oder
  in einer Tabelle ohne Spalte `Kennzahl` sieht das Gate nicht; der Skill create schreibt sie
  deshalb in die Tabelle der Vorlage.
- Tabellen ohne führendes `|` (GitHub erlaubt sie) oder mit mehr als drei Leerzeichen Einzug sind
  keine Tabellen im Sinne der Gates; die Vorlage verwendet sie nicht.
- Gate 4 prüft die Schreibweise der im Glossar geführten Namen; ob ein Systemname überhaupt im
  Glossar steht, prüft es nicht.
- Ein Vorhaben ohne Glossar wird in `alle` nicht auf Schreibweisen geprüft. Der Hinweis auf stderr
  zeigt das; ob ein Glossar angelegt wird, bleibt bei create (K3). Der Hook meldet das Fehlen
  nicht; fehlt das Glossar in einem Vorhaben aus create, fällt das erst bei `gates.py glossar`
  oder beim Zusammenstellen auf. Das Zusammenstellen sieht nur `<D>/glossar.md` an
  ([0009](0009-zusammenstellen.md)).
- Ein neues leeres Wort, eine neue Spalte oder ein weiterer Baustein für `messweg`/`fallback`
  ändert diesen Vertrag; dieses Dokument wird dann angepasst.
