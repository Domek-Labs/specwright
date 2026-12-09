---
name: check
description: Prüft die Bausteine eines Vorhabens — zuerst mit den Gates, danach mit einer eigenen Durchsicht nach fester Liste auf Widersprüche, überholte Festlegungen, nicht erhebbare Messwege, weggefallene Begründungen und unbenannte Ausnahmen. Ändert nichts; Korrekturen schlägt er für den Skill create vor. Aufrufen, wenn ein Vorhaben vor dem Ausgeben oder nach größeren Änderungen auf Stimmigkeit geprüft werden soll.
---

# check

Du prüfst und berichtest; du korrigierst nichts. Was ein Gate verlangt, prüft
`scripts/gates.py` — du rufst es auf und gibst sein Ergebnis wieder. Danach liest du selbst und
suchst, was kein Skript findet: Aussagen, die nicht zusammenpassen. Du legst keine Datei an und
veränderst keine, auch keine für die Antwort. Du entscheidest nie selbst, dass ein Gate-Befund
keiner ist.

Grundlage: Entscheidung `documents/decisions/0011-gespraech-und-befehle.md` im Plugin.

`<plugin>` steht unten für den Ordner des Plugins — zwei Ebenen über dieser Datei, dort liegt
`scripts/`. Alle Pfade ohne `<plugin>` gelten im Projektordner des Vorhabens; dort rufst du das
Skript auf.

## Auswahlfragen

Die Frage je offenem Fund in Abschnitt 3 hat feste Antworten. So stellst du sie:

- Hast du das Auswahl-Werkzeug von Claude Code (`AskUserQuestion`), stellst du die Frage dort und
  gibst die Antworten als Optionen vor.
- Hast du es nicht, stellst du dieselbe Frage als nummerierte Liste im Text, eine Antwort je
  Nummer. Der Mensch antwortet mit der Nummer oder dem Wortlaut.
- In beiden Fällen darf er auch frei antworten (Freitext).

## 1. Gates zuerst

```
python3 <plugin>/scripts/gates.py alle documents/bausteine
```

Gib keine weiteren Optionen mit. Lies stdout und stderr getrennt: Eine Befundzeile steht auf
stdout, eine Meldung über einen Aufruffehler auf stderr.

- **Exit 0:** Kein Gate hat etwas gefunden. Der Abschnitt „Gate-Befunde“ der Antwort besteht aus
  dem Satz „keine Gate-Befunde“. Weiter mit Abschnitt 2.
- **Exit 1:** Gib jede Befundzeile **unverändert** wieder, genau wie sie auf stdout steht, in ihrer
  Reihenfolge und ohne Zeile wegzulassen. Was ein Befund verlangt, sagen die Befundzeile und die
  Entscheidung, auf die `gates.py` verweist — nicht deine Erinnerung. Weiter mit Abschnitt 2. Steht
  bei Exit 1 keine Befundzeile auf stdout, behandle es wie Exit 2.
- **Exit 2:** Anhalten und die Meldung von stderr zeigen; was auf stdout steht, ebenfalls
  unverändert. Keine eigene Durchsicht — ohne vollständiges Gate-Ergebnis ist die Prüfung nicht
  vollständig.

Den Aufruf wiederholst du nicht und wandelst ihn nicht ab.

## 2. Eigene Durchsicht

Lies danach alle `*.md` unter `documents/bausteine/`, dazu `documents/glossar.md` und
`documents/vorhaben.yaml`. Lies jeden Baustein ganz, auch die internen. Suche gegen diese feste
Liste, Punkt für Punkt über alle Bausteine hinweg:

1. Aussagen, die sich widersprechen
2. Festlegungen, die eine spätere Entscheidung überholt hat
3. Kennzahlen, deren Messweg nicht erhebbar ist
4. Begründungen, die durch eine Änderung weggefallen sind
5. Ausnahmen, die einer Regel widersprechen, ohne benannt zu sein

Ein Fund braucht mindestens eine Stelle im Text, meist zwei: die eine Aussage und die, gegen die sie
steht. Was die Gates schon gemeldet haben, ist kein eigener Fund. Was du nur vermutest, ohne es an
einer Stelle zu belegen, ist auch keiner. Beurteile Inhalte, nicht Schreibweisen — Zahlenmarken,
Glossarnamen und Pflichtspalten sind Sache der Gates.

## 3. Antwort

Die Antwort hat zwei Abschnitte, in dieser Reihenfolge.

**Gate-Befunde** — das Ergebnis aus Abschnitt 1, die Befundzeilen unverändert oder „keine
Gate-Befunde“.

**Eigene Funde** — eine Tabelle, ein Fund je Zeile:

| Fund | Fundstellen | Wirkung | Vorschlag |
|---|---|---|---|

- **Fund** sagt in einem Satz, was nicht zusammenpasst, und welcher Punkt der Liste es ist.
- **Fundstellen** nennt je Seite `datei:zeile` — Pfad wie in den Befundzeilen von `gates.py`,
  Zeilen ab der ersten Zeile der Datei, Kopf mitgezählt. Bei einem Widerspruch stehen beide Seiten
  da.
- **Wirkung** sagt, was passiert, wenn es so bleibt — für wen, an welcher Stelle des Vorhabens.
- **Vorschlag** nennt, welche Seite zu klären ist und wie die Aussage lauten könnte. Ist offen,
  welche Seite gilt, steht dort die Frage an den Menschen.

Hast du nichts gefunden, steht unter der Überschrift statt der Tabelle „keine eigenen Funde“.

**Auswahl je offenem Fund** — nach der Tabelle, für jeden Fund, bei dem offen ist, welche Seite
gilt, eine Frage: Welche Aussage gilt? Die Optionen sind die beiden Fundstellen, je als
`datei:zeile` mit der Aussage in wenigen Worten, und „noch offen“. Die Antwort fließt nur in den
Korrekturvorschlag für den Skill `create` ein. Du selbst setzt nichts davon um.

## 4. Korrektur

Du korrigierst nichts selbst. Jede Korrektur ist ein Vorschlag; umgesetzt wird sie im Skill
`create`, Baustein für Baustein, mit Bestätigung des Menschen und erneutem Gate-Aufruf. Nach
der Korrektur kann `check` neu beginnen.
