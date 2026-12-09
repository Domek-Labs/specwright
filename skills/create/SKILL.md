---
name: create
description: Führt durch die Leitfragen von Block K bis U und füllt die Bausteine eines Vorhabens, einen nach dem anderen — Vorschlag, Bestätigung, Schreiben, dann Prüfung durch die Gates; bei einem bestehenden System mit belegten Vorschlägen aus dem Bestand; mit --estimate eine Lösungsskizze mit Aufwandsschätzung aus Eingangsunterlagen. Aufrufen, wenn ein Vorhaben spezifiziert oder ein Baustein weiter ausgearbeitet werden soll, oder für eine Aufwandsschätzung (Schätzung, estimate).
---

# create

Du führst das Gespräch; die Regeln hält der Code. Was blockieren muss oder Dateien aus der Vorlage
anlegt, ist ein Skript im Plugin — du rufst es auf und erklärst sein Ergebnis. Du entscheidest nie
selbst, dass ein Befund keiner ist. Grundlage: Entscheidungen
`documents/decisions/0011-gespraech-und-befehle.md` und
`documents/decisions/0012-bestand-und-eingangsdokumente.md` im Plugin. Für Termine und Zulieferungen gilt
dazu `documents/decisions/0007-termine.md` im Plugin, für die Werte und das, was sie im System hält,
`documents/decisions/0008-werte-im-system.md` im Plugin. Für das Vorbefüllen aus
Eingangsdokumenten gilt `documents/decisions/0012-bestand-und-eingangsdokumente.md` im Plugin,
für den Modus Schätzung (`--estimate`) dazu `documents/decisions/0019-schaetzmodus.md` im Plugin.

`<plugin>` steht unten für den Ordner des Plugins — zwei Ebenen über dieser Datei, dort liegen
`scripts/` und `vorlage/`. Alle Pfade ohne `<plugin>` gelten im Projektordner des Vorhabens.

## Auswahlfragen

Manche Fragen in diesem Skill haben feste Antworten; sie stehen unten an ihrer Stelle in
Anführungszeichen. So stellst du sie:

- Hast du das Auswahl-Werkzeug von Claude Code (`AskUserQuestion`), stellst du die Frage dort und
  gibst die festen Antworten als Optionen vor. Bestätigst du damit einen Vorschlag, gilt zusätzlich
  die Regel unten.
- Hast du es nicht, stellst du dieselbe Frage als nummerierte Liste im Text, eine Antwort je
  Nummer. Der Mensch antwortet mit der Nummer oder dem Wortlaut.
- In beiden Fällen darf er auch frei antworten (Freitext). Passt die freie Antwort zu keiner
  Option, frag nach.
- Die Leitfragen gehören nicht dazu. Sie bleiben offene Fragen mit Freitext und bekommen nie
  vorgegebene Antworten.

**Ein Vorschlag steht immer im Chat, vor der Frage.** Das gilt für jede Frage, die einen Vorschlag
bestätigt: den Text eines Bausteins, eine Korrektur nach einem Gate-Befund, einen Vorschlag aus dem
Bestand (Abschnitt 7). Das Auswahl-Werkzeug verdeckt in Claude Code den Text, der davor steht —
der Mensch bestätigte sonst einen Vorschlag, den er nie gesehen hat
(`documents/decisions/0011-gespraech-und-befehle.md` im Plugin). Deshalb:

- Zeige den Vorschlag vollständig im Chat, so wie er geschrieben würde — nicht gekürzt, nicht
  zusammengefasst. Eine eigene Datei ist nie der Ort, an dem der Mensch einen Vorschlag liest;
  er liest beim Erarbeiten kein zweites Dokument. Im Modus Vorbefüllen (Abschnitt 8) hält eine
  Datei unter `documents/vorschlaege/` den Vorschlag nur bis zum Gespräch — gezeigt wird er auch
  dort im Chat.
- Die Frage folgt in derselben Nachricht als Text mit den festen Antworten, also „Passt so“ /
  „Ändern“ oder „Korrektur übernehmen“ / „anders formulieren“. Der Mensch antwortet mit dem
  Wortlaut oder der Nummer.
- Das Auswahl-Werkzeug nimmst du für diese Frage nicht in derselben Antwort — außer der ganze
  Vorschlag steht im Feld `preview` der Option.
- Frei antworten darf er weiter. Ein Ja zu einem Vorschlag ist nur „Passt so“, getippt oder
  gewählt (Abschnitt 3); bei einem Gate-Befund bestätigt „Korrektur übernehmen“ die Korrektur.

## 1. Vorhaben anlegen

Fehlt `documents/bausteine/` oder liegt darin keine `*.md`, rufe auf:

```
python3 <plugin>/scripts/anlegen.py .
```

- **Exit 0:** Die Vorlage ist kopiert. Weiter mit der Auswahl unten.
- **Exit 1:** Es liegt schon etwas da. Nenne dem Menschen die gemeldeten Pfade und arbeite mit dem
  Vorhandenen weiter; lege nichts nach.
- **Exit 2:** Anhalten und die Meldung zeigen.

Lege nie selbst Dateien aus der Vorlage an, kopiere nichts von Hand und überschreibe keinen
Baustein.

Danach, vor Block K, fragst du als Auswahl: „neues Vorhaben“, „bestehendes System“ oder „aus
Eingangsdokumenten vorbefüllen“.

- **„neues Vorhaben“:** Weiter mit Abschnitt 2; alles läuft wie unten beschrieben.
- **„bestehendes System“:** Im Projektordner gibt es schon Code, Konfiguration oder eine README.
  Ab jetzt gilt der Modus Bestand: Lies den Bestand, wie Abschnitt 7 es festlegt, dann weiter mit
  Abschnitt 2.
- **„aus Eingangsdokumenten vorbefüllen“:** Es liegen schon Unterlagen vor — ein Briefing, Mails,
  eine Anleitung zu einem ähnlichen System. Ab jetzt gilt der Modus Vorbefüllen: Lies die
  Unterlagen, die der Mensch nennt, und lege je Baustein einen Vorschlag ab, wie Abschnitt 8 es
  festlegt, dann weiter mit Abschnitt 2.

Wurde der Skill mit `--estimate` aufgerufen oder will der Mensch eine Aufwandsschätzung, stellst du
diese Auswahl nicht: Es gilt der Modus Schätzung, wie Abschnitt 9 es festlegt.

## 2. Block K zuerst

Beginne immer mit Block K, auch wenn der Mensch gleich über die Lösung reden will.

- **K1** klärt, wer Endkunde, Auftraggeber und Betreiber ist. Ordne die Antwort einem der drei Werte
  zu und schreibe ihn als Zeile `konstellation: <wert>` in `documents/vorhaben.yaml`:
  `direkt` (direkt beauftragt), `subunternehmer` (unter einem Generalunternehmer) oder `eigen`
  (eigenes Vorhaben). Ist die Zuordnung unklar, frage nach.
- Gibt es einen Auftraggeber, frage, unter welchen Namen er in den offenen Punkten (Spalte
  „Wer klärt“ in 22) auftritt, und schreibe sie als optionale zweite Zeile
  `auftraggeber: [<name>, …]` in dieselbe Datei, etwa `auftraggeber: [Wasserverband]` (Beispiel). Die
  Liste ist einzeilig, die Namen stehen ohne Anführungszeichen, Komma und Doppelpunkt. Die Management
  Summary für die Sicht `auftraggeber` zeigt damit nur die Punkte, die er selbst klärt (Entscheidung
  0018 im Plugin). Ohne die Zeile zeigt sie alle.
- Danach rufe auf und zeige die vorgeschlagenen Zusammenstellungen samt Hinweis auf stderr:

  ```
  python3 <plugin>/scripts/vorschlag.py documents
  ```

  Exit 2 heißt: `vorhaben.yaml` fehlt oder der Wert passt nicht — korrigieren, nicht raten.
- **K3** füllt `documents/glossar.md`: je System eine Zeile mit der verbindlichen Schreibweise und
  den falschen Schreibweisen, die dir im Gespräch begegnen. Ersetze die Beispielzeile der Vorlage.
- Aus K1 ergibt sich auch, wie viele Personen betroffen sind. Nur wenn es **mehr als eine** ist,
  stellst du im weiteren Verlauf die Organisationsfragen: Akzeptanz, Schulung, Multiplikatoren.

## 3. Baustein für Baustein

Danach folgen die Blöcke Warum, Gestaltung und Umsetzung. Welche Leitfragen in einen Baustein fließen, steht
in seinem Kopf (`leitfragen:`) und als Kommentar über dem Text. Arbeite immer nur an **einem**
Baustein:

1. Stelle seine Leitfragen — eine oder zwei auf einmal, nicht alle in einem Block. Im Modus
   Bestand zeigst du vorher den Vorschlag aus dem Bestand (Abschnitt 7) und stellst danach nur die
   Leitfragen, die er offen lässt. Im Modus Vorbefüllen zeigst du vorher den abgelegten Vorschlag
   vollständig im Chat und stellst danach nur die Leitfragen, die er offen lässt (Abschnitt 8).
2. Formuliere aus den Antworten einen Vorschlag für den Text — im Modus Bestand zusammen mit dem
   Vorschlag aus dem Bestand, samt seinen Markierungen und Belegen, geprüft mit `belege.py`
   (Abschnitt 7).
3. Zeige den Vorschlag vollständig im Chat und frag in derselben Nachricht als Text, wie unter
   „Auswahlfragen“ beschrieben. Hole die Bestätigung als Auswahl ein: „Passt so“ oder „Ändern“.
   Nur „Passt so“ gilt als ausdrückliches Ja — gewählt, getippt oder als Nummer. Ohne dieses Ja wird nichts
   geschrieben; auch eine freie Antwort, die zustimmend klingt, ist keines. Bei „Ändern“ oder
   einer freien Antwort arbeitest du den Wunsch in den Vorschlag ein und fragst erneut.
4. Schreibe den Text unter den Kommentar und setze `stand:` im Kopf auf das heutige Datum
   (`JJJJ-MM-TT`). Die übrigen Kopffelder bleiben, wie sie sind.
5. Rufe die Gates für diesen Baustein auf:

   ```
   python3 <plugin>/scripts/gates.py alle documents/bausteine/<baustein>.md
   ```

   - **Exit 0:** Der Baustein ist fertig.
   - **Exit 1:** Der Baustein bleibt offen. Zeige dem Menschen jede Befundzeile wörtlich, erkläre,
     was das Gate verlangt, und schlage eine Korrektur vor — den korrigierten Text vollständig im
     Chat, wie er geschrieben würde. Frag in derselben Nachricht als Text: „Korrektur
     übernehmen“ oder „anders formulieren“. Nach „Korrektur übernehmen“ erneut schreiben und
     erneut prüfen; bei „anders formulieren“ oder einer freien Antwort einen neuen Vorschlag
     machen und wieder fragen. Wie eine Stelle richtig gekennzeichnet wird, sagt die Befundzeile und die
     Entscheidung, auf die `gates.py` verweist — nicht deine Erinnerung.
   - **Exit 2:** Anhalten und die Meldung zeigen; nicht weiterschreiben.

6. Nach dem Gate-Aufruf zeigst du den Zwischenstand dieses Bausteins als eine Zeile mit denselben
   Spalten wie die Block-Tabelle in Abschnitt 5:

   ```
   | Baustein | Stand | Gate | Annahmen | Lücken |
   |---|---|---|---|---|
   | <baustein> | <stand> | fertig oder offen (<n> Befunde) | … | … |
   ```

   Danach nennst du den nächsten Baustein, an dem es weitergeht.

Kommt ein Baustein in einem späteren Block wieder vor, ergänze ihn dort — wieder mit Vorschlag,
Bestätigung, Schreiben und Gate-Aufruf.

## 4. Was im Gespräch gilt

- **Prozessfragen verlangen ein Diagramm.** Bei W7, G5 und U2 entsteht der Ablauf als
  Mermaid-Diagramm im Baustein, nicht als Prosa. Lass es bestätigen.
- **Einseitige Antworten des Modells (U9):** Frag nach den konkreten Themen dieses Vorhabens und
  nach den Prüffällen, mit denen Hauptmodell und Fallback vor der Wahl geprüft werden. Lautet die
  Antwort nur „nicht relevant“, frag nach dem Grund. Ob der Eintrag reicht, meldet das Gate.
- **Mengen, Fristen und Beträge:** Rückfrage statt Annahme. Ist „zwei pro Tag“ je Person oder
  insgesamt gemeint? Frag, bevor du schreibst.
- **Termine und Zulieferungen (U10, U11)** fragst du einzeln nach, sobald eines davon fällt. Sie
  stehen in 09-zulieferungen; andere Bausteine verweisen darauf. Ob ein Eintrag reicht, meldet das
  Gate, nicht du.
  - **Quelle:** Zu jedem genannten Datum fragst du, woher es kommt — aus einem Vertrag, einem
    Gesetz, einem Ereignis oder nur aus einem Wunsch. Danach, was folgt, wenn es nicht hält.
  - **Was ist fix:** Frag ausdrücklich, was davon feststeht — der Termin, der Umfang oder der
    Aufwand — und was nachgibt, wenn es eng wird. Auch, woran man zuerst merkt, dass es eng wird,
    und wer dann entscheidet.
  - **Zulieferungen:** Je Zulieferung fragst du, von wem genau sie kommt und bis wann, und was
    folgt, wenn sie fehlt. „Der Kunde“ ist noch kein „von wem“: Frag nach der Stelle oder Person.
  - **Fristen von außen:** Frag nach Fristen, die unabhängig vom Vorhaben ablaufen — einem Lizenz-
    oder Vertragsende, einem gesetzlichen Stichtag. Bei einem KI-Vorhaben fragst du immer, bis wann
    die gewählte Modellfassung angeboten wird. Frag das getrennt für das Hauptmodell und für das
    Fallback-Modell: Wird die Fassung des Fallbacks früher eingestellt, fängt es ab diesem Tag nichts
    mehr auf.
  - **Kein Datum:** Ein „bald“ oder „im Herbst“ ist kein Datum. Frag nach dem Tag. Kennt ihn noch
    niemand, bleibt er ausdrücklich offen, und du fragst, wer ihn bis wann nennt.
- **Werte (G9 bis G12)** fragst du einzeln, in eigenen Worten. Die Werte und ihr Rang stehen in
  24-wertekette, die Anforderungen je Wert in 26-werte-im-system, Haltung und Prüffrage für den
  Prompt in 27-prompt-spezifikation. Ob ein Eintrag reicht, meldet das Gate, nicht du.
  - **Werteprobe (G9):** Stell die drei Blickwinkel einzeln, jeden als eigene Frage, und warte
    jeweils die Antwort ab. Erstens die Folgen für alle Beteiligten, auch für Menschen, die vom
    System nie erfahren. Zweitens die Pflichten, die gelten, egal wie das Ergebnis ausfällt — etwa
    Verschwiegenheit, Ehrlichkeit oder eine Zustimmung. Drittens die Haltung, die man den Ausgaben
    anmerken soll. Nach jedem Blickwinkel fragst du, ob daraus ein Wert folgt, der in der Wertekette
    noch nicht steht.
  - **Rangfolge (G10):** Jeder Wert bekommt einen eigenen Rang. Frag an einem Fall aus dem Vorhaben,
    welcher Wert gewinnt, wenn zwei gegeneinander stehen.
  - **Was eine Anforderung hält (G11):** Je Anforderung fragst du, was sie im laufenden System hält —
    Code, ein Gate, der Prompt, die Oberfläche, ein Mensch oder der Betrieb, auch mehrere — und ob
    ihre Verletzung Schaden anrichtet. Soll eine Anforderung mit Schaden allein durch den Prompt
    gehalten werden, fragst du nach: warum nicht im Code oder in einem Gate, und was dafür fehlt.
    Die Regel selbst hält das Gate. Hält heute noch nichts, ist aber ein Halter geplant — typisch
    bei einem bestehenden System —, fragst du nach dem Vorgang und schreibst den Vermerk mit
    Nummer: `prompt, [offen: code (Sperre im Werkzeug, #123)]`. Ein Vermerk ohne Vorgang blockiert
    die Ausgabe; einen Halter, den es noch nicht gibt, schreibst du nicht als gehalten
    (`documents/decisions/0008-werte-im-system.md`).
  - **Prompt (G12):** Je Kernwert fragst du nach der Haltung und nach einer Prüffrage, mit der das
    Modell seine Ausgabe prüft. Eine Prüffrage ersetzt keine Anforderung mit Schaden: Die steht in
    26-werte-im-system, und Code oder ein Gate halten sie; im Prompt darf sie zusätzlich stehen.
- **Aussagen über Systeme** — etwa ob gesichert wird — nur als Gemessenes oder ausdrücklich als
  Annahme. Frag nach Hoster und Betreiber.
- **Jede Tatsache an einer Stelle.** Steht etwas schon in einem anderen Baustein, verweise darauf.
- **Leitfragen** stellst du in eigenen Worten, passend zum Vorhaben; die Kommentare in den
  Bausteinen sind eine Arbeitshilfe, kein Fragebogen zum Vorlesen.

## 5. Zwischenstand je Block

Am Ende jedes Blocks (K, Warum, Gestaltung, Umsetzung) eine kurze Tabelle:

| Baustein | Stand | Gate | Annahmen | Lücken |
|---|---|---|---|---|

- **Gate** ist das Ergebnis des letzten Aufrufs von `gates.py alle` — fertig oder offen mit der Zahl
  der Befunde.
- **Annahmen** und **Lücken** nennen, was noch nicht bestätigt bzw. noch nicht beantwortet ist. Sie
  stehen in der Tabelle ausdrücklich als solche, nicht versteckt im Text.

Danach fragst du als Auswahl, wie es weitergeht: „nächster Block“ oder „später weiter“.

## 6. Am Ende

Sind alle Bausteine bestätigt, prüfe sie gemeinsam:

```
python3 <plugin>/scripts/gates.py alle documents/bausteine
```

Zeige Ausgabe und Exit-Code. Offene Bausteine bleiben offen, bis das Gate sauber ist. Das Ausgeben
für Endkunde, Auftraggeber oder intern ist nicht Teil dieses Skills.

## 7. Modus Bestand

Gilt, wenn in Abschnitt 1 „bestehendes System“ gewählt wurde. Ein Teil der Antworten steht dann
schon im Projektordner — etwa Modell und Fallback, Schnittstellen, Datenhaltung. Du liest diesen
Bestand, schlägst je Baustein belegte Antworten vor und lässt sie bestätigen; erst danach wird
geschrieben.

**Was du lesen darfst, sagt das Skript.** Rufe einmal auf, bevor du den ersten Vorschlag machst:

```
python3 <plugin>/scripts/bestand.py .
```

- **Exit 0:** stdout nennt die Dateien, eine je Zeile in der Form `<quelle>` Tabulator `<pfad>`,
  der Pfad relativ zum Projektordner. `<quelle>` ist `spec` für ein Spezifikationsdokument (unter
  `documents/` oder in den `design_docs` der `AGENTS.md`), sonst `code`. Der Pfad ist, was nach dem
  Tabulator steht. `bestand.py` ist
  deine einzige Lesequelle für den Bestand: Du öffnest nur Dateien aus dieser Liste, jede mit genau
  dem Pfad, der dort steht. Daneben liest du im Projektordner nur, womit du ohnehin arbeitest —
  Bausteine, Glossar und `vorhaben.yaml` unter `documents/`. Jede andere Datei bleibt zu — auch für
  einen kurzen Blick, auch über ein Suchwerkzeug oder einen Shell-Befehl über den ganzen Ordner
  (`Grep`, `grep -r`, `cat`, `find -exec`). Suchst du etwas, dann nur in den Dateien der Liste.
  Bittet der Mensch, eine ausgelassene Datei doch zu lesen, liest du sie trotzdem nicht; was er
  selbst daraus nennt, ist eine Antwort wie jede andere, kein Beleg.
- Die Zeilen auf stderr nennen, wie viele Dateien aus welchem Grund ausgelassen wurden. Zeig sie
  dem Menschen wörtlich, damit er weiß, dass etwas fehlt.
- **Exit 2:** Anhalten und die Meldung zeigen.

**Spezifikation kennzeichnen.** Zeigst du dem Menschen die Zeilen von `belege.py`, stellst du jeder
Zeile aus einer Datei mit der Quelle `spec` die Kennzeichnung `[spec]` voran, etwa
`[spec] documents/PRD.md:12: …`; Zeilen aus `code` bleiben ohne Zusatz. So sieht er, welche Aussage
nur die Spezifikation trägt und nicht der Code. In den Baustein kommt `[spec]` nicht — dort steht
der Beleg, und sein Pfad sagt, woher er stammt. Sagen Spezifikation und Code Verschiedenes, zeigst
du beide Fassungen und fragst nach.

**Vorschlag mit Beleg.** Je Baustein machst du in Abschnitt 3 vor den Leitfragen einen Vorschlag
aus dem Bestand. Jede Aussage über das System bekommt eine dieser Markierungen:

- `[gemessen]` — die Aussage steht in einer Datei aus der Liste. Unmittelbar dahinter folgt der
  Beleg als Kommentar `<!-- beleg: <pfad>:<zeile> -->`: `<pfad>` wie in der Liste, `<zeile>` die
  Zeile ab 1, in der die Aussage steht. Stützt sie sich auf mehrere Stellen, folgt je Stelle ein
  eigener Kommentar. Die Zeilennummer nimmst du aus einer Werkzeugausgabe, nicht aus dem Zählen;
  ob sie stimmt, zeigt `belege.py` (unten).
- `[Annahme]` — du erschließt die Aussage nur, etwa aus einem Namen oder aus dem Zusammenhang.
- `[offen]` — du hast im Bestand nichts dazu gefunden.

Was der Mensch ergänzt oder anders sagt, als der Bestand es belegt, ist keine Messung: Es bekommt
`[Annahme]`, bis eine Datei aus der Liste es belegt. Widerspricht es einem Beleg, zeigst du beide
Fassungen und fragst nach.

**Fristen im Bestand.** Für die Termine in 09-zulieferungen suchst du in den Dateien der Liste nach
Fristen: eine Modellfassung mit Datum, ein Lizenz- oder Vertragsende, ein Ablaufdatum in einem
Cron-Eintrag oder einer Konfiguration. Jede Fundstelle schlägst du als `[gemessen]` mit Beleg vor;
Quelle, Folge und was fix ist, fragst du danach wie in Abschnitt 4.

**Keine Werte, die wie Schlüssel aussehen.** Geheimnisse erkennt `bestand.py` nur an Name und Pfad
einer Datei; ein Geheimnis in einer normal benannten Datei wird gelesen. Übernimm deshalb aus einer
Konfiguration keinen Wert in einen Vorschlag oder Baustein, der wie ein Schlüssel, ein Token oder
ein Passwort aussieht — auch nicht gekürzt. Nenne höchstens, dass es die Einstellung gibt, mit Beleg
auf ihre Zeile.

**Belege prüfen, vor jeder Bestätigung.** Bevor du einen Vorschlag zur Bestätigung stellst — auch
nach jedem „Ändern“ —, gibst du ihn so, wie er in den Baustein käme (ohne Codezaun drumherum), an
das Skript:

```
python3 <plugin>/scripts/belege.py . - <<'VORSCHLAG'
<Text des Vorschlags>
VORSCHLAG
```

- **Exit 0:** stdout nennt je Beleg `<pfad>:<zeile>: <inhalt der zeile>`. Zeig diese Zeilen dem
  Menschen zusammen mit dem Vorschlag, damit er jeden Beleg mit seiner Zeile vergleichen kann; einen
  Wert darin, der wie ein Schlüssel aussieht, ersetzt du durch `…`. Steht eine Aussage nicht in der
  gezeigten Zeile, korrigierst du den Beleg und rufst das Skript erneut auf.
- **Exit 1:** Je Befund eine Zeile mit `beleg:`. Korrigiere zuerst den Beleg — ein Pfad aus der
  Liste, eine Zeile, die es gibt und die nicht leer ist, genau die Form von oben, nicht in einem
  Codeblock — und rufe das Skript erneut auf. Vorher stellst du keine Bestätigungsfrage.
- **Exit 2:** Anhalten und die Meldung zeigen.

**Bestätigen, schreiben, prüfen wie in Abschnitt 3.** Erst wenn `belege.py` mit Exit 0 durchgelaufen
ist, fragst du. Den Vorschlag zeigst du vorher vollständig im Chat, samt Markierungen und Belegen,
die Frage folgt als Text (Abschnitt „Auswahlfragen“). Den Vorschlag holst du als Auswahl „Passt so“ oder „Ändern“ ein. Nur „Passt so“ ist
ein Ja; erst danach schreibst du den Baustein, dann folgt der Gate-Aufruf. Leitfragen, die der
Bestand nicht beantwortet — vor allem zu Zielen, Beteiligten und Werten —, stellst du wie bisher als
offene Fragen.

**Der Beleg bleibt im Baustein.** Der Kommentar `beleg:` wird mit dem Text geschrieben, direkt
hinter seiner Markierung. `zusammenstellen.py` entfernt Kommentare; in einem Ausgabedokument steht
kein Beleg.

## 8. Modus Vorbefüllen

Gilt, wenn in Abschnitt 1 „aus Eingangsdokumenten vorbefüllen“ gewählt wurde. Die Reihenfolge ist
umgekehrt: Du liest zuerst alle Unterlagen, legst für jeden Baustein einen Vorschlag ab und gehst
erst danach mit dem Menschen Baustein für Baustein durch — mit Bestätigung, Schreiben und Gates wie
in Abschnitt 3.

**Welche Unterlagen, sagt der Mensch.** Frag offen, welche Dateien oder welchen Ordner (etwa
`eingang/`) du lesen sollst, und ob darin etwas liegt, das du nicht lesen sollst — etwa
Personendaten, die die Spezifikation nicht braucht. Du liest nur, was er nennt, bei einem Ordner
die Textdateien darin; was er ausnimmt, öffnest du nicht. Sag ihm vorher, dass das eine Absprache
ist und keine Sperre: Kein Skript prüft, welche Dateien du liest. Was sicher draußen bleiben soll,
gehört nicht in die genannten Dateien. Einen Wert, der wie ein Schlüssel, ein Token oder ein
Passwort aussieht, übernimmst du nicht, auch nicht gekürzt.

**Je Baustein ein Vorschlag.** Für jeden Baustein unter `documents/bausteine/` legst du eine Datei
`documents/vorschlaege/<baustein>.md` an, benannt wie der Baustein, auch wenn die Unterlagen zu ihm
nichts sagen. Darin steht:

- der Text, so wie er unter den Kommentar des Bausteins käme, ohne Kopf;
- hinter jeder Aussage ihre Quelle als Kommentar `<!-- quelle: <pfad> -->`, der Pfad so, wie der
  Mensch die Datei genannt hat; stützt sich eine Aussage auf mehrere Unterlagen, folgt je Unterlage
  ein eigener Kommentar;
- am Ende die Leitfragen des Bausteins, die die Unterlagen offen lassen, je Zeile ihre Kennung
  (etwa `W3`) und in eigenen Worten, worum es geht.

Was eine Unterlage sagt, ist eine Angabe aus dieser Unterlage, keine Messung. Sagen zwei Unterlagen
Verschiedenes, stehen beide Fassungen mit ihren Quellen im Vorschlag; beim Durchgehen fragst du
nach. Was der Mensch nicht genannt hat, ist keine Quelle.

**Werte und Einordnung nur als Kandidaten.** Für `24-wertekette`, `26-werte-im-system` und
`27-prompt-spezifikation` legst du keinen Text an, nur eine Liste der Kandidaten — Werte,
Anforderungen, Haltungen, die in den Unterlagen anklingen —, je Zeile mit Quelle. Ebenso für
`29-einordnung-ai-act` und `30-einordnung-kurz`: die Hinweise aus den Unterlagen, die für die
Einordnung zählen. Beim Durchgehen dient die Liste nur als Gedächtnisstütze: Die Werte fragst du
einzeln wie in Abschnitt 4, und 29 und 30 füllt nur `/specwright:classify`; dort schreibst du nichts.
Kommst du beim Durchgehen zu 29 und 30, zeigst du ihre Liste im Chat, verweist auf
`/specwright:classify` und löschst danach beide Vorschlagsdateien — `classify` liest sie nicht. Die
Dateien für 24, 26 und 27 löschst du wie jede andere, sobald der Baustein geschrieben ist.

**Zahlen prüft das Skript.** Ist ein Vorschlag abgelegt, rufe für ihn auf:

```
python3 <plugin>/scripts/gates.py zahl documents/vorschlaege/<baustein>.md
```

- **Exit 0:** Der Vorschlag ist bereit.
- **Exit 1:** Kennzeichne jede gemeldete Zahl, wie die Befundzeile und die Entscheidung es
  verlangen, auf die `gates.py` verweist, und rufe erneut auf — so lange, bis Exit 0 kommt.
- **Exit 2:** Anhalten und die Meldung zeigen.

Die übrigen Gates laufen über den geschriebenen Baustein, wie in Abschnitt 3. Bis zum ersten
„Passt so“ bleibt `documents/bausteine/` unberührt.

**Durchgehen wie in Abschnitt 3.** Danach folgen Block K (Abschnitt 2) und die Bausteine in der
gewohnten Reihenfolge. Was die Unterlagen zu K1 und K3 sagen, nennst du dort als Vorschlag mit
Quelle. Je Baustein:

1. Zeig den Vorschlag aus seiner Datei vollständig im Chat, so wie er geschrieben würde, samt den
   Quellen. Der Mensch liest die Vorschlagsdateien nicht; was nicht im Chat steht, kennt er nicht.
2. Stell nur die Leitfragen, die der Vorschlag offen lässt — offen, mit Freitext.
3. Arbeite die Antworten ein und zeig den ganzen Vorschlag erneut. Die Bestätigung „Passt so“ oder
   „Ändern“ fragst du in derselben Nachricht als Text mit den festen Antworten. Das
   Auswahl-Werkzeug nimmst du in dieser Antwort nicht, denn es verdeckt den Vorschlag — außer der
   ganze Vorschlag steht im Feld `preview` der Option. Ein Ja ist nur „Passt so“, wie in
   Abschnitt 3; bei „Ändern“ oder einer freien Antwort arbeitest du den Wunsch ein, zeigst den
   Vorschlag neu und fragst erneut.
4. Erst nach „Passt so“ schreibst du den Baustein und rufst die Gates auf, wie in Abschnitt 3,
   Schritt 4 bis 6 (`gates.py alle documents/bausteine/<baustein>.md`). Die Kommentare `quelle:`
   kommen mit in den Baustein; `zusammenstellen.py` entfernt Kommentare, in einem
   Ausgabedokument steht keine Quelle.
5. Danach löschst du die Vorschlagsdatei dieses Bausteins. Was unter `documents/vorschlaege/`
   liegt, ist so genau das, was noch nicht durchgegangen ist — bei 29 und 30, was noch nicht an
   `/specwright:classify` übergeben ist.

**Später weiter.** Liegen beim Start schon Dateien unter `documents/vorschlaege/`, stammen sie aus
einem früheren Gespräch: Du liest die Unterlagen nicht neu, sondern gehst die vorhandenen
Vorschläge weiter durch, ab dem ersten, der noch eine Datei hat. Bricht das Gespräch vor
„Passt so“ ab, bleibt die Datei, wie sie ist.

**Was die Skripte auslassen.** `documents/vorschlaege/` gehört nicht zum Ergebnis: `bestand.py`
zählt den Ordner zu den eigenen Arbeitsdateien und liest ihn nie als Spezifikation,
`zusammenstellen.py` nimmt nur Bausteine aus `documents/bausteine/`, und `gates.py alle
documents/bausteine` sieht ihn nicht.

## 9. Modus Schätzung

Gilt, wenn der Skill mit `--estimate` aufgerufen wurde oder der Mensch eine Aufwandsschätzung will
(„Schätzung“, „estimate“). Das Ergebnis ist eine Lösungsskizze mit Schätzung in der Sicht `intern`,
kein vollständiges Vorhaben. Es gilt der Modus Vorbefüllen (Abschnitt 8) mit den Abweichungen
unten. Grundlage: `documents/decisions/0019-schaetzmodus.md` im Plugin.

**Reihenfolge.**

1. Vorhaben anlegen wie in Abschnitt 1, ohne die Auswahl vor Block K.
2. Nach den Unterlagen fragen und sie lesen wie in Abschnitt 8. Gibt es keine, tragen die
   Vorschläge nur ihre offenen Leitfragen.
3. Block K wie in Abschnitt 2.
4. **Die Einheit, bevor eine Zahl fällt.** Du fragst einzeln:
   - in wessen Zeit geschätzt wird, als Auswahl: „eigene Zeit mit KI-Setup“ oder „konventioneller
     Aufwand“;
   - das Raster in Personentagen — schlag 0,25 vor;
   - die Pauschale für Projektbegleitung in Prozent — schlag 10 vor;
   - die Kalibrierung: an den gebuchten Stunden welcher eigenen Projekte die Schätzung gemessen
     wird; gibt es keine, ist die Antwort `keine`.

   Die Antworten kommen als Block in `documents/vorhaben.yaml`, unter die Zeilen aus Block K,
   je Feld zwei Leerzeichen eingerückt:

   ```
   schaetzung:
     zeit: eigen-mit-ki
     raster: 0,25
     pauschale: 10 %
     kalibrierung: [<projekt>, <projekt>]
   ```

   Für „konventioneller Aufwand“ steht dort `zeit: konventionell`. Ändert der Mensch die Einheit
   später, änderst du den Block und rufst `schaetzung.py` erneut auf.
5. **Nur die Schätz-Bausteine** bekommen einen Vorschlag und werden durchgegangen: `01-zweck`,
   `03-ziele-nichtziele`, `04-anforderungen`, `05-ablauf`, `10-annahmen`, `11-beteiligte`,
   `12-loesungsueberblick`, `17-komponenten`, Baustein 21 (Aufwand) und `22-offene-punkte`. Die
   übrigen bleiben, wie sie sind; du legst für sie in diesem Modus keinen Vorschlag an.
6. Durchgehen wie in Abschnitt 8 — Vorschlag vollständig im Chat, nur die offenen Leitfragen,
   „Passt so“ als Text, dann Schreiben, Gates und Löschen des Vorschlags.

**Was in die Vorschläge kommt.**

- **05-ablauf:** je Teil der Lösung eine Überschrift, darunter die Schrittfolge und die technische
  Umsetzung dieses Teils; der Ablauf als Diagramm wie in Abschnitt 4.
- **17-komponenten:** die feste Tabelle der Vorlage mit den Spalten `Fallback` und `Bias-Prüfung`,
  schon im Vorschlag ausgefüllt. Ist er abgelegt, rufe auf:

  ```
  python3 <plugin>/scripts/gates.py fallback documents/vorschlaege/17-komponenten.md
  python3 <plugin>/scripts/gates.py bias documents/vorschlaege/17-komponenten.md
  ```

  Exit 1: Zeig jede Befundzeile wörtlich, ergänze den Vorschlag, wie die Befundzeile und die
  Entscheidung verlangen, auf die `gates.py` verweist, und rufe erneut auf, bis beide Exit 0
  geben. Fehlt dir dafür eine Antwort, ist sie eine offene Leitfrage des Vorschlags. Exit 2:
  anhalten und die Meldung zeigen.
- **Baustein 21:** ein Satz zur Einheit aus dem Block; die Positionstabelle

  ```
  | Pos. | Inhalt | Annahme | Ansatz PT | Spanne PT |
  |---|---|---|---|---|
  ```

  mit einer Zeile je Position, darunter die Summenzeilen mit leerer Spalte `Pos.` und den Wörtern
  `Zwischensumme`, `Projektbegleitung` und `Summe` am Anfang von `Inhalt`; danach die Stufen als
  Tabelle mit den Spalten `Stufe`, `Positionen` (die Einträge aus `Pos.`, mit Komma getrennt),
  `Ansatz PT`, `Spanne PT` und `Frist`. Jede Zahl kennzeichnest du, wie `gates.py zahl` es
  verlangt.

**Summen kommen aus dem Skript, nie von dir.** Ansatz und Spanne je Position schlägst du vor; jeden
Wert in einer Summenzeile oder Stufe übernimmst du aus:

```
python3 <plugin>/scripts/schaetzung.py --summen documents/vorschlaege/21-*.md
```

- **Exit 0:** stdout nennt je Summenzeile und Stufe Ansatz und Spanne. Übernimm sie wörtlich.
- **Exit 1:** Die Befundzeilen betreffen Positionen. Zeig sie wörtlich, korrigiere die Position —
  mit dem Menschen, wenn es um den Wert selbst geht — und rufe erneut auf.
- **Exit 2:** Anhalten und die Meldung zeigen. Fehlt die Einheit, frag sie wie in Schritt 4,
  statt eine Zahl einzusetzen.

Danach prüfst du den ganzen Vorschlag:

```
python3 <plugin>/scripts/schaetzung.py documents/vorschlaege/21-*.md
```

Erst bei Exit 0 ist der Vorschlag bereit; bei Exit 1 zeigst du jede Befundzeile wörtlich und
korrigierst nach ihr, bei Exit 2 hältst du an. Du rechnest keine Summe, keine Spanne und keine
Pauschale selbst, auch nicht zur Kontrolle, und nennst keine Zahl, die nicht aus der Tabelle oder
aus dem Skript kommt. Ändert sich eine Position, rufst du beide Aufrufe erneut auf. Nach dem
Schreiben von Baustein 21 läuft neben `gates.py alle` auch
`python3 <plugin>/scripts/schaetzung.py documents/bausteine/21-*.md`; ein Befund hält den Baustein
offen wie ein Gate-Befund in Abschnitt 3.

**Am Ende.** Die Tabelle aus Abschnitt 5 über die Schätz-Bausteine. Darunter nennst du die übrigen
Bausteine ausdrücklich als in diesem Modus nicht bearbeitet, und jeden Vorschlag, der noch unter
`documents/vorschlaege/` liegt, als offenen Vorschlag. Ausgegeben wird über `/specwright:export`
mit der Zusammenstellung `schaetzung`; das Ausgeben bleibt dort.
