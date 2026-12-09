---
baustein: 05-ablauf
sichten: [intern, auftraggeber, endkunde]
leitfragen: [W7, G3, G5, G7, U2]
stand: 2026-11-17
---

# Ablauf

<!--
Leitfragen für diesen Baustein, als Arbeitshilfe beim Ausfüllen. Die Antworten
gehören in den Text darunter, nicht in diesen Kommentar.

W7: Welche Daten fließen durch den Ablauf, aus welcher Quelle, nach welcher Regel und mit welchem Aufwand?
G3: An welcher Stelle im Ablauf entscheidet die Datenqualität über das Ergebnis, und wo darf sie bewusst grob sein?
G5: Welche Schritte lassen sich zurücknehmen, welche nicht — und an welchem Punkt entscheidet ein Mensch?
G7: Was geschieht im Ablauf, wenn ein Schritt fehlschlägt?
U2: Wie sieht der Ablauf als Diagramm aus, und hat der Kunde dieses Diagramm bestätigt?
-->

```mermaid
flowchart TD
    A[Mail im Postfach Zählerstände] --> B[Mailtext lesen]
    B --> C{Zählernummer erkannt?}
    C -- ja --> D[Abgleich mit BeispielZähler]
    C -- nein --> E[Kein Vorschlag, Grund vermerken]
    D --> F[Vorschlag an die Sachbearbeitung]
    E --> F
    F --> G{Entscheidung}
    G -- bestätigt oder korrigiert --> H[Stand an BeispielZähler übergeben]
    G -- verworfen --> I[Mail bleibt in der Handablage]
```

Den Ablauf als Diagramm hat der Generalunternehmer noch nicht bestätigt (siehe 09-zulieferungen).

- **Daten:** Mailtext und Absender aus Beispielpost; Haushalt, Zähler und letzter Stand aus
  BeispielZähler, bis zur Bestätigung nur lesend. Aufwand der Beschaffung: je System eine
  Lesekennung, beim Rechenzentrum zu beantragen.
- **Datenqualität:** Entscheidend ist die Zählernummer — ohne sicheren Abgleich gibt es keinen
  Vorschlag. Anrede und Grußformel der Mail sind bewusst egal.
- **Rückholbar** ist alles bis zur Bestätigung. Die Übergabe an BeispielZähler zählt für die
  Abrechnung — dort entscheidet immer ein Mensch.
- **Fehlschlag:** Scheitert das Lesen oder der Abgleich, bleibt die Mail unverändert im Postfach und
  erscheint in der Handablage; nichts geht verloren.
- **Eingang:** Sobald ein Stand an BeispielZähler übergeben ist, schickt das System dem Haushalt
  eine kurze Bestätigungsmail mit dem übernommenen Stand, damit er Tippfehler selbst bemerkt.
