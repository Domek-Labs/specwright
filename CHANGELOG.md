# Änderungen

## 0.1.0

Erste öffentliche Fassung.

- **Skills:** `/specwright:create` (Leitfragen, Baustein für Baustein, auch für ein bestehendes
  System, aus Eingangsdokumenten und als Aufwandsschätzung mit `--estimate`), `/specwright:check`
  (Gates und Durchsicht auf Widersprüche), `/specwright:export` (Dokumente je Zielgruppe),
  `/specwright:review` (Leitfragen neben ein bestehendes System) und `/specwright:classify` (erste
  Einordnung nach EU AI Act, keine Rechtsberatung).
- **Vorlage:** 41 Leitfragen in vier Blöcken, 30 Bausteine, Glossar, die Zusammenstellungen
  `endkunde`, `auftraggeber`, `intern`, `einseiter`, `vollstaendig` und `schaetzung`, der
  Rechtsstand zum EU AI Act.
- **Gates:** zwölf Prüfungen in `scripts/gates.py` — `zahl`, `verlauf`, `recht`, `glossar`,
  `messweg`, `fallback`, `bias`, `termin`, `evr-vollstaendig`, `gehalten-durch`,
  `rangfolge-vollstaendig` und `einordnung` —, dazu Sicht- und Leckprüfung beim Zusammenstellen.
- **Ausgabe:** Markdown, druckfertiges HTML und, mit einem Chromium-Browser, PDF; Management
  Summary, Inhaltsverzeichnis und Lesehilfe zu den Markierungen.
- **Hooks:** Prüfung jedes geschriebenen Bausteins, Sperre für Schreibzugriffe nach `ausgabe/`.
