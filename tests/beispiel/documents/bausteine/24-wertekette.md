---
baustein: 24-wertekette
sichten: [intern, auftraggeber]
leitfragen: [G1, G9, G10, U5]
stand: 2026-11-18
---

# Wertekette

<!--
Leitfragen für diesen Baustein, als Arbeitshilfe beim Ausfüllen. Die Antworten
gehören in den Text darunter, nicht in diesen Kommentar.

G1: Woran hält sich das Vorhaben im Zweifel, und welcher dieser Grundsätze geht welchem vor, wenn nicht alle zugleich zu halten sind?
G9: Welcher Wert fehlt der Liste noch? Geprüft aus drei Richtungen: die Folgen für alle Beteiligten, auch für die, die nie vom System erfahren; die Pflichten, die gelten, gleich was dabei herauskommt; die Haltung, die man den Ausgaben anmerken soll.
G10: Hat jeder Wert mit einer Anforderung in 26 seinen Platz in der Reihenfolge, und an welchem Beispielfall ist gezeigt, welcher von zwei Werten nachgibt?
U5: Mit welcher Kennzahl und welchem Messweg zeigt sich im Betrieb, dass die Werte gehalten werden?
-->

<!-- Feste Spalten, Gate rangfolge-vollstaendig (specwright, Entscheidung 0008): jeder Wert hat einen Rang, eine ganze Zahl ab 1, kein Rang doppelt; jeder Wert aus 26-werte-im-system steht hier. Die Anforderungen je Wert stehen in 26-werte-im-system. -->

Werte des Beispielvorhabens, erfunden. Geht einer vor, dann der mit dem kleineren Rang:

| Wert | Rang | Begründung |
|---|---|---|
| Richtigkeit des Zählerstands | 1 | Ein falscher Stand trifft den Haushalt in seiner Abrechnung; schnelleres Arbeiten wiegt das nicht auf. |
| Vertraulichkeit der Kundendaten | 2 | Die Daten der Haushalte bleiben in der vereinbarten Umgebung, auch wenn ein Dienst außerhalb schneller wäre. Gefunden über die Pflichten, die unabhängig vom Ergebnis gelten. |
| Entlastung der Sachbearbeitung | 3 | Der Zweck des Vorhabens, aber nie auf Kosten der beiden Werte darüber. |

Wirkung im Betrieb:

<!-- Feste Spalten, Gate messweg (specwright, Entscheidung 0005): jede Kennzahl braucht einen Messweg. -->
| Kennzahl | Zielwert | Messweg |
|---|---|---|
| Anteil korrigierter Vorschläge je Monat | höchstens 10 % [Annahme] | Auswertung des Prüfprotokolls, monatlich |
| Bearbeitungszeit je Mail | unter 2 Minuten [Annahme] | Zeitstempel von Eingang bis Bestätigung im Prüfprotokoll |

Die Anforderungen je Wert — Bedrohung, Gegenmaßnahme, wodurch sie gehalten werden und ihre
Kennzahl — stehen in 26-werte-im-system. Nach dem Start wird monatlich mit den Messwegen beider
Tabellen geprüft.
