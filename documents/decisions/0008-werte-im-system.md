# 0008 — Werte im System: Bausteine 26 und 27, Leitfragen G9 bis G12, drei Gates

## Ausgangslage

specwright fragt die Wertekette ab (24, G1, G2, U5) und prüft, dass jede Kennzahl einen Messweg
hat. **Die Lücke liegt beim Übergang vom Wert zum System.** An einem Register aus Kernwerten und
den Anforderungen, die daraus folgen, zeigen sich drei Dinge, die ohne eigene Stelle weder
festgehalten noch geprüft werden: wodurch eine Anforderung gehalten wird — Code, Gate, Prompt,
Oberfläche, Mensch —, was je Wert im Prompt steht, und ob jede Anforderung eine Bedrohung und eine
Gegenmaßnahme hat. Ohne das ist der Grundsatz „eine Regel, deren Verletzung Schaden anrichtet, ist
ein Gate, kein Prompt“ nicht prüfbar. Dazu fehlt in einem solchen Register leicht ein Kernwert, der
erst über eine Probe aus mehreren Blickwinkeln auftaucht, oder ein Wert fehlt in der Rangfolge.

Bei einem bestehenden System (Modus Bestand, [0012](0012-bestand-und-eingangsdokumente.md))
beschreibt die Spezifikation den Ist-Stand samt Lücken, und genau diese Lücken soll der
Auftraggeber sehen. Mehrere Anforderungen haben dort oft nur einen **geplanten** Halter, etwa
`prompt, [offen: code (Sperre im Werkzeug, #123)]`. Blockierte jeder geplante Halter jede
Kundensicht, bliebe nur: einen Halter behaupten, die Anforderung streichen oder kein Dokument.

## Entscheidung

1. **Zwei eigene Bausteine neben der Wertekette.** Eigene Dateien nach
   [0001](0001-bausteine-statt-sichten.md), Kopf nach [0002](0002-vorlage-kopf-und-zuordnung.md).
   - **`24-wertekette`** trägt die Werte, ihren Vorrang und die Wirkung im Betrieb: die feste
     Tabelle `| Wert | Rang | Begründung |` vor der Tabelle `| Kennzahl | Zielwert | Messweg |`
     für U5. Leitfragen: G1, G9, G10, U5.
   - **`26-werte-im-system`**, Leitfragen G2 und G11, mit der festen Tabelle
     `| EVR | Wert | Anforderung | Bedrohung | Gegenmaßnahme | gehalten durch | Schaden | Kennzahl | Zielwert | Messweg |`.
     Die Anforderungen je Wert (EVR) stehen nur hier, nicht in 24.
   - **`27-prompt-spezifikation`**, Leitfrage G12, mit der festen Tabelle
     `| Wert | Haltung | Prüffrage |`: je Kernwert, was im Prompt steht, getrennt von den Regeln.
     Eine Prüffrage darf eine Anforderung mit Schaden zusätzlich abfragen; halten müssen sie Code
     oder ein Gate (Punkt 6, `code, prompt` geht durch, `prompt` allein nicht).
   - Über jeder festen Tabelle steht eine Kommentarzeile mit dem Gate und dieser Entscheidung, wie
     in [0007](0007-termine.md). Das Glossar der Vorlage führt `EVR`, `gehalten durch` und
     `Prompt-Spezifikation` als Fachbegriffe; die Beispielzeile darunter wird beim Start eines
     Vorhabens ersetzt, die Fachbegriffe bleiben.

2. **Leitfragen G9 bis G12** im Block Gestaltung (Wortlaut im Katalog,
   [konzept.md](../konzept.md), Abschnitt 3): G9 die Werteprobe aus drei Blickwinkeln — Folgen für
   alle, auch für die, die nie davon erfahren; Pflichten unabhängig vom Ergebnis; Haltung —, G10
   Rangfolge und Widerspruch, G11 was eine Anforderung hält und ob ihre Verletzung ein Schaden wäre,
   G12 Haltung und Prüffrage je Kernwert. G11 vertieft G6 (wo eine Vorgabe gehalten wird) für die
   Werte; G6 bleibt allgemein. **G2 gehört zu 26**; seine Spalte „fließt in“ heißt „Werte im
   System, PRD 6“, in 04 und 06 steht G2 ebenfalls.

3. **Die Spalte `Schaden` ist eine Spalte, kein Schlüsselwort.** Erlaubt sind `ja` und `nein`
   (Groß-/Kleinschreibung und Hervorhebung egal), sonst nichts. Ein Schlüsselwort im Freitext von
   `Bedrohung` wäre unscharf — „kein Schaden zu erwarten“ enthielte es auch — und ließe sich nicht
   testen. Die Spalte zwingt zu einer Antwort je Anforderung, und das Gate kann sie lesen.

4. **Feste Liste für `gehalten durch`:** `code`, `gate`, `prompt`, `oberflaeche`, `mensch`,
   `betrieb`, einer oder mehrere. Die Befundzeile nennt die erlaubten Werte. **So, wie Register in
   der Praxis geschrieben sind**, wird vor dem Abgleich normiert:
   - Groß-/Kleinschreibung und umschließende Hervorhebung zählen nicht (`CODE`, `**gate**`);
   - Trenner sind `,`, `+`, `/` und das Wort `und` (`OBERFLÄCHE + BETRIEB`, `code/gate`); ein
     anderes Zeichen wie `;` oder `&` trennt nicht, der Eintrag bleibt unbekannt;
   - eine Erläuterung in Klammern hinter einem Wert fällt weg (`Code (Filter in app.py)`), auch mit
     Komma oder Schrägstrich darin;
   - `oberfläche` mit Umlaut gilt als `oberflaeche`, `hook` als `gate` — ein Hook ist eine Prüfung,
     die vor dem Ausführen greift;
   - ein Vermerk `[offen]` oder `[offen: …]` für einen geplanten Halter fällt aus dem Abgleich der
     heutigen Halter heraus; was er bewirkt, regelt Punkt 5.

   Alles andere bleibt ein unbekannter Wert — auch Tippfehler (`Oberflache`), Mehrzahl (`hooks`)
   oder „goldene Fälle“: Prüffälle vor einer Änderung halten im laufenden System nichts; was sie
   absichern, hält `gate` oder `mensch`. Die Regel `nur prompt bei Schaden` arbeitet auf den
   normierten Werten (`Prompt (Systemprompt)` allein mit `Schaden` `ja` blockiert).
   **Warum genau diese sechs:** Sie trennen, wer eine Regel durchsetzt — ein Programm (`code`), eine
   Prüfung vor dem Ausliefern oder Schreiben (`gate`), das Modell (`prompt`), die Bedienung
   (`oberflaeche`), ein Mensch, der bestätigt (`mensch`), oder die Umgebung (`betrieb`, etwa ein
   gesperrter Netzweg). Nur `prompt` hängt vom Verhalten des Modells ab; darauf kommt es in Punkt 6
   an.

5. **Geplanter Halter: Vermerk ohne Vorgang ist ein Befund, mit Vorgang eine dokumentierte Lücke.**
   - **Ohne Vorgang** gibt ein Vermerk `[offen]` oder `[offen: …]` in `gehalten durch` den eigenen
     Befund `gehalten durch offen`, nicht `unbekannter Wert`: Ein Halter, der erst kommen soll,
     hält noch nichts (`[offen: code (Sperre)]` → `gehalten durch offen`).
   - **Mit Vorgang** — `#<zahl>` oder eine Issue-URL (`…/issues/<zahl>`) im Vermerk — gibt er
     keinen Befund `gehalten durch offen`: Die Zeile sagt ausdrücklich, dass der Halter geplant ist
     und unter welchem Vorgang. Eine Zahl ohne `#` (`Sperre 123`) und ein `#` ohne Zahl sind kein
     Vorgang. Ob der Vorgang existiert oder offen ist, prüft das Gate nicht (kein Netzzugriff).
   - **Gelesen wird der Vermerk, wie er steht.** Die Nummer steht meist in der Klammer des Vermerks
     (`[offen: code (…, #123)]`); `halter_eintraege` entfernt Klammern, bevor es den Vermerk sieht.
     Die Funktion `halter_vermerke` liest deshalb die Zelle vor diesem Entfernen und liefert je
     Vermerk, ob er einen Vorgang trägt und welche Werte der festen Liste er plant — der Text im
     Vermerk vor der Klammer, normiert wie in Punkt 4 (`Code`, `hook` als `gate`, Trenner).
   - **Jeder Vermerk zählt für sich.** Stehen mehrere in einer Zelle, gibt einer ohne Vorgang
     `gehalten durch offen`, auch wenn ein anderer einen Vorgang trägt
     (`[offen: code (A, #123)] [offen: gate (B)]`).
   - **Leer-Regel.** Steht nur `offen` oder `[offen]` in der Zelle, gilt die Leer-Regel aus
     [0005](0005-gates-tabellen-und-glossar.md): `gehalten durch fehlt`. Steht nur ein Vermerk mit
     Vorgang in der Zelle (`[offen: code (…, #123)]`), ist sie nicht leer, sondern eine
     dokumentierte Lücke.
   - **Sichtbar im Export.** Der Vermerk bleibt im Ausgabedokument stehen; die Markierung `[offen]`
     wird wie jede andere nach dem Feld `markierungen` behandelt
     ([0016](0016-markierungen-im-export.md)). Kein zusätzlicher Text.
   - **Warum das den Grundsatz nicht aushebelt:** Der Grundsatz verlangt, dass eine Regel mit
     Schaden nicht still im Prompt liegt und als gehalten gilt. Die dokumentierte Lücke behauptet
     nichts als gehalten: Die Zeile sagt, dass heute nur der Prompt hält, dass ein Programm oder
     ein Gate geplant ist und unter welchem Vorgang; der Leser des Exports sieht die Lücke als
     `[offen]` mit Nummer. Was blockiert, ist die unbelegte Lücke — ein Vermerk ohne Vorgang, ein
     geplanter Halter, der selbst wieder nur der Prompt ist, und ein geplanter Mensch oder eine
     Oberfläche, die `nur prompt` nicht ersetzen (Punkt 6). Die Prüfung steht im Skript
     (`scripts/gates.py`), nicht im Skilltext.

6. **Drei Gates in `scripts/gates.py`**, je ein Unterbefehl, Befunde im Format
   `datei:zeile: <gate>: <grund>: <zeile>`, Exit 0/1/2 wie bei den übrigen. Sie wirken nur in ihrem
   Baustein, bestimmt über `baustein:` im Kopf, und nutzen die Tabellenlogik und die Leer-Regel aus
   [0005](0005-gates-tabellen-und-glossar.md). **Geprüft wird jede Zeile einer Tabelle mit Spalte
   `EVR`, die etwas enthält — mit oder ohne Kennung:** Eine Anforderung ohne Kennung umginge sonst
   alle drei Gates. Nur eine ganz leere Zeile ist keine Anforderung.
   - **`evr-vollstaendig`** in 26: Eine Zeile mit Inhalt, aber leerer Zelle `EVR` → `EVR fehlt`.
     Jede solche Zeile braucht `Bedrohung`, `Gegenmaßnahme`, `Kennzahl` und `Schaden` → sonst
     `<Spalte> fehlt`; fehlt die Spalte, `Spalte <Spalte> fehlt` an der Kopfzeile. Ein `Schaden`
     außer `ja` oder `nein` → `Schaden weder ja noch nein`. **Für diese vier Spalten und die
     Kennung gilt eine eigene, strengere Leer-Regel:** Leer ist, was nach
     [0005](0005-gates-tabellen-und-glossar.md) leer ist, und dazu `keine`, `tbd`, `n/a`
     (Groß-/Kleinschreibung egal, ein Punkt dahinter auch), nur Fragezeichen und eine Zelle aus
     bloßer Auszeichnung (`**`, `&nbsp;`, `<br>`). „Gegenmaßnahme: keine“ ist genau die Lücke, für
     die es dieses Gate gibt. Die allgemeine Leer-Regel bleibt für alle anderen Gates, wie sie ist
     (`messweg` mit Messweg `tbd` geht durch); nur ein ganzes Zellwort zählt,
     `keine Übernahme ohne Prüfung` ist Inhalt.
   - **`messweg` wirkt auch in 26.** Den Messweg prüft `messweg`, nicht `evr-vollstaendig`:
     Dieselbe Zelle gibt keine zwei Befunde. In 24 prüft `messweg` die Wirkung im Betrieb.
   - **`gehalten-durch`** in 26, auch für eine Anforderung ohne Kennung: fehlt die Spalte →
     `Spalte gehalten durch fehlt`; leere Zelle → `gehalten durch fehlt`; ein Eintrag außerhalb der
     Liste → `unbekannter Wert <eintrag>`; ein Vermerk ohne Vorgang → `gehalten durch offen`
     (Punkt 5). Ist `Schaden` `ja` und bleibt nach dem Zusammenzählen `prompt` der einzige Halter →
     `nur prompt bei Schaden (Grundsatz: Regel mit Schaden ist Code)`. Gezählt werden die heutigen
     Halter und aus den Vermerken **mit Vorgang** die geplanten `code`, `gate` und `prompt`; ein
     geplantes `mensch`, `oberflaeche` oder `betrieb` zählt hier nicht:
     - `prompt, [offen: code (Sperre, #123)]` → kein Befund;
     - `prompt, [offen: mensch (#123)]` → `nur prompt bei Schaden`, aber kein
       `gehalten durch offen`; ebenso ein geplantes `oberflaeche` oder `betrieb`;
     - `[offen: prompt (#123)]` allein → `nur prompt bei Schaden`: Auch wenn der Vorgang umgesetzt
       ist, hielte nur der Prompt;
     - `prompt, [offen: code (Sperre)]` ohne Vorgang → beide Befunde.

     Bei `Schaden` `nein` geht `prompt` allein durch. Ist `Schaden` leer oder ungültig, meldet das
     `evr-vollstaendig`, nicht dieses Gate ein zweites Mal.
   - **`rangfolge-vollstaendig`** in 24: Jede Zeile mit `Wert` braucht einen `Rang` → sonst
     `Rang fehlt` bzw. `Spalte Rang fehlt`; der Rang ist eine ganze Zahl ab 1 → sonst
     `Rang keine ganze Zahl ab 1`; kein Rang doppelt → sonst `Rang <n> doppelt, auch Zeile <m>` an
     der späteren Zeile.
   - **Abgleich mit 26.** Liegt im selben Ordner eine `26-werte-im-system.md` (Baustein laut Kopf),
     muss jeder Wert aus ihrer Spalte `Wert` in der Wertetabelle von 24 stehen → sonst
     `Wert nicht in der Rangfolge` **an der Zeile in 26**. Gleich ist ein Wert bei gleichem Text,
     ohne Rücksicht auf Groß-/Kleinschreibung, Hervorhebung und Leerraum. Der Abgleich braucht den
     Pfad: Die Gate-Funktion bekommt den Text, der Aufruf in `run_gate` sucht den Partner. Er läuft,
     gleich welcher der beiden Bausteine geprüft wird — so meldet ihn `create` schon beim
     Gate-Aufruf für 26, wenn 24 vorher gefüllt wurde —, und steht nur einmal da, wenn beide im
     Aufruf liegen. Damit der Abgleich nicht still ausfällt, gibt eine EVR-Tabelle in 26 ohne
     Spalte `Wert` `Spalte Wert fehlt`, eine Anforderung ohne Wert `Wert fehlt` — auch eine ohne
     Kennung.
   - `GATES` führt die drei hinter `termin`; `alle` führt sie mit aus
     ([0011](0011-gespraech-und-befehle.md)).

7. **Die Spalten `Rang`, `EVR` und `Wert` haben Ausnahmen vom Gate `zahl`** — in einer Tabelle nach
   [0005](0005-gates-tabellen-und-glossar.md), wie eine Listennummer
   ([0004](0004-gates-aufruf-und-ausnahmen.md)):
   - **`Rang`:** eine Zelle, die nur eine ganze Zahl enthält (umschließende Hervorhebung erlaubt) —
     eine Reihenfolge, keine Messung —, und nur in einer Tabelle, die auch eine Spalte `Wert` hat.
     `1.5`, `2 von 3`, `Rang 1` im Fließtext oder `| Schritt | Rang |` mit `5000` bleiben Befunde.
   - **`EVR`:** eine Kennung am Zellanfang: ein bis vier Großbuchstaben, ein Bindestrich oder
     keiner, ein bis drei Ziffern, danach endet das Wort — `EVR-01`, `E2`, `W-3`, `BW-07`,
     `ABCD-123`. Die Kürzel-Ausnahme des Gates `zahl` deckt nur Buchstaben direkt vor Ziffern;
     `EVR-01` gäbe sonst in jeder Zeile einen Befund. Keine Kennung sind `Umsatz-2026`,
     `Budget-5000`, `EVR-1234`, `ABCDE-1`, `EVR-01:`, `E2.5`, `EVR-01a`, `evr-01`.
   - **`Wert`:** dieselbe Kennung am Zellanfang (`BW-07 Beispielwert Sorgfalt`), aber nur in einer
     Tabelle, die auch eine Spalte `EVR`, `Rang` oder `Prüffrage` hat — also in den festen Tabellen
     von 26, 24 und 27. Eine Spalte `Wert` gibt es auch anderswo, etwa für eine Einstellung
     (`| Einstellung | Wert |`); dort bleibt jede Ziffer ein Befund.

   Ausgenommen ist nur die Zahl bzw. die Kennung am Anfang dieser Zelle; eine Zahl dahinter oder in
   einer anderen Zelle derselben Zeile braucht ihre Markierung, eine Kennung im Fließtext oder in
   einer anderen Spalte auch. Die Ausnahmen hängen an der Spalte, nicht am Baustein, weil
   `zusammenstellen.py` den fertigen Text ohne Kopf prüft. Dass ein Vorgang im Vermerk `[offen: …]`
   für `zahl` keine Zahl ist, regelt [0004](0004-gates-aufruf-und-ausnahmen.md).

8. **Zusammenstellen.** `scripts/zusammenstellen.py` prüft je Baustein auch `evr-vollstaendig`,
   `gehalten-durch` und `rangfolge-vollstaendig` ([0009](0009-zusammenstellen.md)). Den Abgleich
   24 ↔ 26 macht es nur, wenn **beide in der Zusammenstellung** stehen: Ein Baustein, der nicht
   ausgegeben wird, hält die Ausgabe nicht an. Im Ordner prüft ihn `gates.py alle` ohnehin.

9. **Sichten.** 26 hat `[intern, auftraggeber]`, 27 `[intern]`. `intern.yaml` nimmt 26 und 27
   auf, `auftraggeber.yaml` nur 26, `endkunde.yaml` keinen der beiden. 26 ist wie 24 für den
   Endkunden vorläufig gesperrt ([konzept.md](../konzept.md), Abschnitt 8): Bedrohung und
   Gegenmaßnahme je Anforderung sind eine Angriffsfläche. 27 bleibt bei der internen Sicht, weil
   Haltung und Prüffrage den Prompt beschreiben. Prüfung und Leckprüfung laufen wie in
   [0009](0009-zusammenstellen.md).

10. **Keine eigenen internen Begriffe für 26 und 27.** „Prompt-Spezifikation“ und „Prüffrage“ stehen
    nicht in `vorlage/intern-begriffe.txt`: Für sich verraten sie nichts; was 27 enthält, hält die
    Sicht von 27 aus Kundenfassungen heraus. Als interne Begriffe blockierten sie dagegen harmlose
    Sätze in 26, etwa dass eine Anforderung durch den Prompt gehalten wird — 26 geht an den
    Auftraggeber.

11. **Gespräch.** `skills/create/SKILL.md`, Abschnitt „Was im Gespräch gilt“: Bei G9 fragt der
    Skill die drei Blickwinkel einzeln, je als eigene Frage, und danach, ob daraus ein fehlender
    Wert folgt. Bei G10 fragt er an einem Fall, welcher Wert gewinnt. Bei G11 fragt er nach, wenn
    eine Anforderung mit Schaden nur durch den Prompt gehalten werden soll: warum nicht im Code oder
    in einem Gate, und was dafür fehlt. Die Regel selbst hält das Gate; der Skilltext nennt keine
    Grenze, die nur er durchsetzen würde.

12. **`review`.** Die Fragen kommen aus `scripts/leitfragen.py`
    ([0013](0013-review-gegen-leitfragen.md)); G9 bis G12 gehören dort zum Block Gestaltung und
    erscheinen ohne Schalter und mit `--gestaltung`.

## Alternativen

- **Schaden als Schlüsselwort in `Bedrohung`.** Verworfen, siehe Punkt 3.
- **Die EVR-Spalten in 24 führen statt in einem eigenen Baustein.** Verworfen: 24 trüge dann
  Werte, Rangfolge, Wirkung im Betrieb und Anforderungen mit zehn Spalten; die Frage „was hält die
  Regel“ gehört zum System (SDD), nicht zur Wertekette. Ein eigener Baustein bekommt eigene
  Leitfragen und lässt sich je Sicht freigeben.
- **Haltung und Prüffrage als Spalten in 26.** Verworfen: Sie gelten je Kernwert, nicht je
  Anforderung, und gehören in den Prompt, nicht zu den Regeln; dazu bekommt 27 nur die interne
  Sicht.
- **`gehalten durch` als freier Text.** Verworfen: „steht im Systemprompt und wird geprüft“ ließe
  offen, ob ein Programm prüft; die feste Liste macht `prompt` allein erkennbar.
- **`prompt` allein auch bei leerem oder ungültigem `Schaden` blockieren.** Verworfen: Das gäbe
  einen zweiten Befund für eine Lücke, die `evr-vollstaendig` schon meldet, mit einer irreführenden
  Begründung. Sobald `Schaden` `ja` ist, greift die Regel.
- **Der Abgleich nur vom Baustein 24 aus.** Verworfen: Der Gate-Aufruf für 26 allein, wie ihn
  `create` nach jedem Baustein macht, sähe den fehlenden Wert erst am Ende.
- **Den Rang mit `[Annahme]` markieren lassen und das Gate die Markierung abziehen lassen.**
  Verworfen: Ein Rang ist keine Messung; eine Markierung behauptete eine Unsicherheit, die es nicht
  gibt.
- **Jeden geplanten Halter als Befund werten, auch mit Vorgang.** Verworfen: Ein bestehendes System
  ließe sich mit seinen Lücken nicht für den Auftraggeber exportieren; es bliebe nur, einen
  Halter zu behaupten oder die Anforderung zu streichen.
- **Lücke als eigene Spalte `geplant`.** Verworfen: ändert die feste Tabelle von 26 und jedes
  bestehende Vorhaben; der Vermerk `[offen: …]` steht dort schon und ist im Export erkennbar.
- **Geplante Halter nur in der Sicht `auftraggeber` durchlassen.** Verworfen: Der Befund hinge an
  der Sicht statt an der Zeile; in `gates.py alle` blockierte dieselbe dokumentierte Lücke weiter.
- **Jeden geplanten Halter mit Vorgang `nur prompt` aufheben lassen.** Verworfen: Ein geplanter
  Mensch oder eine Oberfläche machen aus einer Regel mit Schaden keinen Code (Punkt 6).
- **Vorgang gegen GitHub prüfen.** Verworfen: Gates laufen ohne Netz; ob ein Vorgang offen ist,
  gehört nicht in die Prüfung des Texts.

## Folgen

- **Ein Vorhaben bekommt Befunde in 24 und 26**, bis es die festen Tabellen hat: Eine Wertetabelle
  ohne Rang gibt `rangfolge-vollstaendig`, eine EVR-Tabelle in 26 ohne die festen Spalten
  `evr-vollstaendig`, `gehalten-durch` und `messweg`. Stehen die Anforderungen als Fließtext in 24,
  meldet kein Gate etwas, und 26 fehlt; die Dateien legt `anlegen.py` nicht nach
  ([0011](0011-gespraech-und-befehle.md)). Das ist gewollt: Eine Anforderung mit Schaden, die nur
  der Prompt hält, soll nicht still weiterlaufen.
- Ein bestehendes System lässt sich mit seinen Lücken für den Auftraggeber exportieren, wenn jede
  Lücke einen Vorgang hat. Eine Lücke ohne Vorgang hält die Ausgabe an.
- Die Gates prüfen, dass die Spalten gefüllt sind, dass `gehalten durch` aus der Liste stammt und
  dass jeder Wert einen Rang hat — nicht, ob eine Gegenmaßnahme wirkt, ob `gehalten durch` stimmt
  oder ob `Schaden` richtig eingeschätzt ist. `gehalten durch` aus dem Code abzuleiten, gehört nicht
  dazu. Ob ein Vorgang existiert, offen ist oder den Halter tatsächlich bringt, prüft kein Gate;
  auch kein Abgleich mit `22-offene-punkte`.
- Ob 24 die Wertetabelle oder 26 überhaupt eine Tabelle hat, prüfen die Gates nicht; die festen
  Spalten kommen über die Vorlage. Eine Tabelle mit anderen Spaltennamen sehen sie nicht.
- Ein Wert, der in 27 steht, aber nicht in 24, fällt keinem Gate auf; 27 hat kein Gate.
- **Nicht geprüft, bewusst offen:**
  - **Wert per Kennung.** Nennt die EVR-Tabelle einen Wert nur über seine Kennung (`BW-07`),
    während 24 Kennung und Namen führt, gibt der Abgleich `Wert nicht in der Rangfolge`: Er
    vergleicht den ganzen Text. Ein Abgleich über die Kennung wäre eine Erweiterung von Punkt 6.
  - **Jeder Wert mit mindestens einer EVR.** Geprüft wird nur die Richtung 26 → 24. Ob jeder Wert
    der Rangfolge in 26 eine Anforderung hat, prüft kein Gate; ein Wert, der bewusst zuletzt steht
    und keine Anforderung braucht, müsste dann ausdrücklich so gekennzeichnet werden.
- `tests/test_gates_teil3.py` prüft die drei Gates, die Schreibweisen von `gehalten durch`, die
  dokumentierte Lücke mit und ohne Vorgang, `prompt` mit geplantem `code`/`gate`, die Sonderfälle
  (geplanter Halter außer Code, mehrere Vermerke), die Issue-URL, `messweg` in 26 und die Spalten
  `Rang`, `EVR` und `Wert` im Gate `zahl`; `tests/test_gates_teil2.py` die Tabellen der Vorlage,
  `tests/test_create.py` den Lauf in `alle`, den Skilltext und die Bausteine 24, 26 und 27 im
  Beispielvorhaben, `tests/test_zusammenstellen.py` Sichten, Zusammenstellungen, Gates je Baustein
  und den Export für den Auftraggeber mit dokumentierter Lücke (Exit 0, Vermerk im Markdown) und
  ohne Vorgang (Exit 1), `tests/test_vorlage.py` Bausteine, Köpfe, Tabellen, Glossar und G9 bis
  G12 in Katalog und Zuordnung, `tests/test_leitfragen.py` und `tests/test_review.py` die Zahl der
  Fragen.
