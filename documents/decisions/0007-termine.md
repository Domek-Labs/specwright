# 0007 — Termine: Leitfragen U10 und U11, Gate `termin`

Termine platzen in der Praxis selten am Datum selbst, sondern an dem, was darum herum fehlt: ein
Datum, bei dem niemand weiß, ob ein Vertrag oder ein Wunsch es gesetzt hat; keine Aussage, ob
Termin, Umfang oder Aufwand fix ist; Zulieferungen anderer ohne „bis wann“; Fristen von außen, die
unabhängig vom Vorhaben ablaufen, etwa die Abkündigung einer Modellfassung, ein Lizenz- oder
Vertragsende oder ein gesetzlicher Stichtag. K5 (wer bestätigt was bis wann) und U3 (welche Stufe
hat eine Frist) berühren Termine nur am Rand.

Zwei dieser Lücken lassen sich mechanisch erkennen — ein Datum ohne Quelle und eine Zulieferung
ohne „bis wann“ —, also prüft sie nach dem Grundsatz des Konzepts ([konzept.md](../konzept.md),
Abschnitt 1) ein Gate.

## Entscheidung

1. **Leitfragen U10 und U11** im Block Umsetzung:
   - **U10**, fließt in PRD 8 und SDD 12: *Welche Termine stehen fest, und woher kommen sie:
     Vertrag, Gesetz, Ereignis oder Wunsch? Was ist fix, der Termin, der Umfang oder der Aufwand?
     Woran merkt man zuerst, dass ein Termin nicht hält, und wer entscheidet dann?*
   - **U11**, fließt in PRD 8, SDD 6 und 12: *Welche Zulieferungen anderer braucht es bis wann,
     damit die Termine halten? Welche Fristen laufen von außen, unabhängig vom Projekt, etwa
     Modell-Abkündigung, Lizenz- oder Vertragsende oder gesetzliche Stichtage?*

   U10 gehört zu `09-zulieferungen` und `21-aufwand-kalkulation`, U11 zu `09-zulieferungen` und
   `14-betrieb-uebergabe`. Jeder dieser Bausteine trägt sie im Kopf (`leitfragen:`) und als
   bausteinbezogene Fassung im Kommentar: In 09 stehen Termine und Zulieferungen selbst, in 21, was
   fix ist und wer über Mehraufwand entscheidet, in 14, was der Betrieb vor einer Frist von außen
   umstellen und prüfen muss. Das Datum steht nur in 09; die anderen Bausteine verweisen darauf.

2. **Zwei feste Tabellen in `09-zulieferungen`**, in der Vorlage leer, im Beispielvorhaben
   ausgefüllt:
   - **Termine:** `| Termin | Datum | Quelle | Folge bei Überschreitung |`
   - **Zulieferungen:** `| Zulieferung | von wem | bis wann | Folge, wenn sie fehlt |`

   Über jeder Tabelle steht eine Kommentarzeile, die das Gate `termin` nennt, wie bei `fallback`
   und `bias` ([0006](0006-bias-pruefung.md)).

3. **Die vier Quellen: Vertrag, Gesetz, Ereignis, Wunsch.**
   - **Vertrag** — vereinbart, mit dem Auftraggeber, einem Betreiber oder einem Lizenzgeber; dazu
     gehört auch ein Lizenz- oder Vertragsende.
   - **Gesetz** — ein gesetzlicher Stichtag.
   - **Ereignis** — ein Datum, das außerhalb des Vorhabens feststeht und nicht verhandelt wird:
     eine Messe, eine Ablesezeit, die Abkündigung einer Modellfassung durch ihren Anbieter.
   - **Wunsch** — jemand möchte den Termin, ohne dass ein Vertrag, ein Gesetz oder ein Ereignis ihn
     verlangt.

   **Warum genau diese vier:** Die Quelle entscheidet, ob und mit wem sich ein Termin verschieben
   lässt — und damit, wer gefragt wird, wenn er nicht hält. Ein Wunsch lässt sich mit dem
   verschieben, der ihn hat; ein Vertrag nur mit der Gegenseite und oft mit Folgen; ein Gesetz gar
   nicht; ein Ereignis findet ohne das Vorhaben statt. Weniger Quellen, etwa nur „fix“ und
   „flexibel“, verlören dieses „mit wem“. Weitere Werte wie „Plan“, „Schätzung“ oder „Abhängigkeit“
   wären keine Herkunft, sondern eine Eigenschaft; was von anderen abhängt, ist eine Zulieferung und
   steht in der zweiten Tabelle.

4. **Gate `termin`** in `scripts/gates.py`. Es wirkt nur im Baustein `09-zulieferungen`, bestimmt
   über `baustein:` im Kopf, und nutzt die Tabellenlogik `check_pflichtspalte` und die Leer-Regel
   aus [0005](0005-gates-tabellen-und-glossar.md). Befunde im Format
   `datei:zeile: termin: <grund>: <zeile>`, Exit 0/1/2 wie bei den übrigen Gates:
   - Tabelle mit Spalte `Datum`, aber ohne Spalte `Quelle` → `Spalte Quelle fehlt` an der Kopfzeile.
   - **Die Zelle `Datum` ist ein Tag oder ausdrücklich offen.** Ein Tag heißt ein Datum in einer
     der Formen, die das Gate `zahl` ausnimmt ([0004](0004-gates-aufruf-und-ausnahmen.md):
     `TT.MM.JJJJ` oder `JJJJ-MM-TT`; Text daneben ist erlaubt: `spätestens 01.10.2027`).
     Ausdrücklich offen heißt leer nach der Leer-Regel (leer, `offen`, `[offen]`, `—`). Alles
     dazwischen → `Datum ohne Tag` (`im Herbst`, `Q4`, `bald`, `März 2027`, `KW 12`); ein Tag mit
     Fragezeichen oder `offen` daneben → `Datum unklar` (`01.10.2027?`, `01.10.2027 [offen]`). Ein
     Termin, der ehrlich noch offen ist, bleibt erlaubt; seine Quelle prüft das Gate dann nicht, und
     wer den Tag nennen muss, steht als Zulieferung mit datiertem „bis wann“ in der zweiten Tabelle.
   - Zeile mit Datum und leerer `Quelle` → `Quelle fehlt`. Leer heißt nach der Leer-Regel: leer,
     `—`, `–`, `-`, `…`, `offen`, auch als `[offen]`.
   - Zeile mit Datum und einer `Quelle`, die nicht mit `Vertrag`, `Gesetz`, `Ereignis` oder
     `Wunsch` beginnt → `Quelle unbekannt`. Groß-/Kleinschreibung ist egal, danach darf Text folgen
     (`Vertrag (Abschnitt 4)`, `gesetz`, `Ereignis: Messe`, `Wunsch des Auftraggebers`). Das Wort
     steht für sich: `vertraglich`, `Wunschtermin` oder `Gesetzt vom Kunden` zählen nicht.
     Vorangestellte Satz- und Hervorhebungszeichen zählen nicht mit (`**Vertrag**`, `„Wunsch“`);
     ein vorangestelltes Wort schon (`laut Vertrag` blockiert).
   - Zeile mit Datum und einer Quelle, die richtig beginnt, aber selbst sagt, dass sie unsicher ist
     → `Quelle unklar`. Das heißt: ein Fragezeichen irgendwo in der Zelle (`Vertrag?`,
     `Vertrag (?)`, `Wunsch oder Vertrag? unklar`), `offen` als ganzes Wort in jeder Form
     (`Vertrag [offen]`, `Vertrag ([offen: bestätigen])`, `` Gesetz `offen` ``) oder die Markierung
     Annahme (`[Annahme]`, `[Annahme: …]`, `` `Annahme` ``). **Die Markierung Annahme blockiert,
     weil eine vermutete Quelle keine ist:** Sie sagt nicht, mit wem sich der Termin verschieben
     lässt — und das soll die Quelle sagen (Punkt 3). Im Modus Bestand bleibt `[Annahme]` für
     Aussagen über das System ([0012](0012-bestand-und-eingangsdokumente.md)); die Quelle eines
     Termins nennt der Mensch, oder sie bleibt offen. Das bloße Wort „Annahme“ zählt nicht, denn bei
     einem Vertrag ist die Annahme eines Angebots ein Vorgang (`Vertrag: Annahme des Angebots am …`
     geht durch). „offen“ zählt nur als ganzes Wort (`Ereignis: Tag der offenen Tür` geht durch).
   - Tabelle mit Spalte `Zulieferung`, aber ohne Spalte `bis wann` → `Spalte bis wann fehlt` an der
     Kopfzeile.
   - Zeile mit Zulieferung und leerem `bis wann` → `bis wann fehlt`.
   - Zeile mit Zulieferung und einem `bis wann` mit Fragezeichen oder `offen` (wie oben) →
     `bis wann unklar`.
   - Sonst muss das `bis wann` ein Datum in einer der Formen oben enthalten (`TT.MM.JJJJ` oder
     `JJJJ-MM-TT`) oder einen Termin aus der Termintabelle derselben Datei nennen — einer Tabelle
     mit den Spalten `Termin` und `Datum` —, **der selbst einen Tag hat** (Zelle `Datum` wie oben,
     ohne Befund). Der Name zählt als ganzes Wort, Groß-/Kleinschreibung egal:
     `zwei Wochen vor Go-live` geht durch, wenn `Go-live` dort mit einem Tag steht; ist Go-live
     offen oder `im Herbst`, reichte ein relatives „bis wann“ die Unschärfe nur weiter. Fehlt beides
     → `bis wann ohne Datum`. So blockieren `bald`, `im Herbst`, `tbd`, `Ende Juli 2027` und
     `KW 12`. Grund: Ein „bis wann“ ist die Zusage, gegen die nachgefragt wird; „im Herbst“ lässt
     sich nicht nachfragen. Ein Datum mit `[Annahme]` geht durch, anders als bei der Quelle: Ein
     angenommener Tag ist ein Tag, gegen den geplant wird, und ob die Zulieferung ihn bestätigt,
     fragt K5.
   - Zeilen ohne Datum bzw. ohne Zulieferung (leer oder `—`) werden auf Quelle bzw. „bis wann“
     nicht geprüft.

   `termin` steht in `GATES` hinter `bias` und läuft in `alle` mit
   ([0011](0011-gespraech-und-befehle.md)). `scripts/zusammenstellen.py` prüft es je Baustein wie
   `messweg`, `fallback` und `bias` ([0009](0009-zusammenstellen.md)).

5. **Das Gate `zahl` gilt auch in 09.** Ein Datum ist eine Zahl: Die Formen `TT.MM.JJJJ` und
   `JJJJ-MM-TT` sind für `zahl` ausgenommen ([0004](0004-gates-aufruf-und-ausnahmen.md)); jede
   andere Form mit Ziffern, etwa „März 2027“ oder „KW 12“, braucht ihre Markierung. Ein „im Herbst“
   hat keine Ziffer und fällt `zahl` nicht auf; `termin` blockiert es in der Spalte `Datum`
   (`Datum ohne Tag`) und im „bis wann“ (`bis wann ohne Datum`). Im Fließtext von 09 hält das
   Gespräch fest, dass es kein Datum ist (Punkt 6).

6. **Gespräch.** `skills/create/SKILL.md`, Abschnitt „Was im Gespräch gilt“: Zu jedem Datum fragt
   der Skill nach der Quelle — die vier aus Punkt 3 — und nach der Folge, wenn es nicht hält; er
   fragt ausdrücklich, was fix ist (Termin, Umfang oder Aufwand), woran man zuerst merkt, dass es
   eng wird, und wer dann entscheidet; je Zulieferung „von wem“ und „bis wann“; nach Fristen von
   außen, bei einem KI-Vorhaben immer danach, bis wann die gewählte Modellfassung angeboten wird.
   Ein „bald“ oder „im Herbst“ ist kein Datum: Er fragt nach dem Tag; kennt ihn niemand, bleibt er
   ausdrücklich offen, und der Skill fragt, wer ihn bis wann nennt. Im Modus Bestand sucht er in
   den Dateien, die `bestand.py` freigibt, nach Fristen — eine Modellfassung mit Datum, ein
   Lizenzende, ein Ablaufdatum in einem Cron-Eintrag — und schlägt sie mit Beleg vor. Nach der
   Modellfassung fragt er getrennt für Hauptmodell und Fallback: Wird die Fassung des Fallbacks
   früher eingestellt, fängt er ab diesem Tag nichts auf. Die Regel selbst hält das Gate: Der
   Skilltext nennt die vier Quellen als Frage und sagt, dass das Gate meldet, ob ein Eintrag
   reicht. Die Markierungen nennt er außerhalb des Abschnitts „Modus Bestand“ nicht
   ([0012](0012-bestand-und-eingangsdokumente.md)); wie eine offene Angabe gekennzeichnet wird,
   sagt die Befundzeile.

7. **`review`.** Die Fragen kommen aus `scripts/leitfragen.py`
   ([0013](0013-review-gegen-leitfragen.md)); U10 und U11 gehören dort zum Block Umsetzung und
   erscheinen ohne Schalter und mit `--umsetzung`.

## Alternativen

- **U3 nur erweitern statt neuer Fragen.** Verworfen: U3 fragt nach Stufen und Fristen je Stufe.
  Quelle, was fix ist, Zulieferungen und Fristen von außen kämen als fünf Teile in eine Frage,
  deren Antworten in drei Bausteinen landen; im Gespräch würde ein Teil übersprungen. Auch K5
  allein zu erweitern genügt nicht: K5 steht in Block K, bevor das Modell gewählt ist — bis wann
  eine Modellfassung angeboten wird, lässt sich erst nach U1 fragen.
- **Ein Freitext ohne Gate.** Verworfen: Eine Antwort ließe sich überspringen, ohne dass etwas
  blockiert. Ein Datum ohne Quelle und eine Zulieferung ohne „bis wann“ sind mechanisch erkennbar;
  nach dem Grundsatz gehört das in den Code.
- **Quelle als freier Text, nur „nicht leer“.** Verworfen: „steht so im Plan“ ginge durch und sagt
  nicht, mit wem sich der Termin verschieben lässt.
- **Quelle als bloßer Wortanfang, ohne Wortgrenze.** Verworfen: „Gesetzt vom Kunden“ ginge als
  Gesetz durch.
- **Das Gate in allen Bausteinen.** Verworfen: Termine stehen an einer Stelle, in 09. Ein Gate auch
  in 14 oder 21 drängte dazu, dasselbe Datum dort noch einmal zu führen.
- **In der Spalte Datum immer einen Tag verlangen.** Verworfen: Ein Termin, den noch niemand kennt,
  muss als offen dastehen dürfen; ein erzwungenes Datum wäre ein erfundenes. Deshalb gibt es genau
  zwei erlaubte Formen, einen Tag oder ausdrücklich offen, und nichts dazwischen wie „im Herbst“.
  Wer den Tag nennen muss, steht als Zulieferung in der zweiten Tabelle, und deren „bis wann“
  braucht ein Datum — so im Beispielvorhaben (`Tag der nächsten Ablesezeit`).
- **Die Spalte Datum gar nicht prüfen.** Verworfen: `im Herbst` mit Quelle `Vertrag` ginge durch,
  und `vor Go-live` mit Go-live `im Herbst` ebenso — die Unschärfe käme über die Termintabelle
  wieder herein.
- **„bis wann“ nur auf „nicht leer“ prüfen.** Verworfen: `bald`, `im Herbst`, `?` und `tbd` gingen
  durch — genau die Angaben, die das Gespräch als „kein Datum“ behandelt.
- **Eine Liste von Verneinungen in der Quelle** („fehlt noch“, „nein“, „kein“). Verworfen: Eine
  solche Liste wäre nie vollständig, wie bei den Vorzeichen in [0006](0006-bias-pruefung.md).
  Geprüft werden die Zeichen, die eine Unsicherheit selbst ausweisen: Fragezeichen, „offen“ und die
  Markierung Annahme.

## Folgen

- **Ein Vorhaben bekommt Befunde in 09**, sobald dort eine Tabelle mit Spalte `Datum` ohne Spalte
  `Quelle` oder mit Spalte `Zulieferung` ohne Spalte `bis wann` steht (`Spalte Quelle fehlt`,
  `Spalte bis wann fehlt`), bis die Spalte nachgetragen und gefüllt ist; ein „bis wann“ wie
  „Ende Juli“ gibt dort `bis wann ohne Datum`, ein Datum wie „Ende Q3“ `Datum ohne Tag`. Das ist
  gewollt: Ein Termin ohne Herkunft soll nicht still weiterlaufen. Eine Tabelle mit anderen
  Spaltennamen, etwa „Bis“ statt „bis wann“, sieht das Gate nicht; die festen Spalten kommen über
  die Vorlage. Ob 09 die Tabellen überhaupt hat, prüft es nicht.
- Das Gate prüft nur, dass ein Datum ein Tag oder offen ist, dass eine Quelle aus den vier ohne
  Unsicherheitszeichen und ein „bis wann“ mit Datum oder datiertem Termin dastehen — nicht, ob ein
  Termin realistisch ist, ob die Quelle stimmt oder ob eine Zulieferung rechtzeitig kommt.
- **Freie Verneinungen** in der Quelle, etwa „Vertrag fehlt noch“ oder „Vertrag: nein“, erkennt das
  Gate nicht. „offen“ als ganzes Wort blockiert dagegen auch dort, wo es nicht die Quelle meint
  (`Wunsch, offen für Verschiebung`); gewollt streng.
- Ein „bis wann“ relativ zu einem Termin zählt nur, wenn dieser Termin einen Tag hat. Ist er offen,
  braucht die Zulieferung ein eigenes Datum. Ziffern im relativen „bis wann“ brauchen für `zahl`
  ihre Markierung (`2 Wochen vor Go-live` blockiert dort, `zwei Wochen vor Go-live` nicht).
- Das Plugin führt keinen Projektplan, kein Gantt-Diagramm und keine Liste gesetzlicher Stichtage;
  welche Fristen zählen, ergibt sich aus dem Vorhaben.
- `tests/test_gates_teil2.py` prüft das Gate und die Tabellen der Vorlage, `tests/test_create.py`
  den Lauf in `alle`, den Skilltext und Baustein 09 im Beispielvorhaben,
  `tests/test_zusammenstellen.py` das Zusammenstellen, `tests/test_vorlage.py` U10 und U11 in
  Katalog, Zuordnung, Kopf und Kommentar, `tests/test_leitfragen.py` und `tests/test_review.py` die
  Zahl der Fragen.
