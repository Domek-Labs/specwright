# 0021 — Leckprüfung als Werkzeug unter `werkzeug/`

Ein öffentliches Repository muss belegen können, dass sein Baum sauber ist: keine Schlüssel, keine
privaten Hosts und Pfade, keine fremden E-Mail-Adressen. Belegen heißt hier: ein Skript mit
Exit-Code, das jedes Mal gleich läuft, nicht ein Durchlesen.

## Entscheidung

1. **Allgemeine Regeln im Baum** — `werkzeug/leckpruefung.py`. Schlüsselformen (GitHub-Token,
   Anthropic- und AWS-Schlüssel, private Schlüssel), Tailnet-Hosts (`*.ts.net`), Adressen aus dem
   CGNAT-Bereich `100.64/10`, absolute Heimatpfade unter `/home/` und `/Users/` außer dem erfundenen
   `/home/beispiel/`, der Ordner für Geheimnisse unter `~/.config/`, und E-Mail-Adressen außer
   `users.noreply.github.com` und erfundenen Domänen (`example`/`beispiel` vor der Endung, oder eine
   reservierte Endung wie `.test`). Geprüft werden Inhalt und Pfad jeder Datei aus `git ls-files`,
   mit `--verlauf <basis>` auch Nachricht, Autor- und Committer-Adresse der Commits seit `<basis>`.
   Die Regeln nennen nichts Privates; sie stehen deshalb im öffentlichen Baum und laufen überall,
   auch in der CI. Die Ausgabe nennt je Befund Datei, Zeile und Regel, nie den gefundenen Text.
   Das Skript führt keine Liste von Namen oder Begriffen, liest keine aus einer Umgebungsvariablen
   und kennt keine Option dafür.

2. **Lokal ein Einstieg und ein Hook.** `werkzeug/pruefen.sh` ruft die Leckprüfung über den ganzen
   Baum und gibt ihren Exit-Code weiter: 0 sauber, 1 Befund, 2 Aufruffehler.
   `werkzeug/hook-einrichten.sh` schreibt einen pre-push-Hook, der dieselbe Prüfung ausführt und
   einen Push mit Befund abbricht. Einen Hook, den es selbst geschrieben hat (erkannt an einer
   Markierungszeile), ersetzt es; einen fremden Hook lässt es stehen und endet mit Exit 2 — dann ruft
   der bestehende Hook `werkzeug/pruefen.sh` auf. Beide Skripte rufen nur Programme aus diesem
   Repository und Standardwerkzeuge (`bash`, `git`, `python3`).

3. **Die CI prüft dieselben Regeln.** Der Job `leckpruefung` in `.github/workflows/tests.yml` ruft
   `python3 werkzeug/leckpruefung.py`, ohne Geheimnis.

4. **Vor dem Veröffentlichen** läuft zusätzlich `python3 werkzeug/leckpruefung.py --verlauf <basis>`
   über die Commits, die öffentlich werden. Das steht in `AGENTS.md`.

5. **`werkzeug/` statt `scripts/`.** Das Hard Gate „Eine Regel, deren Verletzung Schaden anrichtet,
   ist ein Skript in `scripts/`“ gilt den Regeln des Plugins zur Laufzeit: Was ein Skill blockieren
   muss, liegt in `scripts/` und reist mit dem Plugin. Die Leckprüfung ist ein Werkzeug für die
   Pflege dieses Repos; sie ist ein Skript mit Exit-Code, wie das Gate es verlangt, gehört aber nicht
   zum Verhalten des Plugins und soll nicht mit ihm in einen Projektordner kommen.

## Alternativen

- **Eine Liste von Namen und Begriffen im Repository.** Verworfen: Eine solche Liste nennt genau das,
  was sie fernhalten soll, und ein öffentliches Repository kann sie nicht tragen. Die allgemeinen
  Regeln kommen ohne sie aus.
- **Eine Prüfung, die ein Programm außerhalb dieses Repositorys aufruft.** Verworfen: Wer das
  Repository auscheckt, hätte es nicht, und jeder Push schlüge fehl.
- **Nur die CI prüfen lassen.** Verworfen: Ein Befund fiele erst nach dem Push auf, wenn der Commit
  schon öffentlich ist.
- **Die Prüfwerkzeuge unter `scripts/`.** Verworfen, siehe Punkt 5.

## Folgen

- `werkzeug/leckpruefung.py`, `werkzeug/pruefen.sh` und `werkzeug/hook-einrichten.sh` gehören zu
  dieser Entscheidung und verweisen hierher.
- `tests/test_leckpruefung.py` prüft jede allgemeine Regel an einem Verstoß und an einem sauberen
  Text, `--verlauf`, `pruefen.sh` mit 0 auf sauberem und 1 auf einem Baum mit eingepflanztem Befund,
  den Hook, der einen Push mit Befund blockiert und einen sauberen durchlässt, und den fremden Hook,
  der stehen bleibt (Exit 2). Alle Schlüssel, Pfade und Adressen, die die Leckprüfung finden würde,
  setzen die Tests erst zur Laufzeit zusammen.
- `.github/workflows/tests.yml` hat den Job `leckpruefung`; `AGENTS.md` nimmt
  `python3 werkzeug/leckpruefung.py` in `syntax_check` auf, nennt `werkzeug/` in der Architektur
  und beschreibt unter „Vor dem Push“ den lokalen Ablauf.
- Die Prüfung ändert nichts am Baum; Befunde beheben Umbenennungen und Neufassungen.
