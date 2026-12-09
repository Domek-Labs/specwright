# 0022 — Entscheidungen beschreiben den geltenden Stand

Entscheidungsdokumente werden von Skripten, Skills, Vorlage und Tests als Vertrag zitiert: Wer eine
Regel ändern oder verstehen will, liest das Dokument, auf das der Code verweist. Das trägt nur,
wenn dort steht, was gilt. Ein Dokument, das eine frühere Fassung beschreibt und erst über
Nachträge in anderen Dokumenten zum heutigen Stand kommt, zwingt jeden Leser, eine Kette
nachzuverfolgen — und eine vergessene Stelle in der Kette widerspricht dem Code, ohne dass es
auffällt.

Dazu kommt: Das Repository ist öffentlich. Wann etwas entschieden wurde, in welchem Vorgang und von
wem, ist für den Leser kein Grund, sondern Rauschen — und es kann Dinge preisgeben, die nicht
öffentlich sind.

## Entscheidung

1. **Jedes Dokument unter `documents/decisions/` beschreibt eine Entscheidung, wie sie jetzt
   gilt:** Kontext, Entscheidung, verworfene Alternativen mit Grund, Folgen. Format und Regeln
   stehen in [`README.md`](README.md).

2. **Ändert sich eine Festlegung, wird ihr Dokument umgeschrieben.** Es gibt keine Nachträge,
   keine Banner am Anfang und keine Verweise, die eine Änderung an einem anderen Dokument
   festhalten. Greift eine neue Festlegung in eine bestehende ein, wird sie in deren Dokument
   eingearbeitet oder beide werden zu einem zusammengeführt; kein Dokument verweist auf eines, das
   es nicht mehr gibt.

3. **Keine Verlaufsspuren.** Kein Datum der Entstehung, keine Vorgangsnummer, keine Person, kein
   Bezug auf einen bestimmten Lauf, ein bestimmtes Vorhaben oder einen Kunden. Eine Beobachtung,
   die eine Entscheidung begründet, wird allgemein formuliert. Daten, die zum Produkt gehören —
   der Rechtsstand in `vorlage/recht/ai-act.yaml`, erfundene Termine in Beispielen —, sind keine
   Verlaufsspuren.

4. **Begründung und Alternativen bleiben vollständig.** Sie sind der Grund, warum es diese
   Dokumente gibt. Beim Zusammenführen werden die verworfenen Alternativen aller beteiligten
   Dokumente übernommen; Dubletten werden zusammengefasst.

5. **Lückenlose Nummern.** Dokumente sind ab `0001` ohne Lücke nummeriert. Wird beim Zusammenführen
   eine Nummer frei, werden die folgenden Dokumente neu nummeriert und alle Verweise im Repository
   nachgezogen. Wie eine Entscheidung entstanden ist, hält die Versionsgeschichte fest, nicht das
   Dokument.

## Alternativen

- **Nachträge und Änderungsketten zwischen Dokumenten.** Verworfen: Der
  geltende Stand ergibt sich erst aus mehreren Dokumenten, und je länger die Kette, desto eher
  widerspricht ein Glied dem Code. Für die Geschichte gibt es die Versionsgeschichte.
- **Abgelöste Dokumente stehen lassen und als abgelöst kennzeichnen.** Verworfen: Ein Leser, der
  über einen alten Verweis kommt, liest zuerst eine Regel, die nicht gilt. Die verworfene
  Möglichkeit gehört als Alternative mit Grund in das geltende Dokument.
- **Nummern behalten und Lücken zulassen.** Verworfen: Eine Lücke wirft die Frage auf, was dort
  stand, und lädt dazu ein, die Geschichte doch im Dokument zu suchen. Neu nummerieren kostet nur
  das Nachziehen der Verweise, und das prüft ein Test.
- **Datum und Anlass im Kopf jedes Dokuments.** Verworfen: Für die Regel ohne Belang, und im
  öffentlichen Repository eine Quelle für Angaben, die nicht öffentlich sein sollen.

## Folgen

- `documents/decisions/README.md` beschreibt Format und Regeln; `AGENTS.md` verweist darauf und
  führt „Keine Verlaufsspuren in Doku und Entscheidungen“ als Hard Gate.
- `tests/test_doku.py` prüft, dass jeder Markdown-Verweis auf `documents/decisions/*.md` im
  Repository auf eine vorhandene Datei zeigt, dass die Dokumente ab `0001` lückenlos nummeriert
  sind und dass `README.md` daneben liegt.
- `werkzeug/pruefen.sh` (allgemeine Regeln und das Kundenbegriffe-Gate aus values, siehe
  [0021](0021-leckpruefung-und-naehe.md)) läuft vor jedem Push auch über diese Dokumente.
