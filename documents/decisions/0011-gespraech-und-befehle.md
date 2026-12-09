# 0011 — Gespräch und Befehle: Grenze Skript/Skill, Anlegen, Auswahlfragen, Vorschlag im Chat

Der Skill `create` führt das Gespräch, aus dem gefüllte Bausteine werden (konzept.md,
Abschnitt 7). Was dabei Schaden anrichten kann — eine befüllte Datei überschreiben, einen Verstoß
durchlassen, die falsche Fassung vorschlagen —, liegt nicht im Skilltext, sondern in Skripten mit
Exit-Code (AGENTS.md: „Skills führen das Gespräch, Skripte halten die Regeln“).

Das Gespräch selbst braucht feste Formen: Viele Wahlen haben nur zwei oder drei sinnvolle
Antworten, die der Mensch nicht jedes Mal selbst formulieren soll; ein Überblick erst am Ende
eines Blocks käme bei acht Bausteinen spät; und eine Bestätigung ist nur so viel wert wie das, was
der Mensch beim Bestätigen gesehen hat. Das Auswahl-Werkzeug von Claude Code (`AskUserQuestion`)
öffnet einen Dialog, der den Text davor verdeckt — wer darin „Passt so“ wählt, bestätigt sonst
einen Vorschlag, den er nicht gesehen hat. Ein Vorschlag in einer eigenen Datei ist kein Ausweg:
Ein zweites Dokument liest beim Erarbeiten niemand.

## Entscheidung

1. **Grenze Skript/Skill.** `skills/create/SKILL.md` ruft die Skripte auf und sagt, wie mit ihrem
   Exit-Code umzugehen ist; es legt selbst keine Datei aus der Vorlage an und entscheidet nie, dass
   ein Befund keiner ist.
   - Er **wiederholt keine Gate-Regel**: keine Phrase aus `scripts/verlaufsspuren.txt`, kein
     Begriff aus `vorlage/intern-begriffe.txt`, keine Leer-Regel, keine Regel, welche Zahl eine
     Markierung braucht. Die Regeln stehen in [0004](0004-gates-aufruf-und-ausnahmen.md),
     [0005](0005-gates-tabellen-und-glossar.md), [0009](0009-zusammenstellen.md) und im Code; eine
     zweite Fassung im Skilltext liefe ihnen davon. Wie eine Stelle zu kennzeichnen ist, erfährt
     das Gespräch aus der Befundzeile.
   - Die Markierungen `[gemessen]`, `[Annahme]`, `[offen]` nennt der Skilltext nur in Abschnitt 7
     (Modus Bestand) — als Kennzeichnung, woher eine Aussage stammt
     ([0012](0012-bestand-und-eingangsdokumente.md)), nicht als Regel des Gates `zahl`. Außerhalb
     von Abschnitt 7 stehen sie nicht im Skilltext.
   - `tests/test_create.py` prüft den Skilltext: Er nennt `scripts/anlegen.py`,
     `scripts/gates.py alle` und `scripts/vorschlag.py`; er enthält keine Phrase der Verlaufsliste
     und keinen Begriff der internen Liste (Teilstring, Groß-/Kleinschreibung egal); die drei
     Markierungen stehen in Abschnitt 7 und nirgends sonst.
   - Exit-Code des Gates je Baustein: **0** fertig, **1** der Baustein bleibt offen und die Befunde
     werden dem Menschen gezeigt, **2** anhalten und melden.

2. **Kopierregel — `python3 scripts/anlegen.py <projektordner>`.** Kopiert
   `vorlage/bausteine/*.md`, `vorlage/glossar.md` und `vorlage/zusammenstellungen/*.yaml` nach
   `<projektordner>/documents/` (`bausteine/`, `glossar.md`, `zusammenstellungen/`), Inhalt
   byte-gleich. Die Projektliste `intern-begriffe.txt` wird nicht angelegt; sie ist optional
   ([0009](0009-zusammenstellen.md)). Das Skript **überschreibt nie** und ändert entweder alles
   oder nichts:
   - **Exit 1, nichts geändert,** wenn unter `documents/bausteine/` schon mindestens eine `*.md`
     liegt (rekursiv, auch als Symlink, auch als Symlink ins Leere), wenn ein Zielname schon belegt
     ist (Datei, Verzeichnis oder Symlink) oder wenn `documents/`, `documents/bausteine/` oder
     `documents/zusammenstellungen/` ein Symlink oder kein Verzeichnis ist. Je Stelle eine Zeile
     `<pfad>: anlegen: <grund>` auf stdout (`Baustein vorhanden`, `vorhanden`,
     `vorhanden, kein Verzeichnis`, `Symlink statt Verzeichnis`).
   - Andere Dateien bleiben unberührt und hindern nicht: eine `.gitkeep` in `bausteine/`, Notizen
     oder `decisions/` in `documents/`.
   - Jede Datei wird mit `O_CREAT | O_EXCL` angelegt: Ein Name, der zwischen Prüfung und Schreiben
     entsteht, wird nicht überschrieben (Exit 1). Schlägt ein Schreiben fehl, entfernt das Skript
     alles, was dieser Lauf angelegt hat — Dateien und Verzeichnisse, nichts sonst. Ein anderer
     Schreibfehler ist Exit 2.
   - **Exit 0** angelegt, je Datei ihr Pfad auf stdout. **Exit 2** Aufruffehler: kein oder mehr
     als ein Argument, Projektordner fehlt oder ist kein Verzeichnis (er wird nicht angelegt),
     Vorlage unvollständig.

3. **`python3 scripts/gates.py alle [--spuren <datei>] [--glossar <datei>] <pfad>...`** führt alle
   Gates aus `GATES` in `scripts/gates.py` aus, in deren Reihenfolge, auf denselben Dateien — heute
   zwölf: `zahl`, `verlauf`, `recht`, `glossar`, `messweg`, `fallback`, `bias`, `termin`,
   `evr-vollstaendig`, `gehalten-durch`, `rangfolge-vollstaendig`, `einordnung`.
   - Befunde aller Gates im Format aus [0004](0004-gates-aufruf-und-ausnahmen.md), Gate für Gate.
   - **`--spuren` und `--glossar` werden an ihr Gate weitergereicht** (`--spuren` an `verlauf`,
     `--glossar` an `glossar` und an `zahl`, dort für die Schreibweisen mit Ziffer aus
     [0004](0004-gates-aufruf-und-ausnahmen.md)). Beide Optionen gelten für ihr eigenes Gate
     **oder** `alle`; mit jedem anderen Gate bleiben sie ein Aufruffehler.
   - **Exit = höchster Exit eines Gates.** Pfade werden einmal vorab gelesen; ein fehlender Pfad
     oder eine unlesbare Datei ist sofort Exit 2. Scheitert danach ein einzelnes Gate mit einem
     Aufruffehler (etwa eine leere Phrasenliste), laufen die anderen weiter: ihre Befunde stehen
     auf stdout, die Meldung `gates.py: <gate>: <meldung>` auf stderr, Exit 2. Findet `alle` ohne
     `--glossar` zu einer Datei kein Glossar, entfällt für sie das Gate `glossar` mit einem Hinweis
     auf stderr, ohne Aufruffehler ([0005](0005-gates-tabellen-und-glossar.md)).
   - Die einzelnen Gates verhalten sich unter `alle` wie allein aufgerufen.

4. **`documents/vorhaben.yaml` und `python3 scripts/vorschlag.py <documents-ordner>`.** Die Antwort
   auf K1 steht als `konstellation: direkt | subunternehmer | eigen` in einer eigenen Datei
   `documents/vorhaben.yaml`, in der YAML-Teilmenge aus
   [0002](0002-vorlage-kopf-und-zuordnung.md) — nicht als Kopffeld eines Bausteins, damit der
   Kopfvertrag aus 0002 unberührt bleibt. `vorschlag.py` liest sie und gibt die
   Standard-Zusammenstellungen aus konzept.md, Abschnitt 5, aus, eine je Zeile auf stdout:
   `direkt` → `endkunde`, `intern`; `subunternehmer` → `auftraggeber`, `intern`, dazu auf stderr der
   Hinweis `endkunde nur, wenn der Generalunternehmer es weitergeben will`; `eigen` → `intern`.
   Exit 0 mit Vorschlag; Exit 2 bei fehlender Datei, Formatfehler, fehlendem Feld, einer Liste statt
   eines Werts oder einem unbekannten Wert (stdout leer). Weitere Schlüssel in der Datei stören
   nicht — etwa `auftraggeber:` ([0018](0018-management-summary.md)) oder der Block `schaetzung:`
   ([0019](0019-schaetzmodus.md)). Der Skill `export` ruft dasselbe Skript auf und liest
   `vorhaben.yaml` nicht selbst.

5. **Beispielvorhaben `tests/beispiel/`.** Ein erfundenes, als Beispiel gekennzeichnetes Vorhaben
   in der Konstellation `subunternehmer`: `antworten.md` (Antworten auf alle Leitfragen) und das
   daraus befüllte `documents/` — alle Bausteine der Vorlage mit Datum in `stand:` und
   unveränderten Feldern `baustein`, `sichten`, `leitfragen`, dazu Glossar, `vorhaben.yaml` und die
   Zusammenstellungen der Vorlage. Es ist der Gutfall für `gates.py alle` (Exit 0), `vorschlag.py`
   und `zusammenstellen.py` (`auftraggeber`, `intern`: Exit 0). Es trägt keinen Namen aus einem
   bestehenden Projekt; der Test prüft die Namen aus dem Fallenkatalog in konzept.md, Abschnitt 6.

6. **Englische Befehle, deutsches Innenleben.** Die Skills heißen `create`, `export`, `check`,
   `review` und `classify` (Aufruf `/specwright:create` usw.); `name:` im Kopf und die Überschrift
   jedes `SKILL.md` tragen diesen Namen; die Skilltexte prüfen `tests/test_create.py`,
   `tests/test_export.py`, `tests/test_check.py` und `tests/test_review.py`. Englisch ist nur,
   was der Mensch tippt: der Befehl — passend zu den übrigen Befehlen von Claude Code. Die
   Skilltexte, die Skripte unter `scripts/`, die Vorlage und die Dateinamen der Entscheidungen sind
   deutsch: Wer mit dem Plugin arbeitet, liest und spricht Deutsch, die Leitfragen und Befundzeilen
   sind deutsch. `tests/test_skillnamen.py` prüft die Namen in Kopf, Ordner und README und dass
   jeder Skilltext die Regel aus Punkt 7 enthält.

7. **Auswahlfragen über das Werkzeug, sonst als nummerierte Liste.** Jeder Skilltext hat einen
   Abschnitt „Auswahlfragen“ mit derselben Regel: Steht das Auswahl-Werkzeug von Claude Code
   (`AskUserQuestion`) zur Verfügung, werden die festgelegten Fragen dort mit ihren Antworten als
   Optionen gestellt; sonst im Text als nummerierte Liste. Freitext ist in beiden Fällen erlaubt.
   Für Fragen, die einen Vorschlag bestätigen, gelten zusätzlich Punkt 9 und 10. Die Leitfragen
   sind nie eine solche Frage — sie bleiben offen, damit die Antwort nicht von vorgegebenen
   Möglichkeiten geprägt wird. Festgelegt sind:

   | Skill | Frage | Optionen |
   |---|---|---|
   | `create` | Modus, nach dem Anlegen und vor Block K | „neues Vorhaben“ / „bestehendes System“ / „aus Eingangsdokumenten vorbefüllen“ |
   | `create` | Bestätigung eines Vorschlags | „Passt so“ / „Ändern“ |
   | `create` | Befund eines Gates (Exit 1) | „Korrektur übernehmen“ / „anders formulieren“ |
   | `create` | Ende eines Blocks | „nächster Block“ / „später weiter“ |
   | `export` | „Für wen?“ | Mehrfachauswahl: erst die Vorschläge von `vorschlag.py`, dann die übrigen Zusammenstellungen alphabetisch |
   | `check` | je Fund, bei dem offen ist, welche Seite gilt | die beiden Fundstellen und „noch offen“ |
   | `review` | nach der Tabelle: wie weiter? | „Lücken mit create füllen“ / „fertig“ |

   Was die Modi bedeuten, regelt [0012](0012-bestand-und-eingangsdokumente.md); mit `--estimate`
   entfällt die Modusfrage ([0019](0019-schaetzmodus.md)). Die Frage in `review` regelt
   [0013](0013-review-gegen-leitfragen.md), die Fragen in `classify`
   [0015](0015-einordnung-ai-act.md). Bei `check` fließt die Antwort nur in den
   Korrekturvorschlag für `create`; `check` schreibt nichts. Bei `export` steht der Hinweis von
   `vorschlag.py` auf stderr vor der Auswahl.

8. **Höchstens vier Optionen im Werkzeug.** Das Werkzeug fasst höchstens vier Optionen. Hat
   „Für wen?“ mehr als vier Wahlmöglichkeiten, stellt `export` die Frage als nummerierte Liste im
   Text, auch wenn das Werkzeug da ist. Keine Zusammenstellung fällt weg, um unter die Grenze zu
   kommen.

9. **Der Vorschlag steht vollständig im Chat.** Jede Frage, die geschriebenen Text bestätigt —
   der Text eines Bausteins, die Korrektur nach einem Gate-Befund, ein Vorschlag aus dem Bestand
   oder aus Eingangsdokumenten, in `classify` die Tabelle mit Zeile Rechtsstand und die Übernahme
   in 29 und 30 —, folgt auf den Vorschlag, so wie er geschrieben würde: nicht gekürzt, nicht
   zusammengefasst, nie nur in einer eigenen Datei. Legt `create` Vorschläge unter
   `documents/vorschlaege/` ab ([0012](0012-bestand-und-eingangsdokumente.md)), ist die Datei nur
   der Ablageort des Assistenten; gelesen wird jeder Vorschlag im Chat, und auf die Datei wird
   nie verwiesen.

10. **Die Frage folgt als Text in derselben Nachricht; das Werkzeug nur mit `preview`.** Die
    festen Antworten — „Passt so“ / „Ändern“, „Korrektur übernehmen“ / „anders formulieren“, in
    `classify` „in Baustein übernehmen“ / „offen lassen“ — stehen als Text unter dem Vorschlag; der
    Mensch tippt den Wortlaut oder die Nummer. Das Auswahl-Werkzeug wird für diese Fragen nicht in
    derselben Antwort benutzt, in der der Vorschlag steht — außer der ganze Vorschlag steht im Feld
    `preview` der Option; dann sieht der Mensch ihn im Dialog selbst. Für Fragen ohne Vorschlag
    (Modus vor Block K, nächster Block, „Für wen?“, Fragen in `check` und `review`, die Schritte in
    `classify`) gilt Punkt 7 unverändert.

11. **„Passt so“ ist das ausdrückliche Ja.** In `create` gilt nur „Passt so“ — getippt, als
    Nummer oder im Werkzeug gewählt — als Ja zu einem Vorschlag. Eine freie Antwort ist keines,
    auch wenn sie zustimmend klingt; sie wird als Änderungswunsch behandelt. Ohne dieses Ja wird
    nichts geschrieben. Bei einem Gate-Befund ist „Korrektur übernehmen“ die Bestätigung der
    vorgeschlagenen Korrektur.

12. **Zwischenstand je Baustein.** Nach dem Gate-Aufruf eines Bausteins zeigt `create` eine Zeile
    `Baustein | Stand | Gate | Annahmen | Lücken` — dieselben Spalten wie die Block-Tabelle — und
    nennt den nächsten Baustein. Am Ende eines Blocks steht die Block-Tabelle.

## Alternativen

- **Der Skill kopiert die Vorlage selbst.** Verworfen: Ein Kopieren aus dem Gespräch heraus kann
  einen befüllten Baustein überschreiben; ein Hinweis im Skilltext verhindert das nicht.
- **`anlegen.py` ergänzt fehlende Dateien und überspringt vorhandene.** Verworfen: Ein halb
  angelegtes Vorhaben aus zwei Vorlagenständen fällt niemandem auf. Alles oder nichts ist
  nachvollziehbar; was im Weg liegt, nennt die Ausgabe.
- **`konstellation` als Kopffeld eines Bausteins (etwa `11-beteiligte`).** Verworfen: Es änderte
  den Kopfvertrag aus [0002](0002-vorlage-kopf-und-zuordnung.md) und machte eine
  Vorhabenseigenschaft zur Eigenschaft eines Bausteins.
- **`gates.py alle` lehnt `--spuren`/`--glossar` ab.** Verworfen: Ein Vorhaben mit eigener
  Phrasenliste oder einem Glossar an anderer Stelle könnte `alle` dann nicht nutzen.
- **`alle` bricht beim ersten Aufruffehler ab.** Verworfen: Wer korrigiert, will die Befunde der
  übrigen Gates trotzdem sehen; der Exit-Code 2 bleibt.
- **Die Markierungen im ganzen Skilltext erklären.** Verworfen: eine zweite Fassung der Regel des
  Gates `zahl`, die bei der nächsten Änderung abweicht. Nur der Modus Bestand nennt sie, als
  Herkunft einer Aussage.
- **Alles englisch, auch Skripte und Skilltexte.** Verworfen: Der Mensch arbeitet deutsch, die
  Leitfragen und Befundzeilen sind deutsch; ein Wechsel mitten im Gespräch schadet mehr, als ein
  englischer Dateiname nützt. Umbenannte Skripte änderten jeden Aufruf in Skilltexten, Tests und
  Entscheidungen, ohne dass der Mensch etwas davon hat.
- **Deutsche Befehle.** Verworfen: Die Befehle sollen zu den übrigen Befehlen von Claude Code
  passen.
- **Einen zweiten Aufrufnamen je Skill.** Verworfen: zwei Namen für denselben Skill, und die
  Verweise müssten trotzdem auf einen zeigen.
- **Nur das Werkzeug, ohne Rückfall.** Verworfen: Ohne das Werkzeug — etwa in einer Sitzung ohne
  Bedienoberfläche — käme die Frage gar nicht an.
- **Bei mehr als vier Wahlmöglichkeiten im Werkzeug kürzen oder auf mehrere Fragen verteilen.**
  Verworfen: Gekürzt fiele eine Zusammenstellung still weg; verteilt zerfiele eine Mehrfachauswahl
  in Teilfragen, deren Reihenfolge die Wahl beeinflusst.
- **Jede zustimmende freie Antwort als Ja werten.** Verworfen: Was als Ja gilt, wäre wieder
  Auslegung; eine feste Option ist eindeutig.
- **Leitfragen als Auswahl.** Verworfen: Vorgegebene Antworten lenken genau dort, wo das Vorhaben
  in eigenen Worten beschrieben werden soll.
- **Das Werkzeug für die Bestätigung in einer eigenen, späteren Antwort.** Verworfen als Regel: Ob
  der Dialog den Text der vorigen Antwort verdeckt, hängt von der Oberfläche ab; die Frage als Text
  in derselben Nachricht ist überall lesbar. Mit `preview` bleibt das Werkzeug trotzdem möglich.
- **Vorschlag in eine Datei schreiben und darauf verweisen.** Verworfen: Ein zweites Dokument liest
  beim Erarbeiten niemand.
- **Nur eine Kurzfassung im Chat.** Verworfen: Bestätigt würde dann nicht der Text, der geschrieben
  wird.
- **Das Werkzeug ganz streichen.** Verworfen: Für Fragen ohne Vorschlag verdeckt es nichts, und mit
  `preview` zeigt es auch den Vorschlag.

## Folgen

- Eine neue Gate-Regel ändert `gates.py` und ihre Entscheidung; der Skilltext bleibt, wie er ist.
- Wer ein neues Gate in `GATES` aufnimmt, nimmt es automatisch in `alle` auf.
- Der Skill `export` liest `documents/vorhaben.yaml` über `vorschlag.py`, nicht selbst.
- Wer einen Skill aufruft, tippt den englischen Namen; README, konzept.md und AGENTS.md nennen nur
  ihn.
- `skills/create/SKILL.md` und `skills/classify/SKILL.md` tragen die Regel zum Vorschlag im Chat
  im Abschnitt „Auswahlfragen“ und an jeder Stelle, an der eine Bestätigung eingeholt wird.
- Die Werkzeug-Regel, der Vorschlag im Chat und das Schreibverbot ohne Ja sind Anweisungen im
  Skilltext, kein Skript: Eine falsch gestellte Frage richtet keinen Schaden an, und die Skripte
  sehen das Gespräch nicht. Die Gates prüfen danach jeden geschriebenen Baustein.
- Die Skripte und das Beispielvorhaben sind automatisch geprüft. Ob das Werkzeug wirklich angeboten
  wird, ob der Vorschlag im Chat und im `preview` steht und ob der Skill ohne „Passt so“ nichts
  schreibt, zeigt nur ein interaktiver Lauf in Claude Code — eine manuelle Prüfung; automatisch
  prüfbar ist der Text-Rückfall.
