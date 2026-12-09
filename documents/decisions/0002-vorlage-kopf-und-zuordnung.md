# 0002 — Kopfformat der Vorlage, vorläufige Sichten der Werte, Zuordnungstabelle

Mit der Vorlage unter `vorlage/` entsteht ein Vertrag, den die Skills (create, check, export) und
die Skripte lesen: die Köpfe der Bausteine aus [0001](0001-bausteine-statt-sichten.md) und die
Zusammenstellungen. Festzulegen sind das Format beider, wer die Werte des Vorhabens zu sehen
bekommt, solange das nicht entschieden ist, und woher die Leitfragen eines Kopfs kommen.

## Entscheidung

1. **Kopf und Zusammenstellung sind eine feste YAML-Teilmenge.** Ein Bausteinkopf steht zwischen
   zwei Zeilen `---` am Dateianfang; eine Zusammenstellung ist eine `.yaml`-Datei. Erlaubt sind nur
   - `schluessel: wert` (ein Wert, Text ohne Anführungszeichen; Schlüssel aus Kleinbuchstaben und
     `_`, nach dem Doppelpunkt ein Leerzeichen),
   - `schluessel: [a, b, c]` (eine Liste, auf **einer** Zeile; Listenwerte ohne Komma, Doppelpunkt,
     Anführungszeichen und `#`),
   - Leerzeilen und Zeilen, die mit `#` beginnen (Kommentar).

   Alles andere — mehrzeilige Listen, verschachtelte Schlüssel, Anführungszeichen, Kommentare
   hinter einem Wert, ein doppelter Schlüssel — ist ein Formatfehler. Dieselbe Teilmenge gilt für
   `documents/vorhaben.yaml` und für den Rechtsstand `vorlage/recht/ai-act.yaml`, der im Plugin
   bleibt und nie ins Vorhaben kopiert wird ([0015](0015-einordnung-ai-act.md)). Nur
   `vorhaben.yaml` darf zusätzlich einen Block eine Ebene tief tragen
   ([0019](0019-schaetzmodus.md)); Köpfe und Zusammenstellungen bleiben flach.
2. **Der Kopf eines Bausteins hat genau die Felder `baustein`, `sichten`, `leitfragen`, `stand`**,
   in dieser Reihenfolge. In der leeren Vorlage steht **`stand: vorlage`**; beim Ausfüllen wird
   daraus das Datum, an dem der Inhalt bestätigt wurde. Die Zusammenstellung `vollstaendig` nimmt
   jeden Baustein, dessen `stand` nicht `vorlage` ist ([0015](0015-einordnung-ai-act.md)).
3. **Felder einer Zusammenstellung.** Pflicht sind `titel`, `sicht` und `bausteine`. Dazu kommen,
   in derselben Teilmenge und nur als flache Schlüssel und einzeilige Listen:
   - `format: einseiter` mit `felder: [...]` und `feld_a`, `feld_b`, … ([0014](0014-einseiter.md));
   - `format: vollstaendig` mit `bausteine: []` ([0015](0015-einordnung-ai-act.md));
   - `markierungen` ([0016](0016-markierungen-im-export.md));
   - `zusammenfassung` ([0018](0018-management-summary.md)).
4. **`24-wertekette` und `26-werte-im-system` haben vorläufig `sichten: [intern, auftraggeber]`.**
   Solange in [konzept.md](../konzept.md), Abschnitt 8, offen ist, ob die Werte zum Endkunden gehen,
   sind sie für ihn gesperrt. Ohne bewusste Entscheidung geht nichts an den Endkunden; die offene
   Frage bleibt offen, nur der Standard bis zur Antwort ist festgelegt. `27-prompt-spezifikation`
   ist nur für intern bestimmt.
5. **Die Zuordnung Leitfrage → Baustein steht als Tabelle in [konzept.md](../konzept.md),
   Abschnitt 4,** und ist die Quelle für das Feld `leitfragen` jedes Kopfes. `tests/test_vorlage.py`
   liest die Tabelle und vergleicht sie mit den Köpfen.

   Abgeleitet ist sie aus der Spalte „fließt in“ (Abschnitt 3), gelesen so: PRD 1 → 01,
   PRD 2 → 02, PRD 3 → 03, PRD 4 → 04, PRD 5 → 05, PRD 6 → 06, PRD 7 → 07, PRD 8 → 09,
   PRD 9 → 11, PRD 10 → 10, PRD 12 → 22; SDD 1 und 2 → 12, SDD 3 → 17, SDD 4 → 16, SDD 5 → 13,
   SDD 6 → 14, SDD 7 → 15, SDD 10 → 23, SDD 11 → 18 und 19, SDD 12 → 21; „Kopf“ (K1) → 11,
   „Glossar“ (K3) → 08, „Wertekette“ → 24, „Werte im System“ → 26.

   Wo das Thema eines Bausteins eine Frage zusätzlich braucht, steht sie dort auch: K4 in 08
   (Datenstandort), G2 in 04, W5 in 25 (Interessen, nur intern), U1 in 20 (verworfene Wege), W7 in
   16 (Datenherkunft), U12 in 28. Wo ein Baustein eine Frage ganz übernimmt, steht sie nur dort:
   G11 in 26, G12 in 27, U14 in 28, W10 in 29 und 30. U7 steht in 19, nicht in 18 — dass Prüfer
   und Geprüfter dieselbe Person sind, ist ein internes Risiko. U11 steht in 09 und 14, nicht in 21.
   Wo Lesart und Tabelle abweichen, gilt die Tabelle.
6. **`sichten` heißt, wer einen Baustein sehen *darf*; eine Zusammenstellung wählt daraus aus.**
   Welche Sicht welchen Baustein darf, steht in der Tabelle in [konzept.md](../konzept.md),
   Abschnitt 5; `tests/test_vorlage.py` hält sie mit den Köpfen gleich. Die drei
   Standard-Zusammenstellungen, je in Nummernfolge:
   - `endkunde.yaml` übernimmt die Liste aus Abschnitt 4 (07 und 11 sind für den Endkunden erlaubt,
     stehen aber nicht in der Standardfassung);
   - `auftraggeber.yaml` jeden Baustein mit ● in der Spalte auftraggeber;
   - `intern.yaml` alle 30.

   `30-einordnung-kurz` steht in allen dreien. Daneben liegen `einseiter.yaml`
   ([0014](0014-einseiter.md)), `vollstaendig.yaml` ([0015](0015-einordnung-ai-act.md)) und
   `schaetzung.yaml` ([0019](0019-schaetzmodus.md)).

## Alternativen

- **Volles YAML mit einem Fremdpaket (PyYAML).** Verworfen: Das Plugin muss in jedem Projektordner
  laufen, ohne dass dort etwas installiert wird (AGENTS.md, Code Style).
- **Volles YAML mit eigenem Parser.** Verworfen: Ein Parser, der nur einen Teil von YAML kann, aber
  so tut, als könne er alles, liest still falsch. Eine kleine, ausdrücklich begrenzte Teilmenge
  meldet alles andere als Fehler.
- **Wertekette und Werte im System vorläufig für alle Sichten.** Verworfen: Dann ginge ein
  Verkaufsargument, das zugleich Angriffsfläche ist, ohne Entscheidung an den Endkunden; Bedrohung
  und Gegenmaßnahme je Anforderung zeigen einem Angreifer, wo er ansetzen kann.
- **Zuordnung nur in den Köpfen, ohne Tabelle.** Verworfen: Die Zuordnung wäre auf alle
  Bausteindateien verteilt und nirgends als Ganzes zu prüfen.
- **Ein fester Datumswert für `stand` in der Vorlage.** Verworfen: Ein Datum täuscht einen
  bestätigten Stand vor, den die leere Vorlage nicht hat.

## Folgen

- Skripte und Skills, die Köpfe, Zusammenstellungen, `vorhaben.yaml` oder den Rechtsstand lesen,
  verwenden genau diese Teilmenge und weisen alles andere ab.
- Wird Abschnitt 8 zu den Werten in der Endkunden-Sicht entschieden, ändert sich Punkt 4, und die
  Zeilen 24 und 26 in Abschnitt 5 werden angepasst.
- Eine neue Leitfrage oder ein neuer Baustein ändert zuerst die Tabelle in Abschnitt 4, dann die
  Köpfe; der Test hält beide gleich.
