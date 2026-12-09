# Entscheidungen

Hier steht jede Festlegung, die specwright trägt: was gilt, warum, und was dafür verworfen wurde.
Was das Plugin insgesamt tut, beschreibt [`../konzept.md`](../konzept.md); die Dokumente hier
begründen die einzelnen Verträge, auf die Skripte, Skills, Vorlage und Tests verweisen.

## Format

Jede Entscheidung ist eine Datei `NNNN-kurzname.md`, vierstellig nummeriert ab `0001`, ohne Lücke.
Aufbau:

```
# NNNN — Titel

Kontext: welches Problem, warum eine Festlegung nötig ist.

## Entscheidung

1. **Punkt.** Die Regel, so genau, dass Code und Test sie prüfen können.

## Alternativen

- **Verworfene Möglichkeit.** Verworfen: der Grund.

## Folgen

- Was daraus folgt: Dateien, Skripte, Tests, Grenzen.
```

Ist der Kontext länger, steht er unter `## Ausgangslage` vor `## Entscheidung`. Andere Abschnitte
gibt es nicht.

## Regeln

- **Geltender Stand.** Ein Dokument beschreibt die Entscheidung, wie sie jetzt gilt. Ändert sich
  eine Festlegung, wird ihr Dokument umgeschrieben — kein Nachtrag, kein Banner, keine Kette von
  Dokumenten, die einander ändern. Wächst eine Festlegung in eine andere hinein, werden beide zu einem
  Dokument zusammengeführt. Grundsatz und Gründe: [0022](0022-geltender-stand.md).
- **Keine Verlaufsspuren.** Kein Datum der Entstehung, keine Vorgangsnummer, keine Person, kein
  Verweis auf einen bestimmten Lauf oder ein bestimmtes Vorhaben. Eine Beobachtung, die eine
  Entscheidung begründet, steht allgemein da („Ein Export aus dem Modus Bestand trägt schnell
  Hunderte Markierungen“).
- **Begründung bleibt.** Kontext und verworfene Alternativen mit Grund sind der Zweck eines
  Dokuments; sie werden beim Umschreiben nicht gekürzt.
- **Verweise nur auf bestehende Dokumente.** Ein Dokument verweist auf ein anderes, wo es sachlich
  hilft („Tabellenlogik wie in [0005](0005-gates-tabellen-und-glossar.md)“), nie als
  Änderungsgeschichte. `tests/test_doku.py` prüft, dass jeder Verweis auf eine Entscheidung im
  Repository auf eine vorhandene Datei zeigt und die Nummern lückenlos sind.
- **Neue Entscheidung:** nächste freie Nummer, Format wie oben, Verweise aus Skripten, Skills,
  Vorlage und Konzept auf die neue Datei.
