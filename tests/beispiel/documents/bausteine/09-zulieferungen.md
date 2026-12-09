---
baustein: 09-zulieferungen
sichten: [intern, auftraggeber, endkunde]
leitfragen: [K5, U10, U11]
stand: 2026-11-17
---

# Zulieferungen

<!--
Leitfragen für diesen Baustein, als Arbeitshilfe beim Ausfüllen. Die Antworten
gehören in den Text darunter, nicht in diesen Kommentar.

K5: Was muss wer liefern oder bestätigen, bis zu welchem Termin — und was folgt, wenn es nicht kommt?
U10: Welche Termine hat das Vorhaben, mit welchem Datum, und wer oder was hat sie gesetzt — Vertrag, Gesetz, Ereignis oder Wunsch? Was folgt, wenn einer reißt, was davon ist fix, woran zeigt sich zuerst, dass er wackelt, und wer entscheidet dann?
U11: Welche Zulieferung kommt von wem bis wann? Welche Frist läuft von außen mit — bis wann die gewählte Modellfassung angeboten wird, wann eine Lizenz oder ein Vertrag endet, welcher gesetzliche Stichtag gilt?
-->

<!-- Feste Spalten, Gate termin (specwright, Entscheidung 0007): das Datum ist ein Tag (TT.MM.JJJJ) oder ausdrücklich offen, und jeder Termin mit Tag braucht eine Quelle, die mit Vertrag, Gesetz, Ereignis oder Wunsch beginnt — ohne Fragezeichen, ohne „offen“ und ohne Markierung Annahme. -->

| Termin | Datum | Quelle | Folge bei Überschreitung |
|---|---|---|---|
| Ende der Testphase, vor der nächsten Ablesezeit | [offen] | Ereignis: Ablesezeit des Wasserverbands | Der Parallelbetrieb fiele in die Ablesezeit; dort bliebe es bei der Handarbeit |
| Angebotsende der Fassung von Sprachmodell Typ A (Beispiel) | 30.09.2027 | Ereignis: Abkündigung durch den Anbieter, angekündigt in der Dienstliste des Rechenzentrums Beispielhof | Ohne Umstieg steht das Vorsortieren ab diesem Tag; Umstieg wie in 14-betrieb-uebergabe |
| Angebotsende der Fassung von Sprachmodell Typ B (Beispiel) | 31.03.2028 | Ereignis: Abkündigung durch den Anbieter, angekündigt in der Dienstliste des Rechenzentrums Beispielhof | Danach gibt es keinen Fallback mehr; vorher wird ein neuer gewählt und geprüft wie in 14-betrieb-uebergabe |
| Ende der Lesekennungen | 31.12.2027 | Vertrag: Nutzungsvereinbarung mit dem Rechenzentrum Beispielhof | Abholdienst und Abgleich stehen still, bis die Kennungen verlängert sind |
| Vorstellung im Verbandsausschuss | 22.04.2027 | Wunsch der Geschäftsführung des Wasserverbands | Keine vertragliche Folge; vorgestellt wird der Stand, der dann läuft |

<!-- Feste Spalten, Gate termin (specwright, Entscheidung 0007): jede Zulieferung braucht ein „bis wann“ mit Datum (TT.MM.JJJJ) oder mit einem Termin aus der Tabelle oben, der einen Tag hat, etwa „zwei Wochen vor Go-live“. -->

| Zulieferung | von wem | bis wann | Folge, wenn sie fehlt |
|---|---|---|---|
| Bestätigung des Ablaufdiagramms | Generalunternehmer | 01.12.2026 | Der Bau beginnt nicht; die Testphase verschiebt sich |
| Lesekennungen für BeispielZähler und Beispielpost | Rechenzentrum Beispielhof | 08.12.2026 | Entwicklung nur gegen künstliche Daten |
| Bestätigung der Postfachsicherung | Rechenzentrum Beispielhof | 08.12.2026 | Die Sicherung bleibt als Risiko geführt |
| Testmappe mit künstlichen Mails | Sachbearbeitung des Wasserverbands | 15.12.2026 | Abnahme nur mit selbst erstellten Mails |
| Nachfolgefassung für Typ A benennen | Rechenzentrum Beispielhof | drei Monate vor Angebotsende der Fassung von Sprachmodell Typ A (Beispiel) | Der Umstieg lässt sich nicht mehr mit den goldenen Fällen prüfen; es wird auf Typ B umgeschaltet |
| Tag der nächsten Ablesezeit | Wasserverband Beispieltal | 15.01.2027 | Das Ende der Testphase bleibt offen; geplant wird gegen den frühesten möglichen Tag |

- **Fix** ist das Ende der Testphase, weil die Ablesezeit nicht wartet. Nachgeben muss der Umfang:
  Was bis dahin nicht steht, kommt erst im Parallelbetrieb dazu.
- **Zuerst zeigt es sich** an den Lesekennungen: Fehlen sie am 08.12.2026, ist das Ende der
  Testphase in Gefahr. Dann entscheidet der Generalunternehmer, ob die Testphase mit künstlichen
  Daten weiterläuft oder der Umfang kleiner wird.
- **Fristen von außen** sind das Angebotsende der Modellfassungen von Typ A und Typ B und das Ende
  der Lesekennungen. Ein gesetzlicher Stichtag ist für dieses Vorhaben nicht bekannt.
