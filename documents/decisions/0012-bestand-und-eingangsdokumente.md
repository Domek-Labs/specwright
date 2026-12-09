# 0012 — Bestand und Eingangsdokumente: `bestand.py`, Belegformat, Vorbefüllen

## Ausgangslage

Bei einem bestehenden System liegt ein Teil der Antworten schon im Projektordner: Modell und
Fallback, Schnittstellen, Datenhaltung stehen in Code, Konfiguration und README. Fragt `create`
alles von Grund auf ab, landet, was der Mensch aus dem Gedächtnis sagt, ungeprüft im Baustein.
Gebraucht wird die Reihenfolge: Bestand lesen, je Baustein eine belegte Antwort vorschlagen,
bestätigen lassen, erst dann schreiben.

Viele Systeme führen ihre Spezifikation im Projektordner, oft unter `documents/` — PRD, SDD,
Komponentenverzeichnis, Betriebshandbuch, ADRs. Wer nur Code, README und `AGENTS.md` liest, lässt
gerade die Stellen aus, die Ziele, Betrieb und Entscheidungen beantworten, und findet keine
Widersprüche zwischen Spezifikation und Betrieb. specwright legt seine eigenen Arbeitsdateien
ebenfalls unter `documents/` ab; die dürfen nicht als Beleg gelesen werden, denn ein Baustein als
Beleg bestätigte sich selbst.

Oft liegen schon Unterlagen vor, bevor ein Vorhaben spezifiziert wird — ein Briefing, Mails, eine
Anleitung zu einem ähnlichen System. Dann ist die umgekehrte Reihenfolge sinnvoll: erst alles
lesen, je Baustein einen Vorschlag bereitlegen, dann gemeinsam Baustein für Baustein durchgehen.
Ein solcher Ablageort braucht Regeln: Ohne sie läse der Modus Bestand die Entwürfe als
Spezifikation, und nichts hielte fest, dass dort nichts Bestätigtes steht.

## Entscheidung

1. **Drei Modi.** Nach dem Anlegen und vor Block K fragt `create` als Auswahl „neues Vorhaben“,
   „bestehendes System“ oder „aus Eingangsdokumenten vorbefüllen“
   ([0011](0011-gespraech-und-befehle.md), Punkt 7). Bei „neues Vorhaben“ läuft das Gespräch wie in
   [0011](0011-gespraech-und-befehle.md). Bei „bestehendes System“ gilt der Modus Bestand
   (`skills/create/SKILL.md`, Abschnitt 7): Der Skill ruft `scripts/bestand.py` auf, macht je
   Baustein vor den Leitfragen einen Vorschlag aus dem Bestand und stellt danach nur die
   Leitfragen, die der Vorschlag offen lässt — vor allem zu Zielen, Beteiligten und Werten. Bei
   „aus Eingangsdokumenten vorbefüllen“ gilt der Modus Vorbefüllen (Abschnitt 8, Punkte 11 bis 18
   unten). Die Bestätigung läuft in jedem Modus wie in [0011](0011-gespraech-und-befehle.md),
   Punkte 9 bis 11: Vorschlag im Chat, nur „Passt so“ ist ein Ja, erst dann wird geschrieben, dann
   folgt `gates.py alle`. Der Modus wird nicht gespeichert; in einer neuen Sitzung fragt der Skill
   wieder.

2. **Gelesen wird nur über `bestand.py`.** Welche Datei ein Skill vom System lesen darf,
   entscheidet ein Skript, nicht das Gespräch: Eine gelesene Schlüsseldatei steht danach im
   Gesprächsverlauf und kann in einen Baustein geraten — ein Schaden, der sich nicht zurücknehmen
   lässt (AGENTS.md: „Eine Regel, deren Verletzung Schaden anrichtet, ist ein Skript“). Eine Liste
   im Skilltext liefe dem Code davon und ließe sich nicht testen.
   - **Aufruf** `python3 scripts/bestand.py <projektordner>`. stdout: je erlaubter Datei eine
     Zeile `<quelle>\t<pfad>` — `spec` oder `code` (Punkt 6), ein Tabulator, der Pfad relativ zum
     Projektordner, `/` als Trenner, sortiert nach dem Pfad. Ein Pfad enthält nie einen
     Tabulator: Steuerzeichen fallen unter `ungewöhnlicher Name`.
   - **stderr:** je Grund mit mindestens einer ausgelassenen Datei eine Zeile
     `bestand.py: ausgelassen: <grund>: <zahl>`, in der festen Reihenfolge
     `in ausgeschlossenem Ordner`, `eigene Arbeitsdatei`, `Symlink`, `keine normale Datei`,
     `ungewöhnlicher Name`, `mögliches Geheimnis`, `über 512 KiB`, `Binärdatei`, `nicht lesbar`;
     ist nichts ausgelassen, `bestand.py: ausgelassen: nichts`. Kein Dateiname, kein Inhalt — der
     Mensch erfährt, dass etwas fehlt, nicht was. `in ausgeschlossenem Ordner` zählt die Einträge
     unter einem ausgelassenen Ordner, ohne einem Symlink zu folgen; der Name sagt, dass Dateien
     gezählt werden, nicht Ordner. Ein Ordner, der sich nicht öffnen lässt, zählt als eins unter
     `nicht lesbar`.
   - **Exit 0** mit der Liste, auch einer leeren. **Exit 2** bei Aufruffehler: kein oder mehr als
     ein Argument, Projektordner fehlt, ist kein Verzeichnis oder lässt sich nicht öffnen.
   - Der Skill liest nur Dateien aus der Liste, dazu im Modus Bestand seine Arbeitsdateien unter
     `documents/` (Bausteine, Glossar, `vorhaben.yaml`); kein Suchwerkzeug über den ganzen Ordner.
     Er liest eine ausgelassene Datei auch dann nicht, wenn der Mensch darum bittet.

3. **Eigene Arbeitsdateien bleiben draußen**, jeweils am Projektstamm (`OWN_PATHS` in
   `scripts/bestand.py`), gezählt unter `eigene Arbeitsdatei`:
   - `documents/bausteine/` — die Bausteine, die Antworten selbst, kein Beleg dafür;
   - `documents/zusammenstellungen/` — die Zusammenstellungen, die `anlegen.py` aus der Vorlage
     kopiert ([0011](0011-gespraech-und-befehle.md), Punkt 2); sie beschreiben specwright, nicht
     das System;
   - `documents/vorschlaege/` — die unbestätigten Vorschläge des Modus Vorbefüllen (Punkt 13);
   - `ausgabe/` — die Ausgaben von `zusammenstellen.py` ohne `--ausgabe`
     ([0009](0009-zusammenstellen.md)); als Beleg zitiert, bestätigte ein Baustein sich selbst;
   - `documents/glossar.md` und `documents/vorhaben.yaml` — Arbeitsdateien von `create`.

   Alles andere unter `documents/` steht in der Liste. Gleichnamige Pfade tiefer im Baum gehören
   zum System (etwa ein Modul namens `documents`) und werden gelesen. Ein Symlink unter einem
   dieser Namen zählt ebenfalls als eigene Arbeitsdatei. Ein eigener Grund statt
   `in ausgeschlossenem Ordner`: Für einzelne Dateien wie `glossar.md` wäre der Ordner-Grund
   falsch, und der Mensch sieht so, dass nur specwrights eigene Dateien fehlen, nichts vom System.

4. **Die Ausschlussliste.** Geprüft wird in dieser Reihenfolge; eine Datei zählt unter dem ersten
   Grund, der passt. Die Regeln gelten unter `documents/` wie überall
   (`documents/secrets.env`, `documents/betrieb/.env`, `documents/zugang.key` bleiben ausgelassen).
   - **Ordner:** `.git` an jeder Stelle, auch als Datei (in einem Worktree oder Submodul ist
     `.git` eine Datei) — `.git/config` kann Zugangsdaten in einer Remote-Adresse tragen, auch in
     einem eingebetteten Fremdrepository. `node_modules`, `.venv`, `venv`, `__pycache__`, `dist`
     und `build` an jeder Stelle — Abhängigkeiten und Erzeugtes, kein Bestand des Systems.
   - **Eigene Arbeitsdateien** nach Punkt 3.
   - **Symlinks** werden nie verfolgt, ob auf eine Datei oder einen Ordner, innerhalb oder
     außerhalb des Projektordners: Ein Verweis führt sonst aus dem Projektordner hinaus oder auf
     eine ausgelassene Datei unter anderem Namen.
   - **Keine normale Datei** (benannte Pipe, Gerät, Socket): Öffnen könnte hängen.
   - **Ungewöhnlicher Name:** Pfade mit Steuerzeichen oder ohne gültiges UTF-8. Ein Name mit
     Zeilenumbruch ergäbe zwei Zeilen; `notiz⏎.env` erschiene sonst als Zeile `.env`.
   - **Mögliches Geheimnis** nach dem Namen (`SECRET_PATTERNS`), Groß-/Kleinschreibung egal:
     - Umgebung: `.env`, `.env.*` außer `.env.example`, `*.env` (`env_file:` in docker-compose,
       etwa `prod.env`), `.envrc` (direnv, trägt oft `export TOKEN=…`);
     - Schlüssel und Zertifikate: `*.pem`, `*.key`, `*.p12`, `*.pfx`, `*.jks`, `*.keystore`,
       `*.ppk`, `id_*`;
     - Zugangsdateien: `*credentials*`, `*secret*`, `*service-account*.json` (Schlüssel eines
       Dienstkontos, die Namen schwanken), `*.kdbx`, `.netrc`, `.npmrc`, `.pypirc`, `.pgpass`,
       `.vault-token`, `.mcp.json` (Claude Code, oft mit `env`);
     - Infrastruktur: `*.tfstate`, `*.tfstate.*`, `*.tfvars` (Terraform-Zustand und -Variablen
       tragen Geheimnisse fast immer im Klartext; `*.tf` selbst ist erwünschter Bestand),
       `kubeconfig`, `*.kubeconfig`.

     Dazu nach dem Pfadende (`SECRET_PATHS`, so viele letzte Pfadteile wie das Muster, an jeder
     Stelle): `.claude/settings.local.json` — die lokalen, nicht geteilten Einstellungen von Claude
     Code tragen oft Token im Abschnitt `env`; nach dem Namen allein wäre `settings.local.json` zu
     breit, die geteilte `.claude/settings.json` wird gelesen —, `.kube/config`,
     `.docker/config.json`, `.aws/credentials` (fällt auch unter `*credentials*`; hier fest, damit
     es nicht an einem zweiten Muster hängt) und `*.git/config`: die Konfiguration eines nackten
     Repositorys (`spiegel.git/config`), die wie `.git/config` Zugangsdaten in einer
     Remote-Adresse tragen kann; die übrigen Dateien eines nackten Repositorys sind gepackt und
     fallen meist als Binärdatei weg. Gutfälle daneben sind getestet, etwa `main.tf`,
     `prod.tfvars.example`, `env.md`, `kube/config`, `.docker/daemon.json`, `service.json`,
     `docs/config`.

     Eine solche Datei wird nicht einmal geöffnet, auch nicht für die Binärprüfung. Dass auch ein
     Codemodul wie `secret_store.py` wegfällt, ist gewollt: lieber eine Datei zu wenig, und stderr
     zeigt, dass eine fehlt.
   - **Über 512 KiB**, nach der Größe, ohne Öffnen.
   - **Binärdatei:** ein NUL-Byte in den ersten 8 KiB.
   - **Nicht lesbar:** Die Datei lässt sich nicht öffnen.

5. **Die Grenze der Liste.** Die Liste ist eine Liste und damit nie vollständig. Ein Geheimnis in
   einer normal benannten Datei — ein Token in `config.yaml`, ein Passwort in `docker-compose.yml`
   oder `application.properties`, ein Schlüssel im Abschnitt `env` der geteilten
   `.claude/settings.json`, ein Dienstkonto-Schlüssel unter einem frei gewählten Namen wie
   `gcp.json`, ein Passwort im Fließtext eines Betriebshandbuchs unter `documents/` — wird gelesen.
   Deshalb steht in den Skilltexten von `create` und `review` der Satz, keinen Wert aus einer
   Konfiguration in einen Vorschlag, einen Baustein oder eine Antwort zu übernehmen, der wie ein
   Schlüssel, ein Token oder ein Passwort aussieht, auch nicht gekürzt; genannt wird höchstens,
   dass es die Einstellung gibt, mit Beleg. Er verhindert das Übernehmen, nicht das Lesen. Ein
   Gate, das Geheimnisse in Bausteinen findet, gibt es nicht. Wer ein Muster ergänzt, ändert
   `SECRET_PATTERNS` (Name) oder `SECRET_PATHS` (Pfadende) in `scripts/bestand.py`, den Test und
   diese Entscheidung.

6. **Quelle je Datei: `spec` oder `code`.** `spec` sind
   - die Dateien unter `documents/` am Projektstamm, die in der Liste stehen;
   - die Dateien, auf die `strategy.design_docs.prd` und `strategy.design_docs.sdd` im YAML-Kopf
     der `AGENTS.md` am Projektstamm zeigen (die Konvention von stagecrew) — auch außerhalb von
     `documents/`, etwa `docs/spec/prd.md`.

   Alles andere ist `code`: Code, Konfiguration, README, `AGENTS.md` selbst. `bestand.run` und
   damit `belege.py` arbeiten mit der reinen Pfadliste; die Quelle bestimmt `bestand.sources`.

   **`design_docs` holen nichts herein, was die Liste auslässt.** Gelesen wird die `AGENTS.md` nur,
   wenn sie selbst in der Liste steht, und nur ihr Kopf zwischen den beiden `---`, in Blockform,
   ohne YAML-Paket. Ein Pfad aus `design_docs` macht eine Datei, die ohnehin in der Liste steht, zu
   `spec`. Ein Pfad auf ein mögliches Geheimnis, in einen ausgeschlossenen Ordner, mit `..`,
   absolut oder leer (`""` heißt „entschieden, keins“) ändert nichts. Sonst könnte ein Eintrag in
   einer Datei des Systems eine Regel aushebeln, die gerade vor dem Inhalt des Systems schützt.

7. **Belegformat.** Jede Aussage über das System im Vorschlag des Modus Bestand trägt eine
   Markierung:
   - `[gemessen]`, wenn sie in einer Datei aus `bestand.py` steht; unmittelbar dahinter folgt der
     Beleg als HTML-Kommentar `<!-- beleg: <pfad>:<zeile> -->` — `<pfad>` wie in der Liste,
     `<zeile>` ab 1. Stützt sich die Aussage auf mehrere Stellen, folgt je Stelle ein Kommentar.
   - `[Annahme]`, wenn sie nur erschlossen ist; ebenso, was der Mensch ergänzt oder anders sagt,
     als der Bestand belegt, bis eine Datei aus der Liste es belegt. Widerspricht es einem Beleg,
     zeigt der Skill beide Fassungen und fragt nach.
   - `[offen]`, wenn nichts dazu gefunden wurde.

   Die Markierungen sind dieselben wie beim Gate `zahl`
   ([0004](0004-gates-aufruf-und-ausnahmen.md)); eine Zahl in einer Zeile mit `[gemessen]` ist
   damit markiert. Der Kommentar ersetzt keine Markierung: Die Gates außer `verlauf` blenden
   Kommentare aus, eine Zahl ohne Markierung bleibt ein Befund. Der Kommentar bleibt im Baustein
   stehen; `scripts/zusammenstellen.py` entfernt Kommentare ([0009](0009-zusammenstellen.md)),
   kein Beleg erscheint in einem Ausgabedokument. In einer Tabellenzelle stört der Kommentar die
   Tabellenerkennung nicht; `[offen]` gilt dort als leer
   ([0005](0005-gates-tabellen-und-glossar.md)), ein offener Fallback blockiert also.

8. **Belege prüft ein Skript, vor jeder Bestätigung.** Zeilennummern, die ein Modell aus einer
   nummerierten Werkzeugausgabe abliest, liegen gelegentlich um eine Zeile daneben; ob ein Beleg
   stimmt, hinge sonst vom Zählen ab. Deshalb
   `python3 scripts/belege.py <projektordner> <baustein.md | ->...`:
   - `-` liest den Vorschlagstext von stdin — vor der Bestätigung ist nichts geschrieben, und eine
     Zwischendatei wäre ein Schreiben. Eine Bausteindatei muss eine `*.md` unter
     `<projektordner>/documents/` sein, kein Symlink; sonst Exit 2, ohne sie zu lesen (so wird auch
     eine als Baustein übergebene `.env` nicht geöffnet).
   - Je gültigem Beleg gibt es `<pfad>:<zeile>: <inhalt der zeile>` aus. Je Befund eine Zeile
     `<quelle>:<zeile>: beleg: <grund>: <kommentar>` (`<quelle>` ist der Baustein oder `-`) mit den
     Gründen `nicht in der Liste von bestand.py`, `Zeile fehlt (<n> Zeilen)`, `Zeile leer` (nur
     Leerraum, trägt keine Aussage — ein Beleg auf die Leerzeile vor der gemeinten Zeile ist ein
     typischer Zählfehler), `Form falsch` (ein Kommentar, der mit `<!-- beleg` beginnt und nicht
     genau die Form hat, Zeile ab 1, einzeilig) und `im Codeblock`. Exit 0 ohne Befund, 1 mit
     Befund, 2 bei Aufruffehler.
   - Die Liste kommt aus `bestand.run` — dieselbe Funktion, nicht eine zweite Fassung. Eine Datei
     außerhalb der Liste wird nie geöffnet; `./leser.py`, `../x` oder ein absoluter Pfad stehen
     nicht in der Liste und sind damit ein Befund.
   - **Beleg im Codeblock ist ein Befund.** In einem eingezäunten Codeblock (Zaunregel wie in
     [0004](0004-gates-aufruf-und-ausnahmen.md)) ist `<!-- … -->` Text, kein Kommentar: Im
     Baustein sähe man ihn als Code, und `zusammenstellen.py` entfernte ihn trotzdem, änderte also
     still den Code. Der Beleg gehört vor oder hinter den Zaun.
   - Der Skill ruft das Skript vor jeder Bestätigungsfrage auf, auch nach einem „Ändern“, und zeigt
     dem Menschen die Zeilen mit dem Vorschlag; einen Wert darin, der wie ein Schlüssel aussieht,
     ersetzt er durch `…`. Bei Exit 1 korrigiert er zuerst den Beleg und fragt erst nach Exit 0.

   Ob die gezeigte Zeile die Aussage trägt, entscheidet das Skript nicht — eine Aussage ist meist
   umformuliert. Es macht die Zeile sichtbar, die der Beleg meint, statt einer Nummer; verrutscht
   sie, steht neben „Hauptmodell“ die Zeile `fallback = …`.

9. **Kennzeichnung `[spec]` in den Skills.**
   - `create`, Modus Bestand: Beim Zeigen der Zeilen von `belege.py` steht `[spec]` vor jeder
     Zeile aus einer `spec`-Datei. In den Baustein kommt `[spec]` nicht: Dort steht der Beleg als
     Kommentar, sein Pfad sagt, woher er stammt, und eine weitere Markierung im Text erschiene in
     jeder Ausgabe. Sagen Spezifikation und Code Verschiedenes, zeigt der Skill beide Fassungen und
     fragt nach — wie bei einem Widerspruch zwischen Mensch und Beleg.
   - `review`: Eine Fundstelle aus einer Datei mit Quelle `spec` trägt dahinter ` [spec]`
     (`documents/PRD.md:12 [spec]`); eine Fundstelle aus `code` bleibt ohne Zusatz. So bleibt
     sichtbar, was nur in der Spezifikation steht und nicht im Code. An `belege.py` geht die
     Fundstelle ohne Zusatz ([0013](0013-review-gegen-leitfragen.md)).

10. **Beispielsystem `tests/beispiel-system/`.** Ein kleines, erfundenes und als Beispiel
    gekennzeichnetes System, der Zählerstand-Leser: `leser.py` (Modellaufruf mit Fallback),
    `konfiguration.ini` (Modell, Fallback, Zeitlimit), `README.md`, `pruefungen.py` (Prüffälle
    gegen Hauptmodell und Fallback; absichtlich nicht `test*.py`, damit `unittest discover -s
    tests` sie nicht lädt, und ohne `__init__.py`), `.env.example` und absichtlich `.env` und
    `deploy.key` mit offensichtlich falschen Dummy-Werten (`BEISPIEL_NICHT_ECHT`). `.gitignore`
    schließt beide nicht aus; sie liegen im Repository, damit der Test zeigt, dass `bestand.py` sie
    auslässt. Das Beispielsystem dient auch `review` ([0013](0013-review-gegen-leitfragen.md)).

11. **Modus Vorbefüllen.** Die dritte Antwort vor Block K führt in Abschnitt 8 von `create`;
    danach geht es mit Block K weiter. Kein eigener Befehl und keine Option `--prefill`: Die
    Auswahl ist schon der Ort, an dem der Modus gewählt wird.

12. **Der Mensch nennt die Unterlagen.** Der Assistent fragt nach Dateien oder einem Ordner (etwa
    `eingang/`) und danach, was darin nicht gelesen werden soll — etwa Personendaten, die die
    Spezifikation nicht braucht. Gelesen wird nur, was genannt ist. **Das ist eine Absprache, keine
    Sperre:** Kein Skript prüft, welche Dateien der Assistent öffnet, und der Skill sagt das dem
    Menschen, bevor er liest. Einen Wert, der wie ein Schlüssel, ein Token oder ein Passwort
    aussieht, übernimmt er nicht, auch nicht gekürzt.

13. **Je Baustein eine Datei `documents/vorschlaege/<baustein>.md`**, benannt wie der Baustein, im
    Projektordner des Vorhabens — auch für einen Baustein, zu dem die Unterlagen nichts sagen. Sie
    enthält den Text, wie er unter den Kommentar des Bausteins käme (ohne Kopf), hinter jeder
    Aussage ihre Quelle als Kommentar `<!-- quelle: <pfad> -->` und am Ende die Leitfragen, die die
    Unterlagen offen lassen. Die Quelle steht im Kommentar, damit eine Ziffer im Dateinamen (eine
    Mail mit Datum) das Gate `zahl` nicht auslöst und damit sie mit dem Baustein geschrieben werden
    kann, ohne in einer Ausgabe zu erscheinen: `zusammenstellen.py` entfernt Kommentare. Was eine
    Unterlage sagt, ist eine Angabe aus dieser Unterlage, keine Messung; sagen zwei Unterlagen
    Verschiedenes, stehen beide Fassungen mit Quelle im Vorschlag, und beim Durchgehen wird
    nachgefragt. Die Datei ist nur der Ablageort des Assistenten zwischen Lesen und Gespräch; der
    Mensch liest den Vorschlag im Chat ([0011](0011-gespraech-und-befehle.md), Punkt 9).

14. **Zahlen prüft `gates.py zahl` je Vorschlagsdatei**, bis Exit 0 — vor dem Durchgehen, damit
    der Mensch keinen Vorschlag bestätigt, an dem das Gate danach etwas findet. Die übrigen Gates
    laufen über den geschriebenen Baustein; ein Vorschlag ist kein Baustein und hat keinen Kopf, auf
    den sich Gates wie `messweg` oder `evr-vollstaendig` stützen.

15. **Durchgehen wie bei jedem Baustein, Vorschlag im Chat.** Je Baustein zeigt der Assistent den
    Vorschlag vollständig im Chat, stellt nur die offenen Leitfragen, fragt „Passt so“ / „Ändern“ in
    derselben Nachricht als Text (Werkzeug nur mit `preview`), schreibt erst nach „Passt so“ und
    ruft `gates.py alle` auf den Baustein auf ([0011](0011-gespraech-und-befehle.md), Punkte 9
    bis 11). Die Kommentare `quelle:` kommen mit in den Baustein. Bis zum ersten „Passt so“ bleibt
    `documents/bausteine/` unberührt. Abschnitt 8 nennt die Regel für diesen Modus selbst.

16. **Werte und Einordnung nur als Kandidaten.** Für 24, 26 und 27 sowie 29 und 30 legt der
    Assistent nur eine Liste der Kandidaten mit Quelle ab. Die Werte fragt `create` einzeln
    ([0008](0008-werte-im-system.md)), 29 und 30 füllt nur `/specwright:classify`
    ([0015](0015-einordnung-ai-act.md)). Ein vorgefertigter Wertetext nähme der Werteprobe genau
    das, wofür sie da ist: die Antwort des Menschen. Die Kandidaten für 24, 26 und 27 werden
    gelöscht wie jeder Vorschlag, sobald `create` den Baustein geschrieben hat (Punkt 17). Die
    Kandidaten für 29 und 30 zeigt `create` beim Durchgehen im Chat, verweist auf
    `/specwright:classify` und löscht beide Dateien danach — `classify` liest sie nicht, und sonst
    bliebe dort eine Datei liegen, die kein Durchgehen je abräumt.

17. **Nach dem Schreiben wird die Vorschlagsdatei gelöscht.** Ist ein Baustein geschrieben, hat sein
    Vorschlag ausgedient; was unter `documents/vorschlaege/` liegt, ist genau das, was noch nicht
    durchgegangen ist (für 29 und 30: noch nicht an `classify` übergeben, Punkt 16). Ein späteres
    Gespräch setzt dort fort, ohne die Unterlagen neu zu lesen. Bricht ein Gespräch vor
    „Passt so“ ab, bleibt die Datei unverändert.

18. **Die Skripte behandeln den Ordner als Arbeitsablage.**
    - `bestand.py`: `documents/vorschlaege` steht in `OWN_PATHS` (Punkt 3). Sonst läse der Modus
      Bestand einen unbestätigten Vorschlag als `spec`.
    - `zusammenstellen.py` liest nur `<D>/bausteine/<kennung>.md`, auch für
      `format: vollstaendig`; eine Kennung mit `/` (etwa `../vorschlaege/01-zweck`) ist ein
      Aufruffehler ([0009](0009-zusammenstellen.md)).
    - `gates.py` nimmt den Ordner nicht aus: `alle documents/bausteine` geht nur durch die
      Bausteine. Wer `alle documents` aufruft, prüft auch die Vorschläge — der Skill tut das nicht.
      Ein Ausschluss in `collect_files` hätte `gates.py zahl documents/vorschlaege` still sauber
      gemacht, statt die Vorschläge zu prüfen.
    - Die Hooks: `hook_nach_schreiben.py` prüft nur `documents/bausteine/*.md`,
      `hook_vor_schreiben.py` sperrt nur `ausgabe/` ([0010](0010-hooks-und-intern.md)); eine
      Vorschlagsdatei löst keinen aus.

## Alternativen

- **Der Skill liest frei und meidet Geheimnisse nach Anweisung.** Verworfen: Ob eine Datei ein
  Geheimnis enthält, sieht man erst, wenn man sie gelesen hat; dann ist es zu spät.
- **Eine Positivliste (nur `*.py`, `*.md`, `*.yaml` …).** Verworfen: Der Bestand eines Systems
  steckt auch in `Dockerfile`, `Makefile`, `*.tf`, Dateien ohne Endung — eine Positivliste ließe
  gerade die Dateien aus, die Betrieb und Übergabe beantworten, und zwar still für jedes Format,
  das niemand bedacht hat. Die Ausschlussliste lässt wenige Namen aus, sagt auf stderr, wie viele,
  und wird durch den Satz zu Schlüsselwerten ergänzt.
- **`.git` nur am Projektstamm.** Verworfen: Ein eingebettetes Fremdrepository hat eine eigene
  `.git/config` mit denselben Risiken.
- **Eigene Arbeitsdateien an jeder Stelle auslassen.** Verworfen: Ein Ordner `documents` oder
  `ausgabe` tiefer im Baum ist Teil des Systems; ihn auszulassen, nähme dem Vorschlag Bestand, ohne
  ein Geheimnis zu schützen.
- **`documents/` am Projektstamm ganz auslassen.** Verworfen: Der Ausschluss hätte keinen
  Vertraulichkeitsgrund, sondern nur eine Namensgleichheit mit dem eigenen Ablageort; er nähme
  gerade die Spezifikation weg, die viele Leitfragen beantwortet und Widersprüche zum Betrieb
  sichtbar macht.
- **`documents/` ganz lesen, auch die Bausteine.** Verworfen: Ein Baustein als Beleg bestätigte
  sich selbst — derselbe Grund wie für `ausgabe/`.
- **Nur die `design_docs` lesen, `documents/` sonst auslassen.** Verworfen: Antworten stehen oft in
  ADRs und im Betriebshandbuch, die kein `design_docs`-Eintrag sind; und viele Projekte haben keine
  `AGENTS.md` mit `strategy:`.
- **Auch `docs/` am Projektstamm als `spec` kennzeichnen.** Verworfen: `docs/` trägt oft
  Entwicklerdoku zum Code, keine Spezifikation; wer seine Spezifikation dort führt, nennt sie in
  `design_docs`. Gelesen wird `docs/` ohnehin.
- **Die Quelle als zweite Ausgabe (`--quelle`) statt im Standard.** Verworfen: Dann gäbe es zwei
  Fassungen der Liste, und ein Skill, der den Schalter vergisst, sähe die Kennzeichnung nie. Die
  Skilltexte sagen, dass der Pfad nach dem Tabulator steht.
- **`design_docs` dürfen auch ausgelassene Dateien hereinholen** (etwa aus `build/`). Verworfen
  (Punkt 6): Ein Eintrag im untersuchten System entschiede sonst mit, was gelesen wird.
- **`[spec]` auch im Baustein.** Verworfen (Punkt 9): Es erschiene in jeder Ausgabe; der Pfad im
  Beleg trägt dieselbe Auskunft.
- **Ein Hook, der jeden Lesezugriff außerhalb der Liste sperrt.** Verworfen, solange er sich nicht
  verlässlich bauen lässt: Er müsste wissen, ob der Modus Bestand gerade gilt, und Shell-Befehle
  lassen sich nicht verlässlich auf die gelesenen Pfade zerlegen. Das Skript entscheidet, *was*
  gelesen werden darf, und der Skilltext sagt, *dass* nur das gelesen wird — wie das Schreibverbot
  ohne Ja ([0011](0011-gespraech-und-befehle.md)).
- **Der Beleg als sichtbare Fußnote.** Verworfen: Dateipfade und Zeilen aus dem Code des Systems
  gehören nicht in eine Kundenfassung. Als Kommentar bleibt der Beleg im Baustein für die
  Durchsicht und fällt beim Zusammenstellen weg.
- **Ausgelassene Dateien auf stderr mit Namen.** Verworfen: Schon ein Name kann etwas verraten
  (`kunde-x-zugang.key`); die Zahl je Grund genügt, damit der Mensch weiß, dass etwas fehlt.
- **Belege nur nach Anweisung im Skilltext prüfen** („sieh in der Datei nach“). Verworfen: Eine
  abgelesene Zeile verrutscht trotzdem. `belege.py` prüft vor jeder Bestätigung, ob Pfad und Zeile
  es gibt, und zeigt die Zeile.
- **`belege.py` als Unterbefehl von `bestand.py`.** Verworfen: `bestand.py` hat einen Vertrag
  (stdout ist die Liste) und wird vom Skill einmal aufgerufen; ein zweiter Modus verwischte das.
  `belege.py` nutzt `bestand.run` und bleibt ein eigenes Skript mit eigenem Exit-Code.
- **Aussage und Zeile automatisch vergleichen.** Verworfen: Eine Aussage im Baustein ist meist
  umformuliert („Hauptmodell beispielmodell-a“ zu `haupt = beispielmodell-a`); ein Textvergleich
  meldete Falsches oder ließe Falsches durch. Die gezeigte Zeile entscheidet der Mensch.
- **Ein Beleg im Codeblock wird wie jeder andere geprüft.** Verworfen: Dort ist er kein Kommentar
  (Punkt 8).
- **Eine Sperre im Skript für die Eingangsdokumente.** Nicht Teil dieser Entscheidung: Welche
  Unterlagen gelesen werden, ist eine Absprache (Punkt 12); eine Sperre bräuchte dieselbe
  Zerlegung der gelesenen Pfade wie der Hook oben.
- **Option `--prefill` am Befehl.** Verworfen: Der Modus wird schon an der Auswahl vor Block K
  gewählt; ein zweiter Weg dorthin wäre eine zweite Regel für dasselbe.
- **Vorschläge nur im Gespräch, ohne Datei.** Verworfen: Bei dreißig Bausteinen und mehreren
  Unterlagen geht der Vorschlag über das Gespräch hinaus verloren, und ein späteres Gespräch müsste
  alles neu lesen.
- **Vorschläge direkt in die Bausteine schreiben.** Verworfen: Dann stünde Unbestätigtes im
  Baustein, und ein Export vor dem Durchgehen gäbe es aus — gegen die Regel „erst nach Passt so“.
- **Die Vorschlagsdatei behalten.** Verworfen: Ein alter Vorschlag neben einem geänderten Baustein
  ist eine zweite Fassung derselben Tatsache.

## Folgen

- Ein neues Muster für mögliche Geheimnisse ändert `scripts/bestand.py`, `tests/test_bestand.py`
  und diese Entscheidung; der Skilltext bleibt. Wer einen eigenen Arbeitsordner von specwright
  ergänzt, ändert `OWN_PATHS`, den Test und diese Entscheidung.
- `tests/test_bestand.py` prüft jeden Ausschluss gegen einen Treffer und eine saubere Datei, dazu
  das Beispielsystem; `documents/PRD.md` und ADRs stehen in der Liste, Bausteine,
  Zusammenstellungen, Glossar und `vorhaben.yaml` nicht; Geheimnis-, Größen- und Binärregeln unter
  `documents/`; die Quelle `spec` für `documents/PRD.md` und `code` für `scripts/x.py`; die
  `design_docs` aus der `AGENTS.md`, auch was sie nicht hereinholen. `tests/test_belege.py` prüft
  jeden Befund von `belege.py` gegen einen richtigen Beleg; `tests/test_create.py` den Skilltext;
  `tests/test_zusammenstellen.py`, dass ein Baustein mit Beleg `gates.py alle` besteht und der
  Beleg in keiner Ausgabe steht. `tests/test_vorschlaege.py` hält für `bestand.py`,
  `zusammenstellen.py`, `gates.py` und die Hooks fest, dass ein Vorschlag nicht gelesen,
  ausgegeben oder als Baustein geprüft wird, je mit einem sauberen Projektordner daneben.
- Belege veralten, wenn sich der Code ändert; sie bleiben im Baustein. Nach dem Schreiben prüft
  kein Skill sie gegen den Code; ein späterer Abgleich wäre eine eigene Entscheidung.
- Ein Beleg auf eine falsche, aber vorhandene Zeile fängt `belege.py` nicht ab; es zeigt sie. Der
  Mensch sieht den Unterschied vor „Passt so“.
- Welche Eingangsdokumente gelesen werden, hält kein Skript fest (Punkt 12).
- Ob der Skill sich an die Liste hält, ohne „Passt so“ nichts schreibt und aus der Spezifikation
  mit `[spec]` mehr Leitfragen beantwortet, zeigt nur ein Lauf — eine manuelle Prüfung.
