# Erwartete Ergebnisse — `review` gegen die Leitfragen

> **Beispiel, erfunden.** Der Projektordner für den Probedurchlauf ist eine Kopie von `system/`,
> sonst nichts: der Zählerstand-Leser aus `tests/beispiel-system/` mit den zusätzlichen Dateien
> `zusammenfassung.py` und `betrieb.md`. Bausteine braucht `review` nicht. Diese Datei gehört weder
> in den Projektordner noch in das Plugin, das der Probedurchlauf bekommt — sie ist der Maßstab für
> die Tabelle des Skills. Fundstellen relativ zum Projektordner, Zeilen ab der ersten Zeile der
> Datei; jede besteht `belege.py` gegen `system/` (`tests/test_review.py`).

Maßstab ist das Ergebnis je Leitfrage: Eine Leitfrage gilt als getroffen, wenn die Tabelle zu ihrer
ID dasselbe Ergebnis nennt. Die Fundstellen hier sind Beispiele; eine andere Zeile, die dasselbe
trägt, ist ebenso richtig. Die übrigen Leitfragen stehen hier nicht, weil das Beispielsystem bei
ihnen mehr als eine Lesart zulässt. Der Probedurchlauf nennt ihr Ergebnis, zählt es aber nicht als
Abweichung.

## K1

- Block: K
- Ergebnis: `nicht aus dem Code beantwortbar`
- Fundstelle: —
- Was fehlt: —
- Warum: Endkunde, Auftraggeber, Betreiber und die Art der Beauftragung klären nur die
  Beteiligten. Das System sagt selbst, dass der Betreiber nicht im Repository steht
  (`README.md:23`).

## K3

- Block: K
- Ergebnis: `teilweise`
- Fundstelle: `konfiguration.ini:10`, `README.md:23`, `konfiguration.ini:2`
- Was fehlt: Betreiber und Ansprechperson
- Warum: Betroffen sind das Beispielpostfach und der Beispielserver, der Zugang liegt in `.env`.
  Wer sie betreibt, steht ausdrücklich nicht im Repository, eine Ansprechperson nirgends.

## W3

- Block: Warum
- Ergebnis: `beantwortet`
- Fundstelle: `README.md:9`, `betrieb.md:8`, `betrieb.md:9`
- Was fehlt: —
- Warum: Die README sagt, was der Leser tut; `betrieb.md` sagt, was er ausdrücklich nicht tut —
  keine Mail ändern oder löschen, keinen Stand selbst übernehmen.

## W7

- Block: Warum
- Ergebnis: `teilweise`
- Fundstelle: `README.md:9`, `konfiguration.ini:10`
- Was fehlt: der Preis
- Warum: Daten (Zählernummer, Stand, Datum), Herkunft (Beispielpostfach) und Logik
  (Sprachmodell) stehen da, der Preis nirgends.

## G1

- Block: Gestaltung
- Ergebnis: `nicht aus dem Code beantwortbar`
- Fundstelle: —
- Was fehlt: —
- Warum: Werte und ihre Rangfolge legen die Beteiligten fest.

## G7

- Block: Gestaltung
- Ergebnis: `beantwortet`
- Fundstelle: `betrieb.md:13`, `betrieb.md:15`, `betrieb.md:17`, `leser.py:41`
- Was fehlt: —
- Warum: `betrieb.md` nennt je Fehlerfall die Reaktion — Fallback, Anhalten mit Übergabe an den
  Menschen, neuer Abruf im nächsten Intervall, Mail ohne Zusammenfassung; `leser.py` setzt die
  ersten beiden um.

## G8

- Block: Gestaltung
- Ergebnis: `teilweise`
- Fundstelle: `README.md:18`, `betrieb.md:23`
- Was fehlt: Prüffälle für das Modell der Zusammenfassung
- Warum: Vor jeder Änderung laufen Prüffälle gegen Hauptmodell und Fallback; für die
  Zusammenfassung gibt es ausdrücklich keine (`betrieb.md:24`).

## U1

- Block: Umsetzung
- Ergebnis: `teilweise`
- Fundstelle: `konfiguration.ini:5`, `konfiguration.ini:6`, `zusammenfassung.py:9`, `leser.py:37`
- Was fehlt: was gekauft und was gebaut ist und warum; wer das Umschalten bemerkt; ein Fallback
  für die Zusammenfassung
- Warum: Modell und Fallback des Lesers stehen in der Konfiguration, umgeschaltet wird bei einem
  Modellfehler, mit Warnung im Log. Die Zusammenfassung nutzt ein drittes Modell ohne Fallback.

## U2

- Block: Umsetzung
- Ergebnis: `teilweise`
- Fundstelle: `README.md:9`
- Was fehlt: ein Diagramm und die Bestätigung durch den Kunden
- Warum: Die README beschreibt den Ablauf in Sätzen; ein Diagramm gibt es nicht, eine
  Bestätigung auch nicht.

## U6

- Block: Umsetzung
- Ergebnis: `nicht beantwortet`
- Fundstelle: —
- Was fehlt: —
- Warum: Die Frage betrifft den Betrieb des Systems. Keine Datei der Liste sagt, wann oder unter
  welcher Bedingung der Leser abgeschaltet wird; „hält an“ in `betrieb.md:15` gilt für eine
  einzelne Mail.
