# 0001 — Bausteine als eigene Dokumente, Ergebnisse als Zusammenstellung

Eine Spezifikation geht an verschiedene Leser: den Endkunden, einen Auftraggeber, der selbst nur
Generalunternehmer ist, und die eigene, interne Arbeit. Jeder braucht andere Teile von PRD und SDD,
und manches darf nur ein Teil von ihnen sehen. Schreibt man je Leser eine eigene Fassung, steht
dieselbe Tatsache mehrfach da und läuft auseinander. Es braucht eine Form, in der jede Tatsache
einmal steht und jede Fassung daraus entsteht.

## Entscheidung

1. **Jeder Teil von PRD und SDD ist eine eigene Datei, ein Baustein.** Die Vorlage hat 30 Bausteine
   unter `vorlage/bausteine/` (`01-zweck` … `30-einordnung-kurz`). Jeder trägt einen Kopf, der
   festhält, für welche Sichten er bestimmt ist; Format und Felder des Kopfs legt
   [0002](0002-vorlage-kopf-und-zuordnung.md) fest.
2. **Kundenfassung, Auftraggeber-Fassung und interne Spezifikation sind Zusammenstellungen** dieser
   Dateien, keine Kopien. Je nach Rolle braucht es andere Teile: Als Subunternehmer unter einem
   Generalunternehmer braucht es PRD und SDD gemischt, als direkt Beauftragter weniger — und die
   Infrastruktur des Kunden braucht es in jedem Fall, weil der Kunde sie bestätigen muss.
3. **Eine Tatsache an genau einer Stelle.** Wo eine Zielgruppe weniger sehen soll, wird geteilt,
   nicht doppelt geschrieben:
   - `18-risiken` für alle Sichten, `19-risiken-intern` nur intern; ebenso `22-offene-punkte` und
     `23-offene-punkte-intern`;
   - `29-einordnung-ai-act` voll für intern und auftraggeber, `30-einordnung-kurz` für alle Sichten.
     Die vorläufige Klasse steht in beiden; das Gate `einordnung` hält sie gleich
     ([0015](0015-einordnung-ai-act.md));
   - die Werte und ihre Rangfolge stehen in `24-wertekette`, die Anforderungen je Wert in
     `26-werte-im-system`, Haltung und Prüffrage je Kernwert im Prompt in
     `27-prompt-spezifikation` ([0008](0008-werte-im-system.md)).
4. **Prüfbar.** Das Zusammenstellen verweigert jeden Baustein, dessen Kopf die Sicht der
   Zusammenstellung nicht erlaubt — eine Regel im Code statt eines Vorsatzes
   ([0009](0009-zusammenstellen.md)).

## Alternativen

- **Je Zielgruppe eine eigene Fassung des Dokuments.** Verworfen: Zwei Fassungen desselben Inhalts
  driften auseinander, und ob die Kundenfassung nichts Internes enthält, ließe sich nur von Hand
  prüfen.
- **Ein Quelldokument mit markierten Abschnitten je Sichtbarkeit.** Verworfen: Es hätte dieselbe
  Trennung erlaubt, aber jeder Abschnitt wäre an seinen Platz im Gesamtdokument gebunden geblieben;
  neue Zusammenstellungen — Rückfragen an einen Betreiber, ein Abnahmeprotokoll — wären nur über
  Umbauten möglich gewesen.

## Folgen

- Eine neue Fassung für einen weiteren Leser ist eine neue Zusammenstellung, also eine Liste von
  Bausteinen; kein Baustein wird dafür kopiert.
- Wer Inhalte für eine Sicht kürzen will, teilt den Baustein; ein Baustein, der für eine Sicht zu
  viel enthält, ist für sie ganz gesperrt.
