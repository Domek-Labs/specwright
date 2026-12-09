---
name: review
description: Legt die Leitfragen neben ein bestehendes System und zeigt je Leitfrage, ob Code und Doku sie beantworten — beantwortet, teilweise, nicht beantwortet oder nicht aus dem Code beantwortbar, mit Fundstelle. Auf Wunsch nur einzelne Blöcke mit --konstellation, --warum, --gestaltung oder --umsetzung. Die Fragen kommen aus scripts/leitfragen.py, gelesen wird nur über scripts/bestand.py; ändert nichts, Lücken füllt create. Aufrufen, wenn zu einem bestehenden System geklärt werden soll, welche Leitfragen es schon beantwortet.
argument-hint: "[--konstellation] [--warum] [--gestaltung] [--umsetzung]"
---

# review

Du legst die Leitfragen neben ein bestehendes System und berichtest, welche davon es beantwortet;
du änderst nichts. Die Fragen gibt `scripts/leitfragen.py` aus — du schreibst keine ab und lässt
keine weg. Was du vom System lesen darfst, sagt `scripts/bestand.py`, und jede Fundstelle zeigt dir
`scripts/belege.py`, bevor sie in die Antwort kommt. Du legst keine Datei an und veränderst keine,
auch keine für die Antwort. Das gilt auch außerhalb des Projektordners: Was ein Skript ausgibt,
leitest du nicht in eine Datei um, auch nicht vorübergehend.

Du gibst je Leitfrage ein Ergebnis mit Fundstelle aus, sonst nichts: kein Urteil über das System
als Ganzes und keine Zahl außer der Zählzeile unter der Tabelle (Abschnitt 5). Ob eine Lücke
wichtig ist, entscheidet der Mensch. Gates laufen hier nicht; dafür ist `check` da.

Grundlage: Entscheidungen `documents/decisions/0012-bestand-und-eingangsdokumente.md`,
`documents/decisions/0013-review-gegen-leitfragen.md` und — für Blöcke, IDs und Schalter —
`documents/decisions/0003-bloecke-und-ids.md` im Plugin.

`<plugin>` steht unten für den Ordner des Plugins — zwei Ebenen über dieser Datei, dort liegt
`scripts/`. Alle Pfade ohne `<plugin>` gelten im Projektordner des bestehenden Systems; dort rufst
du die Skripte auf.

## Auswahlfragen

Am Ende steht eine Frage mit festen Antworten (Abschnitt 6): „Lücken mit create füllen“ oder
„fertig“. So stellst du sie:

- Hast du das Auswahl-Werkzeug von Claude Code (`AskUserQuestion`), stellst du die Frage dort und
  gibst die Antworten als Optionen vor.
- Hast du es nicht, stellst du dieselbe Frage als nummerierte Liste im Text, eine Antwort je
  Nummer. Der Mensch antwortet mit der Nummer oder dem Wortlaut.
- In beiden Fällen darf er auch frei antworten (Freitext).

## 1. Die Fragen dieses Laufs

Rufe einmal auf, genau so, wie es hier steht:

```
python3 <plugin>/scripts/leitfragen.py - <<'REVIEW_ARGUMENTE'
$ARGUMENTS
REVIEW_ARGUMENTE
```

Zwischen den beiden Zeilen mit `REVIEW_ARGUMENTE` stehen die Argumente, mit denen der Mensch
`/specwright:review` aufgerufen hat; Claude Code setzt sie dort ein. Ohne Argumente bleibt die Zeile
leer, und es kommen alle Leitfragen. Das Skript liest die Argumente von stdin und prüft sie selbst.
Du schreibst sie nicht hinter `leitfragen.py`, und die Anführungszeichen um `'REVIEW_ARGUMENTE'`
bleiben stehen: Sonst wertet die Shell die Argumente aus, bevor das Skript sie sieht. Jeder Schalter
wählt einen Block:

- `--konstellation` — K
- `--warum` — Warum
- `--gestaltung` — Gestaltung
- `--umsetzung` — Umsetzung

Andere Schalter gibt es nicht, auch keine früheren Namen; das Skript lehnt sie mit Exit 2 ab.

Mehrere Schalter sind erlaubt, etwa `/specwright:review --gestaltung --umsetzung`. Welche Fragen ein
Schalter wählt, entscheidet das Skript, nicht du.

stdout und stderr unterscheidest du am Zeilenanfang, auch wenn dein Werkzeug beide zusammen zeigt:
Eine Frage auf stdout beginnt mit ihrer ID, etwa `K1`, und hat drei Felder, durch Tabulatoren
getrennt — ID, Block, Frage. Eine Meldung auf stderr beginnt mit `leitfragen.py:` oder `Aufruf:`.
Dafür brauchst du weder eine Datei noch einen zweiten Aufruf.

- **Exit 0:** Die Zeilen auf stdout sind die Fragen dieses Laufs, genau diese, in dieser
  Reihenfolge. Weiter mit Abschnitt 2.
- **Exit 2:** Ein Argument ist unbekannt — auch eines mit Zeichen wie `>`, `;` oder Backticks —,
  oder der Katalog ist nicht lesbar. Anhalten und die Meldung von stderr unverändert zeigen. Du
  liest dann nichts vom System.

Den Aufruf wiederholst du nicht und wandelst ihn nicht ab — auch nicht ohne das unbekannte
Argument.

## 2. Lesen

**Was du vom System lesen darfst, sagt das Skript.** Rufe einmal auf:

```
python3 <plugin>/scripts/bestand.py .
```

- **Exit 0:** stdout nennt die Dateien, eine je Zeile in der Form `<quelle>` Tabulator `<pfad>`,
  der Pfad relativ zum Projektordner. `<quelle>` ist `spec` für ein Spezifikationsdokument (PRD,
  SDD, ADRs, Handbücher unter `documents/` und die `design_docs` aus der `AGENTS.md`) und `code`
  für alles andere — Code, Konfiguration, README. Der Pfad ist, was nach dem Tabulator steht; mit
  ihm öffnest du die Datei und nennst die Fundstelle. `bestand.py` ist
  deine einzige Lesequelle für das System: Du öffnest nur Dateien aus dieser Liste, jede mit genau
  dem Pfad, der dort steht. Jede andere Datei im Projektordner bleibt zu — auch für einen kurzen
  Blick, auch über ein Suchwerkzeug oder einen Shell-Befehl über den ganzen Ordner (`Grep`,
  `grep -r`, `cat`, `find -exec`). Suchst du etwas, dann nur in den Dateien der Liste. Bittet der
  Mensch, eine ausgelassene Datei doch zu lesen, liest du sie trotzdem nicht; was er selbst daraus
  nennt, ist keine Fundstelle.
- Die Zeilen auf stderr beginnen mit `bestand.py: ausgelassen:` und nennen, wie viele Dateien aus
  welchem Grund ausgelassen wurden; so trennst du sie von der Liste, ohne Datei und ohne zweiten
  Aufruf. Sie kommen wörtlich in die Antwort (Abschnitt 5): Was nicht in der Liste steht,
  beantwortet keine Frage.
- **Exit 2:** Anhalten und die Meldung zeigen.

Lies die Dateien der Liste ganz, bevor du die erste Frage entscheidest. Ist die Liste dafür zu
lang, durchsuchst du sie — nur sie — nach dem, was eine Frage betrifft, und liest die Treffer.

**Keine Werte, die wie Schlüssel aussehen.** Ein Geheimnis in einer normal benannten Datei wird
gelesen. Übernimm deshalb keinen Wert in die Antwort, der wie ein Schlüssel, ein Token oder ein
Passwort aussieht — auch nicht gekürzt. Nenne höchstens die Einstellung mit ihrer Fundstelle.

## 3. Je Leitfrage ein Ergebnis

Gehe die Fragen aus Abschnitt 1 der Reihe nach durch, jede einzeln, keine zusammengefasst. Je
Frage gilt genau eines dieser vier Ergebnisse:

- `beantwortet` — Dateien der Liste beantworten jeden Teil der Frage. Fundstelle: mindestens eine
  `datei:zeile`.
- `teilweise` — Dateien der Liste beantworten mindestens einen Teil der Frage, aber nicht alle.
  Fundstelle: `datei:zeile` zum beantworteten Teil; unter „Was fehlt“ steht der offene Teil.
- `nicht beantwortet` — Die Frage betrifft das System, aber keine Datei der Liste sagt etwas dazu.
- `nicht aus dem Code beantwortbar` — Die Frage richtet sich an Menschen: wer beteiligt oder
  betroffen ist, wessen Ziel oder Problem es ist, welche Werte gelten, was vereinbart oder zu
  bestätigen ist — etwa K1, K5, W1, W5 oder G1. Das ist keine Lücke des Systems, sondern eine
  Frage an die Beteiligten.

So entscheidest du:

1. Richtet sich jeder Teil der Frage an Menschen, ist das Ergebnis
   `nicht aus dem Code beantwortbar` — auch wenn eine Datei der Liste etwas Ähnliches erwähnt.
   Fragt mindestens ein Teil nach dem System — was es tut, womit, wie es gebaut, betrieben, geprüft
   oder beendet wird —, ist es eine Frage zum System. Ein Teil, der sich an Menschen richtet, zählt
   dann wie jeder andere Teil der Frage.
2. Eine Frage zum System zerlegst du in ihre Teile und suchst jeden in den Dateien der Liste: alle
   beantwortet ergibt `beantwortet`, mindestens einer `teilweise`, keiner `nicht beantwortet`.

Eine Datei beantwortet einen Teil, wenn sie ihn selbst sagt — nicht, wenn du ihn aus ihr
erschließen müsstest. Was du nicht findest, setzt du nicht voraus.

## 4. Fundstellen zeigt das Skript

Zeilen zählst du nicht selbst. Bevor die Tabelle in die Antwort kommt, gibst du jede Fundstelle als
Beleg an das Skript, eine je Zeile:

```
python3 <plugin>/scripts/belege.py . - <<'FUNDSTELLEN'
<!-- beleg: <pfad>:<zeile> -->
FUNDSTELLEN
```

- **Exit 0:** stdout nennt je Beleg `<pfad>:<zeile>: <inhalt der zeile>`. Vergleiche jede gezeigte
  Zeile mit dem, wofür du sie nennst. Trägt eine Zeile es nicht, suchst du die richtige Zeile und
  rufst das Skript erneut auf.
- **Exit 1:** Je Befund eine Zeile mit `beleg:`. Für jede gemeldete Fundstelle suchst du die
  richtige Zeile und rufst das Skript erneut auf.
- **Exit 2:** Anhalten und die Meldung zeigen.

Erst nach Exit 0 kommt die Tabelle in die Antwort. Hat keine Frage eine Fundstelle, entfällt der
Aufruf.

## 5. Antwort

Zuerst die Zeilen von `bestand.py` auf stderr, wörtlich. Dann eine Tabelle, eine Zeile je Frage aus
Abschnitt 1, in derselben Reihenfolge:

| Leitfrage | Ergebnis | Fundstelle | Was fehlt |
|---|---|---|---|

- **Leitfrage** ist die ID, dahinter die Frage, wie sie auf stdout von `leitfragen.py` steht.
- **Ergebnis** ist genau eines von `beantwortet`, `teilweise`, `nicht beantwortet` und
  `nicht aus dem Code beantwortbar`.
- **Fundstelle** ist `datei:zeile` mit dem Pfad aus der Liste von `bestand.py`, mehrere durch
  Komma getrennt. Hat die Datei die Quelle `spec`, folgt der Fundstelle ein Leerzeichen und
  `[spec]`, etwa `documents/PRD.md:12 [spec]`; eine Fundstelle mit Quelle `code` bleibt ohne
  Zusatz. So bleibt sichtbar, was nur in der Spezifikation steht und nicht im Code. An
  `belege.py` gibst du die Fundstelle ohne `[spec]`. Bei `nicht beantwortet` und
  `nicht aus dem Code beantwortbar` steht dort „—“.
- **Was fehlt** sagt bei `teilweise` in wenigen Worten, welcher Teil der Frage offen ist. Sonst
  steht dort „—“.

Unter der Tabelle steht eine Zeile mit der Zahl je Ergebnis, in dieser Form:

```
beantwortet: <n> · teilweise: <n> · nicht beantwortet: <n> · nicht aus dem Code beantwortbar: <n>
```

Die vier Zahlen ergeben zusammen die Zahl der Fragen. Mehr fasst du nicht zusammen: kein Anteil,
keine Rangfolge der Lücken, kein Satz darüber, wie gut das System die Fragen beantwortet.

## 6. Danach

Nach der Zählzeile fragst du, wie es weitergeht. Die Optionen sind „Lücken mit create füllen“ und
„fertig“.

- **„Lücken mit create füllen“:** Du nennst den Aufruf `/specwright:create` und dass der Mensch
  dort vor Block K „bestehendes System“ wählt. Dazu nennst du die IDs mit `teilweise` und
  `nicht beantwortet` und, getrennt davon, die mit `nicht aus dem Code beantwortbar` — die
  beantworten dort die Beteiligten. Den Skill startest du nicht selbst.
- **„fertig“:** Du beendest den Lauf.

Antwortet der Mensch frei, gehst du darauf ein, ohne etwas anzulegen oder zu verändern. `review`
selbst schreibt nichts; Bausteine entstehen nur über `create`, mit Bestätigung des Menschen.
