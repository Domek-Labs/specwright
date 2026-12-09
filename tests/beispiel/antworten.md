# Antworten auf die Leitfragen — Beispielvorhaben

> **Beispielvorhaben, erfunden.** Alle Namen, Stellen, Systeme und Zahlen sind ausgedacht. Die
> Antworten dienen als Eingabe für einen Probedurchlauf des Skills `create`; aus ihnen ist
> `documents/` daneben befüllt.

Vorhaben: E-Mails mit Zählerständen beim Wasserverband Beispieltal werden vorsortiert; ein
Sprachmodell schlägt Haushalt, Zähler und Stand vor, die Sachbearbeitung bestätigt.

## K — Konstellation und Umgebung

- **K1** Endkunde ist der Wasserverband Beispieltal. Auftraggeber ist die Beispiel Systemhaus GmbH
  als Generalunternehmer; ich arbeite als Subunternehmer für sie. Die Systeme betreibt das
  Rechenzentrum Beispielhof. Betroffen sind mehrere Personen: die Sachbearbeitung (ein Team), die
  Haushalte, der Ablesedienst.
- **K2** Eine Zielbeschreibung des Generalunternehmers, als Mail mit Anhang. Ein Wunschbild, kein
  Pflichtenheft — ohne Mengen, ohne Abnahmekriterien.
- **K3** BeispielZähler (Haushalte, Zähler, Stände) und Beispielpost (Postfach Zählerstände), beide
  beim Rechenzentrum Beispielhof; Zugang über Lesekennungen; ansprechbar ist die Servicestelle.
- **K4** Kundendaten des Verbands, personenbezogen. Gearbeitet wird nur im Rechenzentrum.
- **K5** Der Generalunternehmer bestätigt den Ablauf bis 01.12.2026, das Rechenzentrum liefert
  Kennungen und die Auskunft zur Sicherung bis 08.12.2026, der Verband die Testmappe bis
  15.12.2026. Bleibt etwas aus, verschiebt sich die Testphase.

## W — Warum

- **W1** Die Sachbearbeitung tippt Zählerstände aus Mails ab; in der Ablesezeit staut es sich.
  Gelöst ist es, wenn sie nur noch fertige Vorschläge bestätigt.
- **W2** Der Rückstand wächst mit jeder Ablesezeit, Abrechnungen verzögern sich.
- **W3** Gebaut wird das Vorsortieren mit Bestätigung. Nicht dazu gehören automatische Übernahme,
  Antwortmails und Zählerfotos.
- **W4** Nutzen: weniger Abtippen und Tippfehler. Ein falsch übernommener Stand schadet am meisten
  dem Haushalt.
- **W5** Die Sachbearbeitung arbeitet damit, die Haushalte merken es kaum, der Ablesedienst erfährt
  nie davon, obwohl sich seine Planung ändert. Der Generalunternehmer sucht eine Referenz, die
  Teamleitung sorgt sich um Stellen.
- **W6** Scheitern lässt es eine Übernahme ohne Bestätigung oder fehlende Kennungen.
- **W7** Mailtext aus Beispielpost, Haushalte und Stände aus BeispielZähler, je über eine
  Lesekennung; Aufwand: Antrag beim Rechenzentrum.
- **W8** DSGVO, Auftragsverarbeitung über den Generalunternehmer; ob der AI Act eine Kennzeichnung
  verlangt, ist offen. Orientierung, keine Rechtsberatung.
- **W9** Die Sachbearbeitung tippt nicht mehr ab und hat in der Ablesezeit keinen Rückstau; die
  Haushalte bekommen schneller Antwort und eine Abrechnung mit dem richtigen Stand; der Ablesedienst,
  der nie davon erfährt, muss seltener nachablesen.
- **W10** Der Wasserverband betreibt das System, gebaut wird es in seinem Auftrag. Kein Verbot, kein
  hohes Risiko: Wasserversorgung gehört zwar zur kritischen Infrastruktur, das Herauslesen von
  Zählerständen steuert aber keine Anlage, und die Übernahme entscheidet ein Mensch. Ob die
  Vorschläge gekennzeichnet werden müssen, ist offen (wie bei W8). Das Sprachmodell wird als Dienst
  gekauft, nicht angeboten. Erste Einschätzung, keine Rechtsberatung.

## G — Gestaltung

- **G1** Richtigkeit vor Geschwindigkeit, dann Daten in der vereinbarten Umgebung, dann Entlastung.
- **G2** Je Wert eine Anforderung oder mehr: vertauschter Haushalt → Abgleich von Nummer und
  Adresse; Übernahme ohne Prüfung → nur über „Bestätigen“; Daten außerhalb des Rechenzentrums →
  Modell als Dienst im Rechenzentrum; unverständlicher Vorschlag → kurzer Satz ohne Fachsprache. Je
  Anforderung eine Kennzahl mit Messweg, etwa vertauschte Haushalte in der monatlichen Stichprobe.
- **G3** Die Zählernummer muss stimmen, die Grußformel nicht. Vorschläge werden gelöscht, nicht
  entpersonalisiert.
- **G4** Bestätigung aus Gewohnheit — dagegen eine regelmäßige Stichprobe.
- **G5** Rückholbar bis zur Bestätigung; die Übernahme entscheidet immer ein Mensch.
- **G6** Abgleich, Plausibilität und „keine Übernahme ohne Bestätigung“ im Code; im Prompt nur das
  Herauslesen. Das System ändert keine Regel selbst.
- **G7** Bei Störung bleibt die Mail im Postfach, die Sachbearbeitung arbeitet von Hand weiter.
- **G8** Goldene Fälle aus der Testmappe vor jeder Änderung, gegen Hauptmodell und Fallback.
- **G9** Folgen für alle: Die Haushalte erfahren nie, dass ein Modell ihre Mail liest. Pflicht, gleich
  was herauskommt: Verschwiegenheit über ihre Daten. Daraus kommt der Wert Vertraulichkeit der
  Kundendaten, der in G1 noch fehlte. Haltung: vorsichtig und sachlich; im Zweifel bleibt das Feld
  leer, statt dass ein Stand geraten wird.
- **G10** Alle drei Werte haben einen Rang. Steht schnelles Arbeiten gegen einen richtigen Stand,
  gilt der richtige Stand; steht Entlastung gegen Vertraulichkeit, bleiben die Daten im
  Rechenzentrum.
- **G11** Den Abgleich hält der Code, die Bestätigung Code, Oberfläche und Mensch, die Vertraulichkeit
  ein Gate in der Auslieferung und der Betrieb. Nur der verständliche Satz im Vorschlag steht allein
  im Prompt — eine Verletzung kostet Zeit, aber keinen Schaden.
- **G12** Je Wert Haltung und Prüffrage: vorsichtig („Steht jede Ziffer so in der Mail?“),
  zurückhaltend („Ist etwas Unnötiges übernommen?“), knapp („Versteht die Sachbearbeitung das ohne
  Rückfrage?“).

## U — Umsetzung

- **U1** Gekauft: Sprachmodell als Dienst im Rechenzentrum. Gebaut: Abholdienst, Abgleich,
  Oberfläche, Übernahme. Modell Typ A, Fallback Typ B, Umschaltung nach drei Fehlschlägen in
  Folge, die Betreuung bekommt eine Meldung; fällt auch Typ B aus, wird angehalten.
- **U2** Ablauf als Diagramm in `05-ablauf`, Bestätigung durch den Generalunternehmer ausstehend.
- **U3** Testphase, Parallelbetrieb, Übergabe; eine Frist hat nur die Testphase.
- **U4** Testmappe läuft durch, Modellausfall wird nachgestellt, Mail ohne Nummer landet in der
  Handablage.
- **U5** Monatlich korrigierte Vorschläge und Bearbeitungszeit aus dem Prüfprotokoll.
- **U6** Abgeschaltet bei Umstellung auf ein Kundenportal oder wenn zu viele Vorschläge korrigiert
  werden müssen.
- **U7** Die Abnahme macht der Verband; ich prüfe sonst meine eigene Arbeit.
- **U8** Kennzeichnungspflicht, Termin der Ablesezeit, Löschfrist; intern Vergütung der Testphase
  und Vertretung.
- **U9** Einseitig werden könnte das Vorlesen bei Mails in einfacher Sprache, mit Tippfehlern, in
  einer anderen Sprache oder von Absendern mit ausländisch klingendem Namen. Geprüft wird vor der
  Wahl mit Fällen aus der Testmappe, die denselben Zählerstand in diesen Formen enthalten, gegen
  Typ A und Typ B; das Ergebnis muss in allen Formen gleich sein.
- **U10** Fest steht das Ende der Testphase: vor der nächsten Ablesezeit, ein Ereignis, dessen Tag
  der Verband noch nennt. Die Vorstellung im Verbandsausschuss am 22.04.2027 ist ein Wunsch der
  Geschäftsführung, ohne Folge, wenn sie sich verschiebt. Fix sind der Termin der Testphase und der
  Aufwand; nachgeben muss der Umfang. Zuerst merkt man es, wenn die Lesekennungen am 08.12.2026
  fehlen; dann entscheidet der Generalunternehmer.
- **U11** Zulieferungen wie in K5, dazu nennt der Verband den Tag der Ablesezeit bis 15.01.2027.
  Die Nachfolgefassung für Typ A benennt das Rechenzentrum drei Monate vor deren Angebotsende. Von
  außen laufen das Angebotsende der Fassung von Typ A am 30.09.2027 und das des Fallbacks Typ B am
  31.03.2028 (je Abkündigung durch den Anbieter) und das Ende der Lesekennungen am 31.12.2027
  (Nutzungsvereinbarung mit dem Rechenzentrum); ein gesetzlicher Stichtag ist nicht bekannt.
- **U12** Die Sachbearbeitung kennt Zähler und Abrechnung, muss aber lernen, Vorschläge zu prüfen
  statt abzutippen: kurze Einführung am eigenen Postfach vor dem Start. Das Rechenzentrum betreibt
  noch kein Sprachmodell als Dienst und lernt es bei der Übergabe.
- **U13** Laufend im Monat etwa 140 EUR [Annahme] für das Modell und 60 EUR [Annahme] für Betrieb
  und Sicherung im Rechenzentrum, dazu 4 Stunden [Annahme] eigene Zeit für die Betreuung. Der größte
  Posten ist das Modell.
- **U14** Annehmen muss es die Sachbearbeitung. Früh zu sehen ist es am Anteil der Mails, die trotz
  Vorschlag abgetippt werden. Widerstand ist absehbar, solange das Prüfen länger dauert als das
  Abtippen.

## Organisationsfragen

Weil K1 mehrere betroffene Personen ergibt: Akzeptanz über die Begleitung der Testphase durch eine
Person aus dem Team, Schulung als kurze Einführung am eigenen Postfach.
