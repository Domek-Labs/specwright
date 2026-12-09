---
baustein: 04-anforderungen
sichten: [intern, auftraggeber, endkunde]
leitfragen: [W3, G2]
stand: 2026-11-17
---

# Anforderungen

<!--
Leitfragen für diesen Baustein, als Arbeitshilfe beim Ausfüllen. Die Antworten
gehören in den Text darunter, nicht in diesen Kommentar.

W3: Welche Leistung muss das Ergebnis zeigen, damit der zugesagte Umfang als geliefert gilt?
G2: Welche Anforderung lässt sich überprüfen — gegen welche Bedrohung schützt sie, mit welcher Maßnahme, mit welcher Kennzahl, und wie wird diese Kennzahl tatsächlich gemessen?
-->

- **R1** Das System liest die Mails im Postfach Zählerstände von Beispielpost, ohne sie zu
  verändern oder zu löschen.
- **R2** Zu jeder Mail entsteht ein Vorschlag mit Haushalt, Zählernummer, Stand und Ablesedatum —
  oder der Vermerk „kein Vorschlag“ mit Grund.
- **R3** Ein Stand geht erst nach Bestätigung durch eine Person an BeispielZähler.
- **R4** Jeder Vorschlag wird mit der Fassung des Modells gespeichert, das ihn erzeugt hat.
- **R5** Bedrohung: ein vertauschter Haushalt. Gegenmaßnahme: Abgleich von Zählernummer und Adresse
  vor jedem Vorschlag. Kennzahl und Messweg stehen in 06-abnahme.
