---
baustein: 26-werte-im-system
sichten: [intern, auftraggeber]
leitfragen: [G2, G11]
stand: 2026-11-18
---

# Werte im System

<!--
Leitfragen für diesen Baustein, als Arbeitshilfe beim Ausfüllen. Die Antworten
gehören in den Text darunter, nicht in diesen Kommentar.

G2: Welche prüfbare Anforderung (EVR) folgt aus jedem Wert der Wertekette — gegen welche Bedrohung, mit welcher Gegenmaßnahme, an welcher Kennzahl gemessen und auf welchem Messweg?
G11: Was hält jede Anforderung im laufenden System — Code, Gate, Prompt, Oberfläche, Mensch oder Betrieb? Richtet ihre Verletzung Schaden an? Wenn ja und nur der Prompt hält sie: Was fehlt, damit Code oder ein Gate sie hält?
-->

<!-- Feste Spalten, Gates evr-vollstaendig, gehalten-durch und messweg (specwright, Entscheidungen 0008 und 0005): jede EVR braucht Bedrohung, Gegenmaßnahme, Kennzahl und Schaden (ja oder nein) und einen Messweg; gehalten durch nimmt einen oder mehrere Werte aus code, gate (auch hook), prompt, oberflaeche (auch oberfläche), mensch, betrieb, getrennt durch Komma, +, / oder und, je mit Erläuterung in Klammern; ein geplanter Halter steht als [offen: …] und bleibt ohne Vorgang (#<n> oder Issue-URL) ein Befund (0008); prompt allein reicht nur bei Schaden nein. Jeder Wert steht mit Rang in 24-wertekette. -->

Anforderungen des Beispielvorhabens, erfunden, je Wert aus 24-wertekette:

| EVR | Wert | Anforderung | Bedrohung | Gegenmaßnahme | gehalten durch | Schaden | Kennzahl | Zielwert | Messweg |
|---|---|---|---|---|---|---|---|---|---|
| E1 | Richtigkeit des Zählerstands | Ein Vorschlag nennt nur einen Haushalt, dessen Zählernummer und Adresse zur Mail passen. | vertauschter Haushalt | Abgleich von Zählernummer und Adresse vor jedem Vorschlag (R5 in 04-anforderungen) | code | ja | vertauschte Haushalte im Betrieb | keine | Stichprobe der Sachbearbeitung, monatlich, wie bei der Abnahme in 06-abnahme |
| E2 | Richtigkeit des Zählerstands | Kein Stand geht ohne Bestätigung einer Person an BeispielZähler. | Übernahme ohne Prüfung | Die Übernahme läuft nur über „Bestätigen“ in der Oberfläche; die Schnittstelle nimmt keinen unbestätigten Stand an (R3 in 04-anforderungen) | code, oberflaeche, mensch | ja | Übernahmen ohne Bestätigung | keine | Abgleich der Bestätigungen im Prüfprotokoll mit den übernommenen Ständen in BeispielZähler, monatlich |
| E3 | Vertraulichkeit der Kundendaten | Mailtext und Vorschläge verlassen das Rechenzentrum nicht. | ein Modell außerhalb des Rechenzentrums wird aufgerufen | Das Modell läuft als Dienst im Rechenzentrum; ein Gate in der Auslieferung lässt nur Adressen des Rechenzentrums zu | gate, betrieb | ja | Datenabflüsse aus dem Rechenzentrum | keine | Netzprotokoll des Rechenzentrums, Abfrage beim Betreiber |
| E4 | Entlastung der Sachbearbeitung | Ein Vorschlag sagt in einem kurzen Satz ohne Fachsprache, woher der Stand stammt. | ein Vorschlag, den die Sachbearbeitung erst entziffern muss | Haltung und Prüffrage im Prompt | prompt | nein | Rückfragen der Sachbearbeitung zu einem Vorschlag | höchstens eine je Woche [Annahme] | Rückmeldeliste im Team, in der Testphase geführt von der begleitenden Person (02-nutzer), danach von der Teamleitung; monatlich ausgezählt |

Was eine Verletzung von E1 bis E3 anrichtet — ein falscher Stand in der Abrechnung, Daten der
Haushalte außerhalb der vereinbarten Umgebung —, hält deshalb Code oder ein Gate, nicht der
Prompt. E4 kostet bei einer Verletzung nur Zeit und darf im Prompt stehen.
