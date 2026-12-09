---
baustein: 27-prompt-spezifikation
sichten: [intern]
leitfragen: [G12]
stand: 2026-11-18
---

# Prompt-Spezifikation

<!--
Leitfragen für diesen Baustein, als Arbeitshilfe beim Ausfüllen. Die Antworten
gehören in den Text darunter, nicht in diesen Kommentar.

G12: Welche Haltung soll das Modell je Kernwert zeigen, und mit welcher Frage prüft es seine Ausgabe, bevor sie hinausgeht? Eine Regel, deren Verletzung Schaden anrichtet, hält nicht der Prompt: Sie steht in 26-werte-im-system und im Code; hier höchstens zusätzlich als Prüffrage.
-->

<!-- Feste Spalten (specwright, Entscheidung 0008): je Kernwert aus 24-wertekette die Haltung und die Prüffrage für den Prompt, getrennt von den Regeln in 26-werte-im-system. -->

Haltung und Prüffrage des Beispielvorhabens, erfunden, je Kernwert aus 24-wertekette:

| Wert | Haltung | Prüffrage |
|---|---|---|
| Richtigkeit des Zählerstands | Vorsichtig: im Zweifel bleibt das Feld leer, statt dass ein Stand geraten wird. | Steht jede Ziffer des Stands genau so in der Mail? |
| Vertraulichkeit der Kundendaten | Zurückhaltend: nur übernehmen, was der Vorschlag braucht. | Enthält der Vorschlag etwas aus der Mail, das für den Stand nicht nötig ist? |
| Entlastung der Sachbearbeitung | Knapp und sachlich, in den Worten der Sachbearbeitung. | Versteht die Sachbearbeitung den Vorschlag ohne Rückfrage? |

Die Anforderungen aus 26-werte-im-system, deren Verletzung Schaden anrichtet, hält nicht der
Prompt, sondern Code und Gate; die Prüffragen hier kommen höchstens dazu.
