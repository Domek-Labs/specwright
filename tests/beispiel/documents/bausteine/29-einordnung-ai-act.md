---
baustein: 29-einordnung-ai-act
sichten: [intern, auftraggeber]
leitfragen: [W10]
stand: 2026-11-18
---

# Einordnung nach KI-Verordnung

<!--
Leitfragen für diesen Baustein, als Arbeitshilfe beim Ausfüllen. Die Antworten
gehören in den Text darunter, nicht in diesen Kommentar.

W10: In welcher Rolle steht das Vorhaben zum EU AI Act, und fällt das System unter ein Verbot, unter Hochrisiko oder eine Ausnahme davon, unter Transparenzpflichten oder nur unter minimales Risiko? Wird ein Modell mit allgemeinem Verwendungszweck angeboten? Gefragt ist eine erste Einschätzung, keine Rechtsberatung.
-->

<!-- Feste Tabelle, Gate einordnung (specwright, Entscheidung 0015), ausgefüllt mit dem Skill classify: je Schritt genau eine Zeile. Antwort ist ja, nein oder offen; bei rolle anbieter, betreiber, einführer oder händler, auch mehrere durch Komma, oder offen; bei hochrisiko ja: <bereich>, bei transparenz ja: <fall> — Bereiche und Fälle nennt scripts/einordnung.py --auswahl. Begründung in eigenen Worten, Fundstelle ist der Baustein oder Beleg im Vorhaben, auf den sich die Antwort stützt. Darunter die Zeile Vorläufige Klasse, wie scripts/einordnung.py sie ableitet, dazu Rechtsstand und „Erste Einschätzung, keine Rechtsberatung.“ Solange nichts eingetragen ist, prüft das Gate nichts. -->
| Schritt | Antwort | Begründung | Fundstelle |
|---|---|---|---|
| rolle | betreiber | Der Wasserverband setzt das System in eigener Verantwortung ein; gebaut wird es in seinem Auftrag über den Generalunternehmer. | 11-beteiligte |
| verboten | nein | Das System beeinflusst niemanden, bewertet keine Personen und erkennt niemanden biometrisch; es liest nur Zählerstände aus Mails. | 01-zweck |
| hochrisiko | nein | Wasserversorgung gehört zwar zur kritischen Infrastruktur, das Herauslesen von Zählerständen steuert aber keine Anlage und ist kein Sicherheitsbauteil; die Übernahme entscheidet ein Mensch. | 05-ablauf, 17-komponenten |
| ausnahme | nein | Entfällt, weil kein Bereich mit hohem Risiko berührt ist. | — |
| transparenz | offen | Die Vorschläge sieht nur die Sachbearbeitung; ob sie trotzdem als maschinell erzeugt gekennzeichnet werden müssen, ist noch nicht geklärt. | 22-offene-punkte, 07-randbedingungen |
| gpai | nein | Das Sprachmodell wird als Dienst eingekauft, nicht selbst angeboten. | 17-komponenten |

Vorläufige Klasse: fachlich prüfen lassen

Offen ist nur die Kennzeichnung der Vorschläge; bis sie geklärt ist, kennzeichnet die Oberfläche jeden
Vorschlag vorsorglich (22-offene-punkte). Inhalte des Beispielvorhabens, erfunden.

Rechtsstand 18.11.2026. Erste Einschätzung, keine Rechtsberatung.
