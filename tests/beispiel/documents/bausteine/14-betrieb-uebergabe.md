---
baustein: 14-betrieb-uebergabe
sichten: [intern, auftraggeber, endkunde]
leitfragen: [G7, G8, U1, U3, U6, U9, U11, U13]
stand: 2026-11-17
---

# Betrieb und Übergabe

<!--
Leitfragen für diesen Baustein, als Arbeitshilfe beim Ausfüllen. Die Antworten
gehören in den Text darunter, nicht in diesen Kommentar.

G7: Was tut die Anwendung im Betrieb, wenn ein Schritt ausfällt — anhalten, wiederholen, weiterreichen —, und wer bekommt es mit?
G8: Wie wird vor jeder Änderung geprüft, dass nichts schlechter wird — einschließlich der Prüffälle aus U9, gegen Hauptmodell und Fallback?
U1: Welches Ersatzmodell springt je Schritt ein, ab wann wird umgeschaltet, wer bemerkt es — oder wird ausdrücklich angehalten statt umgeschaltet?
U3: In welchen Stufen wird ausgerollt und übergeben?
U6: Wie und wann wird der Betrieb beendet?
U9: Mit welchen Prüffällen wird vor dem Betrieb gezeigt, dass Hauptmodell und Fallback bei den heiklen Themen dieses Vorhabens nicht einseitig antworten?
U11: Welche Frist von außen trifft den Betrieb — bis wann wird die gewählte Modellfassung angeboten, wann endet eine Lizenz oder ein Betriebsvertrag —, und was muss bis dahin umgestellt und geprüft sein? Das Datum steht in 09-zulieferungen.
U13: Was kostet der Betrieb jeden Monat — Modell, Betrieb, Lizenzen, Betreuung, auch die eigene Zeit —, und welcher Posten ist der größte? Wie die Beträge zustande kommen, gehört in 21-aufwand-kalkulation, nicht hierher.
-->

Laufend rund 200 EUR [Annahme] im Monat und 4 Stunden [Annahme] eigene Zeit, Beispielwerte, erfunden.

- **Sprachmodell** als Dienst, Typ A und Typ B: 140 EUR [Annahme], der größte Posten.
- **Rechenzentrum** für Betrieb, Postfach und Sicherung: 60 EUR [Annahme] als Pauschale.
- **Eigene Zeit** für Betreuung, Meldungen und Prüfungen: 4 Stunden [Annahme].

<!-- Feste Spalten, Gates fallback und bias (specwright, Entscheidungen 0005 und 0006): jeder Schritt mit Modell braucht einen Fallback oder „anhalten statt umschalten“ und eine Bias-Prüfung oder „nicht relevant, weil …“ mit Begründung. -->

| Arbeitsschritt | Modell | Fallback | Bias-Prüfung | Umschaltung |
|---|---|---|---|---|
| Nummer, Stand und Datum aus dem Mailtext lesen | Sprachmodell Typ A (Beispiel), im Rechenzentrum | Sprachmodell Typ B (Beispiel), im Rechenzentrum | Prüffälle aus der Testmappe: gleicher Zählerstand in Mails auf Deutsch, in einfacher Sprache, mit Tippfehlern und in einer anderen Sprache; dazu Mails von Absendern mit ausländisch klingendem Namen — gegen Typ A und Typ B, Ergebnis muss gleich sein | nach drei Fehlschlägen in Folge; die Betreuung erhält eine Meldung |
| Abgleich und Plausibilität | — | — | — | kein Modell, Regel im Code |

- **Störung:** Jede Mail bleibt im Postfach. Die Oberfläche zeigt oben „Vorsortieren steht“, die
  Sachbearbeitung arbeitet von Hand weiter, die Betreuung erhält eine Meldung.
- **Vor jeder Änderung** an Prompt oder Modellfassung laufen die goldenen Fälle aus der Testmappe —
  gegen das Hauptmodell und gegen den Fallback, darunter die Prüffälle zur Bias-Prüfung aus der
  Tabelle. Wird das Ergebnis schlechter, wird nicht ausgerollt.
- **Stufen:** Testphase mit künstlichen Mails, dann Parallelbetrieb neben der Handarbeit, dann
  Übergabe an den Betrieb im Rechenzentrum. Eine Frist hat nur die Testphase: Sie endet vor der
  nächsten Ablesezeit, deren Termin der Verband noch nennt.
- **Frist von außen:** Die Fassung von Typ A wird nur bis zu dem Tag angeboten, der in
  09-zulieferungen steht. Vorher laufen die goldenen Fälle samt den Prüffällen zur Bias-Prüfung
  gegen die Nachfolgefassung; umgestellt wird erst, wenn sie nicht schlechter abschneidet. Reicht
  die Zeit dafür nicht, wird an diesem Tag auf Typ B umgeschaltet; Typ B wird länger angeboten,
  ebenfalls in 09-zulieferungen. Die Verlängerung der
  Lesekennungen beantragt der Betrieb vor ihrem Ende, ebenfalls in 09-zulieferungen.
- **Ende des Betriebs** nach den Kriterien in 03-ziele-nichtziele: Das Postfach wird wieder ganz von
  Hand bearbeitet, gespeicherte Vorschläge werden gelöscht.
