---
baustein: 17-komponenten
sichten: [intern, auftraggeber]
leitfragen: [K3, G6, U1, U9]
stand: 2026-11-17
---

# Komponenten

<!--
Leitfragen für diesen Baustein, als Arbeitshilfe beim Ausfüllen. Die Antworten
gehören in den Text darunter, nicht in diesen Kommentar.

K3: Welche bestehenden Systeme sind Teil der Lösung?
G6: In welcher Komponente liegt welche Regel?
U1: Welche Komponente wird gekauft, welche gebaut, und welches Modell steckt darin?
U9: Bei welchen Themen könnte das Modell in dieser Komponente einseitig antworten, und mit welchen Fällen wird das vor der Wahl geprüft — auch für den Fallback?
-->

<!-- Feste Spalten, Gates fallback und bias (specwright, Entscheidungen 0005 und 0006): jeder Schritt mit Modell braucht einen Fallback oder „anhalten statt umschalten“ und eine Bias-Prüfung oder „nicht relevant, weil …“ mit Begründung. -->

| Arbeitsschritt | Modell | Fallback | Bias-Prüfung | Umschaltung |
|---|---|---|---|---|
| Abholdienst für Beispielpost | — | — | — | — |
| Herauslesen von Nummer, Stand und Datum | Sprachmodell Typ A (Beispiel) | Sprachmodell Typ B (Beispiel); fällt auch dieses aus: anhalten statt umschalten | vor der Wahl mit denselben Prüffällen wie in 14-betrieb-uebergabe gegen Typ A und Typ B: Sprache und Schreibweise der Mail, Name des Absenders | wie in 14-betrieb-uebergabe |
| Abgleich und Plausibilität | — | — | — | — |
| Oberfläche und Übernahme | — | — | — | — |

- **Bestehend:** BeispielZähler und Beispielpost beim Rechenzentrum Beispielhof.
- **Gebaut:** Abholdienst, Abgleich, Oberfläche, Übernahme. **Gekauft:** das Sprachmodell als Dienst.
- Die Regel „keine Übernahme ohne Bestätigung“ liegt in der Komponente Übernahme, nicht im Prompt.
