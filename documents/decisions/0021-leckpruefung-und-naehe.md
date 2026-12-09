# 0021 — Leckprüfung in zwei Teilen und Unabhängigkeitsprüfung, als Werkzeuge unter `werkzeug/`

Ein öffentliches Repository muss belegen können, dass sein Baum sauber ist: keine Schlüssel, keine
privaten Hosts und Pfade, keine Kunden-, Personen- oder Organisationsbezüge, keine Begriffe aus
nicht öffentlichen Unterlagen, und keine Texte, die einer nicht öffentlichen Unterlage zu nahe
kommen. Belegen heißt hier: ein Skript mit Exit-Code, das jedes Mal gleich läuft, nicht ein
Durchlesen.

## Entscheidung

1. **Zwei Teile, eine Liste.** Die Leckprüfung hat zwei Teile:
   - **Allgemeine Regeln im Baum** — `werkzeug/leckpruefung.py`. Schlüsselformen (GitHub-Token,
     Anthropic- und AWS-Schlüssel, private Schlüssel), Tailnet-Hosts (`*.ts.net`), Adressen aus
     dem CGNAT-Bereich `100.64/10`, absolute Heimatpfade unter `/home/` und `/Users/` außer dem
     erfundenen `/home/beispiel/`, der Ordner für Geheimnisse unter `~/.config/`, und E-Mail-Adressen
     außer `users.noreply.github.com` und erfundenen Domänen (`example`/`beispiel` vor der Endung,
     oder eine reservierte Endung wie `.test`). Geprüft werden Inhalt und Pfad jeder Datei aus
     `git ls-files`, mit `--verlauf <basis>` auch Nachricht, Autor- und Committer-Adresse der
     Commits seit `<basis>`. Die Regeln nennen nichts Privates; sie stehen deshalb im öffentlichen
     Baum und laufen überall, auch in der CI. Die Ausgabe nennt je Befund Datei, Zeile und Regel,
     nie den gefundenen Text.
   - **Kunden-, Personen- und Organisationsbegriffe und Begriffe aus nicht öffentlichen Unterlagen
     nur über das values-Gate** — `client_terms.py` aus dem values-Repo mit seiner privaten Liste.
     specwright führt **keine eigene Liste**, liest keine aus einer Umgebungsvariablen, kennt keine
     Option dafür und keinen CI-Schlüssel. Begriffe aus nicht öffentlichen Unterlagen gehören als
     eigener Block in die Ergänzungsdatei von values, nicht hierher. Eingebunden wird das Gate über
     `werkzeug/pruefen.sh` (der eine lokale Einstieg: allgemeine Regeln, dann
     `check-tree --public`) und über den pre-push-Hook aus `werkzeug/hook-einrichten.sh`
     (allgemeine Regeln, dann `pre-push --public`). Fehlt values oder seine Liste, endet beides mit
     Exit 3 und einer Meldung — nie still bestanden, nie ein Rückgriff auf eine eigene Liste.
     `.client-scope.json` erlaubt keinen Kunden (`"allow": []`); `allow_terms` nimmt nur
     belegte Fehltreffer mit `reason` auf.

2. **Die CI prüft nur die allgemeinen Regeln.** Der Job `leckpruefung` in
   `.github/workflows/tests.yml` ruft `python3 werkzeug/leckpruefung.py`, ohne Schlüssel. Die
   private Liste kennt die CI nicht und soll sie nie kennen: Eine zweite, von Hand gepflegte Liste
   wäre sofort eine veraltete. Soll die CI je Kundenbegriffe prüfen, muss ihre Liste per Skript aus
   der Liste von values entstehen — eine eigene Entscheidung.

3. **Vor dem Veröffentlichen:** `client_terms.py check-history --public` über den Commit, der
   öffentlich wird, und `werkzeug/naehe.py` gegen die lokale Referenz. Beides steht in `AGENTS.md`.

4. **Unabhängigkeitsprüfung** — `werkzeug/naehe.py --referenz <pfad>`. Die Referenz ist eine
   lokale, nicht öffentliche Kopie; gelesen werden `.md`, `.txt` und der Zellentext von `.xlsx`
   (Inline-Strings und Shared Strings), nur mit der Standardbibliothek. `referenz/` steht in
   `.gitignore`, damit eine in den Checkout kopierte Referenz nie in den Index kommt. Gemessen wird
   gegen jede Textdatei aus `git ls-files`:
   - **Gemeinsame Fünf-Wort-Folgen** (kleingeschrieben, `\w+`). Ausgenommen ist eine Folge, deren
     Wörter alle in einer Wendung aus `werkzeug/naehe-ausnahmen.txt` liegen oder kurze Bindewörter
     sind. Die Ausnahmedatei enthält nur Wendungen aus dem Gesetzestext der Verordnung (EU)
     2024/1689 — Fundstellen, Rollen, Begriffe —, nie Text aus einer Unterlage.
   - **Je Leitfrage** (Katalog aus `documents/konzept.md` über `scripts/leitfragen.py`) gegen jede
     fragenartige Stelle der Referenz — Zeile oder Tabellenzelle mit `?` am Ende, Excel-Zelle mit
     `?` am Ende oder in einer Spalte, deren Kopf „frage“ enthält: das Verhältnis aus
     `difflib.SequenceMatcher` und die Stammüberdeckung (gemeinsame Stämme aus fünf Buchstaben ohne
     Füllwörter, geteilt durch die kleinere Menge). Verglichen wird nur mit Stellen aus mindestens
     vier Wörtern, und die Stammüberdeckung zählt nur, wenn beide Seiten mindestens vier Stämme
     haben. Ohne diese Untergrenze ergibt ein einziger gemeinsamer Stamm gegen eine kurze Stelle
     schon 1,00 — die Messung wäre Zufall und jede Leitfrage ein Befund.
   - **Schwellen:** Exit 1 bei einer nicht ausgenommenen gemeinsamen Folge oder bei einer Leitfrage
     mit Verhältnis ≥ 0,60 oder Stammüberdeckung ≥ 0,60; sonst 0; Exit 2 bei fehlender Referenz.
   - **Kein Referenztext in der Ausgabe:** nur Kennungen, Werte und Fundstellen
     (`leitfrage <ID>: ratio <x> stamm <y> naechste <datei>:<zeile>`,
     `<datei>:<zeile>: folge: <datei>:<zeile>`). `naechste` ist die Stelle, die den Befund
     auslöst: die mit dem höchsten Verhältnis, oder — wenn nur die Stammüberdeckung die Schwelle
     erreicht — die mit der höchsten Überdeckung. `--zeige` gibt den Text lokal aus und wird
     verweigert (Exit 2), wenn `$CI` gesetzt ist, auch leer. `--ohne <datei>` nimmt eine Datei
     aus, damit eine Änderung ihre eigene Arbeit messen kann, während eine andere Datei noch
     aussteht.
   - **Nie in der CI** — dort gibt es keine Referenz und darf keine geben.

5. **`werkzeug/` statt `scripts/`.** Das Hard Gate „Eine Regel, deren Verletzung Schaden anrichtet,
   ist ein Skript in `scripts/`“ gilt den Regeln des Plugins zur Laufzeit: Was ein Skill blockieren
   muss, liegt in `scripts/` und reist mit dem Plugin. Leck- und Unabhängigkeitsprüfung sind
   Werkzeuge für die Pflege dieses Repos; sie sind Skripte mit Exit-Code, wie das Gate es verlangt,
   gehören aber nicht zum Verhalten des Plugins und sollen nicht mit ihm in einen Projektordner
   kommen.

## Alternativen

- **Eine eigene Sperrliste in specwright** (privat neben dem Checkout, in der CI als Schlüssel).
  Verworfen: zwei Listen für dieselben Begriffe, die auseinanderlaufen; die values-Liste entsteht
  aus der Stammdatenquelle und ist die einzige, die gepflegt wird.
- **Das values-Gate in der CI.** Verworfen: Die CI bräuchte die private Liste oder eine Kopie davon.
- **Der Hook von values (`install-pre-push`) allein.** Verworfen: Er prüft ohne `--public` und
  ohne die allgemeinen Regeln. `werkzeug/hook-einrichten.sh` schreibt deshalb einen Umschlag um
  beide, ersetzt einen Hook von values und lässt einen fremden Hook stehen (Exit 2).
- **Die Leitfragen nur am Wortlaut messen.** Verworfen: Eine umgestellte Frage mit denselben
  Begriffen fiele durch; die Stammüberdeckung fängt das, das Verhältnis die nahe Formulierung.
- **Die Prüfwerkzeuge unter `scripts/`.** Verworfen, siehe Punkt 5.

## Folgen

- `werkzeug/leckpruefung.py`, `werkzeug/pruefen.sh`, `werkzeug/hook-einrichten.sh`,
  `werkzeug/naehe.py` und `werkzeug/naehe-ausnahmen.txt` gehören zu dieser Entscheidung; beide
  Python-Skripte verweisen hierher.
- `tests/test_leckpruefung.py` prüft jede allgemeine Regel an einem Verstoß und an einem sauberen
  Text, `--verlauf`, den Abbruch von `pruefen.sh` ohne values und den Hook an einer
  values-Attrappe; `tests/test_naehe.py` prüft beide Messungen an einer erfundenen Referenz, die
  Ausnahmen, `--ohne`, `--zeige` in der CI und die fehlende Referenz. Alle Schlüssel, Pfade und
  Adressen, die die Leckprüfung finden würde, setzen die Tests erst zur Laufzeit zusammen.
- `.github/workflows/tests.yml` hat den Job `leckpruefung`; `AGENTS.md` nimmt
  `python3 werkzeug/leckpruefung.py` in `syntax_check` auf, nennt `werkzeug/` in der Architektur
  und beschreibt unter „Vor dem Push“ den lokalen Ablauf.
- `.client-scope.json` und der Eintrag `referenz/` in `.gitignore` gehören dazu.
- Die Prüfungen ändern nichts am Baum; Befunde beheben Umbenennungen und Neufassungen.
