# specwright

Ein Plugin für Claude Code, das ein Vorhaben — besonders ein KI-Vorhaben — vom ersten Gespräch bis
zur übergabefähigen Spezifikation führt.

## Was es ist

specwright stellt in einem Projektordner fünf Befehle bereit: `/specwright:create`,
`/specwright:check`, `/specwright:export`, `/specwright:review` und `/specwright:classify`.

- **Leitfragen führen das Gespräch.** 41 Fragen in vier Blöcken — Konstellation, Warum, Gestaltung,
  Umsetzung —, jede mit dem Kapitel, in das ihre Antwort gehört.
- **Bausteine statt Dokumente.** Jeder Teil von Anforderungs- und Systemspezifikation (PRD und SDD)
  ist eine eigene Markdown-Datei im Repository des Vorhabens, 30 davon. Ein Dokument für Endkunde,
  Auftraggeber oder die eigene Arbeit ist eine Zusammenstellung dieser Bausteine, keine zweite
  Fassung, die auseinanderläuft.
- **Regeln im Code statt im Prompt.** Was sich an einem Text prüfen lässt, prüfen Skripte mit
  Exit-Code und Test. Ein Befund blockiert, er wird nicht nur angemerkt.

## Warum

Teuer wird eine Spezifikation meist durch Lücken, die zu spät bemerkt werden. specwright fängt die
häufigsten davon ab:

- **Das Eingangsdokument ist nicht, was es heißt.** Ein „Pflichtenheft“ ohne Mengen und
  Abnahmekriterien ist ein Zielbild. Die Leitfrage K2 ordnet es ein, bevor darauf gebaut wird.
- **Unklar, wer Kunde ist.** Endkunde, Auftraggeber und Betreiber der Systeme sind oft drei
  verschiedene Stellen. specwright klärt das zuerst und leitet daraus ab, welche Fassung an wen
  geht.
- **Zahlen ohne Herleitung.** Jede Zahl trägt `[gemessen]`, `[Annahme]` oder `[offen]` — sonst
  blockiert das Gate.
- **Interna im Kundendokument.** Sichtbarkeit je Baustein und eine Liste interner Begriffe; eine
  Kundenfassung, die etwas davon enthält, wird nicht geschrieben.
- **Kennzahlen, die niemand messen kann.** Jede Kennzahl braucht einen Messweg.
- **KI-Schritte ohne Fallback und ohne Bias-Prüfung.** Je Arbeitsschritt mit Modell ein Ersatzmodell
  oder ausdrücklich „anhalten statt umschalten“, dazu Prüffälle für Haupt- und Ersatzmodell oder eine
  begründete Ausnahme.
- **Termine, deren Quelle niemand kennt.** Jedes Datum ist ein Tag oder ausdrücklich offen, mit
  Quelle — Vertrag, Gesetz, Ereignis oder Wunsch —; jede Zulieferung hat ein „bis wann“.
- **Werte, die nur im Prompt stehen.** Jede Anforderung, die aus einem Wert folgt, nennt Bedrohung,
  Gegenmaßnahme, Kennzahl und wodurch sie gehalten wird. Eine Regel, deren Verletzung Schaden
  anrichtet, darf nicht nur der Prompt halten.
- **Dieselbe Aussage an zwei Stellen, die sich widersprechen.** `check` sucht nach fester Liste nach
  Widersprüchen und überholten Festlegungen.
- **EU AI Act zu spät bedacht.** `classify` gibt früh eine erste, vorläufige Einordnung — mit
  Rechtsstand, damit klar ist, worauf sie sich stützt.

Das Team bekommt damit eine Spezifikation, deren Lücken sichtbar sind, statt einer, die vollständig
aussieht. Der ganze Katalog steht in [`documents/konzept.md`](documents/konzept.md), Abschnitt 6.

## Installation

Projektgebunden, nicht global: specwright wird nur im Ordner eines Vorhabens eingeschaltet. Das
Repository ist zugleich ein Marktplatz mit genau einem Plugin; der Aufruf lautet deshalb
`specwright@specwright`. Beide Wege schreiben die Aktivierung in `.claude/settings.json` des
Projektordners. Voraussetzung ist `python3`; weitere Pakete braucht es nicht. Die Hooks des Plugins
(`hooks/hooks.json`) laden von selbst mit
([0010](documents/decisions/0010-hooks-und-intern.md)).

### Weg A: über die Projektdatei

`.claude/settings.json` im Projektordner anlegen oder um diese zwei Schlüssel ergänzen:

```json
{
  "extraKnownMarketplaces": {
    "specwright": {
      "source": {
        "source": "github",
        "repo": "Domek-Labs/specwright"
      }
    }
  },
  "enabledPlugins": {
    "specwright@specwright": true
  }
}
```

Mit einem lokalen Klon als Quelle steht statt `github` der Ordner des Klons (hier ein erfundener
Beispielpfad):

```json
{
  "extraKnownMarketplaces": {
    "specwright": {
      "source": {
        "source": "directory",
        "path": "/home/beispiel/specwright"
      }
    }
  },
  "enabledPlugins": {
    "specwright@specwright": true
  }
}
```

Ist dem Projektordner noch nie vertraut worden, fragt Claude Code beim nächsten Start danach; erst
mit „Yes, I trust this folder“ lädt das Plugin. `claude -p` überspringt diese Frage und lädt das
Plugin in einem solchen Ordner nicht — dann einmal interaktiv starten oder Weg B nehmen.

### Weg B: über die CLI

Im Projektordner:

```
claude plugin marketplace add Domek-Labs/specwright --scope project
claude plugin install specwright@specwright --scope project
```

Für einen lokalen Klon steht statt `Domek-Labs/specwright` dessen Pfad. Ohne `--scope project`
landet beides in den Einstellungen des Nutzers, also global — das ist hier nicht gewollt.

### Danach

Claude Code im Projektordner neu starten. Die Befehle heißen `/specwright:create`,
`/specwright:check`, `/specwright:export`, `/specwright:review` und `/specwright:classify`. Entfernen
geht mit `claude plugin uninstall specwright@specwright --scope project` und
`claude plugin marketplace remove specwright --scope project`.

**Plugin-Cache:** Claude Code liest das Plugin beim Start einer Sitzung; eine laufende Sitzung sieht
nach einem Update die alte Fassung. Beim lokalen Klon genügen `git pull` und ein Neustart. Bei der
GitHub-Quelle holt `claude plugin marketplace update specwright` den neuen Stand, übernommen wird er
mit `claude plugin uninstall specwright@specwright --scope project` und danach
`claude plugin install specwright@specwright --scope project`. `claude plugin update` hilft nur,
wenn `version` in `.claude-plugin/plugin.json` erhöht wurde; sonst meldet es „already at the latest
version“ und behält die alte Fassung.

## Erster Durchlauf

Ein erfundenes Beispiel: Der Wasserverband Beispieltal bekommt Zählerstände per E-Mail; ein
Sprachmodell soll Haushalt, Zähler und Stand vorschlagen, die Sachbearbeitung bestätigt. Gebaut wird
im Auftrag der Beispiel Systemhaus GmbH als Generalunternehmer; die Systeme BeispielZähler und
Beispielpost betreibt das Rechenzentrum Beispielhof. Das vollständig befüllte Vorhaben liegt unter
[`tests/beispiel/`](tests/beispiel/).

1. **`/specwright:create`** fragt zuerst: neues Vorhaben, bestehendes System oder aus
   Eingangsdokumenten vorbefüllen. Bei einem neuen Vorhaben kopiert es die leere Vorlage nach
   `documents/` — überschrieben wird nie etwas.
2. **Block K** klärt die Konstellation: Endkunde Wasserverband Beispieltal, Auftraggeber Beispiel
   Systemhaus GmbH, Betreiber Rechenzentrum Beispielhof, gearbeitet wird als Subunternehmer. Das
   landet als `konstellation: subunternehmer` in `documents/vorhaben.yaml`.
3. **Baustein für Baustein:** Zu jedem Baustein steht ein Vorschlag vollständig im Chat; erst nach
   „Passt so“ wird er geschrieben, und sofort laufen die Gates. Fehlt etwa in
   `14-betrieb-uebergabe` die Markierung an den laufenden Kosten, kommt
   ```
   documents/bausteine/14-betrieb-uebergabe.md:24: zahl: Laufend rund 200 EUR im Monat und 4 Stunden eigene Zeit, …
   ```
   und der Baustein bleibt offen, bis beide Zahlen `[Annahme]` tragen.
4. **`/specwright:check`** gibt zuerst die Gate-Befunde über alle Bausteine wieder und danach eine
   Tabelle eigener Funde — Widersprüche, überholte Festlegungen, Messwege, die sich nicht erheben
   lassen — mit Fundstelle je Seite. Er ändert nichts; Korrekturen laufen über `create`.
5. **`/specwright:export`** fragt „Für wen?“ und schlägt aus der Konstellation `auftraggeber` und
   `intern` vor, mit dem Hinweis, dass eine Endkunden-Fassung nur entsteht, wenn der
   Generalunternehmer sie weitergeben will. Nach Sicht- und Leckprüfung entstehen
   `ausgabe/auftraggeber-<datum>.md`, dieselbe Fassung als druckfertiges HTML und, wenn Chromium
   oder Chrome installiert ist, als PDF — mit Management Summary, Inhaltsverzeichnis und einer
   Lesehilfe zu den Markierungen.

Für ein System, das es schon gibt, legt **`/specwright:review`** die Leitfragen neben Code und Doku
und zeigt je Frage, ob sie beantwortet ist, mit Fundstelle
([0013](documents/decisions/0013-review-gegen-leitfragen.md)). **`/specwright:classify`** führt in
sechs festen Schritten zu einer ersten Einordnung nach EU AI Act; die Klasse leitet ein Skript ab,
nicht das Modell ([0015](documents/decisions/0015-einordnung-ai-act.md)).

## Aufbau

```
.claude-plugin/   Plugin-Manifest und Marktplatz
skills/           die fünf Skills: create, check, export, review, classify
scripts/          Gates, Zusammenstellen, HTML/PDF, Bestand, Einordnung, Schätzung — Python ohne Fremdpakete
hooks/            prüft Bausteine beim Schreiben, sperrt Schreiben nach ausgabe/
vorlage/          die 30 leeren Bausteine, Glossar, Zusammenstellungen, Rechtsstand EU AI Act
tests/            Selbsttests und erfundene Beispielvorhaben
werkzeug/         Prüfwerkzeuge für dieses Repository
documents/        Konzept und Entscheidungen
```

Was das Plugin tut und warum, beschreibt [`documents/konzept.md`](documents/konzept.md): Leitfragen,
Bausteine, Zusammenstellungen, Fallenkatalog und die Gates. Jede einzelne Festlegung — Aufruf und
Exit-Codes der Skripte, Ausnahmen der Gates, Format der Ausgabe — steht mit Begründung und
verworfenen Alternativen unter [`documents/decisions/`](documents/decisions/README.md), etwa das
Zusammenstellen in [0009](documents/decisions/0009-zusammenstellen.md) und das Lesen eines
bestehenden Systems in [0012](documents/decisions/0012-bestand-und-eingangsdokumente.md).

## Grenzen

- **Keine Rechtsberatung.** `classify` gibt eine erste, vorläufige Einschätzung nach EU AI Act mit
  ausgewiesenem Rechtsstand, kein rechtliches Gutachten. Wo es auf die Einordnung ankommt, gehört sie
  in fachkundige Hände.
- **Kein Audit, keine Zertifizierung.** specwright spezifiziert; es bewertet nicht, vergibt keine
  Note und sagt nicht, ein System sei konform.
- **Die Gates prüfen die Form, nicht die Wahrheit.** Ob eine Zahl stimmt, eine Gegenmaßnahme wirkt
  oder ein Termin hält, prüft kein Skript — nur, dass die Angabe vollständig und gekennzeichnet ist.
- **Ergebnis ist ein Entwurf.** Jeder Baustein wird erst nach Bestätigung durch einen Menschen
  geschrieben; was hinausgeht, verantwortet er.
- **Nur Deutsch.** Leitfragen, Vorlage, Skills und Ausgabe sind deutsch.

## Unterstützung

specwright wird von einer Person offen gepflegt. Fragen, Fehlermeldungen und Vorschläge bitte über
[Discussions](https://github.com/Domek-Labs/specwright/discussions); daraus entstehen bei Bedarf
Issues. Eine Antwortzeit wird nicht zugesagt, einen Supportvertrag gibt es nicht. Wer Unterstützung
beim Einsatz im eigenen Unternehmen sucht, findet den Kontakt über das
[GitHub-Profil](https://github.com/scheinecker-dev).

## Mitwirken

Pull Requests von außen nehme ich derzeit nicht an; Ideen und Fehlerberichte sind in Discussions
willkommen. Wer specwright für sich anpassen will, darf es unter der Lizenz forken. Maßstab für
Änderungen ist [`AGENTS.md`](AGENTS.md): Konventionen, Prüfbefehle und harte Grenzen —
etwa nur erfundene, als Beispiel gekennzeichnete Daten in Vorlagen und Tests. Vor jedem Commit:

```
python3 -m unittest discover -s tests -q
python3 werkzeug/leckpruefung.py
```

Die Selbsttests brauchen nur die Standardbibliothek. `leckpruefung.py` prüft mit allgemeinen Regeln
auf Schlüssel, interne Rechneradressen, Heimatpfade und E-Mail-Adressen; dieselbe Prüfung läuft in
CI, ohne Geheimnis. `werkzeug/hook-einrichten.sh` richtet einmal je Checkout einen pre-push-Hook
ein, der sie vor jedem Push ausführt; von Hand tut es `werkzeug/pruefen.sh`.

## Lizenz

Apache License 2.0 — siehe [`LICENSE`](LICENSE). Hinweise zu Quellen und Drittkomponenten stehen
in [`NOTICE`](NOTICE).
