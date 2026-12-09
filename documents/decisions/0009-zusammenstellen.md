# 0009 — Zusammenstellen: Projektaufbau, Prüfreihenfolge, Gate-Zuordnung, Listenvereinigung

Ein Kundendokument ist eine Zusammenstellung von Bausteinen
([0001](0001-bausteine-statt-sichten.md)). Damit kein interner Baustein und kein interner Begriff
beim Kunden landet, prüft das Zusammenstellen selbst — Gate 3 aus [konzept.md](../konzept.md),
Abschnitt 7. `scripts/zusammenstellen.py` setzt das um; der Skill `export` ruft es auf.

## Entscheidung

1. **Aufruf.** `python3 scripts/zusammenstellen.py <zusammenstellung.yaml> [--ausgabe <verzeichnis>]
   [--datum JJJJ-MM-TT]`. Exit **0** geschrieben (je geschriebene Datei ihr Pfad auf einer Zeile von
   stdout), **1** Sicht- oder Leckverstoß (nichts geschrieben), **2** Aufruffehler (Meldung auf
   stderr, nichts geschrieben). Je Befund eine Zeile `datei:zeile: <regel>: <text>` auf stdout wie
   bei `gates.py`; alle Befunde werden gesammelt, nicht nur der erste. In der Sicht `intern` warnen
   Gate-Befunde nur, statt zu blockieren ([0010](0010-hooks-und-intern.md)).

2. **Projektaufbau relativ zur Zusammenstellung.** `<D>` ist das Elternverzeichnis des Ordners, in
   dem die Zusammenstellung liegt — `documents/` im Vorhaben, `vorlage/` im Plugin; dasselbe Skript
   läuft auf beiden. Bausteine: `<D>/bausteine/<kennung>.md`, Glossar: `<D>/glossar.md`,
   Projektliste interner Begriffe: `<D>/intern-begriffe.txt` (optional). Ausgabe ohne `--ausgabe`:
   `<Elternverzeichnis von D>/ausgabe/`, Datei `<name>-<datum>.md`, `<name>` ist der Dateiname der
   Zusammenstellung ohne `.yaml` ([0014](0014-einseiter.md)); Datum ohne `--datum`: heute. Die
   Zusammenstellung und die Bausteinköpfe werden in der YAML-Teilmenge aus
   [0002](0002-vorlage-kopf-und-zuordnung.md) gelesen.

3. **Prüfreihenfolge**, alles vor dem ersten Schreiben:
   1. *Aufruf:* Optionen, Datum, Ausgabeverzeichnis. Liegt das Ausgabeverzeichnis — nach Auflösen
      von Symlinks — in oder unter einem Ordner namens `bausteine`, ist das ein Aufruffehler. So
      kann das Skript nie in `documents/bausteine/` schreiben.
   2. *Lesen:* Zusammenstellung (`titel`, `sicht`, `bausteine`), jede Bausteindatei und ihr Kopf,
      Glossar, Listen. Exit 2 bei: fehlender Bausteindatei, `baustein:` im Kopf ≠ Kennung,
      unbekannter `sicht`, Kennung mit `/` oder `\` (ein Name, kein Pfad), Formatfehler nach
      [0002](0002-vorlage-kopf-und-zuordnung.md), unlesbarem Glossar (Punkt 6), leerer
      Begriffsliste.
   3. *Sichtprüfung:* Jeder Baustein, dessen `sichten` die Zielsicht nicht enthält (auch: kein
      Feld `sichten`), ist ein Befund `sicht: <kennung> nicht für <sicht>` an der Zeile `sichten:`
      der Bausteindatei.
   4. *Zusammenfügen* im Speicher: `# <titel>`, dann die Bausteine in der Reihenfolge der
      Zusammenstellung, je ohne YAML-Kopf und ohne HTML-Kommentare, getrennt durch eine Leerzeile.
      Kommentare werden überall entfernt, auch in Codeblöcken; eine Zeile, die nur Kommentar war,
      entfällt samt einer dadurch doppelten Leerzeile.
   5. *Leckprüfung* auf diesem Text (Punkt 4).
   6. *Schreiben* nur ohne blockierenden Befund aus 3 und 5 — über eine Temporärdatei im
      Zielverzeichnis, die umbenannt wird; bricht das Schreiben ab, wird sie entfernt. Eine
      vorhandene Datei wird überschrieben (die Ausgabe ist erzeugt), ein Symlink am Zielnamen
      ersetzt, nicht durchschrieben.

   Sicht- und Leckbefunde werden gemeinsam gemeldet; ein gesperrter Baustein wird also auch auf
   Leck geprüft.

4. **Gate-Zuordnung.** Die Gates werden als Funktionen aus `scripts/gates.py` aufgerufen, nicht
   nachgebaut; ihre Regeln gelten unverändert ([0004](0004-gates-aufruf-und-ausnahmen.md),
   [0005](0005-gates-tabellen-und-glossar.md)).
   - `zahl`, `verlauf`, `glossar` (mit `<D>/glossar.md`) auf dem **fertigen Text** — er ist das, was
     den Kunden erreicht — **und zusätzlich je Baustein** auf der Bausteindatei, wie
     `gates.py <gate> <datei>` sie prüfen würde. So verdeckt das Zusammenfügen nichts: weder ein
     Codezaun noch ein Kommentar in einem Baustein kann einen späteren Baustein vor den Gates
     verstecken, und `verlauf` findet eine Spur auch in einem Kommentar
     ([0004](0004-gates-aufruf-und-ausnahmen.md)). Derselbe Befund aus beiden Läufen wird einmal
     gemeldet. Die verbindlichen Schreibweisen mit Ziffer aus `<D>/glossar.md` nimmt `zahl` aus
     wie in `gates.py alle` ([0004](0004-gates-aufruf-und-ausnahmen.md)).
   - `recht`, `messweg`, `fallback`, `bias` ([0006](0006-bias-pruefung.md)), `termin`
     ([0007](0007-termine.md)), `evr-vollstaendig`, `gehalten-durch`, `rangfolge-vollstaendig`
     ([0008](0008-werte-im-system.md)) und `einordnung` ([0015](0015-einordnung-ai-act.md)) **nur je
     enthaltenem Baustein** auf der Bausteindatei: `recht` verlangt Rechtsstand in derselben Datei,
     die übrigen lesen `baustein:` im Kopf.
   - **Abgleiche zwischen Bausteinen.** Den Abgleich 24 ↔ 26 macht das Skript nur, wenn beide in der
     Zusammenstellung stehen ([0008](0008-werte-im-system.md)): Ein Baustein, der nicht ausgegeben
     wird, hält die Ausgabe nicht an. Eine Kurzfassung 30 wird dagegen mit 29 im selben Ordner
     abgeglichen, auch wenn 29 nicht in der Zusammenstellung steht
     ([0015](0015-einordnung-ai-act.md)): Die Kurzfassung geht an den Endkunden, die volle
     Einordnung nicht.
   - **codezaun:** Ein Codezaun, der in der Bausteindatei oder im Rumpf nach dem Entfernen der
     Kommentare bis zum Ende offen bleibt, ist ein Befund `codezaun: nicht geschlossen` an der
     Zeile, die ihn öffnet — er machte im fertigen Text alles Folgende zu Code.
   - **kommentar:** Enthält eine Zeile des fertigen Texts nach dem Entfernen noch `<!--` (etwa aus
     `<!-<!-- x -->-` entstanden), ist das ein Befund `kommentar: Rest in der Ausgabe`. Ein
     einzelnes `-->` ist kein Befund: Ohne `<!--` öffnet es keinen Kommentar, und es ist der Pfeil
     in Ablaufdiagrammen (Mermaid `A --> B`, Baustein `05-ablauf`).
   - **intern-begriffe** auf dem ganzen fertigen Text, auch in Codeblöcken; entfällt für die Sicht
     `intern`. Verglichen wird eine **Vergleichskopie**; Ausgabe und Zeilenangaben bleiben
     unverändert. Zuerst werden HTML-Entitäten aufgelöst (`Stunden&shy;satz`, `&#x200b;`). Danach
     fallen in der Kopie weg: Markdown-Hervorhebung `*`, `~`, `` ` `` (auch mitten im
     Wort: `Stunden**satz**`), unsichtbare Formatzeichen der Unicode-Kategorie `Cf` (bedingter
     Trennstrich U+00AD, Nullbreite U+200B–U+200D, U+2060, U+FEFF …) und HTML-Tags `<…>`
     (`Stunden<b></b>satz`); `_` wird zu Leerraum (`_Marge_`, `marge_prozent`). Tags werden in
     **drei Läufen** behandelt: entfernt, als Leerraum (ein Tag kann Wörter trennen:
     `Marge<br>Text`) und unverändert (was wie ein Tag aussieht, ist oft keiner:
     `` `<Stundensatz> x Stunden` `` im Code, der Autolink `<https://…/kalkulation>`,
     `<Kosten plus Marge>`). Ein Treffer in irgendeinem Lauf ist ein Befund. Treffer als ganzes Wort
     bzw. ganze Wortfolge: davor und danach kein Buchstabe und keine Ziffer; zwischen den Wörtern
     einer Folge zählt jeder Leerraum, auch geschütztes Leerzeichen und Zeilenumbruch.
     Groß-/Kleinschreibung egal (verglichen nach `casefold`). Befund
     `intern-begriffe: <begriff>: <zeilentext>` mit dem Begriff in der Schreibweise der Liste, an
     der Zeile, in der der Treffer beginnt. **Bekannte Grenze:** Weil jeder Leerraum trennt,
     überspannt eine Wortfolge auch Absatz- und Bausteingrenzen — endet ein Baustein auf „gilt nur“
     und beginnt der nächste mit „Intern …“, meldet die Prüfung „nur intern“. Das ist eine
     Fehlmeldung, kein Leck; sie wird hingenommen, statt die Folge auf eine Zeile zu beschränken
     und damit einen Umbruch als Umgehung zuzulassen.
   - **Zeilenangaben** zeigen immer auf die Quelle: die Zeile in der Bausteindatei, für den Titel die
     Zeile `titel:` der Zusammenstellung — nicht die Zeile im zusammengefügten Text.

5. **Listenvereinigung.** Die Liste interner Begriffe ist `vorlage/intern-begriffe.txt` des Plugins
   **vereinigt mit** `<D>/intern-begriffe.txt`, falls vorhanden. Format wie
   `scripts/verlaufsspuren.txt` ([0004](0004-gates-aufruf-und-ausnahmen.md)): ein Begriff je
   Zeile, Leerzeilen und `#`-Zeilen zählen nicht, eine Datei ohne Begriff ist ein Aufruffehler. Die
   Projektliste **ergänzt** die Pluginliste, sie ersetzt sie nicht — ein Vorhaben kann blockieren,
   aber nichts freigeben. Startliste in eigenen Worten: Stundensatz, Marge, Deckungsbeitrag,
   Einkaufspreis, Kalkulation, Risikoaufschlag, nur intern.

6. **Fehlt das Glossar, entfällt die Glossar-Prüfung.** Ein Vorhaben, das nur über `classify` oder
   `review` Bausteine bekommen hat, hat kein Glossar — das legt nur `scripts/anlegen.py` an. Es soll
   sich trotzdem exportieren lassen, wie es sich mit `gates.py alle` prüfen lässt
   ([0005](0005-gates-tabellen-und-glossar.md)).
   - Fehlt `<D>/glossar.md`, entfallen beide Aufrufe von `gates.check_glossar` in der Leckprüfung,
     auf dem fertigen Text und je Baustein, und damit auch die Ausnahme der Glossar-Schreibweisen
     von `zahl`. Ein Hinweis auf stderr nennt es: `zusammenstellen.py: glossar: entfällt — kein
     Glossar gefunden (keine glossar.md in <D>; die übrigen Prüfungen laufen)`, eine Zeile je
     Aufruf. Der Hinweis ist kein Befund und kein Aufruffehler: Er ändert weder Exit noch
     Schreiben, auch nicht in `intern`.
   - **Alle übrigen Prüfungen bleiben**: Sicht, die übrigen Gates je Baustein und auf dem Text, die
     Abgleiche 24 ↔ 26 und 30 ↔ 29, Codezaun, Kommentarrest und die internen Begriffe aus Plugin-
     und Projektliste.
   - **„Fehlt“ heißt: Der Pfad existiert nicht** (`os.path.lexists`). Ein `glossar.md`, das da ist,
     aber nicht lesbar — ein Verzeichnis, eine Datei ohne Leserecht oder in falscher Kodierung, ein
     Symlink, der ins Leere zeigt — bleibt Exit 2. Wer ein Glossar hinlegt, will es geprüft haben;
     das ist dieselbe Haltung wie bei einem ausdrücklich genannten Glossar in `gates.py`
     ([0005](0005-gates-tabellen-und-glossar.md)).
   - **Bewusst anders als `gates.find_glossar`:** Die Suche dort nimmt die erste `glossar.md`, die
     eine Datei ist (`os.path.isfile`), im Verzeichnis der geprüften Datei oder darüber. Ein
     Verzeichnis namens `glossar.md` zählt dort als „nicht gefunden“, das Gate entfiele still. Das
     Zusammenstellen sieht nur `<D>/glossar.md` an, ohne Suche nach oben, und prüft auf Existenz
     statt auf Datei, damit die Regel zum unlesbaren Glossar auch für diesen Fall gilt.
   - **Die Regel steht im Skript** (`load_glossar_or_none` und `run` in
     `scripts/zusammenstellen.py`), nicht im Skilltext; `skills/export/SKILL.md` sagt nur, wie der
     Hinweis wiederzugeben ist.

7. **Freigelegt in `gates.py`**, damit das Zusammenstellen die Gates nicht nachbaut:
   - `scan_comments` mit dem Schalter `keep_width`: mit `keep_width=True` (Standard, die Gates)
     ersetzt die Funktion Kommentare durch Leerzeichen, damit die Spalten bleiben (festgehalten in
     `tests/test_zusammenstellen.py`); mit `keep_width=False` entfernt sie sie.
   - `open_fence(text)`: die Zeile eines bis zum Ende offenen Codezauns, nach denselben Regeln wie
     `visible_lines`.
   - `load_spuren(path, fold=False)`: die Liste in ihrer Schreibweise statt casefold.

8. **Was nach den Prüfungen aus dem Text wird**, je in eigener Entscheidung: Lesehilfe oder
   Ausblenden der Markierungen nach dem Feld `markierungen`
   ([0016](0016-markierungen-im-export.md)), die Seite „Management Summary“ nach dem Feld
   `zusammenfassung` ([0018](0018-management-summary.md)), HTML neben dem Markdown und PDF, wenn ein
   Browser da ist ([0017](0017-html-pdf-und-druckbild.md)). Mit `format: einseiter` entsteht eine
   Seite mit Auszügen ([0014](0014-einseiter.md)), mit `format: vollstaendig` eine Fassung aus
   jedem bearbeiteten Baustein ([0015](0015-einordnung-ai-act.md)). Die Prüfungen aus Punkt 3 und 4
   gelten in jedem Format für jeden enthaltenen Baustein ganz.

## Alternativen

- **Alle Gates auf dem fertigen Text.** Verworfen: Die Gates, die `baustein:` im Kopf lesen,
  brauchen den Kopf, und `recht` würde von einem Rechtsstand in einem anderen Baustein still
  erfüllt.
- **Alle Gates je Baustein, kein Prüfen des fertigen Texts.** Verworfen: Der Titel käme ungeprüft in
  die Ausgabe, und geprüft würde nicht genau das, was geschrieben wird.
- **Projektliste ersetzt die Pluginliste** (wie `--spuren` bei `verlauf`). Verworfen: Ein Vorhaben
  könnte mit einer eigenen Liste die Grundbegriffe still freigeben.
- **Teilstring statt ganzes Wort.** Verworfen: „Marge“ träfe „Margenta“, jede Fehlmeldung lehrt, das
  Gate zu umgehen.
- **`_` als Wortzeichen (Regex `\w`).** Verworfen: `_Marge_` ist gewöhnliche Hervorhebung und wäre
  durchgegangen.
- **Auch `-->` als Kommentarrest.** Verworfen: blockierte jedes Ablaufdiagramm mit Pfeilen.
- **Abbruch nach dem ersten Befund.** Verworfen: Wer korrigiert, will alle Stellen auf einmal sehen.
- **Zeile im zusammengefügten Text melden.** Verworfen: Die Stelle muss im Baustein korrigiert
  werden; im erzeugten Text findet sie niemand.
- **Ausgabeort fest unter `documents/`.** Verworfen: Das Skript läuft auch auf der Vorlage im Plugin.
- **Ohne Glossar den Export mit Exit 2 abbrechen.** Verworfen: Ein Vorhaben aus `classify` oder
  `review` ließe sich prüfen, aber nicht exportieren.
- **`export` legt ein Glossar an, wenn keins da ist.** Verworfen: Ein Glossar mit der Beispielzeile
  der Vorlage sähe wie Projektdaten aus, und `export` schreibt außer dem Dokument nichts.
- **`gates.find_glossar` auch hier verwenden.** Verworfen: Ein Glossar aus einem Elternordner
  gehörte zu einem anderen Vorhaben, und ein Verzeichnis `glossar.md` wäre still übergangen worden
  (Punkt 6).
- **Die ganze Leckprüfung ohne Glossar überspringen.** Verworfen: Das Glossar betrifft nur die
  Schreibweise; interne Begriffe, Zahlen und Verlaufsspuren müssen trotzdem aus einer Kundenfassung
  heraus bleiben.

## Folgen

- Der Skill `export` ruft `scripts/zusammenstellen.py` auf und erklärt die Befunde; er entscheidet
  nicht, dass einer keiner ist.
- Ein neuer interner Begriff für alle Vorhaben ist eine Zeile in `vorlage/intern-begriffe.txt`, für
  ein Vorhaben eine Zeile in `documents/intern-begriffe.txt` — keine Codeänderung.
- Die Standard-Zusammenstellungen der Vorlage laufen mit Exit 0 (`tests/test_zusammenstellen.py`);
  ein Begriff der Startliste in einem für Kunden freigegebenen Baustein der Vorlage bricht diesen
  Test.
- Ein Dokument aus einem Vorhaben ohne Glossar ist nicht auf Schreibweisen geprüft. Der Hinweis auf
  stderr zeigt das bei jedem Aufruf; der Skill `export` gibt ihn wörtlich wieder.
- Ein Vorhaben aus `create` hat das Glossar aus `anlegen.py`. Löscht jemand es dort, fällt das beim
  Zusammenstellen nur als Hinweis auf, nicht als Exit 2.
