# Betrieb des Zählerstand-Lesers (Beispielsystem, erfunden)

Kein echtes System. Ergänzt die README um das, was im Betrieb gilt. Alle Namen und Werte sind
Beispiele.

## Was der Leser nicht tut

- Er ändert und löscht keine Mail im Beispielpostfach; er liest sie nur.
- Er übernimmt keinen Zählerstand selbst. Das tut der Mensch, nachdem er bestätigt hat.

## Wenn etwas schiefgeht

- Das Hauptmodell antwortet nicht im Zeitlimit aus `konfiguration.ini`: Der Leser fragt das
  Fallback-Modell und schreibt eine Warnung ins Log.
- Auch das Fallback-Modell antwortet nicht: Der Leser hält an, schreibt einen Fehler ins Log und
  legt die Mail dem Menschen vor, der den Stand selbst liest.
- Das Beispielpostfach ist nicht erreichbar: Der Abruf fällt aus und läuft beim nächsten
  Intervall wieder; das Log nennt den Fehler.
- Die Zusammenfassung bekommt keine Antwort: Die Mail geht ohne Zusammenfassung an den Menschen.

## Vor einer Änderung

Vor jeder Änderung an Code, Konfiguration oder Modell laufen die Prüffälle aus `pruefungen.py`
gegen Hauptmodell und Fallback. Für die Zusammenfassung gibt es keine Prüffälle.
