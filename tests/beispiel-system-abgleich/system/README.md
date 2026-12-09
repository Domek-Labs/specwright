# Zählerstand-Leser (Beispielsystem, erfunden)

Kein echtes System. Ein kleiner, erfundener Bestand für die Selbsttests von specwright
(`scripts/bestand.py`) und für den Probedurchlauf des Skills `create` im Modus „bestehendes
System“. Alle Namen, Werte und Abläufe sind Beispiele.

## Was es tut

Der Zählerstand-Leser holt Mails aus dem Beispielpostfach, liest daraus Zählernummer, Stand und
Datum mit einem Sprachmodell und legt das Ergebnis einem Menschen zur Bestätigung vor. Übernommen
wird nichts ohne diese Bestätigung.

## Aufbau

- `leser.py` — Modellaufruf mit Fallback: erst das Hauptmodell, antwortet es nicht, das
  Fallback-Modell; antwortet auch das nicht, hält der Leser an und legt die Mail dem Menschen vor.
- `konfiguration.ini` — welches Modell und welcher Fallback laufen, Zeitlimit, Abholintervall.
- `pruefungen.py` — Prüffälle, die vor jeder Änderung gegen Hauptmodell und Fallback laufen.
- `.env.example` — Vorlage für die Zugangsdaten zum Beispielpostfach, ohne Wert.

## Betrieb

Läuft als geplanter Auftrag auf einem Beispielserver. Wer ihn betreibt und wie gesichert wird,
steht nicht in diesem Repository.
