---
baustein: 06-abnahme
sichten: [intern, auftraggeber, endkunde]
leitfragen: [G2, U4]
stand: 2026-11-17
---

# Abnahme

<!--
Leitfragen für diesen Baustein, als Arbeitshilfe beim Ausfüllen. Die Antworten
gehören in den Text darunter, nicht in diesen Kommentar.

G2: Mit welcher Kennzahl und welchem Messweg wird bei der Abnahme gezeigt, dass eine Anforderung erfüllt ist?
U4: Welche durchführbaren Prüfungen belegen, dass das Ergebnis fertig ist?
-->

<!-- Feste Spalten, Gate messweg (specwright, Entscheidung 0005): jede Kennzahl braucht einen Messweg. -->

| Kennzahl | Zielwert | Messweg |
|---|---|---|
| Anteil Mails mit Vorschlag | mindestens 80 % [Annahme] | Zählung im Prüfprotokoll über die Testmappe |
| Anteil Vorschläge ohne Korrektur | mindestens 90 % [Annahme] | Vergleich Vorschlag gegen bestätigten Stand im Prüfprotokoll |
| Vertauschte Haushalte | 0 [Annahme] | Stichprobe der Sachbearbeitung: bestätigter Stand gegen die Zählernummer in der Mail |

Durchführbare Prüfungen bei der Abnahme:

- Die Testmappe künstlicher Mails läuft vollständig durch; das Prüfprotokoll zeigt je Mail
  Vorschlag oder Grund.
- Der Ausfall des Hauptmodells wird nachgestellt; der Ablauf schaltet auf den Fallback aus
  14-betrieb-uebergabe um, und die Betreuung erhält die Meldung.
- Eine Mail ohne erkennbare Zählernummer landet in der Handablage, nicht als Vorschlag.

Abgenommen ist das Vorsortieren, sobald der Auftragnehmer die Testmappe ohne Fehler durchlaufen
lässt; das Prüfprotokoll geht danach zur Kenntnis an den Generalunternehmer.
