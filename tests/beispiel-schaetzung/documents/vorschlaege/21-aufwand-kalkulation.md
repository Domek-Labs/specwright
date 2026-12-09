<!-- Beispielvorhaben für den Schätzmodus, erfunden — alle Namen und Zahlen sind ausgedacht. -->

Einheit [Annahme]: Personentage eigener Zeit mit KI-Setup, Raster 0,25 PT, Projektbegleitung als
Pauschale von 10 % [Annahme]; kalibriert an den gebuchten Stunden von Beispielprojekt Alpha und Beispielprojekt
Beta (beide erfunden). Summen, Spannen und Pauschale kommen aus `scripts/schaetzung.py`.

| Pos. | Inhalt | Annahme | Ansatz PT | Spanne PT |
|---|---|---|---|---|
| 1 | Abholdienst für das Reklamationspostfach | Lesekennung liegt vor dem Start bereit | 1,0 [Annahme] | 0,75–1,5 |
| 2 | Zuordnung der Art mit dem Sprachmodell | vier Arten wie in der Anfrage | 2,0 [Annahme] | 1,5–3,0 |
| 3 | Antwortentwurf und Maske zur Freigabe | eine Maske, kein eigenes Rollenmodell | 2,5 [Annahme] | 2,0–3,5 |
| 4 | Übergabe an MusterTicket | Schnittstelle wie dokumentiert | 1,0 [Annahme] | 0,75–1,5 |
| 5 | Prüffälle, Bias-Prüfung und Abnahme | Prüffälle erfunden, von der Sachbearbeitung ergänzt | 1,5 [Annahme] | 1,0–2,0 |
| | Zwischensumme | Summe der Positionen | 8,0 [Annahme] | 6,0–11,5 |
| | Projektbegleitung | Pauschale aus der Einheit | 0,75 [Annahme] | 0,5–1,25 |
| | Summe | Zwischensumme und Projektbegleitung | 8,75 [Annahme] | 6,5–12,75 |

| Stufe | Positionen | Ansatz PT | Spanne PT | Frist |
|---|---|---|---|---|
| Grundausbau | 1, 2, 4 | 4,0 [Annahme] | 3,0–6,0 | vor der Testphase, Termin offen |
| Freigabe und Abnahme | 3, 5 | 4,0 [Annahme] | 3,0–5,5 | keine |

Fix ist der Umfang aus 04-anforderungen; wird es eng, gibt der Termin nach. Mehraufwand fällt erst
an, wenn die Beispielwerk GmbH ihn vorher freigibt.

Offene Leitfragen:

- U13: welche laufenden Kosten das Sprachmodell als Dienst verursacht
