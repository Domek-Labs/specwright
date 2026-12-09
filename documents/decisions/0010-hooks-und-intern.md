# 0010 — Hooks nach und vor dem Schreiben, `intern` warnt statt zu blockieren

## Ausgangslage

`scripts/zusammenstellen.py` lässt vor dem Schreiben alle Gates je Baustein laufen, dazu die
Abgleiche 24 ↔ 26 und 30 ↔ 29 ([0009](0009-zusammenstellen.md)). Eine Kundenfassung ohne Gates gibt
es also nicht. Drei Dinge regelt das Zusammenstellen allein aber nicht:

- Ob ein Baustein die Regeln einhält, erführe Claude erst, wenn ein Skill die Gates aufruft,
  spätestens beim Export — nicht beim Schreiben des Bausteins.
- Eine Fassung ließe sich von Hand nach `ausgabe/` schreiben, an der Prüfung vorbei.
- `intern` ist die Arbeitsfassung; blockierte sie bei jedem Gate-Befund wie eine Kundenfassung,
  gäbe es keinen internen Stand, solange ein Punkt offen ist.

## Entscheidung

1. **`intern` schreibt und warnt.** Gate-Befunde sind die Befunde der Regeln aus `gates.GATES`
   (`zahl` bis `einordnung`, auch die Abgleiche 24 ↔ 26 und 30 ↔ 29). Sie blockieren **jede Sicht
   außer `intern`**: Exit 1, nichts geschrieben, Befundzeilen auf stdout. Bei `intern` wird
   trotzdem geschrieben: Exit 0, die Pfade auf stdout, die Befundzeilen unverändert auf **stderr**.
   Die Regel nennt nur `intern`. Jede andere Sicht blockiert, auch eine später hinzukommende, bis
   eine eigene Entscheidung für sie etwas anderes festlegt. Einen Schalter, der das für eine andere
   Sicht abschaltet, gibt es nicht.

2. **Was auch bei `intern` blockiert:** ein Befund `sicht:`, ein offener Codezaun (`codezaun`) und
   ein Kommentarrest (`kommentar`). Sie machen die Fassung selbst falsch: ein Baustein, der nicht
   für diese Sicht freigegeben ist, alles Folgende als Code, ein Rest `<!--` im Text. Blockiert
   `intern` aus einem dieser Gründe, stehen diese Befunde auf stdout (Exit 1, nichts geschrieben);
   Gate-Befunde bleiben auch dann Warnungen auf stderr. Aufruffehler bleiben Exit 2.

3. **Hook nach dem Schreiben.** `hooks/hooks.json` trägt `PostToolUse` mit dem Matcher
   `Write|Edit|MultiEdit` ein und ruft `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/hook_nach_schreiben.py"`
   auf. Claude Code lädt `hooks/hooks.json` eines Plugins von selbst; `.claude-plugin/plugin.json`
   verweist nicht darauf. Ein Verweis ist überflüssig: Claude Code 2.1.327 erkennt ihn und lädt die
   Datei einmal (gemessen), ältere Fassungen melden die Hooks als doppelt.
   - Das Skript liest das Hook-JSON von stdin: `cwd` und `tool_input.file_path`.
   - **Betroffen** ist nur eine `*.md` unter `<projekt>/documents/bausteine/`. `<projekt>` ist
     `CLAUDE_PROJECT_DIR`, sonst `cwd`. Ein relativer Pfad gilt gegen `cwd`; verglichen wird nach
     `realpath`, auch über einen Symlink, und ohne Rücksicht auf Groß-/Kleinschreibung und
     Unicode-Normalform — Ordner wie Endung: Unter macOS ist `Documents/Bausteine/x.MD` derselbe
     Baustein, ein Ordner aus dem Finder steht meist in NFD, ein Pfad von Claude meist in NFC, und
     `realpath` gleicht beides nicht an. Verglichen wird deshalb der Schlüssel NFD → casefold → NFD
     (kanonisches caseless matching nach Unicode). Die Vorlage im Plugin und die Tests fallen nicht
     darunter.
   - Für eine betroffene Datei laufen die Gates wie bei `gates.py alle <datei>`, als Funktion
     `gates.run` — nicht nachgebaut. Ohne auffindbares Glossar entfällt das Gate `glossar` wie in
     `alle` ([0005](0005-gates-tabellen-und-glossar.md)); ein sonst sauberer Baustein ist dann
     Exit 0 ohne Ausgabe.
   - Ein Befund ergibt **Exit 2** mit den Befundzeilen auf **stderr**. Bei Exit 2 erreicht nur
     stderr Claude, stdout nicht (gemessen).
   - Ein Aufruffehler eines Gates, etwa „Phrasenliste nicht lesbar“, ergibt ebenfalls Exit 2 mit der
     Meldung auf stderr. Er wird nie still verschluckt; die Befunde der übrigen Gates stehen trotzdem
     da.
   - Eine andere Datei, fehlendes oder kaputtes JSON und ein fehlender `file_path` ergeben Exit 0
     ohne Ausgabe.
   - Der Hook nimmt das Schreiben nicht zurück. Die Datei steht, Claude bekommt den Befund und
     korrigiert den Baustein.

4. **Hook vor dem Schreiben.** `PreToolUse` mit demselben Matcher ruft
   `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/hook_vor_schreiben.py"` auf, mit derselben Eingabe und
   denselben Pfadregeln wie Punkt 3. Liegt das Ziel nach `realpath` in `<projekt>/ausgabe/`, endet
   der Hook mit **Exit 2**. Auf stderr steht der Hinweis, dass Fassungen nur über
   `/specwright:export` entstehen. Claude Code führt den Schreibvorgang dann nicht aus. Dorthin
   schreibt `zusammenstellen.py` ohne `--ausgabe`, und so ruft `export` es auf. `realpath` löst auch
   ein Ziel auf, das es noch nicht gibt; `ausgabe/` muss also nicht vorhanden sein. Ist `ausgabe/`
   selbst ein Symlink, etwa auf ein anderes Laufwerk, gilt auch ein Ziel dort als gesperrt. Wie in
   Punkt 3 zählen Schreibweise und Unicode-Normalform nicht: `Ausgabe/` und `AUSGABE/` sind unter
   macOS derselbe Ordner und werden ebenso abgelehnt, ebenso ein Ziel in NFC unter einem
   Projektordner mit Umlaut in NFD und umgekehrt. Auf einem Dateisystem mit Unterscheidung (Linux)
   sperrt das auch einen eigenen Ordner `Ausgabe/` neben `ausgabe/` oder einen Ordner, der sich nur
   in der Normalform unterscheidet; diese Übersperre ist harmlos, denn dorthin schreibt specwright
   nichts. Jedes andere Ziel ergibt Exit 0. `zusammenstellen.py` schreibt aus Python, nicht über
   ein Werkzeug von Claude Code; der Hook berührt es nicht.

5. **Grenzen.**
   - Schreibzugriffe über `Bash` (`echo … > ausgabe/x.md`) und über andere Werkzeuge erfasst der
     Matcher nicht.
   - Ein eigenes Ziel über `--ausgabe` kennt der Hook vor dem Schreiben nicht; er sperrt nur
     `<projekt>/ausgabe/`.
   - Hooks wirken nur, wo specwright aktiviert ist — projektgebunden, siehe README, Abschnitt
     Installation.
   - Der Hook nach dem Schreiben prüft den einzelnen Baustein wie `gates.py alle`. Sicht und interne
     Begriffe prüft erst `zusammenstellen.py`, weil sie von der Zusammenstellung abhängen.

## Alternativen

- **Nur beim Export prüfen, ohne Hook nach dem Schreiben.** Verworfen: Ein Verstoß fiele erst beim
  Export auf, lange nach dem Schreiben des Bausteins, und dann für alle Bausteine auf einmal.
- **`intern` wie jede andere Sicht blockieren lassen.** Verworfen: Wer mitten in der Arbeit einen
  internen Stand braucht, müsste erst jeden offenen Punkt schließen. In einer Kundensicht landet
  ein Befund beim Kunden, in `intern` nicht; deshalb bleibt die Sperre dort.
- **Ein Schalter wie `--warnen` für alle Sichten.** Verworfen: Ein Schalter, der eine Kundenfassung
  trotz Befund schreibt, wird benutzt, wenn es eilt — genau dann, wenn ein Befund am meisten schadet.
- **Auch Sicht, Codezaun und Kommentarrest bei `intern` nur warnen.** Verworfen: Sie machen das
  Dokument selbst falsch; eine Warnung daneben repariert nichts.
- **Die Regel an eine Liste der Kundensichten binden** (`auftraggeber`, `endkunde`). Verworfen: Eine
  neue Sicht wäre bis zum Nachtragen ungeschützt. So ist nur die Ausnahme benannt.
- **Befundzeilen des Hooks auf stdout**, wie bei `gates.py`. Verworfen: Bei Exit 2 erreicht nur
  stderr Claude; eine Rückmeldung, die nicht ankommt, hält nichts.
- **Die Gates im Hook nachbauen oder `gates.py` als Unterprozess starten.** Verworfen: Die Regeln
  stehen einmal, in `gates.py`; der Hook ruft `gates.run` auf, wie `zusammenstellen.py` die
  Gate-Funktionen aufruft.
- **Den Inhalt schon vor dem Schreiben prüfen.** Verworfen: Bei `Edit` steht der neue Inhalt erst
  nach dem Schreiben fest. Nach dem Schreiben prüft der Hook die Datei, wie sie ist.
- **Verweis `"hooks": "./hooks/hooks.json"` in `plugin.json`.** Verworfen: Die Datei lädt von selbst;
  ältere Fassungen von Claude Code melden den Verweis als doppelt.

## Folgen

- Der Skill `export` gibt bei Exit 0 und Exit 1 die Zeilen von stderr unverändert wieder: Warnungen
  der Arbeitsfassung. Er entscheidet nicht, dass eine keine ist.
- `tests/test_zusammenstellen.py` prüft für `intern` Exit 0 mit den Gate-Befunden auf stderr — und
  dieselben Bausteine blockierend in jeder anderen Sicht.
- `tests/test_hooks.py` ruft beide Hooks als eigenen Prozess mit dem Hook-JSON auf stdin auf, in
  einem Projekt unter einem Temp-Ordner, und prüft `hooks/hooks.json`.
- Der Einseiter der Vorlage hat die Sicht `auftraggeber` und blockiert bei Gate-Befunden wie jede
  Kundenfassung ([0014](0014-einseiter.md)); die Zusammenstellung `vollstaendig` hat die Sicht
  `intern` und warnt ([0015](0015-einordnung-ai-act.md)).
