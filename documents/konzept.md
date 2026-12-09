# Konzept: specwright

specwright ist ein Plugin für Claude Code, das ein KI-Vorhaben in **Bausteinen** spezifiziert.
Leitfragen (Abschnitt 3) führen durch das Gespräch, jede Antwort landet in genau einem Baustein
(Abschnitt 4), und aus den Bausteinen stellt ein Skript die Dokumente für Endkunde, Auftraggeber und
die eigene Arbeit zusammen (Abschnitt 5). Was sich an einem Text prüfen lässt — unmarkierte Zahlen,
Verlaufsspuren, Kennzahlen ohne Messweg, Modelle ohne Fallback, Termine ohne Herkunft, Anforderungen
ohne Halter —, prüfen Gates im Code, nicht Hinweise im Prompt (Abschnitt 6 und 7). Dieses Dokument
beschreibt, was das Plugin tut und warum; die einzelnen Festlegungen mit Begründung und verworfenen
Alternativen stehen unter [`decisions/`](decisions/README.md).

---

## 1. Entschieden

| Punkt | Festlegung |
|---|---|
| Installation | **projektgebunden** — aktiviert im Ordner eines Vorhabens, nicht global |
| Ergebnis für die eigene Arbeit | ein PRD/SDD je Vorhaben |
| Ergebnis für den Kunden | ein weitergebbares Dokument — **zusammengestellt aus Bausteinen**, nicht als zweite Fassung (siehe 4 und 5) |
| Bausteine | Jeder Teil von PRD und SDD ist ein **eigenes Dokument**; Ergebnisse werden je Bedarf daraus zusammengestellt |
| Erste Frage des Plugins | **Für wen wird erstellt?** — daraus folgen die Zusammenstellungen |
| Grundsatz | Jede Falle aus Abschnitt 6, die sich prüfen lässt, wird **im Code geprüft**, nicht als Hinweis im Prompt |

---

## 2. Gestaltungsgrundsätze

| Grundsatz | Folge |
|---|---|
| Die Lücken, die PRD und SDD gewöhnlich lassen — stille Betroffene, die Kette vom Wert zur prüfbaren Anforderung, Datenqualität, Grenzen der Autonomie, ob eine Regel im Code oder im Prompt steht —, sind der eigentliche Wert einer Spezifikation | Sie haben eigene Bausteine und eigene Leitfragen |
| Ein Fragenkatalog, der dieselbe Tatsache aus mehreren Richtungen erfragt, erzeugt Widersprüche | Verdichten: jede Tatsache an einer Stelle, jede Leitfrage fragt etwas anderes |
| Eine Frage, die man zweimal lesen muss, bekommt zwei verschiedene Antworten | Leitfragen sind kurz, eindeutig und nennen, was sie wissen wollen |
| Fragen zu Change Management und Multiplikatoren setzen eine Organisation voraus | Nur bei mehreren Beteiligten |
| Eine Tabellenkalkulation als Arbeitsformat ist schwer zu versionieren, zu prüfen und zusammenzustellen | Markdown im Repository |
| Ein Fragenkatalog nützt erst, wenn seine Antworten in PRD und SDD landen | Jede Leitfrage nennt ihr Zielkapitel |
| **Wer der Kunde ist**, entscheidet in Auftragsarbeit alles Weitere: Endkunde, Generalunternehmer, Betreiber der Systeme | Block **K** steht vor Warum |
| Eine Regel, deren Verletzung Schaden anrichtet, hält ein Hinweis im Prompt nicht zuverlässig — er wird überlesen, gekürzt oder anders ausgelegt | Jede prüfbare Regel ist ein Gate im Code mit Exit-Code und Test |

---

## 3. Leitfragen

**K — Konstellation und Umgebung** *(neu, steht vor allem anderen)*

| # | Leitfrage | fließt in |
|---|---|---|
| K1 | Wer ist **Endkunde**, wer **Auftraggeber**, wer **betreibt** die betroffenen Systeme? Bin ich direkt beauftragt oder Subunternehmer? | Kopf, PRD 9 |
| K2 | Welches **Eingangsdokument** liegt vor — Lastenheft, Pflichtenheft, Zielbild, Mail? Was ist es wirklich? | PRD 1, 10 |
| K3 | Welche **Systeme** sind betroffen — mit korrekter Schreibweise, Betreiber, Zugang, Ansprechperson? | Glossar, SDD 3, 5 |
| K4 | Welche **Datenklasse** — eigene Daten oder Kundendaten? *(bestimmt, wo gearbeitet wird)* | SDD 7 |
| K5 | **Wer muss was bestätigen, bis wann** — und was passiert, wenn es ausbleibt? | PRD 8, 10 |

**W — Warum**

| # | Leitfrage | fließt in |
|---|---|---|
| W1 | Wessen Problem, welches genau, woran merkt der Mensch, dass es weg ist? | PRD 1 |
| W2 | Was passiert, wenn nichts passiert? | PRD 1 |
| W3 | Welcher Umfang wird zugesagt, und welche naheliegende Erweiterung wird schriftlich ausgeschlossen, damit sie später nicht als stillschweigend vereinbart gilt? | PRD 3, 4 |
| W4 | Was bringt es, was gefährdet es? Wem schadet derselbe Fehler am meisten? | PRD 1, SDD 11 |
| W5 | Wer nutzt das Ergebnis selbst, wen trifft es mittelbar, ohne dass er es merkt — und was will jede Stelle im Vorhaben tatsächlich erreichen, auch wenn sie es nicht sagt? | PRD 2, 9 |
| W6 | Was lässt es garantiert scheitern? | SDD 11 |
| W7 | Welche Daten braucht es, woher kommen sie, mit welcher Logik, zu welchem Preis? | PRD 5, SDD 5 |
| W8 | Welche Gesetze, Verträge und Normen begrenzen die Lösung, und auf welchen Rechtsstand stützt sich diese Liste? *(Orientierung mit Datum, keine Rechtsberatung)* | PRD 7 |
| W9 | Was gewinnt jede Gruppe aus W5 konkret — und wo erkauft eine Gruppe ihren Gewinn mit einem Nachteil für eine andere, die nicht mitredet? | PRD 2 |
| W10 | Wie ist das System nach EU AI Act vorläufig einzuordnen: in welcher Rolle, verboten, hochriskant, mit Ausnahme, mit Transparenzpflichten oder minimal, und wird ein Modell mit allgemeinem Verwendungszweck angeboten? | PRD 7 |

**G — Gestaltung**

| # | Leitfrage | fließt in |
|---|---|---|
| G1 | Woran soll sich das Vorhaben im Zweifel halten — und welcher dieser Werte geht welchem vor, wenn nicht alle zugleich zu halten sind? | Wertekette |
| G2 | Welche überprüfbaren Anforderungen folgen daraus — mit Bedrohung, Gegenmaßnahme, Kennzahl und **Messweg**? | Werte im System, PRD 6 |
| G3 | Welche Felder müssen stimmen, damit das Ergebnis trägt, bei welchen genügt eine grobe Angabe — und werden Personendaten am Ende gelöscht oder nur entpersonalisiert? | PRD 5, SDD 4 |
| G4 | Welche systematischen Fehler entstehen — vor allem Bestätigungsschleifen? | SDD 11 |
| G5 | Welcher Schritt lässt sich nicht mehr zurücknehmen, sobald er ausgeführt ist, und wer gibt ihn vorher frei? | PRD 5, SDD 1 |
| G6 | Welche Vorgabe hält ein Skript und welche nur ein Text an das Modell — und was darf die Anwendung ohne Freigabe umstellen? | SDD 2, 3 |
| G7 | Was tut das System, wenn ein Schritt ausfällt oder ein unbrauchbares Ergebnis liefert: anhalten, wiederholen oder weiterreichen — und wer bekommt es mit? | PRD 5, SDD 6 |
| G8 | Wie wird geprüft, dass eine Änderung nichts verschlechtert? | SDD 6 |
| G9 | Fehlt ein Wert? Wem nützt oder schadet das System, auch denen, die nie davon erfahren? Welche Pflicht gilt unabhängig vom Ergebnis, etwa Verschwiegenheit, Wahrhaftigkeit oder Einwilligung? Welche Haltung soll man den Ausgaben anmerken? | Wertekette |
| G10 | Hat jeder Wert, für den es in 26 eine Anforderung gibt, seinen Platz in der Reihenfolge, und an welchem Beispielfall ist gezeigt, welcher von zwei Werten nachgibt? | Wertekette |
| G11 | Wodurch wird jede Anforderung gehalten: Code, Gate, Prompt, Oberfläche, Mensch oder Betrieb? Wäre ihre Verletzung ein Schaden, und wenn ja, warum steht sie nicht im Code? | SDD 2, 3 |
| G12 | Welche Haltung und welche Prüffrage stehen je Kernwert im Prompt? | SDD 3 |

**U — Umsetzung**

| # | Leitfrage | fließt in |
|---|---|---|
| U1 | Welche Teile kommen fertig von außen, welche entstehen selbst, und mit welcher Begründung? **Welches Modell übernimmt welchen Schritt, was springt bei Ausfall ein, ab wann, und wer bemerkt den Wechsel?** | SDD 1, 3, 6 |
| U2 | Wie sieht der Ablauf aus? **Als Diagramm**, vom Kunden bestätigt | PRD 5, SDD 2 |
| U3 | In welchen Stufen entsteht es, welche Stufe hat eine Frist? | SDD 6, 12 |
| U4 | Woran zeigen wir, dass es fertig ist? *(durchführbare Tests)* | PRD 6 |
| U5 | Mit welcher Kennzahl und welchem Messweg zeigt sich im Betrieb, dass die Werte gehalten und die Ziele erreicht werden? | Wertekette |
| U6 | Wann wird es abgeschaltet? | PRD 3, SDD 6 |
| U7 | Wer steht für welches Ergebnis ein, und wo prüft jemand seine eigene Arbeit, ohne dass eine zweite Person draufsieht? | PRD 9, SDD 11 |
| U8 | Was bleibt offen, mit welcher Folge? | PRD 12, SDD 10 |
| U9 | Bei welchen Themen dieses Anwendungsfalls könnte das Modell einseitig antworten? Mit welchen Fällen wird das vor der Wahl geprüft, und gilt das Ergebnis auch für den Fallback? | SDD 3, 6 |
| U10 | Welche Termine stehen fest, und woher kommen sie: Vertrag, Gesetz, Ereignis oder Wunsch? Was ist fix, der Termin, der Umfang oder der Aufwand? Woran merkt man zuerst, dass ein Termin nicht hält, und wer entscheidet dann? | PRD 8, SDD 12 |
| U11 | Welche Zulieferungen anderer braucht es bis wann, damit die Termine halten? Welche Fristen laufen von außen, unabhängig vom Projekt, etwa Modell-Abkündigung, Lizenz- oder Vertragsende oder gesetzliche Stichtage? | PRD 8, SDD 6, 12 |
| U12 | Welche Kompetenz braucht welche Rolle, ist sie vorhanden, und wie wird sie aufgebaut, wenn nicht? | PRD 9 |
| U13 | Was kostet der Betrieb laufend, und welcher Posten dominiert, eigene Zeit eingeschlossen? | SDD 6, 12 |
| U14 | Wer muss das Ergebnis annehmen, woran merkt man früh, dass es nicht angenommen wird, und welche Widerstände sind absehbar? | PRD 9 |

41 Leitfragen. Bedingt, nur bei Organisationen mit mehreren Beteiligten: Akzeptanz,
Schulung, Multiplikatoren — festgehalten in `28-einfuehrung-akzeptanz` (U12, U14). Die laufenden
Kosten (U13) stehen für den Auftraggeber in `14-betrieb-uebergabe`, ihre Kalkulation nur intern in
`21-aufwand-kalkulation`. Die Einordnung nach EU AI Act (W10) steht voll in `29-einordnung-ai-act`
und kurz in `30-einordnung-kurz`; ihre Klasse leitet ein Skript ab, nicht das Gespräch.

---

## 4. Die Vorlage: Bausteine als eigene Dokumente

Jeder Teil von PRD und SDD ist eine **eigene Datei**. Ein Ergebnis — Kundendokument, Auftraggeber-
Fassung, interne Spezifikation — ist nur eine **Zusammenstellung** dieser Dateien. Damit lebt jede
Tatsache an genau einer Stelle, und keine Kundenfassung driftet von der eigenen weg.

Der Baum unten zeigt ein Vorhaben-Repository. Die leere Vorlage dazu liegt im Plugin unter
`vorlage/` (`vorlage/bausteine/`, `vorlage/glossar.md`, `vorlage/zusammenstellungen/`); in
`documents/` lebt die befüllte Kopie eines Vorhabens.

```
documents/
  bausteine/
    01-zweck.md                 06-abnahme.md              12-loesungsueberblick.md
    02-nutzer.md                07-randbedingungen.md      13-schnittstellen.md
    03-ziele-nichtziele.md      08-umgebung-kunde.md       14-betrieb-uebergabe.md
    04-anforderungen.md         09-zulieferungen.md        15-zugang-sicherung.md
    05-ablauf.md  (Diagramm)    10-annahmen.md             16-datenmodell.md
                                11-beteiligte.md           17-komponenten.md
    18-risiken.md               20-verworfene-alternativen.md
    19-risiken-intern.md        21-aufwand-kalkulation.md
    22-offene-punkte.md         23-offene-punkte-intern.md
    24-wertekette.md            25-einschaetzung-beteiligte.md
    26-werte-im-system.md       27-prompt-spezifikation.md
    28-einfuehrung-akzeptanz.md   29-einordnung-ai-act.md   30-einordnung-kurz.md
  glossar.md
  vorhaben.yaml       ← Konstellation aus K1 (Entscheidung 0011), im Schätzmodus die Einheit (0019)
  decisions/
  zusammenstellungen/
    endkunde.yaml   auftraggeber.yaml   intern.yaml   einseiter.yaml   vollstaendig.yaml
    schaetzung.yaml
    (weitere nach Bedarf)
ausgabe/            ← nur erzeugt, nie von Hand bearbeitet
```

**Jeder Baustein trägt im Kopf, für wen er bestimmt ist:**

```yaml
---
baustein: 18-risiken
sichten: [intern, auftraggeber, endkunde]   # wer ihn sehen darf
leitfragen: [W4, W6, G4]                    # woraus er befüllt wird
stand: 2026-11-17
---
```

Kopf und Zusammenstellung sind eine feste YAML-Teilmenge, die ohne Fremdpaket gelesen wird; in der
leeren Vorlage steht `stand: vorlage`. Festgelegt in Entscheidung
[0002](decisions/0002-vorlage-kopf-und-zuordnung.md).

**Welche Leitfragen in welchen Baustein fließen.** Abgeleitet aus der Spalte „fließt in“ in
Abschnitt 3 und dem Thema des Bausteins. Diese Tabelle ist die Quelle für das Feld `leitfragen`
jedes Kopfes; ein Test hält beide gleich.

| Baustein | Leitfragen |
|---|---|
| 01-zweck | K2, W1, W2, W4 |
| 02-nutzer | W5, W9 |
| 03-ziele-nichtziele | W3, U6 |
| 04-anforderungen | W3, G2 |
| 05-ablauf | W7, G3, G5, G7, U2 |
| 06-abnahme | G2, U4 |
| 07-randbedingungen | W8 |
| 08-umgebung-kunde | K3, K4 |
| 09-zulieferungen | K5, U10, U11 |
| 10-annahmen | K2, K5 |
| 11-beteiligte | K1, W5, U7, U12 |
| 12-loesungsueberblick | G5, G6, U1, U2 |
| 13-schnittstellen | K3, W7 |
| 14-betrieb-uebergabe | G7, G8, U1, U3, U6, U9, U11, U13 |
| 15-zugang-sicherung | K4 |
| 16-datenmodell | W7, G3 |
| 17-komponenten | K3, G6, U1, U9 |
| 18-risiken | W4, W6, G4 |
| 19-risiken-intern | W4, W6, G4, U7 |
| 20-verworfene-alternativen | U1 |
| 21-aufwand-kalkulation | U3, U10, U13 |
| 22-offene-punkte | U8 |
| 23-offene-punkte-intern | U8 |
| 24-wertekette | G1, G9, G10, U5 |
| 25-einschaetzung-beteiligte | W5 |
| 26-werte-im-system | G2, G11 |
| 27-prompt-spezifikation | G12 |
| 28-einfuehrung-akzeptanz | U12, U14 |
| 29-einordnung-ai-act | W10 |
| 30-einordnung-kurz | W10 |

**Wo eine Zielgruppe weniger sehen soll, wird geteilt, nicht doppelt geschrieben.** Statt einer
Kundenfassung und einer internen Fassung derselben Risiken gibt es `18-risiken.md` — von Anfang an
in Kundensprache — und `19-risiken-intern.md` mit dem, was nur mich betrifft. Dasselbe bei offenen
Punkten und der Einschätzung der Beteiligten. Keine Tatsache steht zweimal.

**Eine Zusammenstellung ist eine Liste, keine Kopie:**

```yaml
# zusammenstellungen/endkunde.yaml
titel: Leistungsbeschreibung
sicht: endkunde
bausteine: [01-zweck, 02-nutzer, 03-ziele-nichtziele, 04-anforderungen, 05-ablauf,
            06-abnahme, 08-umgebung-kunde, 09-zulieferungen, 10-annahmen,
            12-loesungsueberblick, 13-schnittstellen, 14-betrieb-uebergabe,
            15-zugang-sicherung, 18-risiken, 22-offene-punkte, 30-einordnung-kurz]
```

---

## 5. Für wen? — die erste Frage und die Standard-Zusammenstellungen

Das Plugin fragt zuerst, für wen erstellt wird. Die Antwort aus K1 (Konstellation) schlägt die
Zusammenstellungen vor. Die Antwort steht als `konstellation: direkt | subunternehmer | eigen` in
`documents/vorhaben.yaml`; `scripts/vorschlag.py` gibt daraus die Standard-Zusammenstellungen aus
(Entscheidung [0011](decisions/0011-gespraech-und-befehle.md)).

| Konstellation | erzeugt standardmäßig |
|---|---|
| direkt beauftragt | **endkunde** + **intern** |
| Subunternehmer unter einem Generalunternehmer | **auftraggeber** + **intern** — und **endkunde** nur, wenn der Generalunternehmer es weitergeben will |
| eigenes Vorhaben | **intern** |

| Baustein | intern | auftraggeber | endkunde |
|---|:---:|:---:|:---:|
| 01–07 Zweck, Nutzer, Ziele, Anforderungen, Ablauf, Abnahme, Randbedingungen | ● | ● | ● |
| 08 **Umgebung des Kunden** — Systeme, Betreiber, Zugänge, Datenstandort | ● | ● | ● |
| 09–11 Zulieferungen mit Frist und Folge, Annahmen, Beteiligte | ● | ● | ● |
| 12–15 Lösungsüberblick, Schnittstellen, Betrieb, Zugang und Sicherung | ● | ● | ● |
| 16–17 Datenmodell, Komponenten | ● | ● | — |
| 18 Risiken | ● | ● | ● |
| 19 Risiken intern | ● | — | — |
| 20 Verworfene Alternativen | ● | ● | — |
| 21 **Aufwand und Kalkulation** | ● | — | — |
| 22 Offene Punkte | ● | ● | ● |
| 23 Offene Punkte intern | ● | — | — |
| 24 Wertekette | ● | ● | — (vorläufig, siehe 8) |
| 25 Einschätzung der Beteiligten | ● | — | — |
| 26 **Werte im System** — Anforderungen je Wert, wodurch sie gehalten werden | ● | ● | — (vorläufig, siehe 8) |
| 27 Prompt-Spezifikation | ● | — | — |
| 28 **Einführung und Akzeptanz** — wer annehmen muss, Kompetenzen, Widerstände | ● | ● | — |
| 29 **Einordnung nach EU AI Act** — je Schritt Antwort, Begründung, Fundstelle, vorläufige Klasse | ● | ● | — |
| 30 Einordnung, Kurzfassung — vorläufige Klasse, Transparenzpflichten, Rechtsstand | ● | ● | ● |

**`sichten` heißt, wer einen Baustein sehen *darf*; eine Zusammenstellung wählt daraus aus.**
`endkunde.yaml` enthält die Liste aus Abschnitt 4 — 07 und 11 sind für den Endkunden erlaubt,
stehen aber nicht in der Standardfassung. `auftraggeber.yaml` enthält jeden Baustein mit ● in der
Spalte auftraggeber, `intern.yaml` alle 30, je in Nummernfolge. Die Wertekette und die Werte im
System sind für den Endkunden gesperrt, bis Abschnitt 8 entschieden ist — ohne bewusste Entscheidung
geht nichts an ihn (Entscheidungen [0002](decisions/0002-vorlage-kopf-und-zuordnung.md) und
[0008](decisions/0008-werte-im-system.md)). Bedrohung und Gegenmaßnahme je Anforderung sind eine
Angriffsfläche; die Prompt-Spezifikation bekommt nur die interne Sicht.

Warum die Infrastruktur auch beim Endkunden steht: Bei externen Unternehmen ist sie das, was der
Kunde **bestätigen** muss. Ohne diese Bestätigung ist das Angebot nicht belastbar.

Weitere Zusammenstellungen nach Bedarf, ohne neue Bausteine — zum Beispiel **Rückfragen an den
Betreiber** (nur 08, 09 und die offenen Punkte, die er beantworten muss) oder **Abnahmeprotokoll**
(nur 03, 06 und die Ergebnisse).

**Einseiter — das Vorhaben auf einer Seite.** Für Kickoff und Statusrunde mit Lenkungskreis
und Auftraggeber liegt `einseiter.yaml` bei den Standard-Zusammenstellungen, Titel „Vorhaben auf
einer Seite“, mit `sicht: auftraggeber` und `format: einseiter`. Statt ganzer Bausteine stehen dort
elf Felder, je Feld höchstens vier Blöcke — Absatz, Listenpunkt, Zitat oder Tabellenzeile — wörtlich
aus den zugeordneten Bausteinen, in deren Reihenfolge; hat keiner davon Inhalt, steht `[offen]`. Kein
Block steht zweimal auf der Seite, und eine Einleitung, die auf `:` endet, zählt nicht. Gekürzt wird
nach fester Regel im Skript, kein Modell fasst zusammen; geprüft wird trotzdem jeder Baustein ganz.
Die Datei heißt nach der Zusammenstellung, `einseiter-<datum>.md`, und steht neben der
Auftraggeber-Fassung desselben Tages (Entscheidung [0014](decisions/0014-einseiter.md)). Die Felder
folgen den Bausteinen: je Feld eine Frage, die ein Lenkungskreis an das Vorhaben stellt, beantwortet
aus den Bausteinen, die sie ausführlich beantworten; das letzte zeigt die Kurzfassung der Einordnung
nach EU AI Act ([0015](decisions/0015-einordnung-ai-act.md)). Feldnamen und Zuordnung stehen nur in
der YAML:

| Feld | Bausteine |
|---|---|
| Zweck und Grenzen | 01-zweck, 03-ziele-nichtziele |
| Beteiligte und Betroffene | 11-beteiligte, 02-nutzer |
| Ablauf und Daten | 05-ablauf, 16-datenmodell |
| Lösungsweg | 12-loesungsueberblick, 17-komponenten |
| Werte und Anforderungen | 24-wertekette, 26-werte-im-system |
| Abnahme | 06-abnahme |
| Was schiefgehen kann | 18-risiken |
| Termine und Zulieferungen | 09-zulieferungen |
| Betrieb und laufende Kosten | 14-betrieb-uebergabe |
| Annahme im Betrieb | 28-einfuehrung-akzeptanz |
| Einordnung EU AI Act | 30-einordnung-kurz |

Interne Bausteine (19, 21, 23, 25, 27) kommen in kein Feld; die Sichtprüfung hielte sie an.

**Alles Vorhandene — `vollstaendig.yaml`.** Für den eigenen Blick auf den ganzen Stand gibt es eine
interne Zusammenstellung mit `format: vollstaendig` und leerer Liste `bausteine`: Das Skript nimmt
jeden Baustein, dessen `stand` nicht `vorlage` ist, in Nummernfolge, auch einen neuen, den keine Liste
nennt — so auch die Einordnung nach EU AI Act. Gepflegt wird dafür nichts (Entscheidung
[0015](decisions/0015-einordnung-ai-act.md)).

**Die Zusammenstellung wird geprüft, nicht vertraut:** Das Skript, das zusammenstellt, verweigert
jeden Baustein, dessen Kopf die Zielsicht nicht erlaubt, und prüft den fertigen Text auf interne
Begriffe, Kalkulation und Verlaufsspuren. Es ist `scripts/zusammenstellen.py`; Projektaufbau, Prüfreihenfolge,
Gate-Zuordnung und die Vereinigung der Begriffslisten (Plugin und Vorhaben) legt Entscheidung
[0009](decisions/0009-zusammenstellen.md) fest.

**Die Markierungen bleiben ehrlich, das Dokument lesbar.** Die Herkunftsmarkierungen `[gemessen]`,
`[Annahme]`, `[offen]` ([0012](decisions/0012-bestand-und-eingangsdokumente.md)) stehen ohne weiteres Feld in
jeder Ausgabe; unter dem Titel erklärt eine Lesehilfe die, die vorkommen. Wer für einen Auftraggeber eine ruhigere Fassung
braucht, setzt in der Zusammenstellung `markierungen: ausblenden`: Dann entfallen `[gemessen]` und
`[Annahme]`, `[offen]` bleibt als Wort „offen“ stehen, weil es Inhalt ist. Geprüft wird immer der
Text mit Markierungen; das Ausblenden kommt danach (Entscheidung
[0016](decisions/0016-markierungen-im-export.md)).

**Lesbar weitergeben.** Aus demselben geprüften Text entsteht neben dem Markdown eine druckfertige
HTML-Datei, in der die Ablaufdiagramme gezeichnet sind, und mit einem vorhandenen Chromium oder
Chrome das PDF — ohne Fremdpaket und ohne Installation; fehlt der Browser, bleibt es beim HTML
(Entscheidung [0017](decisions/0017-html-pdf-und-druckbild.md)). Ein langes Dokument bleibt lesbar:
ein Inhaltsverzeichnis vorne, Diagramme nie über einen Seitenumbruch, Markierungen klein und grau,
„Seite x von y“ unten (Entscheidung [0017](decisions/0017-html-pdf-und-druckbild.md)). Kurz soll es auch bleiben:
Eine neue Seite beginnt nur nach der Management Summary und nach dem Verzeichnis, die Bausteine
fließen weiter; Diagramme sind höchstens 120 mm hoch, damit vor ihnen keine halbe Seite leer bleibt,
und ein breites Diagramm wird von oben nach unten gezeichnet (Entscheidung
[0017](decisions/0017-html-pdf-und-druckbild.md)).

**Die erste Seite sagt, worauf es ankommt.** Wer im Management nur die erste Seite liest, findet
dort mit `zusammenfassung: ja` eine Management Summary. Sie sagt, worum es geht, wie das Vorhaben
nach EU AI Act vorläufig eingeordnet ist, was zu tun ist, welche Termine anstehen und was das
Vorhaben sicher scheitern ließe. Jede Zeile ist ein wörtlicher Auszug aus einem Baustein der
Zusammenstellung, ausgewählt nach fester Regel, und sie wird mit dem übrigen Dokument geprüft. Für
den Auftraggeber zeigt sie nur die offenen Punkte, die er selbst klärt (Entscheidung
[0018](decisions/0018-management-summary.md)).

---

## 6. Fallenkatalog

Typische Fallen bei der Spezifikation von KI-Vorhaben und was das Plugin gegen jede tut. Wo es
möglich ist, prüft ein Gate im Code.

| Falle | Gegenmaßnahme im Plugin |
|---|---|
| Ein als „Pflichtenheft" bezeichnetes Eingangsdokument ist nur ein Zielbild | K2: Eingangsdokument einordnen; Reifegrad steht im Kopf |
| Information kommt erst nach mehrfachem Nachfragen | K5 und PRD 8: jede Zulieferung mit Frist und Folge bei Ausbleiben |
| Ein Systemname wird durchgehend falsch geschrieben | Glossar mit verbindlicher Schreibweise; **Prüfung im Code** gegen das Glossar (`gates.py glossar`, [0005](decisions/0005-gates-tabellen-und-glossar.md)) |
| Eine Mail an den Kunden enthält inhaltliche Fehler, und die Korrektur trägt einen davon weiter | Kundensicht wird aus der Quelle erzeugt, nicht frei formuliert; Abläufe als Diagramm bestätigen lassen |
| Ein Dritter muss bestätigen, ob sein System das kann | Liste der Abhängigkeiten von Dritten mit Bestätigungsstatus |
| Kette Endkunde – Auftraggeber – Systembetreiber | K1 zuerst; bestimmt, welche Sicht an wen geht |
| Kundendaten und eigene Daten gemischt | K4: Datenklasse festlegen, bevor gearbeitet wird |
| Unausgesprochene Ziele der Beteiligten („unsere IT soll besser dastehen") | W5: Interessen erfassen — nur in der internen Sicht |
| Erfundene Zahl und erfundene Vergangenheit im Text | **Prüfung im Code:** jede Zahl ist `[gemessen]`, `[Annahme]` oder `[offen]` markiert, sonst blockiert (`gates.py zahl`, Ausnahmen, auch für Systemnamen mit Ziffer aus dem Glossar, in [0004](decisions/0004-gates-aufruf-und-ausnahmen.md)) |
| Änderungskommentare und Datumsstempel im übergabefähigen Dokument | **Prüfung im Code:** keine Phrase aus `scripts/verlaufsspuren.txt` (etwa „Korrektur vom") in Bausteinen (`gates.py verlauf`, [0004](decisions/0004-gates-aufruf-und-ausnahmen.md)) |
| Interne Infrastruktur-Historie im Kundendokument | Sichtbarkeit je Abschnitt; Liste interner Begriffe, die in Kundensichten blockiert |
| Dieselbe Aussage an mehreren Stellen, dann widersprüchlich | Skill **check**: Widersprüche zwischen Abschnitten finden |
| Kennzahl, die gar nicht messbar ist | G2: jede Kennzahl braucht einen Messweg, sonst keine Kennzahl — **Prüfung im Code** in den Bausteinen 06, 24 und 26 (`gates.py messweg`, [0005](decisions/0005-gates-tabellen-und-glossar.md), für 26 [0008](decisions/0008-werte-im-system.md)) |
| Aussage über eine Maschine ohne Messung — „keine Sicherung", obwohl der Hoster sichert | Aussagen über Systeme nur gemessen oder als Annahme; Hoster- und Betreiberebene ausdrücklich abfragen |
| Lizenz- oder Kostenannahme ohne Prüfung — „eigenes Konto nötig" | Kosten und Lizenzen als offene Punkte mit Prüfweg, nie als Feststellung |
| Die Datenbeschaffung wird gar nicht gefragt | W7 ist Pflicht |
| Abläufe als Prosa statt als Bild | Prozessfragen verlangen ein Diagramm |
| Mehrdeutige Menge stillschweigend ausgelegt — „zwei pro Tag" | Bei Mengen, Fristen, Beträgen: Rückfrage statt Annahme |
| Prüfer und Geprüfter sind dieselbe Person, etwa in einem kleinen Team | U7: als Risiko benennen, durch Prüfung im Code ersetzen |
| **Kein Fallback-Modell im Workflow** — fällt das Modell aus, wird abgekündigt, gedrosselt oder ändert sein Verhalten, steht der Ablauf | Pflichtfrage in U1: *Welches Modell, welcher Fallback, wann wird umgeschaltet, und wer merkt es?* Je Arbeitsschritt ein Ersatzmodell oder ausdrücklich „anhalten statt umschalten"; die goldenen Fälle (G8) laufen auch gegen den Fallback; Modellfassung im Prüfpfad. **Prüfung im Code** in den Bausteinen 14 und 17 (`gates.py fallback`, [0005](decisions/0005-gates-tabellen-und-glossar.md)) |
| **Modell ohne Bias-Prüfung gewählt** — das Modell antwortet bei Themen, die für den Anwendungsfall zählen, einseitig; der Fallback kann anders einseitig sein als das Hauptmodell; es fällt erst auf, wenn Menschen schon benachteiligt sind | Leitfrage U9: Themen und Prüffälle vor der Wahl, für Hauptmodell und Fallback; die Prüffälle laufen mit den goldenen Fällen (G8) vor jeder Änderung. Je Arbeitsschritt mit Modell eine Bias-Prüfung oder „nicht relevant, weil …“ mit Begründung. **Prüfung im Code** in den Bausteinen 14 und 17 (`gates.py bias`, [0006](decisions/0006-bias-pruefung.md)) |
| **Termin ohne Herkunft** — ein Datum steht fest, aber niemand weiß, ob ein Vertrag, ein Gesetz, ein Ereignis oder nur ein Wunsch es gesetzt hat; offen ist, ob Termin, Umfang oder Aufwand nachgibt; Zulieferungen anderer haben kein „bis wann“; eine Frist von außen, etwa die Abkündigung der Modellfassung, läuft unbemerkt ab | Leitfragen U10 und U11: Quelle und Folge je Termin, was fix ist, woran man zuerst merkt, dass ein Termin nicht hält, und wer dann entscheidet; je Zulieferung „von wem“ und „bis wann“; Fristen von außen, bei KI-Vorhaben immer, bis wann die Modellfassung von Hauptmodell und Fallback angeboten wird. Je Termin ein Tag oder ausdrücklich offen, nichts dazwischen; je Termin mit Tag eine klare Quelle — Vertrag, Gesetz, Ereignis oder Wunsch, ohne Fragezeichen oder „offen“ —, je Zulieferung ein „bis wann“ mit Datum oder datiertem Termin. **Prüfung im Code** in Baustein 09 (`gates.py termin`, [0007](decisions/0007-termine.md)) |
| **Regel mit Schaden nur im Prompt** — eine Anforderung, deren Verletzung Schaden anrichtet, hält nur der Prompt; auffallen kann es nicht, solange nirgends steht, wodurch eine Anforderung gehalten wird | Leitfrage G11 und Baustein 26: je Anforderung `gehalten durch` aus einer festen Liste und `Schaden` ja oder nein; nachgefragt im Skill **create**. **Prüfung im Code** in Baustein 26 (`gates.py gehalten-durch`, [0008](decisions/0008-werte-im-system.md)) |
| **Anforderung ohne Bedrohung oder Gegenmaßnahme** — eine Tabelle mit nur Kennzahl, Zielwert und Messweg lässt eine Anforderung ohne Gegenmaßnahme nicht auffallen | Baustein 26 mit fester Tabelle je Anforderung; **Prüfung im Code** (`gates.py evr-vollstaendig`, den Messweg prüft `messweg`, [0008](decisions/0008-werte-im-system.md)) |
| **Fehlender Kernwert, Wert ohne Rang** — ein Kernwert wie Vertraulichkeit gegenüber Kunden zeigt sich oft erst über eine Probe aus drei Blickwinkeln: Folgen für alle Beteiligten, Pflichten unabhängig vom Ergebnis, Haltung; ein anderer Wert fehlt in der Rangfolge | Leitfragen G9 (im Skill **create** drei einzelne Fragen) und G10; Wertetabelle mit Rang in 24. **Prüfung im Code** in Baustein 24, mit Abgleich gegen 26 (`gates.py rangfolge-vollstaendig`, [0008](decisions/0008-werte-im-system.md)) |

---

## 7. Aufbau des Plugins

| Skill | Aufgabe |
|---|---|
| **create** | Die Leitfragen von K bis U, Baustein für Baustein, Vorschlag → Bestätigung, Markierungen gesetzt; bei einem bestehenden System zuerst belegte Vorschläge aus dem Bestand; aus Eingangsdokumenten zuerst je Baustein ein Vorschlag mit Quelle |
| **check** | Widersprüche, unmarkierte Zahlen, Glossarverstöße, fehlende Messwege, offene Bestätigungen |
| **export** | Fragt „für wen?", schlägt die Zusammenstellung vor, stellt die Bausteine zusammen — mit Sichtprüfung je Baustein und Leckprüfung des fertigen Texts |
| **review** | Legt die Leitfragen neben ein bestehendes System, auf Wunsch nur einzelne Blöcke: je Leitfrage `beantwortet`, `teilweise`, `nicht beantwortet` oder `nicht aus dem Code beantwortbar`, mit Fundstelle, keine Bewertung |
| **classify** | Erste Einschätzung nach EU AI Act: sechs feste Schritte, die Klasse leitet `scripts/einordnung.py` ab; schreibt 29 und 30 erst nach Bestätigung, keine Rechtsberatung |

Die Vorlage selbst — alle Bausteine leer, mit ihren Leitfragen als Kommentar, plus die drei
Standard-Zusammenstellungen, der Einseiter und `vollstaendig` — liegt im Plugin und wird beim
Start eines Vorhabens ins Repository kopiert, durch `scripts/anlegen.py`, das nie eine vorhandene
Datei überschreibt. Der Rechtsstand für die Einordnung (`vorlage/recht/ai-act.yaml`) bleibt im
Plugin und wird nicht kopiert.

**create** (`skills/create/SKILL.md`) führt das Gespräch und ruft für alles, was blockieren
oder Dateien anlegen muss, ein Skript auf: `anlegen.py` beim Start, `vorschlag.py` nach K1 und
`gates.py alle` nach jedem bestätigten Baustein — Exit 1 hält den Baustein offen. Der Skilltext
wiederholt keine Gate-Regel; Grenze, Kopierregel und `vorhaben.yaml` legt Entscheidung
[0011](decisions/0011-gespraech-und-befehle.md) fest. Nach jedem Baustein steht eine Zeile Zwischenstand,
am Ende eines Blocks die Tabelle über den Block. Bei jedem Termin fragt **create** nach Quelle und
Folge, danach, was fix ist, je Zulieferung nach „von wem“ und „bis wann“ und nach Fristen von außen —
bei KI-Vorhaben immer, bis wann die Modellfassung von Hauptmodell und Fallback angeboten wird; ein
„im Herbst“ ist kein Datum. Ob der Eintrag reicht, meldet `gates.py termin` ([0007](decisions/0007-termine.md)).
Bei den Werten stellt **create** die Werteprobe aus G9 als drei einzelne Fragen — Folgen für alle
Beteiligten, Pflichten unabhängig vom Ergebnis, Haltung — und fragt bei G11 nach, wenn eine
Anforderung mit Schaden nur durch den Prompt gehalten werden soll: warum nicht im Code oder in
einem Gate. Ob der Eintrag reicht, melden `gates.py evr-vollstaendig`, `gehalten-durch` und
`rangfolge-vollstaendig` ([0008](decisions/0008-werte-im-system.md)).

Vor Block K fragt **create**: „neues Vorhaben“, „bestehendes System“ oder „aus Eingangsdokumenten
vorbefüllen“ (unten). Bei einem bestehenden
System stehen Antworten wie Modell und Fallback schon in Code, Konfiguration und README. Dann
gilt: Bestand lesen, je Baustein einen belegten Vorschlag machen, bestätigen lassen, erst dann
schreiben. Was gelesen werden darf, gibt `scripts/bestand.py` aus, je Datei mit der Quelle `code`
oder `spec` — ohne `.git/`, die eigenen Arbeitsdateien (Bausteine, Zusammenstellungen, Vorschläge, Glossar,
`vorhaben.yaml` unter `documents/`, frühere Ausgaben unter `ausgabe/`; die übrige Spezifikation
unter `documents/` wird gelesen, Entscheidung [0012](decisions/0012-bestand-und-eingangsdokumente.md)), Erzeugtes, Symlinks, Binärdateien, große Dateien und Dateien,
deren Name oder Pfad nach einem Geheimnis aussieht; nur die Zahl der ausgelassenen Dateien je Grund erscheint. Jede Aussage über das System
trägt `[gemessen]` mit dem Beleg `<!-- beleg: <pfad>:<zeile> -->`, `[Annahme]` oder `[offen]`. Vor
jeder Bestätigung zeigt `scripts/belege.py` zu jedem Beleg die Zeile, auf die er zeigt, und hält
einen Beleg an, dessen Datei nicht in der Liste steht oder dessen Zeile fehlt. Der Beleg bleibt im
Baustein und erscheint in keiner Ausgabe. Weil die Ausschlussliste nie vollständig
ist, übernimmt der Skill keine Werte, die wie Schlüssel aussehen. Modi, Ausschlussliste samt ihrer
Grenze und Belegformat legt Entscheidung [0012](decisions/0012-bestand-und-eingangsdokumente.md) fest; ein
erfundenes bestehendes System liegt unter `tests/beispiel-system/`.

Die dritte Antwort vor Block K ist „aus Eingangsdokumenten vorbefüllen“. Liegen schon Unterlagen
vor — Briefing, Mails, eine Anleitung zu einem ähnlichen System —, nennt der Mensch Dateien oder
einen Ordner; **create** liest nur diese und legt je Baustein einen Vorschlag unter
`documents/vorschlaege/<baustein>.md` ab, jede Aussage mit ihrer Quelle als Kommentar. `gates.py
zahl` läuft über jeden Vorschlag, bis er sauber ist. Werte (24, 26, 27) und Einordnung (29, 30)
bekommen nur eine Liste der Kandidaten, ihre eigenen Fragen bleiben. Danach läuft das Durchgehen wie
sonst: Vorschlag im Chat, nur die offenen Leitfragen, „Passt so“, Schreiben, `gates.py alle`; der
Vorschlag wird danach gelöscht. Welche Unterlagen gelesen werden, ist eine Absprache, kein Skript
prüft es. `bestand.py` zählt den Ordner zu den eigenen Arbeitsdateien, Zusammenstellen und
`gates.py alle documents/bausteine` sehen ihn nicht (Entscheidung
[0012](decisions/0012-bestand-und-eingangsdokumente.md)).

Für eine Aufwandsschätzung braucht der Auftraggeber kein vollständiges Vorhaben, sondern eine
Lösungsskizze mit Schätzung. Dafür gibt es `create --estimate`: das Vorbefüllen, beschränkt auf die
Schätz-Bausteine 01, 03, 04, 05, 10, 11, 12, 17, 21 und 22. Die Einheit — in wessen Zeit, Raster,
Pauschale für Projektbegleitung, Kalibrierung — steht nach Block K und vor der ersten Zahl als
Block `schaetzung:` in `documents/vorhaben.yaml`. 05 trägt je Teil Ablauf und technische Umsetzung,
21 die Positionstabelle (Inhalt, Annahme, Ansatz, Spanne je Position) und die Stufen. Raster,
Summen, Spannen und Pauschale rechnet `scripts/schaetzung.py`, nicht der Skill; auf dem Vorschlag
für 17 laufen `fallback` und `bias` schon vor dem Durchgehen. Ausgegeben wird über die
Zusammenstellung `schaetzung`, Sicht `intern` (Entscheidung [0019](decisions/0019-schaetzmodus.md)).

**review** (`skills/review/SKILL.md`) nimmt den Code eines bestehenden Systems und legt die
Leitfragen daneben; vorher muss kein `create` gelaufen sein. Die Fragen gibt `scripts/leitfragen.py`
aus, gelesen aus Abschnitt 3 dieses Dokuments — der Skilltext schreibt keine ab, eine neue
Leitfrage erscheint so von selbst. Mit `--konstellation`, `--warum`, `--gestaltung` oder
`--umsetzung`, auch zusammen, kommen nur die Fragen dieser Blöcke (`/specwright:review --gestaltung`;
Blöcke, IDs und Schalter: Entscheidung [0003](decisions/0003-bloecke-und-ids.md)); der Skill gibt
seine Argumente über stdin an das Skript weiter, nicht durch die Shell, und hält bei einem
unbekannten an. Das System
liest er nur über `scripts/bestand.py`. Je Leitfrage gilt eines von vier Ergebnissen: `beantwortet`
und `teilweise` mit Fundstelle, bei `teilweise` mit dem, was fehlt; `nicht beantwortet`, wenn die
Frage das System betrifft, der Bestand aber nichts dazu sagt; `nicht aus dem Code beantwortbar`,
wenn sie sich an Menschen richtet — Beteiligte, Ziele, Werte, Vereinbarungen. Eine Fundstelle aus der
Spezifikation trägt `[spec]`. Zeilen zählt er nicht
selbst; `scripts/belege.py` zeigt zu jeder Fundstelle die Zeile. Die Antwort ist eine Tabelle
`Leitfrage | Ergebnis | Fundstelle | Was fehlt` mit einer Zeile der Zahl je Ergebnis darunter,
danach die Frage „Lücken mit create füllen“ oder „fertig“. Er ändert nichts und gibt keine Note,
keinen Erfüllungsgrad und keine Aussage „konform“ — das Plugin spezifiziert, es zertifiziert nicht.
Gates laufen in **review** nicht, dafür ist **check** da. Ergebnisse, Schalter und Grenze legt
Entscheidung [0013](decisions/0013-review-gegen-leitfragen.md) fest; der Testfall liegt unter
`tests/beispiel-system-abgleich/`.

Die Skills werden als `/specwright:create`, `/specwright:export`, `/specwright:check`,
`/specwright:review` und `/specwright:classify` aufgerufen; Skripte und Skilltexte bleiben deutsch. Fragen mit festen Antworten — die Bestätigung
eines Vorschlags („Passt so“ ist das einzige Ja), „Für wen?“, die Auswahl je offenem Fund — stellen
die Skills über das Auswahl-Werkzeug von Claude Code, sonst als nummerierte Liste im Text — in
**review** am Ende „Lücken mit create füllen“ oder „fertig“ ([0013](decisions/0013-review-gegen-leitfragen.md)); die
Leitfragen bleiben Freitext ([0011](decisions/0011-gespraech-und-befehle.md)). Bestätigt
eine Frage einen Vorschlag, steht er vorher vollständig im Chat und die Frage folgt als Text in
derselben Nachricht; das Auswahl-Werkzeug nur, wenn der ganze Vorschlag im Feld `preview` steht
([0011](decisions/0011-gespraech-und-befehle.md)). Ein
erfundenes Beispielvorhaben liegt unter `tests/beispiel/`.

Gates als Skripte, nicht als Prompt:

1. Unmarkierte Zahl → blockiert.
2. Verlaufsspur im übergabefähigen Text → blockiert.
3. Interner Abschnitt oder Begriff in einer Kundensicht → blockiert.
4. Systemname nicht im Glossar oder falsch geschrieben → blockiert.
5. Kennzahl ohne Messweg → blockiert.
6. Rechtliche Aussage ohne Rechtsstand → blockiert.
7. KI-Arbeitsschritt ohne Fallback-Modell oder ohne ausdrückliches „anhalten statt umschalten" → blockiert.
8. KI-Arbeitsschritt ohne Bias-Prüfung oder mit „nicht relevant“ ohne Begründung → blockiert.
9. Termin mit einem Datum, das weder ein Tag noch ausdrücklich offen ist, Termin ohne klare Quelle (Vertrag, Gesetz, Ereignis oder Wunsch) oder Zulieferung ohne „bis wann“ mit Datum oder datiertem Termin → blockiert.
10. Anforderung je Wert (EVR) ohne Bedrohung, Gegenmaßnahme, Kennzahl oder Schaden (`ja` oder `nein`) → blockiert.
11. Anforderung, die nichts aus der festen Liste hält und keinen geplanten Halter mit Vorgang hat, oder Anforderung mit Schaden, die nur der Prompt hält, ohne geplanten Code- oder Gate-Halter mit Vorgang → blockiert.
12. Wert ohne Rang, doppelter Rang oder Wert einer Anforderung, der nicht in der Rangfolge steht → blockiert.
13. Vorläufige Klasse nach EU AI Act, die nicht zur Tabelle der Einordnung passt, eine Kurzfassung, die von dem abweicht, was die Tabelle ergibt, oder eine Einordnung ohne Rechtsstand und Hinweis „keine Rechtsberatung“ → blockiert.

Gates 1, 2 und 6 stehen in `scripts/gates.py` (`zahl`, `verlauf`, `recht`). Aufruf,
Markierungssyntax, Ausnahmen des Zahlen-Gates und das Format der Phrasenliste legt Entscheidung
[0004](decisions/0004-gates-aufruf-und-ausnahmen.md) fest; ein Systemname mit Ziffer, der im Glossar in seiner
verbindlichen Schreibweise steht (`Bitrix24`), ist dort
ebenfalls keine Zahl. Gates 4, 5 und 7 stehen ebenda (`glossar`, `messweg`,
`fallback`); Tabellenerkennung, Leer-Regel, Glossarsuche und Schreibweisenregel legt Entscheidung
[0005](decisions/0005-gates-tabellen-und-glossar.md) fest. Gate 4 prüft die Schreibweise der im Glossar geführten
Namen; ob ein Systemname überhaupt im Glossar steht, prüft es nicht. Ist kein Glossar auffindbar
und keins angegeben, entfällt Gate 4 in `gates.py alle` mit Hinweis, statt den Lauf mit Exit 2
abzubrechen (Entscheidung [0005](decisions/0005-gates-tabellen-und-glossar.md)). Gate 8 steht ebenfalls dort
(`bias`), in denselben Bausteinen und mit derselben Tabellenlogik wie `fallback`; Spalte, Leer-Regel
und die begründete Ausnahme legt Entscheidung [0006](decisions/0006-bias-pruefung.md) fest. Ob eine
Bias-Prüfung inhaltlich genügt, prüft es nicht. Gate 9 steht ebenfalls dort (`termin`), nur in
Baustein 09, mit derselben Tabellenlogik und Leer-Regel; die beiden Tabellen und die vier Quellen
legt Entscheidung [0007](decisions/0007-termine.md) fest. Ob ein Termin realistisch ist, prüft es
nicht.

Gates 10, 11 und 12 stehen ebenfalls dort (`evr-vollstaendig` und `gehalten-durch` in Baustein 26,
`rangfolge-vollstaendig` in Baustein 24 mit Abgleich gegen 26 im selben Ordner), mit derselben
Tabellenlogik und Leer-Regel; `messweg` wirkt auch in 26, damit eine Zelle nur einen Befund gibt.
Die Spalte `Schaden`, die feste Liste für `gehalten durch` samt den Schreibweisen der Praxis, den
Abgleich und die Ausnahmen der Spalten `Rang`, `EVR` und `Wert` vom Gate `zahl` legt Entscheidung [0008](decisions/0008-werte-im-system.md) fest. Ob eine Gegenmaßnahme wirkt oder ob
`gehalten durch` stimmt, prüfen sie nicht. Ein geplanter Halter mit Vorgang
(`[offen: code (Sperre, #123)]`) ist eine dokumentierte Lücke, die nicht blockiert und im Export
sichtbar bleibt — so kann die Spezifikation eines bestehenden Systems seine Lücken zeigen, statt
einen Halter zu behaupten ([0008](decisions/0008-werte-im-system.md)). Ob der Vorgang
existiert, prüft das Gate nicht.

Gate 13 steht ebenfalls dort (`einordnung`, das zwölfte Gate in `gates.py`), in Baustein 29 und
in der Kurzfassung 30, die es gegen das abgleicht, was die Tabelle in 29 im selben Ordner ergibt.
Rechtsstand und „keine Rechtsberatung“ verlangt es in beiden selbst, weil das Gate `recht` bei den
meisten Klassen nicht auslöst. Es baut die Ableitung nicht nach, sondern ruft dieselben
Funktionen wie `scripts/einordnung.py`; Bereiche, Fälle, Pflichtenbereiche und Fristen stehen nur im
Rechtsstand `vorlage/recht/ai-act.yaml`, der im Plugin bleibt. Ob die Antworten stimmen, prüft es
nicht — es ist eine erste Einschätzung, keine Rechtsberatung und keine Konformitätsbewertung
(Entscheidung [0015](decisions/0015-einordnung-ai-act.md)).

**classify** (`skills/classify/SKILL.md`) stellt die sechs Schritte der Einordnung — Rolle, Verbot,
Hochrisiko, Ausnahme, Transparenz, Modell mit allgemeinem Verwendungszweck — in fester Reihenfolge,
feste Antworten über das Auswahl-Werkzeug, Bereiche und Fälle aus `einordnung.py --auswahl`. Bei
einem bestehenden System liest er nur über `bestand.py` und belegt mit `belege.py`. Tabelle und
Übernahme zeigt er vollständig im Chat und fragt dazu als Text
([0011](decisions/0011-gespraech-und-befehle.md)). Er schreibt 29
erst nach „Passt so“, ruft dann `einordnung.py` auf und erklärt das Ergebnis, ohne es zu ändern; mit
„in Baustein übernehmen“ kommen die Klasse in 29 und die Kurzfassung in 30, danach läuft
`gates.py alle`.

Gate 3 steht in `scripts/zusammenstellen.py`: Sichtprüfung je Baustein und Leckprüfung des fertigen
Texts mit den Gates aus `gates.py` und der Liste interner Begriffe (`vorlage/intern-begriffe.txt`,
im Vorhaben erweiterbar), alles vor dem Schreiben (Entscheidung
[0009](decisions/0009-zusammenstellen.md)). Gate-Befunde blockieren dort jede Sicht außer `intern`.
Die interne Fassung ist die Arbeitsfassung: Sie wird trotz Gate-Befund geschrieben, die Befunde
stehen als Warnung auf stderr. Sicht, offener Codezaun und Kommentarrest blockieren auch sie
(Entscheidung [0010](decisions/0010-hooks-und-intern.md)). Beim Einseiter prüft
das Skript jeden Baustein ganz, nicht nur die Zeilen, die auf der Seite landen, und dazu die Seite
selbst (Entscheidung [0014](decisions/0014-einseiter.md)). Fehlt `<D>/glossar.md`, entfällt
beim Zusammenstellen nur Gate 4, mit Hinweis auf stderr; ein vorhandenes, aber unlesbares Glossar
bleibt ein Aufruffehler (Entscheidung [0009](decisions/0009-zusammenstellen.md)). Erst nach
allen Prüfungen entstehen aus demselben Text Markdown, HTML und, mit einem Browser im `PATH`, PDF;
blockiert die Prüfung, entsteht keine davon (Entscheidung
[0017](decisions/0017-html-pdf-und-druckbild.md)). Die Management Summary steht im Dokument, bevor die
Leckprüfung läuft; sie zitiert nur Bausteine der Zusammenstellung (Entscheidung
[0018](decisions/0018-management-summary.md)).

Zwei Hooks in `hooks/hooks.json` holen die Gates an das Schreiben heran, ebenfalls nach
[0010](decisions/0010-hooks-und-intern.md). Nach jedem `Write`, `Edit` oder `MultiEdit` an einer
`*.md` unter `documents/bausteine/` laufen dieselben Gates wie bei `gates.py alle`; ein Befund geht
sofort als Rückmeldung an Claude, nicht erst beim Export. Der Hook nimmt das Schreiben nicht zurück,
Claude korrigiert den Baustein. Vor jedem Schreibvorgang nach `ausgabe/` lehnt ein zweiter Hook ab:
Fassungen entstehen nur über **export**. Schreibzugriffe über `Bash` und eigene Ziele über
`--ausgabe` erfassen die Hooks nicht, und sie wirken nur dort, wo specwright aktiviert ist.

---

## 8. Offen

| Frage | Optionen |
|---|---|
| Abgabeformat der Kundensicht | Markdown, HTML und PDF sind gebaut ([0017](decisions/0017-html-pdf-und-druckbild.md)); offen bleibt, ob dazu eine Seite wie das Artifact kommt |
| Wertekette und Werte im System (24, 26) in der Endkunden-Sicht | ganz, gekürzt, oder gar nicht — sie sind Verkaufsargument und Angriffsfläche zugleich |
| Anschluss an `stagecrew` | ob **export** direkt Vorgänge nach `/create-issue`-Standard vorschlägt |
