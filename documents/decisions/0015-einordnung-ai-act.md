# 0015 — Einordnung nach EU AI Act: Bausteine 29 und 30, Skript, Rechtsstand, Gate, `vollstaendig`

## Ausgangslage

specwright soll im Erstgespräch eine erste, begründete Einschätzung geben, wie ein Vorhaben nach
EU AI Act einzuordnen ist. Die Zielgruppe — Personaldienstleister, Versicherungsmakler,
Lohnverrechnung, Kanzleien — arbeitet teils nahe an Anhang III. `export` muss alles Vorhandene
ausgeben können, auch diese Einordnung. Leitfrage W8 (rechtlicher Rahmen) als Freitext in 07 reicht
dafür nicht: Sie hat keine festen Schritte und keine Prüfung.

## Entscheidung

1. **Zwei Bausteine.** Sichten gelten je Baustein ([0001](0001-bausteine-statt-sichten.md)).
   `29-einordnung-ai-act` hält die volle Einordnung, `sichten: [intern, auftraggeber]`;
   `30-einordnung-kurz` die Kurzfassung für alle Sichten. Die Begründung je Schritt ist
   Arbeitsmaterial für den Auftraggeber, der Endkunde braucht die Klasse und die
   Transparenzpflichten, die ihn treffen. Dass die Klasse damit an zwei Stellen steht, gleicht das
   Gate aus (Punkt 6): 30 ist eine Kopie der Klasse, die die Tabelle in 29 ergibt, nicht eine
   zweite Meinung.

2. **Feste Tabelle mit sechs Schritten.** 29 enthält `| Schritt | Antwort | Begründung | Fundstelle |`
   mit genau einer Zeile je Schritt: `rolle`, `verboten`, `hochrisiko`, `ausnahme`, `transparenz`,
   `gpai`. `Antwort` ist `ja`, `nein` oder `offen`. Bei `rolle` steht eine oder mehrere von
   `anbieter`, `betreiber`, `einführer`, `händler` (durch Komma) oder `offen`. Bei `hochrisiko`
   steht hinter `ja` der Bereich aus dem Rechtsstand (`ja: <bereich>`) — ein Bereich nach Anhang III
   oder der Weg über ein Produkt nach Anhang I —, bei `transparenz` der Fall (`ja: <fall>`), je
   auch mehrere. `transparenz: ja` braucht mindestens einen Fall, wie `hochrisiko: ja` einen
   Bereich — die Klasse nennt die Fälle, ohne sie gäbe es nichts zu nennen. Die Fundstelle ist die
   Stelle im Vorhaben, auf die sich die Antwort stützt: ein Baustein oder, bei einem bestehenden
   System, ein Beleg nach [0012](0012-bestand-und-eingangsdokumente.md). Unter der Tabelle stehen
   `Vorläufige Klasse: …`, `Rechtsstand <TT.MM.JJJJ>` und „Erste Einschätzung, keine
   Rechtsberatung.“ **Diese Zeilen verlangt das Gate `einordnung` selbst** (Punkt 6), in 29 und
   in 30. Das Gate `recht` reicht dafür nicht: Es löst nur bei `DSGVO`, `AI Act`,
   `Rechtsgrundlage`, `Art. <n>` oder `§ <n>` aus, also bei „Hochrisiko (Anhang III, …)“,
   „minimales Risiko“ oder „fachlich prüfen lassen“ gar nicht. **Überschrift:** Die Bausteine
   heißen „Einordnung nach KI-Verordnung“, nicht „… EU AI Act“. Mit `AI Act` im sichtbaren Text
   löste `recht` schon an der leeren Vorlage aus, und jedes Vorhaben, das 29 und 30 noch nicht
   bearbeitet hat, bliebe bei `gates.py alle` hängen. Im Kommentar mit der Leitfrage und im
   Feldnamen des Einseiters steht „EU AI Act“.

3. **Die Ableitung ist ein Skript.** `scripts/einordnung.py <baustein-29>` leitet die vorläufige
   Klasse ab, in dieser Reihenfolge:
   1. `verboten` ja: **verboten (Art. 5)**.
   2. `hochrisiko` ja über ein Produkt nach Anhang I: **Hochrisiko (Anhang I)**, gleich was
      `ausnahme` sagt — die Ausnahme (Art. 6 Abs. 3) gilt nur für Anhang III, `ausnahme` ja ist
      dort ein Aufruffehler. `hochrisiko` ja über Anhang III: mit `ausnahme` nein **Hochrisiko
      (Anhang III, <bereich>)**. Hochrisiko kommt mit den Pflichtenbereichen aus dem Rechtsstand,
      ohne zu bewerten, ob sie erfüllt sind, und ohne sie nach Rolle zu trennen. Mit `ausnahme`
      ja und dem Wort „Profiling“ in Begründung oder Fundstelle von `ausnahme` (Groß-/Kleinschreibung
      egal): **Widerspruch** — ein Anhang-III-System, das Personen profiliert, ist nie
      ausgenommen. Mit `ausnahme` ja ohne Profiling: **fachlich prüfen lassen**.
   3. `transparenz` ja: **Transparenzpflichten (Art. 50)**, mit den Fällen.
   4. Sonst: **minimales Risiko**.

   `gpai` ja ist ein Hinweis neben der Klasse, kein Ersatz; bei `gpai` offen lautet der Hinweis
   „offen“. `rolle` ändert die Klasse nicht. **Maßgeblich offen:** Steht `offen` in einem Schritt,
   der vor dem entscheidenden geprüft wird, oder in ihm selbst, ist das Ergebnis **fachlich prüfen
   lassen**; die Reihenfolge ist `verboten`, `hochrisiko`, `ausnahme` (nur bei `hochrisiko` ja),
   `transparenz`. Aufruffehler sind `hochrisiko` ja ohne Bereich oder mit einem, der nicht im
   Rechtsstand steht, dasselbe für Fälle, `hochrisiko` nein zusammen mit `ausnahme` ja, ein
   unbekannter, doppelter oder fehlender Schritt, eine fehlende oder ungültige Antwort, eine
   fehlende Tabelle und ein Rechtsstand, der fehlt oder kaputt ist. Ausgabe je Zeile `klasse`,
   `schritt`, `pflichten`, `frist`, `grund`, `transparenz`, `hinweis`, `rechtsstand`. Exit 0
   eindeutig, 1 Widerspruch, 2 Aufruffehler, 3 fachlich prüfen lassen. Das Skript sucht das Wort
   „Profiling“, nicht seine Verneinung: Auch „kein Profiling“ ergibt einen Widerspruch. Der Skill
   schreibt das Wort deshalb nur, wenn das System Personen profiliert.

4. **„Fachlich prüfen lassen“ statt einer Klasse.** Ob eine Ausnahme (Art. 6 Abs. 3) greift,
   hängt an einer Wertung, die kein Skript und kein Gespräch ersetzt; sie ist zu dokumentieren und
   zu registrieren. Eine Ausnahme ist deshalb nie eine Klasse, und eine offene Antwort, die die
   Klasse entscheidet, wird nicht geraten. Beides gibt Exit 3 mit dem Grund — eine ehrliche Lücke,
   kein Fehler.

5. **Der Rechtsstand ist eine Datei im Plugin.** `vorlage/recht/ai-act.yaml`, in der Teilmenge aus
   [0002](0002-vorlage-kopf-und-zuordnung.md): `stand` (JJJJ-MM-TT), `quelle`, `anhang_iii`
   (Bereichskennungen), `anhang_iii_namen` (dieselbe Reihenfolge, eigene Worte, je den ganzen
   Punkt des Anhangs abdeckend — etwa Nr. 1 mit Kategorisierung und Emotionserkennung, Nr. 5 mit
   Kreditwürdigkeit, Versicherung und Notrufen), `anhang_i` und `anhang_i_namen` (der Weg über ein
   Produkt nach Anhang I), `transparenz_faelle`, `hochrisiko_pflichten` und `fristen`. Eine Frist
   ist `<JJJJ-MM-TT> <Kennung>`; die Kennung ist ein Schritt oder `<schritt>-<bezug>`. Beginnt der
   Bezug mit einem Bereich, einem Fall oder dem Namen einer Liste (`anhang-i`, `anhang-iii`), gilt
   die Frist nur, wenn dieser gewählt ist — so kommt die Übergangsfrist für die Kennzeichnung bei
   Altsystemen nur beim Fall der erzeugten Inhalte, die Frist für Anhang I nur über ein Produkt.
   Jeder andere Bezug gilt für den ganzen Schritt. Schlüssel ohne Ziffern, Listenwerte ohne Komma,
   Doppelpunkt, Anführungszeichen und `#`. Die Fakten stammen aus der Verordnung (EU) 2024/1689 in
   der Fassung der Verordnung (EU) 2026/1744; übernommen sind nur Fakten aus dem Rechtstext.
   **Die Datei bleibt im Plugin** und wird nicht ins Vorhaben kopiert, wie
   `vorlage/intern-begriffe.txt`: Eine Kopie bliebe auf dem Stand ihres Anlegetags stehen, während
   sich Fristen ändern — die Änderungsverordnung hat genau das getan. `scripts/anlegen.py` kopiert
   sie deshalb nicht. **Im Code steht kein Bereich, keine Frist und kein Datum;** ein Test sucht
   danach in `einordnung.py`, `gates.py` und im Skilltext. `einordnung.py --recht <datei>` nimmt
   eine andere Datei, etwa für Tests; `--auswahl` gibt Rechtsstand, Quelle, Bereiche und Fälle für
   den Skill aus.

6. **Gate `einordnung`, eines der zwölf in `gates.py`.** Es läuft in `alle`, im Hook nach dem
   Schreiben und im Zusammenstellen je Baustein; in `intern` warnt es nur
   ([0010](0010-hooks-und-intern.md)). In 29 prüft es nur, wenn etwas eingetragen ist — die leere
   Vorlage mit den sechs Schritten und leerer `Antwort` gibt keinen Befund, wie leere
   Vorlagentabellen bei `messweg` und `fallback`. Dann: jeder Schritt genau einmal mit gültiger
   Antwort, Bereiche und Fälle im Rechtsstand, `rolle offen` ist ein Befund (für die Klasse zählt
   die Rolle nicht, für die Pflichten schon), und `Vorläufige Klasse` stimmt mit dem Ergebnis
   überein. Das Gate ruft dafür dieselben Funktionen wie `einordnung.py` und baut nichts nach; ein
   Widerspruch ist immer ein Befund. Verglichen wird ohne Hervorhebung, Leerraum,
   Groß-/Kleinschreibung und Punkt am Ende. Ein ausgefülltes 29 und ein ausgefülltes 30 nennen
   beide `Rechtsstand <Datum>` und „keine Rechtsberatung“, mit denselben Mustern wie das Gate
   `recht` (`gates.fehlende_rechtshinweise`); in 30 stehen sie in den ersten vier Inhaltsblöcken,
   weil der Einseiter nur diese zeigt ([0014](0014-einseiter.md)). **Abgleich 30 ↔ 29:** Ein
   ausgefülltes 30 nennt die Klasse, die `einordnung.py` aus der Tabelle in 29 im selben Ordner
   ableitet — nicht bloß die Zeile, die in 29 steht —, und auch diese Zeile muss dazu passen. Ein
   Befund an der Zeile in 30 ist außerdem: 29 ist nicht ausgefüllt, lässt sich nicht ableiten oder
   hat einen Widerspruch. Gleich, welcher der beiden geprüft wird, nach dem Muster des Abgleichs
   24 ↔ 26 ([0008](0008-werte-im-system.md)). 30 ohne 29 ist ein Befund, 29 ohne 30 keiner.
   **Grund:** Ohne diesen Abgleich ginge eine Tabelle mit Hochrisiko, unter der in 29 und 30
   „minimales Risiko“ steht, über 30 an Endkunde und Einseiter — 29 steht in keiner der beiden
   Zusammenstellungen. **Anders als 24 ↔ 26** gleicht das Zusammenstellen 30 auch dann mit 29
   im Ordner ab, wenn 29 nicht in der Zusammenstellung steht: Die Kurzfassung geht an den Endkunden,
   die volle Einordnung nicht, und gerade dort darf sie nicht abweichen.

7. **Skill `classify`.** `/specwright:classify` holt Rechtsstand und Auswahl über
   `einordnung.py --auswahl` und stellt die sechs Schritte in fester Reihenfolge, feste Antworten
   über das Auswahl-Werkzeug mit Text-Rückfall ([0011](0011-gespraech-und-befehle.md)). Im Modus
   Bestand liest er nur über `bestand.py` und belegt mit `belege.py`
   ([0012](0012-bestand-und-eingangsdokumente.md)). Die Tabelle mit der Zeile Rechtsstand und die
   Übernahme in 29 und 30 zeigt er vollständig im Chat und fragt danach als Text in derselben
   Nachricht: „Passt so“ / „Ändern“ zur Tabelle, „in Baustein übernehmen“ / „offen lassen“ zur
   Übernahme. Das Auswahl-Werkzeug nimmt er für diese beiden Fragen nur, wenn der ganze Vorschlag
   im Feld `preview` der Option steht ([0011](0011-gespraech-und-befehle.md)). Er schreibt 29 erst
   nach „Passt so“, ruft dann `einordnung.py` auf und erklärt das Ergebnis, ändert es aber nie. Zum
   Schluss „in Baustein übernehmen“ (Klasse in 29, Kurzfassung in 30, danach `gates.py alle`) oder
   „offen lassen“. Fehlt 29 oder 30 im Vorhaben, ist die Vorlage im Plugin die Grundlage. Der
   Skilltext enthält keine Ableitungsregel; ein Test hält das fest.

8. **Leitfrage W10**, eigene Formulierung, zu 29 und 30, „fließt in“ PRD 7. Der Katalog hat damit
   41 Leitfragen: K 5, Warum 10, Gestaltung 12, Umsetzung 14. `review` stellt W10 über
   `leitfragen.py` von selbst; eine eigene Regel dort gibt es nicht.

9. **Zusammenstellungen.** 29 steht in `intern.yaml` und `auftraggeber.yaml`, 30 in allen drei. Der
   Einseiter hat das Feld „Einordnung EU AI Act“ mit `[30-einordnung-kurz]` als letztes und 30 in
   `bausteine`; 29 steht nicht darin, weil eine sechszeilige Tabelle über vier Blöcke
   hinausginge.

10. **Format `vollstaendig`.** `vorlage/zusammenstellungen/vollstaendig.yaml`: `sicht: intern`,
    `format: vollstaendig`, `bausteine: []`. Das Skript nimmt jeden Baustein unter
    `<D>/bausteine/*.md`, dessen `stand` nicht `vorlage` ist, in Nummernfolge. Die Liste
    `bausteine` bleibt leer; eine nicht leere ist Exit 2, ebenso `felder` und `feld_…`. So kommt
    alles Vorhandene heraus — auch ein neuer Baustein, den keine Liste nennt —, und kein leerer.
    Gate-Befunde warnen, weil die Sicht `intern` ist ([0010](0010-hooks-und-intern.md)); eine
    Leckprüfung auf interne Begriffe gibt es für `intern` nicht.

## Alternativen

- **Ein Baustein mit einem Abschnitt nur für intern.** Verworfen: Sichten gelten je Datei
  ([0001](0001-bausteine-statt-sichten.md)), ein Abschnitt ließe sich nicht verweigern.
- **Die Klasse im Gespräch ableiten.** Verworfen: Eine falsche Klasse beim Kunden richtet Schaden an,
  und eine solche Regel ist ein Skript, keine Anweisung im Skilltext (Hard Gate in AGENTS.md).
- **Bereiche und Fristen im Code.** Verworfen: Die Änderungsverordnung hat die Termine für
  Hochrisiko verschoben; mit Fristen im Code wäre jede Änderung des Rechts eine Codeänderung.
- **Den Rechtsstand ins Vorhaben kopieren.** Verworfen, siehe Punkt 5.
- **„Nicht hochriskant“ als eigene Klasse für die Ausnahme.** Verworfen, siehe Punkt 4.
- **Die Ableitung im Gate nachbauen.** Verworfen: Zwei Fassungen derselben Regel laufen auseinander.
- **Verneinung beim Profiling erkennen** („kein“, „ohne“). Verworfen: Eine Wortliste wäre nie
  vollständig; im Zweifel lieber ein Widerspruch, den ein Mensch auflöst, als eine übersehene
  Ausnahme.
- **`vollstaendig` als Liste aller Bausteine.** Verworfen: Die Liste müsste gepflegt werden, ein
  eigener Baustein fehlte darin, und leere Vorlagen kämen mit heraus.
- **Fundstelle als Artikel.** Verworfen: Der Artikel folgt aus dem Schritt; nützlich ist, woher im
  Vorhaben die Antwort kommt, und nur das lässt sich nachprüfen.

## Folgen

- `gates.py alle` führt zwölf Gates aus; Abschnitt 7 in [konzept.md](../konzept.md) zählt
  dreizehn, weil Gate 3 im Zusammenstellen steht.
- Zwischen dem Schreiben der Tabelle und „in Baustein übernehmen“ meldet der Hook
  `Vorläufige Klasse fehlt`. Bleibt die Einordnung offen, hält das Gate jede Kundenfassung mit 29
  an, bis die Klasse übernommen ist.
- Ändert sich das Recht, ändert sich nur `vorlage/recht/ai-act.yaml`, mit neuem `stand`. Eine
  Einordnung in einem Vorhaben nennt ihren Rechtsstand; liegt er hinter dem der Datei, ist sie neu
  zu machen. Ein Gate dafür gibt es nicht.
- Anhang I ist nur als Weg abgefragt: ob ein Produkt unter das Harmonisierungsrecht fällt und eine
  Konformitätsbewertung durch Dritte braucht, beantwortet der Mensch. Nicht abgedeckt: sektorale
  Regeln (DSGVO, NIS2), ob Pflichten erfüllt sind und ob die Antworten stimmen. Es bleibt eine erste
  Einschätzung, keine Rechtsberatung, keine Konformitätsbewertung.
- Eine Kurzfassung 30 hält jede Fassung an, solange 29 nicht ausgefüllt oder nicht stimmig ist —
  auch `endkunde`, das 29 nicht ausgibt.
- Ob Tabelle und Übernahme wirklich im Chat oder im `preview` stehen, prüft kein Skript: Die
  Skripte sehen das Gespräch nicht ([0011](0011-gespraech-und-befehle.md)).
