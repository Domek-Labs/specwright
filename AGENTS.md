---
# AGENTS.md — Standards für /create-issue und /work-issue in specwright.

work-issue:
  branch_pattern: "feature/<scope>-<issue>"
  default_branch: dev
  pr_base: dev
  commit_format: "conventional"
  # Bezeichner im Code sind deutsch (Entscheidung 0020) — die Sprachprüfung des Loops entfällt.
  code_language: none
  # Gates und Zusammenstellung sind Python ohne Fremdpakete — das Plugin muss in jedem
  # Projektordner laufen, ohne dass dort etwas installiert wird.
  # Dazu die allgemeine Leckprüfung (0021) — Kunden- und fremde Begriffe prüft lokal das values-Gate.
  syntax_check: "git ls-files '*.py' | xargs -r -n1 python3 -m py_compile && git ls-files '*.sh' | xargs -r -n1 bash -n && python3 werkzeug/leckpruefung.py"
  smoke_test:
    gates: "python3 -m unittest discover -s tests -q"
    default: ""
    parallel_safe: true
    scopes:
      gates: ["scripts/**", "tests/**", "vorlage/**"]
  deploy_command: ""
  linter: "git ls-files '*.sh' | xargs -r shellcheck -S error"
  docs_command: ""
  commit_identity:
    name: "Dominik Scheinecker"
    email: "269312923+domek-at@users.noreply.github.com"
  test_globs:
    - "tests/**"
  unit_test:
    command: "python3 -m unittest discover -s tests -q"
    paths:
      - "tests/**"
  # Preset `balanced` (stagecrew model-presets.md) — gesetzt per /init-agents --models --preset balanced.
  models:
    validator:   sonnet
    implementer: opus
    tester:      sonnet
    visual:      sonnet
    critic:      opus
    closer:      sonnet
  effort:
    validator:   medium
    implementer: xhigh
    tester:      medium
    visual:      medium
    critic:      high
    closer:      low

  hard_gates:
    - "No direct edit on dev or main"
    - "No new secrets in repo"
    - "Keine echten Kunden- oder Personendaten in Vorlagen, Beispielen oder Tests — nur erfundene, als Beispiel gekennzeichnete Daten"
    - "Eine Regel, deren Verletzung Schaden anrichtet, ist ein Skript in scripts/ — keine Anweisung im Skill-Text"
    - "Kein fremder Fragenkatalog und kein fremdes Kurs- oder Schulungsmaterial, weder wörtlich noch eng umschrieben — Leitfragen sind eigene Formulierungen; `werkzeug/naehe.py` vor jeder Veröffentlichung"
    - "Änderung an einer getroffenen Entscheidung erfordert einen Eintrag unter documents/decisions/"
    - "Keine Verlaufsspuren in Doku und Entscheidungen — kein Datum der Entstehung, keine Vorgangsnummer, keine Person, kein Verweis auf einen bestimmten Lauf; `werkzeug/pruefen.sh` (allgemeine Regeln + Kundenbegriffe-Gate aus values) ist grün"
    - "no_unconfigured_coauthors"

  default_oos:
    - "Excel- oder Word-Ausgabe"
    - "Globale Installation — das Plugin wird projektgebunden aktiviert"
    - "Versand an Kunden — das Plugin erzeugt Dokumente, es verschickt nichts"
    - "Rechtsberatung als Funktion — rechtliche Hinweise bleiben Orientierung mit Rechtsstand"

  ac_templates:
    - "Python-Code besteht py_compile; die Selbsttests unter tests/ laufen grün"
    - "Jedes neue oder geänderte Gate hat mindestens einen Test, der einen echten Verstoß blockiert, und einen, der einen sauberen Text durchlässt"
    - "README.md und documents/konzept.md sind nachgezogen, wenn sich Verhalten ändert"
    - "No new secrets in repo (Secret-Check passed)"

loop_types:
  enabled: [code, research]
  default: code

plan-issues:
  areas: ["vorlage", "skills", "gates", "zusammenstellung", "doku"]
  goals: ["erster-durchlauf", "kundenausgabe", "veroeffentlichung"]
  goal_default: "erster-durchlauf"

strategy:
  design_docs:
    prd: "documents/konzept.md"
    sdd: ""
  gates:
    architecture_adr: true
    component_reuse:  false
    test_evidence:    true
    documentation:    true
---

# Agent Instructions für specwright

Ein Claude-Code-Plugin, das ein Vorhaben vom ersten Gespräch bis zur übergabefähigen
Spezifikation führt. Was es tun soll und warum, steht in
[`documents/konzept.md`](documents/konzept.md). Diese Datei regelt, wie im Repository gearbeitet
wird.

## Purpose and Non-Goals

**Zweck:** Leitfragen in vier Blöcken (Konstellation, Warum, Gestaltung, Umsetzung) führen zu Bausteinen —
je ein Dokument je Teil von PRD und SDD. Ergebnisse für Endkunde, Auftraggeber oder intern werden
daraus zusammengestellt. Typische Fallen bei der Spezifikation von KI-Vorhaben fängt das Plugin per
Skript ab.

**Nicht-Ziele:** kein Lernmaterial, keine Lernmodi, kein Quiz. Keine Excel-Ausgabe. Kein Versand.
Keine Bewertung im Sinne eines Audits — das Plugin spezifiziert, es zertifiziert nicht. Für den
Blick auf ein bestehendes System (`review`, die Leitfragen neben dem Code) zieht
[0013](documents/decisions/0013-review-gegen-leitfragen.md) die Grenze: je Leitfrage ein Ergebnis
mit Fundstelle, keine Note, kein Erfüllungsgrad, keine Aussage „konform“.

## Architecture (short)

```
.claude-plugin/plugin.json   Plugin-Manifest
hooks/hooks.json             Hooks: Gates nach dem Schreiben eines Bausteins, keine Fassung von Hand
                             in ausgabe/ (0010)
skills/
  create/                    Leitfragen, Baustein für Baustein, Vorschlag → Bestätigung
  check/                     Widersprüche und Gate-Verstöße über alle Bausteine
  export/                    "Für wen?" → Zusammenstellung → Ausgabe
  review/                    Leitfragen neben ein bestehendes System legen, ändert nichts
  classify/                  erste Einordnung nach EU AI Act, Klasse von scripts/einordnung.py (0015)
scripts/                     die Gates, das Zusammenstellen, die Einordnung, die Schätzung
                             (schaetzung.py, 0019) und die Leser für Bestand und Leitfragen —
                             Python, ohne Fremdpakete
vorlage/                     leere Bausteine mit Leitfragen, Glossar, Standard-Zusammenstellungen,
                             Rechtsstand für die Einordnung (recht/, bleibt im Plugin)
tests/                       Selbsttests der Gates
documents/                   Konzept und Entscheidungen
werkzeug/                    Pflege des Repos, nicht Teil des Plugins (0021): Leckprüfung,
                             Einstieg ins values-Gate, pre-push-Hook, Unabhängigkeitsprüfung
```

### Leading Decision

**Skills führen das Gespräch, Skripte halten die Regeln.** Alles, was blockieren muss — unmarkierte
Zahlen, Verlaufsspuren, interne Bausteine in Kundenfassungen, Glossarverstöße, Kennzahlen ohne
Messweg, KI-Schritte ohne Fallback —, ist ein Skript mit Exit-Code. Ein Skill darf ein Gate aufrufen
und sein Ergebnis erklären, aber nie selbst entscheiden, dass ein Verstoß keiner ist.

Daraus folgt: Bausteine als eigene Dateien mit Kopf (Entscheidung
[0001](documents/decisions/0001-bausteine-statt-sichten.md)), weil sich nur so je Datei prüfen lässt,
für wen sie bestimmt ist.

### Entscheidungen

Festlegungen mit Begründung und verworfenen Alternativen stehen unter `documents/decisions/`, im
Format aus [`documents/decisions/README.md`](documents/decisions/README.md). Jede Entscheidung
beschreibt den geltenden Stand (Entscheidung
[0022](documents/decisions/0022-geltender-stand.md)): Ändert sich eine Festlegung, wird ihr
Dokument umgeschrieben — kein Nachtrag, keine Kette, kein Datum, keine Vorgangsnummer, keine Person.

## Code Style

- **Python 3, nur Standardbibliothek.** Kein `pip install` — das Plugin läuft in jedem Projektordner.
- Skripte geben auf stdout maschinenlesbar aus (eine Zeile je Befund: `datei:zeile: regel: text`)
  und melden über den Exit-Code: 0 sauber, 1 Verstoß, 2 Aufruffehler.
- **Sprache:** Skills, Vorlagen, Doku, Kommentare, Docstrings und Commit-Nachrichten auf Deutsch.
  Bezeichner im Code dürfen deutsch sein und folgen den Fachbegriffen des Plugins (Baustein, Sicht,
  Zusammenstellung, Leitfrage …); innerhalb einer Datei einheitlich. Standardbibliothek und
  Python-Schlüsselwörter bleiben englisch (Entscheidung 0020).
- Leitfragen sind eigene Formulierungen — siehe Hard Gate zu fremdem Fragen- und Schulungsmaterial.

## Test Conventions

`unittest` aus der Standardbibliothek, Tests unter `tests/`. **Jedes Gate hat zwei Arten von Fällen:**
einen echten Verstoß, der blockiert werden muss, und einen sauberen Text, der durchgehen muss. Ein Gate,
das nur am Gutfall getestet ist, ist ungetestet. Testdaten sind erfunden und als Beispiel erkennbar.

## Known Gotchas

- **Plugin-Cache:** Nach einer Änderung an Skills sieht eine laufende Claude-Sitzung die alte Fassung,
  bis sie neu gestartet wird.
- **Projektgebundene Installation:** Das Plugin wird über `.claude/settings.json` im Projektordner
  aktiviert, nicht über die globalen Einstellungen.
- **Leckprüfung in zwei Teilen (0021):** `werkzeug/leckpruefung.py` prüft allgemeine Regeln
  (Schlüssel, Tailnet-Hosts und -Adressen, Heimatpfade, E-Mail-Adressen) und läuft überall, auch in
  der CI. Kunden-, Personen- und Organisationsbegriffe sowie Begriffe aus fremden Unterlagen prüft
  **nur** das values-Gate (`client_terms.py` aus einem lokalen Checkout von values, Standard
  `~/Projects/values`, Pfad über `VALUES_DIR`) mit seiner privaten Liste (`~/.config/values/client_terms.json`). specwright hat
  keine eigene Liste und keinen CI-Schlüssel dafür; solche Begriffe kommen in die Ergänzungsdatei
  von values. Ohne values-Checkout oder Liste schlagen `werkzeug/pruefen.sh` und der Hook fehl (Exit 3).

## Vor dem Push

- Einmal je Checkout: `werkzeug/hook-einrichten.sh` — der pre-push-Hook ruft die allgemeinen
  Regeln und `client_terms.py pre-push --public`. Ein fremder Hook bleibt stehen; dann
  `werkzeug/pruefen.sh` aus ihm aufrufen.
- Von Hand jederzeit: `werkzeug/pruefen.sh` (allgemeine Regeln, dann `check-tree --public`).

**Vor dem Veröffentlichen** (lokal, nie in der CI):

- `python3 <values>/scripts/client_terms.py check-history --public --repo .` über den Commit, der
  öffentlich wird.
- `python3 werkzeug/leckpruefung.py --verlauf <basis>` für Nachrichten und Adressen der Commits.
- `python3 werkzeug/naehe.py --referenz <lokale Kopie>` — misst die Nähe zur nicht öffentlichen
  Referenz; die Kopie liegt außerhalb des Repos oder unter `referenz/` (ignoriert). Ins Protokoll
  oder den PR gehören nur Befehl, Exit-Code und Anzahl, nie Text der Referenz; `--zeige` nur am
  eigenen Rechner.
