---
baustein: 16-datenmodell
sichten: [intern, auftraggeber]
leitfragen: [W7, G3]
stand: 2026-11-17
---

# Datenmodell

<!--
Leitfragen für diesen Baustein, als Arbeitshilfe beim Ausfüllen. Die Antworten
gehören in den Text darunter, nicht in diesen Kommentar.

W7: Welche Daten werden gehalten, aus welcher Herkunft und in welcher Struktur?
G3: Welche Felder müssen verlässlich stimmen, welche nicht — und wird beim Aufräumen gelöscht oder entpersonalisiert?
-->

| Feld | Herkunft | muss verlässlich stimmen |
|---|---|---|
| Mail-Kennung | Beispielpost | ja |
| Zählernummer | Mailtext, abgeglichen mit BeispielZähler | ja |
| Zählerstand | Mailtext | ja, Plausibilität im Code |
| Ablesedatum | Mailtext, sonst Eingangsdatum der Mail | ja |
| Anrede, Grußformel | Mailtext | nein, wird nicht gespeichert |
| Modellfassung | Betrieb | ja |

Beim Aufräumen wird gelöscht, nicht entpersonalisiert: Nach der Übernahme hat ein Vorschlag keinen
Zweck mehr.
