# 0013 — `review` gegen die Leitfragen

Bei einem bestehenden System ist die erste Frage, was davon schon beschrieben ist: den Code und
die Doku nehmen, die Leitfragen daneben legen und sehen, welche davon das System beantwortet,
welche nur teilweise und welche gar nicht. Das soll ohne vorherigen Lauf von `create` gehen —
Bausteine gibt es dann meist noch nicht —, und es soll nichts ändern. Die Lücken füllt danach
`create` im Modus „bestehendes System“ ([0012](0012-bestand-und-eingangsdokumente.md)).

Der Katalog in `documents/konzept.md`, Abschnitt 3, ist die einzige Quelle der Leitfragen
([0002](0002-vorlage-kopf-und-zuordnung.md)); Blöcke und IDs regelt
[0003](0003-bloecke-und-ids.md). Gelesen wird das System wie im Modus Bestand nur über
`scripts/bestand.py`, und jede Fundstelle zeigt `scripts/belege.py`
([0012](0012-bestand-und-eingangsdokumente.md)). Weil `review` ein bestehendes System beschreibt,
liegt eine Aussage über dessen Güte nahe; das Plugin spezifiziert aber, es zertifiziert nicht
(Nicht-Ziel in `AGENTS.md`).

## Entscheidung

1. **Gegenstand sind die Leitfragen.** Der Skill `review` (`skills/review/SKILL.md`, Aufruf
   `/specwright:review`) legt die Leitfragen neben das System. Er braucht keinen Baustein und
   keinen vorherigen Lauf von `create`. Gates laufen in `review` nicht; dafür ist `check` da.

2. **Die Fragen gibt `scripts/leitfragen.py` aus.** Aufruf
   `python3 scripts/leitfragen.py [--konstellation] [--warum] [--gestaltung] [--umsetzung]`. Das
   Skript liest Abschnitt 3 von `documents/konzept.md` im Plugin — nie eine Datei im
   Projektordner — und gibt je Frage eine Zeile `<ID>\t<Block>\t<Frage>` aus, in
   Katalogreihenfolge. Der Block (`K`, `Warum`, `Gestaltung`, `Umsetzung`) folgt aus dem Buchstaben
   der ID; die Markdown-Hervorhebung ist entfernt. Exit 0 mit den Fragen, Exit 2 bei einem
   unbekannten Argument, bei `-` zusammen mit einem anderen Argument, bei stdin, das kein UTF-8
   ist, oder einem Katalog, der sich nicht lesen lässt, mit Meldung auf stderr (`leitfragen.py:`
   oder `Aufruf:` am Zeilenanfang) und leerem stdout.
   - Der Skilltext schreibt keine Frage ab. Eine neue Leitfrage im Konzept erscheint damit in
     `review`, ohne dass jemand den Skilltext anfasst.
   - Den Katalog liest genau eine Funktion, `katalog()` in `scripts/leitfragen.py`. Auch
     `tests/test_vorlage.py` liest die IDs darüber. Zwei Leser mit eigenem Muster könnten
     auseinanderlaufen, und dann prüften Test und Skill verschiedene Kataloge.

3. **Die Schalter.** `--konstellation` wählt K, `--warum` Warum, `--gestaltung` Gestaltung,
   `--umsetzung` Umsetzung. Ohne Schalter kommen alle Fragen. Mehrere Schalter sind erlaubt, die
   Fragen kommen dann trotzdem in Katalogreihenfolge. Andere Schalter gibt es nicht. Ist ein
   Argument unbekannt, zeigt der Skill die Meldung und hält an. Er ruft das Skript nicht ohne das
   Argument erneut auf: Liefe ein stillschweigend gekürzter Aufruf, stünden andere Fragen in der
   Tabelle, als der Mensch verlangt hat. Welche Fragen ein Schalter wählt, entscheidet das Skript,
   nicht das Modell. Eine lange Liste, die ein Modell selbst filtert, kann eine Frage verlieren,
   und das sähe kein Test.

   **Die Argumente gehen über stdin, nicht über die Shell.** Claude Code setzt `$ARGUMENTS`
   wörtlich und ohne Quoting in den Skilltext ein; ohne Argumente bleibt die Stelle leer. Stünde es
   als Shell-Wort hinter `leitfragen.py`, wertete die Shell die Argumente aus, bevor das Skript sie
   sieht: Mit Backticks um `--gestaltung` verschwände der Schalter, und es kämen alle Fragen mit
   Exit 0; `--gestaltung => nur Gestaltung` legte eine leere Datei `nur` im Projektordner an; `;`,
   `|` und `$(…)` führten Befehle aus. Deshalb steht `$ARGUMENTS` allein auf einer Zeile in einem
   Heredoc mit gequotetem Begrenzer:

   ```
   python3 <plugin>/scripts/leitfragen.py - <<'REVIEW_ARGUMENTE'
   $ARGUMENTS
   REVIEW_ARGUMENTE
   ```

   Die Shell wertet darin nichts aus, auch kein `$` und keine Backticks. `leitfragen.py -` liest
   stdin und zerlegt es **an Leerraum, sonst nichts** (`str.split()`), kein `shlex`. Jedes Wort
   muss genau einer der vier Schalter sein, sonst Exit 2 mit leerem stdout. Ein leeres stdin heißt
   „ohne Schalter“. Mit `shlex` wäre `"--gestaltung"` gültig, und ein unpaariges Anführungszeichen
   ergäbe einen eigenen Fehlerweg — eine zweite Quoting-Sprache, deren Regeln der Mensch nicht
   getippt hat. Die strenge Zerlegung weist alles ab, was nicht wörtlich ein Schalter ist; eine
   falsche Auswahl kann so nie mit Exit 0 durchgehen. Die Kommandozeilenform mit echten Argumenten
   (`leitfragen.py --gestaltung`) gilt für den direkten Aufruf; `-` gilt nur allein. Eine Grenze
   bleibt: Eine Argumentzeile, die genau `REVIEW_ARGUMENTE` lautet, beendete den Heredoc
   vorzeitig. Dafür müsste der Mensch ein mehrzeiliges Argument mit genau diesem Wort tippen; der
   Begrenzer ist so gewählt, dass das nicht aus Versehen geschieht.

4. **Vier Ergebnisse.** Je Leitfrage genau eines:
   - `beantwortet` — Dateien aus der Liste von `bestand.py` beantworten jeden Teil der Frage, mit
     Fundstelle;
   - `teilweise` — sie beantworten mindestens einen Teil, nicht alle; mit Fundstelle und dem, was
     fehlt;
   - `nicht beantwortet` — die Frage betrifft das System, im Bestand steht aber nichts dazu;
   - `nicht aus dem Code beantwortbar` — die Frage richtet sich an Menschen: Beteiligte, Ziele,
     Werte, Vereinbarungen. Der Skilltext nennt K1, K5, W1, W5 und G1 als Beispiele.

   Zuerst wird entschieden, an wen sich die Frage richtet. Richtet sich jeder Teil an Menschen, ist
   das Ergebnis `nicht aus dem Code beantwortbar`, auch wenn eine Datei etwas Ähnliches erwähnt.
   Fragt ein Teil nach dem System, ist es eine Frage zum System, und ein Teil, der Menschen
   betrifft, zählt wie jeder andere. Eine Datei beantwortet einen Teil nur, wenn sie ihn selbst
   sagt, nicht, wenn das Modell ihn erschließt. `nicht aus dem Code beantwortbar` ist ein eigenes
   Ergebnis, weil diese Fragen sonst als Lücken des Systems erschienen; die Antwort darauf kann
   nur von den Beteiligten kommen. Die Beispiele stehen mit ID im Skilltext, damit zwei Läufe
   dieselbe Frage gleich einordnen. Ändern sich diese IDs im Katalog, ändern sich Skilltext und
   diese Entscheidung mit.

5. **Gelesen wird nur über `bestand.py`** ([0012](0012-bestand-und-eingangsdokumente.md),
   Punkt 2). Der Skill öffnet nur Dateien aus der Liste, sucht nur in ihnen und liest keine
   ausgelassene Datei, auch nicht auf Bitte des Menschen; was der Mensch selbst daraus nennt, ist
   keine Fundstelle. Die Liste enthält die Spezifikation unter `documents/` (Quelle `spec`), nicht
   die eigenen Arbeitsdateien von specwright; Bausteine liest `review` nicht. Die Zeilen von
   `bestand.py` auf stderr stehen wörtlich vor der Tabelle: Was fehlt, beantwortet keine Frage, und
   der Mensch soll sehen, dass etwas fehlt. Werte, die wie ein Schlüssel, ein Token oder ein
   Passwort aussehen, übernimmt er nicht in die Antwort, auch nicht gekürzt.

6. **Zeilen zählt das Skript.** Jede Fundstelle geht vor der Antwort als Beleg über stdin an
   `belege.py . -` (Form wie in [0012](0012-bestand-und-eingangsdokumente.md), Punkt 8). Der
   Skill vergleicht jede gezeigte Zeile mit dem, wofür er sie nennt; trägt sie es nicht, oder
   meldet das Skript Exit 1, sucht er die richtige Zeile und ruft es erneut auf. Erst nach Exit 0
   kommt die Tabelle. Exit 0 heißt nur, dass es die Zeile gibt; ob sie die Aussage trägt,
   entscheidet der Vergleich. Eine gezählte Zeile liegt leicht um eins daneben.

7. **Antwort.** Zuerst die Zeilen von `bestand.py` auf stderr, dann eine Tabelle
   `Leitfrage | Ergebnis | Fundstelle | Was fehlt`, eine Zeile je Frage, in der Reihenfolge von
   `leitfragen.py`. Eine Fundstelle ist `datei:zeile`; aus einer Datei mit Quelle `spec` trägt sie
   dahinter ` [spec]` ([0012](0012-bestand-und-eingangsdokumente.md), Punkt 9). Darunter steht eine
   Zeile mit der Zahl je Ergebnis:

   ```
   beantwortet: <n> · teilweise: <n> · nicht beantwortet: <n> · nicht aus dem Code beantwortbar: <n>
   ```

8. **Die Grenze zum Audit.** `review` gibt je Leitfrage ein Ergebnis mit Fundstelle aus, sonst
   nichts: keine Note, keinen Erfüllungsgrad, keinen Prozentwert, keine Rangfolge der Lücken und
   keine Aussage, das System sei konform. Eine Bewertung behauptete mehr, als das Lesen trägt: Es
   sieht nur die Dateien, die `bestand.py` freigibt, und ein Anteil über Fragen verschiedenen
   Gewichts misst nichts; ein „zu achtzig Prozent beantwortet“ verdeckte, welche zwanzig fehlen. Die
   Zählzeile ist keine Bewertung: Sie sagt nur, wie viele Fragen welches Ergebnis haben — kein
   Anteil, kein Satz über das System als Ganzes. Die Grenze ist am Text prüfbar:
   `tests/test_review.py` prüft, dass im Skilltext keines der Wörter `Note`, `Erfüllungsgrad`,
   `konform`, `Prozent` oder `Score` steht (`Note` als ganzes Wort, auch im Plural, die übrigen
   auch als Wortteil, etwa `Konformität` oder `Scoring`).

9. **Eine Auswahlfrage am Ende** (Form nach [0011](0011-gespraech-und-befehle.md), Punkt 7).

   | Skill | Frage | Optionen |
   |---|---|---|
   | `review` | nach der Tabelle: wie weiter? | „Lücken mit create füllen“ / „fertig“ |

   Bei „Lücken mit create füllen“ verweist `review` auf `/specwright:create` im Modus „bestehendes
   System“ ([0012](0012-bestand-und-eingangsdokumente.md), Punkt 1). Er nennt dazu die IDs mit
   `teilweise` und `nicht beantwortet`, getrennt davon die mit `nicht aus dem Code beantwortbar` —
   die beantworten dort die Beteiligten. Den Skill startet er nicht selbst.

10. **`review` schreibt nichts.** Er legt keine Datei an und verändert keine, auch keine
    Zwischendatei, auch nicht außerhalb des Projektordners, und leitet keine Ausgabe eines Skripts
    in eine Datei um, auch nicht vorübergehend. Ein Werkzeug, das stdout und stderr zusammen zeigt,
    verleitet dazu, beide getrennt in Dateien umzuleiten oder ein Skript zweimal aufzurufen; deshalb
    unterscheidet der Skill sie am Zeilenanfang — eine Frage beginnt mit ihrer ID, eine Fundstelle
    mit `<datei>:<zeile>:`, eine Meldung auf stderr mit dem Namen des Skripts oder `Aufruf:`.
    `tests/test_review.py` prüft den Skilltext mit derselben Schreibregel wie bei `check`
    (`tests/skilltext.py`) und den Zeilenanfang an den Skripten selbst. Ein Baustein entsteht nur
    über `create`, mit „Passt so“ und Gate-Aufruf; das System passt der Mensch außerhalb des
    Plugins an.

11. **Testfall `tests/beispiel-system-abgleich/`.** `system/` ist eine Kopie von
    `tests/beispiel-system/` ([0012](0012-bestand-und-eingangsdokumente.md), Punkt 10) mit
    `zusammenfassung.py` und `betrieb.md`. `betrieb.md` macht einige Antworten eindeutig; ohne sie
    ließe das kleine Beispielsystem bei fast jeder Frage zwei Lesarten zu. Die Dummy-Dateien `.env`
    und `deploy.key` sind mitkopiert und bleiben offensichtlich falsch (`BEISPIEL_NICHT_ECHT`).
    `tests/beispiel-system/` bleibt unverändert, weil `tests/test_bestand.py` seine Dateiliste fest
    prüft und `tests/test_belege.py` es kopiert. `erwartet.md` nennt für mindestens acht Leitfragen
    das erwartete Ergebnis, jedes der vier Ergebnisse mindestens einmal und mindestens zwei Fragen
    aus Gestaltung; jede Fundstelle darin besteht `belege.py` gegen `system/`. Welche Fragen es
    sind und welches Ergebnis sie haben, steht nur in `erwartet.md`, nicht hier: Eine manuelle
    Prüfung bekommt das Plugin ohne `tests/`, und eine Beschreibung hier nähme ihr das Suchen ab.

## Alternativen

- **Abgleich der Bausteine mit dem System** — je Aussage eines Bausteins `belegt`,
  `widerspricht` oder `kein Beleg`, dazu eine Gegenrichtung nach fester Suchliste (Modellaufrufe,
  externe Dienste, personenbezogene Felder, geplante Läufe) mit dem Ergebnis `nicht beschrieben`.
  Verworfen: Er setzt voraus, dass `create` gelaufen ist und Bausteine existieren, und beantwortet
  damit nicht die Frage, die sich bei einem bestehenden System zuerst stellt — was davon schon
  beschrieben ist. Zwei Skills für dasselbe bestehende System, der eine über Bausteine, der andere
  über Leitfragen, ließen offen, welcher wann gilt.
- **Den Abgleich als Teil von `check`.** Verworfen: `check` liest nur Bausteine und braucht keinen
  Bestand; mit einem Abgleich hinge jede Prüfung auf Widersprüche an `bestand.py`, auch bei einem
  neuen Vorhaben ohne Code.
- **Die Fragen im Skilltext.** Verworfen: Eine abgeschriebene Frage läuft dem Katalog davon
  ([0002](0002-vorlage-kopf-und-zuordnung.md)), und ob ein Modell beim Abschreiben eine auslässt,
  sieht kein Test.
- **Ein eigener Katalogleser in den Tests.** Verworfen, siehe Punkt 2: Zwei Muster für dieselbe
  Tabelle können verschieden lesen, ohne dass es auffällt.
- **Nur zwei Ergebnisse, beantwortet oder nicht.** Verworfen: Die meisten Leitfragen haben mehrere
  Teile, und gerade „teilweise“ sagt, was fehlt. Fragen an die Beteiligten stünden dann als
  Lücken des Systems da.
- **Eine Bewertung je Block oder über alles** (Anteil beantworteter Fragen, Ampel). Verworfen,
  siehe Punkt 8: Sie wäre eine Audit-Aussage, und ein Anteil über Fragen verschiedenen Gewichts
  misst nichts.
- **Die Blöcke filtert der Skill selbst** („nur Gestaltung“ als Satz statt Schalter). Verworfen,
  siehe Punkt 3: Was ein Modell aus einer Liste filtert, prüft kein Test.
- **`$ARGUMENTS` als Shell-Wörter hinter `leitfragen.py`.** Verworfen, siehe Punkt 3: Die Shell
  läuft vor der Prüfung im Skript. Ein Verbot im Skilltext schützt nicht davor, dass sie Backticks,
  Umleitungen oder `$(…)` auswertet.
- **`shlex` statt Leerraum auf stdin.** Verworfen, siehe Punkt 3: Dann gäbe es eine zweite
  Quoting-Sprache, die `"--gestaltung"` akzeptierte und einen eigenen Fehlerweg für unpaarige
  Anführungszeichen bräuchte.
- **Aussage und Code per Skript vergleichen.** Verworfen wie in
  [0012](0012-bestand-und-eingangsdokumente.md): Aussagen sind umformuliert, ein Textvergleich
  meldete Falsches oder ließe Falsches durch. Das Skript zeigt die Zeile; den Vergleich macht der
  Skill.
- **`review` passt Bausteine oder das System selbst an.** Verworfen: Ob eine Lücke im Code oder in
  der Spezifikation liegt, sieht der Skill nicht; wer anpasst, ohne zu fragen, schriebe einen
  Fehler des Systems als Anforderung fest. Anpassen bleibt bei `create`, mit Bestätigung.
- **`review` startet `create` gleich selbst.** Verworfen: `review` bleibt lesend. `create` fragt den
  Modus und jede Bestätigung selbst, und wann der Mensch Bausteine anlegt, entscheidet er.
- **Das Beispielsystem `tests/beispiel-system/` selbst erweitern.** Verworfen:
  `tests/test_bestand.py` prüft seine Dateiliste fest, und `tests/test_belege.py` kopiert es.

## Folgen

- `tests/test_leitfragen.py` prüft das Skript: alle Fragen in Katalogreihenfolge, die Zahl je
  Schalter, Schalter in jeder Reihenfolge, Exit 2 ohne stdout, keine Hervorhebung, eine ergänzte
  Frage mit zweistelliger ID in einer Kopie des Konzepts, dazu stdin mit Shell-Zeichen (Exit 2,
  keine Datei im Arbeitsverzeichnis). `tests/test_review.py` prüft den Skilltext und den Testfall;
  den Codeblock aus Punkt 3 führt der Test in einer echten `bash` aus, mit eingesetzten Argumenten
  wie bei Claude Code.
- Eine neue Leitfrage im Konzept erscheint in `review` ohne Änderung an Skript und Skilltext. Was
  [0002](0002-vorlage-kopf-und-zuordnung.md) für eine neue Frage verlangt (Zuordnung zu
  Bausteinen, Vorlage), gilt auch hier; dazu ändern sich die Zahlen in `tests/test_leitfragen.py`.
  Ein neuer Block mit neuem Buchstaben ändert `scripts/leitfragen.py`, den Skilltext, die Tests,
  [0003](0003-bloecke-und-ids.md) und diese Entscheidung.
- Belege in Bausteinen prüft nach dem Schreiben kein Skill gegen den Code; `belege.py` zeigt die
  Zeile vor jeder Bestätigung in `create`. Ein späterer Abgleich der Belege wäre eine eigene
  Entscheidung.
- Ob der Skill die Fragen so einordnet wie `erwartet.md`, sich an die Liste von `bestand.py` hält,
  `[spec]` setzt und nichts schreibt, zeigt nur ein Lauf — eine manuelle Prüfung.
