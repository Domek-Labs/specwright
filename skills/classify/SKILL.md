---
name: classify
description: Gibt eine erste Einschätzung, wie ein Vorhaben nach EU AI Act einzuordnen ist — sechs feste Schritte im Gespräch, die vorläufige Klasse leitet ein Skript aus den Antworten ab, geschrieben wird erst nach Bestätigung, in die Bausteine 29 (voll) und 30 (Kurzfassung). Keine Rechtsberatung. Aufrufen, wenn für ein Vorhaben die Risikoklasse nach EU AI Act vorläufig eingeordnet werden soll.
---

# classify

Du führst das Gespräch; die Regeln hält der Code. Welche Klasse aus den Antworten folgt, leitet
`scripts/einordnung.py` ab, gegen den Rechtsstand im Plugin. Du rufst es auf und erklärst sein
Ergebnis. Du änderst es nie und schreibst keine andere Klasse hin — auch dann nicht, wenn sie dir
oder dem Menschen falsch vorkommt. Dann ist eine Antwort in der Tabelle zu klären, nicht die
Klasse. Ob die Bausteine danach stimmen, meldet `scripts/gates.py`.

Das Ergebnis ist eine **erste Einschätzung**: keine Rechtsberatung, keine verbindliche Einstufung,
keine Konformitätsbewertung. Sag das gleich zu Beginn und noch einmal zum Schluss, je in einem Satz. Ob Pflichten erfüllt
sind, prüfst du nicht.

Grundlage: Entscheidungen `documents/decisions/0015-einordnung-ai-act.md`,
`documents/decisions/0011-gespraech-und-befehle.md` und
`documents/decisions/0012-bestand-und-eingangsdokumente.md` im Plugin.

`<plugin>` steht unten für den Ordner des Plugins — zwei Ebenen über dieser Datei, dort liegen
`scripts/` und `vorlage/`. Alle Pfade ohne `<plugin>` gelten im Projektordner des Vorhabens; dort
rufst du die Skripte auf.

## Auswahlfragen

Manche Fragen in diesem Skill haben feste Antworten; sie stehen unten an ihrer Stelle in
Anführungszeichen oder als Liste. So stellst du sie:

- Hast du das Auswahl-Werkzeug von Claude Code (`AskUserQuestion`), stellst du die Frage dort und
  gibst die festen Antworten als Optionen vor. Das Werkzeug fasst höchstens vier Optionen; sind es
  mehr, stellst du die Frage als nummerierte Liste im Text, auch wenn das Werkzeug da ist.
- Hast du es nicht, stellst du dieselbe Frage als nummerierte Liste im Text, eine Antwort je
  Nummer. Der Mensch antwortet mit der Nummer oder dem Wortlaut.
- In beiden Fällen darf er auch frei antworten (Freitext). Passt die freie Antwort zu keiner
  Option, frag nach.

**Ein Vorschlag steht immer im Chat, vor der Frage.** Das gilt für beide Fragen, die geschriebenen
Text bestätigen: „Passt so“ / „Ändern“ zur Tabelle (Abschnitt 4) und „in Baustein übernehmen“ /
„offen lassen“ (Abschnitt 6). Das Auswahl-Werkzeug verdeckt in Claude Code den Text, der davor
steht — der Mensch bestätigte sonst, was er nie gesehen hat
(`documents/decisions/0011-gespraech-und-befehle.md` im Plugin). Deshalb:

- Zeige vollständig im Chat, was geschrieben würde — nicht gekürzt, nicht zusammengefasst, nie in
  einer eigenen Datei.
- Die Frage folgt in derselben Nachricht als Text mit den festen Antworten. Der Mensch antwortet
  mit dem Wortlaut oder der Nummer.
- Das Auswahl-Werkzeug nimmst du für diese Fragen nicht in derselben Antwort — außer der ganze
  Vorschlag steht im Feld `preview` der Option.
- Frei antworten darf er weiter. Ein Ja zur Tabelle ist nur „Passt so“, getippt oder gewählt.

## 1. Rechtsstand und Auswahl holen

Rufe zuerst auf:

```
python3 <plugin>/scripts/einordnung.py --auswahl
```

- **Exit 0:** Jede Zeile auf stdout ist durch Tabulatoren geteilt: `rechtsstand` mit dem Datum,
  `quelle`, je Bereich nach Anhang III und für den Weg über ein Produkt nach Anhang I eine Zeile
  `bereich` mit Kennung und Name, je Fall nach Art. 50 eine Zeile `fall` mit Kennung. Nenne dem Menschen Rechtsstand und Quelle. Bereiche und
  Fälle bietest du in Abschnitt 3 genau so an, wie sie hier stehen; eine eigene Liste hast du
  nicht, und du ergänzt keine.
- **Exit 2:** Anhalten und die Meldung zeigen. Ohne Rechtsstand gibt es keine Einordnung.

## 2. Woher die Antworten kommen

Lies zuerst, was unter `documents/bausteine/` schon steht, vor allem Zweck, Nutzer, Ablauf,
Komponenten, Randbedingungen und offene Punkte. Was dort eine Antwort trägt, schlägst du mit diesem
Baustein als Fundstelle vor, statt neu zu fragen.

Danach fragst du als Auswahl: „neues Vorhaben“ oder „bestehendes System“.

- **„neues Vorhaben“:** Die Antworten kommen aus dem Gespräch und den Bausteinen.
- **„bestehendes System“:** Es gilt der Modus Bestand wie im Skill `create` (Entscheidung 0012).
  Was du lesen darfst, sagt das Skript:

  ```
  python3 <plugin>/scripts/bestand.py .
  ```

  Bei Exit 0 öffnest du nur Dateien aus dieser Liste, jede mit genau dem Pfad, der dort nach dem
  Tabulator steht (davor die Quelle `code` oder `spec`, Entscheidung 0012) — auch nicht über ein Suchwerkzeug oder einen Shell-Befehl über den ganzen Ordner. Die Zeilen auf
  stderr zeigst du dem Menschen wörtlich. Bei Exit 2 hältst du an. Stützt sich eine Antwort auf den
  Bestand, steht in der Spalte Fundstelle `[gemessen]` und unmittelbar dahinter der Beleg
  `<!-- beleg: <pfad>:<zeile> -->`; erschließt du sie nur, steht dort `[Annahme]`. Werte, die wie
  ein Schlüssel aussehen, übernimmst du nie.

## 3. Die sechs Schritte

Stell die Schritte einzeln, in dieser Reihenfolge, jeden in eigenen Worten und auf das Vorhaben
bezogen. Ist eine Antwort unklar, ist `offen` richtig; du rätst keine. Zu jedem Schritt notierst du
eine Begründung in eigenen Worten und die Fundstelle: den Baustein, auf den sich die Antwort stützt,
im Modus Bestand den Beleg.

1. **rolle** — Welche Rolle hat der Endkunde nach EU AI Act, bei einem eigenen Vorhaben du selbst:
   entwickelt er das System und bringt es unter eigenem Namen heraus, setzt er es in eigener
   Verantwortung ein, führt er es in die EU ein oder vertreibt er es weiter? Feste Antworten:
   „anbieter“, „betreiber“, „anbieter, betreiber“, „einführer“, „händler“, „offen“.
2. **verboten** — Gehört das System zu den verbotenen Praktiken nach Art. 5, etwa unterschwellige
   Beeinflussung, Ausnutzen einer Schwäche, Bewertung sozialen Verhaltens oder Erkennen von
   Emotionen am Arbeitsplatz? Feste Antworten: „ja“, „nein“, „offen“.
3. **hochrisiko** — Wird das System in einem der Bereiche nach Anhang III eingesetzt, oder ist es
   Sicherheitsbauteil eines Produkts nach Anhang I oder selbst ein solches Produkt? Zur Wahl stehen
   die Bereiche aus Abschnitt 1 mit ihrem Namen, dazu „keiner“ und „offen“; mehrere sind möglich.
   In die Tabelle kommt bei einem Bereich `ja: <kennung>`, bei mehreren durch Komma getrennt, bei
   „keiner“ `nein`.
4. **ausnahme** — Nur wenn hochrisiko einen Bereich nach Anhang III nennt oder `offen` ist: Greift eine Ausnahme (Art. 6
   Abs. 3), weil das System nur eine eng umrissene Verfahrensaufgabe erledigt, nur das Ergebnis
   einer abgeschlossenen menschlichen Arbeit verbessert, nur Muster findet, ohne eine menschliche
   Bewertung zu ersetzen, oder eine Bewertung nur vorbereitet? Frag ausdrücklich, ob das System
   einzelne Menschen bewertet oder Profile über sie bildet. Tut es das, nennst du es in der
   Begründung mit dem Wort Profiling; tut es das nicht, schreibst du dieses Wort nicht, sondern
   etwa „bewertet keine einzelnen Menschen“. Feste Antworten: „ja“, „nein“, „offen“. Sonst steht
   hier `nein` mit der Begründung „entfällt, kein Bereich nach Anhang III“.
5. **transparenz** — Trifft das System einer der Fälle nach Art. 50? Zur Wahl stehen die Fälle aus
   Abschnitt 1, je in einem Satz erklärt, dazu „keiner“ und „offen“; mehrere sind möglich. In die
   Tabelle kommt `ja: <fall>`, bei mehreren durch Komma getrennt, bei „keiner“ `nein`.
6. **gpai** — Bietet das Vorhaben selbst ein Modell mit allgemeinem Verwendungszweck an, also eines,
   das andere für viele verschiedene Aufgaben weiterverwenden? Ein eingekauftes Modell zu nutzen,
   gehört nicht dazu. Feste Antworten: „ja“, „nein“, „offen“.

## 4. Vorschlag, Bestätigung, Schreiben

Aus den Antworten formulierst du die Tabelle, so wie sie in den Baustein käme, und darunter die
Zeile `Rechtsstand <rechtsstand aus Abschnitt 1>. Erste Einschätzung, keine Rechtsberatung.`:

```
| Schritt | Antwort | Begründung | Fundstelle |
|---|---|---|---|
| rolle | … | … | … |
```

Im Modus Bestand gibst du den Vorschlag vor jeder Bestätigung — auch nach jedem „Ändern“ — an
`belege.py` und zeigst dem Menschen zu jedem Beleg die Zeile, wie im Skill `create`:

```
python3 <plugin>/scripts/belege.py . - <<'VORSCHLAG'
<Text des Vorschlags>
VORSCHLAG
```

Bei Exit 1 korrigierst du zuerst den Beleg und rufst erneut auf; bei Exit 2 hältst du an.

Dann zeigst du Tabelle und Zeile Rechtsstand vollständig im Chat und holst in derselben Nachricht
die Bestätigung als Text ein (Abschnitt „Auswahlfragen“): „Passt so“ oder „Ändern“. Nur „Passt so“
gilt als ausdrückliches Ja — gewählt, getippt oder als Nummer. Ohne dieses Ja wird nichts geschrieben;
auch eine freie Antwort, die zustimmend klingt, ist keines. Bei „Ändern“ arbeitest du den Wunsch ein
und fragst erneut.

Erst nach „Passt so“ schreibst du `documents/bausteine/29-einordnung-ai-act.md`. Liegt die Datei
nicht im Vorhaben, ist `<plugin>/vorlage/bausteine/29-einordnung-ai-act.md` die Grundlage, mit Kopf
und Kommentaren unverändert. Die Tabelle der Vorlage ersetzt du durch die bestätigte, darunter
steht nach einer Leerzeile die Zeile Rechtsstand. Steht in 29 schon eine Einordnung, entfällt alles
unter den Kommentaren: alte Tabelle, alte Zeile Vorläufige Klasse und Text dazu. Das sagst du dem
Menschen schon vor der Bestätigung. `stand:` im Kopf wird das heutige Datum (`JJJJ-MM-TT`), die
übrigen Kopffelder bleiben. Meldet der Hook danach „Vorläufige Klasse fehlt“,
ist das bis Abschnitt 6 richtig so.

## 5. Ableiten lassen

```
python3 <plugin>/scripts/einordnung.py documents/bausteine/29-einordnung-ai-act.md
```

Jede Zeile auf stdout ist `<schlüssel>: <wert>`: `klasse`, `schritt` (der Schritt, der entschieden
hat), `pflichten`, je Frist `frist`, bei Bedarf `grund`, `transparenz`, bei Bedarf `hinweis` und
`rechtsstand`.

- **Exit 0:** Die Klasse ist eindeutig. Erkläre sie in wenigen Sätzen: welcher Schritt entschieden
  hat, welche Pflichtenbereiche genannt sind — ohne zu bewerten, ob sie erfüllt sind; die Liste gilt
  für alle Rollen zusammen, welcher Bereich die Rolle aus der Tabelle trifft, sagst du nicht
  verbindlich —, welche Fristen gelten und was `transparenz` und `hinweis` sagen.
- **Exit 3:** Fachlich prüfen lassen. `grund` nennt, woran es hängt. Sag, welche Antwort jemand mit
  Fachkunde klären muss; die Klasse lautet trotzdem so, wie das Skript sie ausgibt.
- **Exit 1:** Widerspruch. `grund` nennt ihn. Es gibt nichts zu übernehmen: Geh mit dem Menschen
  zurück zu dem Schritt, den `schritt` nennt, und weiter wie in Abschnitt 4.
- **Exit 2:** Anhalten und die Meldung zeigen. Eine Korrektur der Tabelle läuft wieder über
  Abschnitt 4, nicht von dir allein.

Hältst du eine Antwort für falsch, sag es und geh zurück zu diesem Schritt in Abschnitt 3. Die
Klasse selbst änderst du nie.

## 6. Übernehmen oder offen lassen

Nach Exit 0 oder Exit 3 zeigst du vollständig im Chat, was in 29 und 30 geschrieben würde, und
fragst in derselben Nachricht als Text (Abschnitt „Auswahlfragen“): „in Baustein übernehmen“ oder
„offen lassen“.

- **„in Baustein übernehmen“:** In 29 kommt zwischen Tabelle und Rechtsstand, je durch eine
  Leerzeile getrennt, die Zeile `Vorläufige Klasse: <klasse>` — `<klasse>` Zeichen für Zeichen aus
  der Zeile `klasse:` des Skripts. Dann schreibst du `documents/bausteine/30-einordnung-kurz.md`,
  Grundlage wie in Abschnitt 4 (Vorhaben, sonst die Vorlage im Plugin): unter die Kommentare
  dieselbe Zeile `Vorläufige Klasse: <klasse>`, eine Zeile `Transparenzpflichten:` mit den Fällen
  aus der Zeile `transparenz:` in eigenen Worten, „keine“ oder „noch offen“, und die Zeile
  Rechtsstand wie in 29, je als eigener Absatz; `stand:` wird das heutige Datum. Mehr steht in 30
  nicht — die Begründung bleibt in 29. Danach:

  ```
  python3 <plugin>/scripts/gates.py alle documents/bausteine/29-einordnung-ai-act.md documents/bausteine/30-einordnung-kurz.md
  ```

  Exit 0: fertig. Exit 1: Zeig jede Befundzeile wörtlich und erkläre, was das Gate verlangt; ein
  Befund `einordnung` an 29 oder 30 heißt, dass Klasse oder Kurzfassung nicht zur Tabelle passen.
  Exit 2: anhalten und die Meldung zeigen.
- **„offen lassen“:** Nichts weiter wird geschrieben. Sag dem Menschen, dass 29 ohne Zeile
  Vorläufige Klasse offen bleibt, das Gate es meldet und eine Fassung für Kunden mit 29 daran
  anhält, bis die Einordnung übernommen ist.

## 7. Am Ende

Eine kurze Zusammenfassung: Klasse, entscheidender Schritt, offene Schritte, Rechtsstand, und der
Satz „Erste Einschätzung, keine Rechtsberatung.“ Ausgeben für Endkunde, Auftraggeber oder intern ist
Sache des Skills `export`; dieser Skill verschickt nichts.
