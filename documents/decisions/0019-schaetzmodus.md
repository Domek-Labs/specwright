# 0019 — Schätzmodus: `create --estimate`, Lösungsskizze mit Aufwandsschätzung

## Ausgangslage

Für eine Aufwandsschätzung aus Eingangsunterlagen braucht ein Auftraggeber kein vollständiges
Vorhaben, sondern eine Lösungsskizze — je Teil Ablauf und technische Umsetzung — und eine Tabelle
mit Inhalt, Annahme, Ansatz und Spanne je Position. Ohne eigenen Weg entsteht die Schätzung zuerst
als eigenes Dokument und wird danach Baustein für Baustein in die Bausteine übertragen — ein guter
Teil der Gesprächszeit ist doppelte Arbeit. Dazu kommen drei Reibungen:

- Die Schätzung steht in der falschen Einheit — Aufwand eines Entwicklers ohne KI statt der eigenen
  Zeit mit KI-Setup —, wenn die Einheit nirgends feststeht, bevor geschätzt wird.
- Summen, Spannen und der Pauschalanteil der Projektbegleitung werden von Hand gerechnet, nach jeder
  Korrektur erneut.
- Das Gate `fallback`/`bias` auf 17-komponenten meldet sich erst beim Schreiben, nicht schon beim
  Vorschlag.

Der Schätzmodus ist deshalb das Vorbefüllen aus Eingangsunterlagen
([0012](0012-bestand-und-eingangsdokumente.md)), beschränkt auf die Bausteine, die eine Schätzung
braucht, und mit einer Einheit, die vor der ersten Zahl feststeht. Es gilt alles aus dem
Vorbefüllen: Unterlagen nennt der Mensch, Vorschläge liegen unter `documents/vorschlaege/` mit
Quelle als Kommentar, `gates.py zahl` läuft je Vorschlag, der Vorschlag steht im Chat
([0011](0011-gespraech-und-befehle.md)), geschrieben wird erst nach „Passt so“, danach wird der
Vorschlag gelöscht.

## Entscheidung

1. **Modus `--estimate` im Skill `create`.** Aufruf `/specwright:create --estimate`; die
   `description` des Skills nennt „Aufwandsschätzung“, „Schätzung“ und „estimate“, damit der Modus
   auch ohne Option gewählt wird. Im Modus entfällt die Auswahl vor Block K: Es gilt das Vorbefüllen
   aus [0012](0012-bestand-und-eingangsdokumente.md) mit den Einschränkungen unten (Abschnitt 9 des
   Skills). Das Vorbefüllen selbst kommt ohne Option aus; der Schätzmodus bekommt eine, weil er
   nicht nur den Weg zu den Vorschlägen ändert, sondern Umfang, Reihenfolge (Einheit vor Zahl) und
   Ausgabe — wer schätzen will, weiß das vor der ersten Frage. Ohne Unterlagen bleibt der Modus
   gleich; die Vorschläge tragen dann nur die offenen Leitfragen.

2. **Die Einheit steht vor der ersten Zahl, in `documents/vorhaben.yaml`.** Nach Block K fragt der
   Skill, in wessen Zeit geschätzt wird (`eigen-mit-ki` oder `konventionell`), das Raster in
   Personentagen (Standard 0,25), die Pauschale für Projektbegleitung in Prozent (Standard 10) und
   die Kalibrierung (gebuchte Stunden welcher eigenen Projekte, oder `keine`). Die Antworten stehen
   als Block:

   ```yaml
   schaetzung:
     zeit: eigen-mit-ki
     raster: 0,25
     pauschale: 10 %
     kalibrierung: [Beispielprojekt Alpha, Beispielprojekt Beta]
   ```

   Die YAML-Teilmenge aus [0002](0002-vorlage-kopf-und-zuordnung.md) erlaubt dafür in
   `vorhaben.yaml` — nur dort — genau eine Form mehr: eine Zeile `schluessel:` ohne Wert, darunter
   Zeilen `  unterschluessel: wert`, zwei Leerzeichen eingerückt, eine Ebene tief, Werte wie sonst.
   `parse_subset` liest sie nur mit `bloecke=True`, und das setzen nur die Leser von `vorhaben.yaml`
   (`vorschlag.py`, `zusammenstellen.py` für `auftraggeber:`, `schaetzung.py`). Köpfe und
   Zusammenstellungen bleiben flach: Ein Kopf oder eine Zusammenstellung mit Block ist ein
   Aufruffehler. **Ohne den Block rechnet `schaetzung.py` nicht** (Exit 2) — die Reihenfolge hält
   das Skript, nicht der Skilltext.

3. **Nur die Schätz-Bausteine:** 01, 03, 04, 05, 10, 11, 12, 17, 21 und 22 werden vorbefüllt und
   durchgegangen. Die übrigen bekommen in diesem Modus keinen Vorschlag und bleiben, wie sie sind;
   in der Tabelle am Ende stehen sie ausdrücklich als nicht bearbeitet. Liegt aus einem vorigen
   Vorbefüllen schon ein Vorschlag für einen von ihnen unter `documents/vorschlaege/`, bleibt er
   liegen und wird als offener Vorschlag genannt. 02 fehlt bewusst: Wer das Ergebnis nutzt, steht
   für eine Schätzung in 01 und 11.

4. **05 und 21 tragen die Skizze und die Zahlen.** 05-ablauf hat je Teil die Schrittfolge und die
   technische Umsetzung. 21 hat die Positionstabelle mit den Spalten `Pos.`, `Inhalt`, `Annahme`,
   `Ansatz PT`, `Spanne PT`, darunter die Summenzeilen `Zwischensumme`, `Projektbegleitung` und
   `Summe` (ohne `Pos.`), und auf Wunsch eine Stufentabelle mit `Stufe`, `Positionen`, `Ansatz PT`,
   `Spanne PT` und `Frist`; `Frist` ist frei und wird nicht gerechnet. Jede Zeile mit Zahl trägt
   ihre Markierung, wie `gates.py zahl` es verlangt — eine Schätzung ist eine Annahme.

5. **Die Rechenregeln stehen in `scripts/schaetzung.py`, nicht im Skilltext.** Das Skript liest die
   Einheit und prüft: jeder Ansatz und jede Spannengrenze ein Vielfaches des Rasters; untere Grenze
   ≤ Ansatz ≤ obere Grenze; Zwischensumme gleich der Summe der Positionen; Projektbegleitung gleich
   der Pauschale auf die Zwischensumme, je Wert auf das Raster gerundet, die Hälfte nach oben; Summe
   gleich Zwischensumme plus Projektbegleitung; je Stufe die Summe ihrer Positionen, jede Position in
   genau einer Stufe. Ausgabe und Exit wie bei den Gates (`datei:zeile: schaetzung: …`, 0/1/2). Mit
   `--summen` gibt es die Werte der Summenzeilen und Stufen aus; der Skill übernimmt sie von dort und
   rechnet nie selbst. Spanne und Pauschale stehen damit an einer Stelle, und eine Korrektur einer
   Position ist eine Korrektur, kein neues Nachrechnen.

6. **`fallback` und `bias` laufen auf dem Vorschlag für 17.** Der Vorschlag für 17-komponenten hat
   die festen Spalten `Fallback` und `Bias-Prüfung` schon beim Vorbefüllen. `gates.py` liest den
   Baustein einer Datei ohne Kopf dafür aus ihrem Namen, wenn sie direkt in einem Ordner
   `vorschlaege/` liegt und wie ein Baustein der Vorlage heißt (`vorschlag_kennung`); ein Kopf geht
   immer vor. Nur diese zwei Gates tun das: Sie hängen allein an der Tabelle, und ein Fehler dort ist
   genau der, den man vor der Bestätigung sehen will. Die übrigen Gates mit Kopf laufen auf dem
   geschriebenen Baustein ([0012](0012-bestand-und-eingangsdokumente.md)).

7. **Ausgabe über die Standard-Zusammenstellung `schaetzung.yaml`**, Sicht `intern`, mit genau den
   Bausteinen aus Punkt 3. `anlegen.py` kopiert sie wie jede andere; `/specwright:export` bietet sie
   unter den übrigen an. `create` gibt weiter nichts aus. Die Sicht ist `intern`, weil 21 nur dort
   steht; eine Fassung für den Auftraggeber ist eine eigene Entscheidung.

## Alternativen

- **Ein eigener Skill `estimate`.** Verworfen: Er hätte Block K, das Vorbefüllen, das Durchgehen
  und die Gates aus `create` doppelt geführt — zwei Texte für dieselben Regeln.
- **Eine vierte Antwort in der Auswahl vor Block K.** Verworfen: Wer schätzen will, sagt es mit der
  Anfrage; die Auswahl käme zu spät, und die Auslöser in der `description` erreichen den Modus ohne
  Umweg.
- **Summen im Skilltext rechnen lassen.** Verworfen: Von Hand gerechnete Summen müssen nach jeder
  Korrektur neu gerechnet werden und gehen dabei leicht schief; eine Regel, deren Verletzung
  Schaden anrichtet, ist ein Skript.
- **Flache Schlüssel wie `schaetzung_raster:`.** Verworfen: Vier Schlüssel, die nur zusammen gelten,
  gehören in einen Block; ein Block eine Ebene tief, nur in `vorhaben.yaml`, ist eine kleine,
  ausdrücklich begrenzte Erweiterung der Teilmenge.
- **Die Pauschale als gewöhnliche Position.** Verworfen: Dann hinge sie nicht an der Zwischensumme
  und wäre nach der ersten Korrektur falsch.
- **`fallback` und `bias` erst nach dem Schreiben.** Verworfen: Ein Fehler in der Tabelle von 17
  zeigte sich dann erst nach der Bestätigung (dritte Reibung der Ausgangslage).
- **Preise in Euro.** Nicht Teil dieser Entscheidung; die Schätzung bleibt in Personentagen.

## Folgen

- `skills/create/SKILL.md` hat Abschnitt 9 (Modus Schätzung), die `description` nennt die Auslöser,
  der Kopf verweist auf diese Entscheidung.
- `scripts/schaetzung.py` verweist hierher; `scripts/zusammenstellen.py` (`parse_subset` mit
  `bloecke`) und `scripts/vorschlag.py` lesen den Block; `scripts/gates.py` hat
  `vorschlag_kennung` für `fallback` und `bias`.
- `vorlage/zusammenstellungen/schaetzung.yaml` ist eine Standard-Zusammenstellung.
- `tests/test_schaetzung.py` prüft jede Regel von `schaetzung.py` an einem Verstoß und an einem
  sauberen Baustein, die Gates auf dem Vorschlag für 17 und das erfundene Beispiel
  `tests/beispiel-schaetzung/` von Vorschlag bis Ausgabe; `tests/test_create.py` prüft den
  Skilltext, `tests/test_export.py` die Ausgabe aus `schaetzung.yaml`.
- Ob der Modus in unter einer Dreiviertelstunde von Unterlagen zur internen Fassung führt, zeigt nur
  ein Lauf mit wirklichen Unterlagen in einer frischen Sitzung; kein Test misst das.
