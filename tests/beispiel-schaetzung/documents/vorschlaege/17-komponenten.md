<!-- Beispielvorhaben für den Schätzmodus, erfunden — alle Namen und Zahlen sind ausgedacht. -->

| Arbeitsschritt | Modell | Fallback | Bias-Prüfung | Umschaltung |
|---|---|---|---|---|
| Mails abholen | — | — | — | — |
| Art zuordnen | Sprachmodell Typ A (Beispiel) | Sprachmodell Typ B (Beispiel); fällt auch dieses aus: anhalten statt umschalten | vor der Wahl mit erfundenen Prüffällen gegen Typ A und Typ B: Sprache der Mail, Name und Herkunft des Absenders | von Hand in der Oberfläche |
| Antwortentwurf | Sprachmodell Typ A (Beispiel) | anhalten statt umschalten: ohne Entwurf schreibt die Sachbearbeitung selbst | vor der Wahl mit denselben Prüffällen: Ton und Länge der Antwort je nach Name des Absenders | keine |
| Freigabe und Übergabe | — | — | — | — |

- **Bestehend:** das Reklamationspostfach und MusterTicket bei der Beispielwerk GmbH. <!-- quelle: eingang/anfrage-beispiel.md -->
- **Gebaut:** Abholdienst, Oberfläche, Übergabe. **Gekauft:** das Sprachmodell als Dienst.
- Die Regel „kein Ticket ohne Freigabe“ liegt in der Komponente Übergabe, nicht im Prompt. <!-- quelle: eingang/anfrage-beispiel.md -->

Offene Leitfragen:

- U9: welche Prüffälle die Sachbearbeitung aus eigenen Mails beisteuern kann
