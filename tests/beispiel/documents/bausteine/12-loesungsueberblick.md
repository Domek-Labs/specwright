---
baustein: 12-loesungsueberblick
sichten: [intern, auftraggeber, endkunde]
leitfragen: [G5, G6, U1, U2]
stand: 2026-11-17
---

# Lösungsüberblick

<!--
Leitfragen für diesen Baustein, als Arbeitshilfe beim Ausfüllen. Die Antworten
gehören in den Text darunter, nicht in diesen Kommentar.

G5: Wo im Gesamtbild sitzen die nicht umkehrbaren Schritte, und wo greift ein Mensch ein?
G6: Wo im Gesamtbild hält ein Skript eine Vorgabe, wo nur ein Text an das Modell — und was stellt die Anwendung ohne Freigabe selbst um?
U1: Welche Teile werden zugekauft, welche selbst gebaut — und welches Modell übernimmt welchen Schritt?
U2: Wie sieht das Zusammenspiel der Teile als Diagramm aus?
-->

```mermaid
flowchart LR
    P[Beispielpost] --> H[Abholdienst]
    H --> M[Sprachmodell: Nummer, Stand, Datum herauslesen]
    M --> A[Abgleich und Plausibilität]
    Z[BeispielZähler] --> A
    A --> O[Oberfläche Sachbearbeitung]
    O -- bestätigt --> U[Übernahme]
    U --> Z
```

- **Nicht umkehrbar** ist nur die Übernahme nach BeispielZähler; davor steht immer die Bestätigung
  in der Oberfläche.
- **Im Code:** Abgleich der Zählernummer, die Plausibilitätsprüfung (ein Stand ist nicht kleiner als
  der letzte) und die Regel „keine Übernahme ohne Bestätigung“. **Im Prompt:** das Herauslesen von
  Nummer, Stand und Datum aus dem Mailtext und ein kurzer Satz, woher der Stand stammt — keine Regel,
  die der Code hält. Das System ändert keine Regel selbst.
- **Gekauft:** das Sprachmodell als Dienst im Rechenzentrum. **Gebaut:** Abholdienst, Abgleich,
  Oberfläche, Übernahme. Modell und Fallback je Schritt stehen in 14-betrieb-uebergabe.
