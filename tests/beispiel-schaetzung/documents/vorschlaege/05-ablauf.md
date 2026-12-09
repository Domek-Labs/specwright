<!-- Beispielvorhaben für den Schätzmodus, erfunden — alle Namen und Zahlen sind ausgedacht. -->

```mermaid
flowchart TD
    A[Mail im Reklamationspostfach] --> B[Mail abholen]
    B --> C[Art zuordnen]
    C --> D[Antwortentwurf]
    D --> E{Freigabe}
    E -- freigegeben oder geändert --> F[Ticket in MusterTicket anlegen]
    E -- verworfen --> G[Mail bleibt bei der Sachbearbeitung]
```

### Teil Abholen

- **Schritte:** Mail abholen, als gelesen merken, an die Zuordnung geben. <!-- quelle: eingang/anfrage-beispiel.md -->
- **Technische Umsetzung:** ein Abholdienst mit der Lesekennung des Postfachs, ohne Schreibrecht. <!-- quelle: eingang/anfrage-beispiel.md -->

### Teil Zuordnen und Entwurf

- **Schritte:** Art bestimmen, Antwortentwurf erzeugen, beides zur Freigabe legen. <!-- quelle: eingang/anfrage-beispiel.md -->
- **Technische Umsetzung:** ein Aufruf des Sprachmodells je Mail, Fallback wie in 17-komponenten.

### Teil Freigabe und Übergabe

- **Schritte:** Sachbearbeitung gibt frei, ändert oder verwirft; erst dann folgt das Ticket. <!-- quelle: eingang/anfrage-beispiel.md -->
- **Technische Umsetzung:** eine Maske in der Oberfläche, danach ein Aufruf der Schnittstelle von
  MusterTicket. <!-- quelle: eingang/anfrage-beispiel.md -->

Offene Leitfragen:

- G7: was geschieht, wenn MusterTicket beim Anlegen nicht antwortet
