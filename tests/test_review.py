"""Selbsttests für den Skill `review`: der Skilltext `skills/review/SKILL.md` und der Testfall
`tests/beispiel-system-abgleich/` mit seinem Maßstab `erwartet.md`.

Vertrag: documents/decisions/0013-review-gegen-leitfragen.md. Die Fragen gibt
`scripts/leitfragen.py` aus, gelesen wird über `scripts/bestand.py`, Fundstellen zeigt
`scripts/belege.py` (0012). Ob der Skill die Leitfragen so einordnet wie `erwartet.md`, zeigt der
Probedurchlauf, kein Test hier. Alle Inhalte sind erfunden und als Beispiel gedacht.
"""
import filecmp
import os
import re
import shlex
import shutil
import subprocess
import sys
import tempfile
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCRIPTS = os.path.join(ROOT, "scripts")
sys.path.insert(0, SCRIPTS)
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import gates  # noqa: E402
from leitfragen import SWITCHES, katalog  # noqa: E402
from skilltext import DOCUMENTS, abschnitt, schreibanweisungen  # noqa: E402

BESTAND = os.path.join(SCRIPTS, "bestand.py")
BELEGE = os.path.join(SCRIPTS, "belege.py")
LEITFRAGEN = os.path.join(SCRIPTS, "leitfragen.py")
SKILL = os.path.join(ROOT, "skills", "review", "SKILL.md")
KONZEPT = os.path.join(ROOT, "documents", "konzept.md")
DECISIONS = os.path.join(ROOT, "documents", "decisions")
ENTSCHEIDUNG = "0013-review-gegen-leitfragen.md"
BEGRIFFE = os.path.join(ROOT, "vorlage", "intern-begriffe.txt")
BEISPIEL_SYSTEM = os.path.join(ROOT, "tests", "beispiel-system")
FALL = os.path.join(ROOT, "tests", "beispiel-system-abgleich")
SYSTEM = os.path.join(FALL, "system")
ERWARTET = os.path.join(FALL, "erwartet.md")
NEUE_DATEIEN = ["betrieb.md", "zusammenfassung.py"]

ERGEBNISSE = ("beantwortet", "teilweise", "nicht beantwortet", "nicht aus dem Code beantwortbar")
MIT_FUNDSTELLE = ("beantwortet", "teilweise")
SPALTEN = "| Leitfrage | Ergebnis | Fundstelle | Was fehlt |"
ZAEHLZEILE = ("beantwortet: <n> · teilweise: <n> · nicht beantwortet: <n> · "
              "nicht aus dem Code beantwortbar: <n>")
OPTIONEN = ("„Lücken mit create füllen“", "„fertig“")
# Die Argumente des Aufrufs gehen über einen Heredoc mit gequotetem Begrenzer an stdin, damit die
# Shell nichts davon auswertet (0013, Punkt 3).
BEGRENZER = "REVIEW_ARGUMENTE"
LEITFRAGEN_AUFRUF = ("python3 <plugin>/scripts/leitfragen.py - <<'REVIEW_ARGUMENTE'\n"
                     "$ARGUMENTS\n"
                     "REVIEW_ARGUMENTE\n")
# Eingaben, die keine Auswahl sind: Tipp- und Schreibgewohnheiten und Shell-Zeichen. Keine davon darf
# mit Exit 0 durchgehen oder eine Datei anlegen.
KEINE_AUSWAHL = ("`--gestaltung`", "`touch b`", "--gestaltung > x", "--gestaltung => nur Gestaltung",
                 "--gestaltung; touch y", "--gestaltung | cat", "--gestaltung && touch w", "$(touch z)",
                 "${HOME}", "\"--gestaltung\"", "'--gestaltung'", "--gestaltung 2>&1", "--gestaltung &")
BESTAND_AUFRUF = "python3 <plugin>/scripts/bestand.py .\n"
BELEGE_AUFRUF = "python3 <plugin>/scripts/belege.py . - <<'FUNDSTELLEN'\n"
BEISPIELE_MENSCHEN = ("K1", "K5", "W1", "W5", "G1")

# Wörter eines Abgleichs über Bausteine, den 0013 verwirft.
ALTER_ABGLEICH = ("widerspricht", "nicht beschrieben", "kein Beleg")

# Grenze zum Audit (0013, Punkt 8): kein Wort, das eine Bewertung ausdrückt. `Note`
# nur als ganzes Wort (`Notiz` trifft nicht), die übrigen als Wortteil, Groß-/Kleinschreibung egal.
BEWERTUNG = re.compile(r"(?<!\w)noten?(?!\w)|erfüllungsgrad|konform|prozent|scor(?:e|ing)",
                       re.IGNORECASE)

_FUNDSTELLE = re.compile(r"`([^`\s:]+):(\d+)`")


def liste(out):
    """Die Pfade aus stdout von `bestand.py` — je Zeile `<quelle>\\t<pfad>` (Entscheidung 0012)."""
    return [zeile.split("\t", 1)[1] for zeile in out.splitlines()]


def lesen(path):
    with open(path, encoding="utf-8") as fh:
        return fh.read()


def dateien(top):
    """Relative Pfade aller Dateien unter `top`, ohne `__pycache__` (entsteht beim Syntaxcheck)."""
    result = []
    for root, dirs, names in os.walk(top):
        dirs[:] = [d for d in dirs if d != "__pycache__"]
        result += [os.path.relpath(os.path.join(root, n), top) for n in names]
    return sorted(result)


def run(script, *args, cwd=None, stdin=None):
    proc = subprocess.run([sys.executable, script, *args], cwd=cwd, input=stdin,
                          capture_output=True, text=True, timeout=60)
    return proc.returncode, proc.stdout, proc.stderr


def erwartet(text):
    """Je Abschnitt `## <ID>` aus erwartet.md ein dict mit `id` und den Feldern der Liste darunter,
    in Dateireihenfolge; `fundstellen` sind die `pfad:zeile` aus dem Feld `Fundstelle`."""
    result = []
    for teil in text.split("\n## ")[1:]:
        kopf, _, rumpf = teil.partition("\n")
        felder = {}
        for punkt in re.split(r"\n- ", "\n" + rumpf.strip())[1:]:
            name, _, wert = punkt.partition(":")
            felder[name.strip()] = " ".join(wert.split())
        felder["id"] = kopf.strip()
        felder["Ergebnis"] = felder.get("Ergebnis", "").strip("`")
        felder["fundstellen"] = [(pfad, int(zeile))
                                 for pfad, zeile in _FUNDSTELLE.findall(felder.get("Fundstelle", ""))]
        result.append(felder)
    return result


def fragen():
    """[(ID, Block, Frage)] aus dem Katalog, über dieselbe Lesefunktion wie `leitfragen.py`."""
    return katalog(lesen(KONZEPT))


def abgeschrieben(text, katalog_fragen):
    """[(ID, Teil)] jeder Leitfrage, die `text` wörtlich enthält — ganz oder einen ihrer Sätze mit
    mindestens drei Wörtern, auch über Zeilenumbrüche und mit Markdown-Hervorhebung."""
    flach = " ".join(text.replace("*", "").split())
    treffer = []
    for frage_id, _, frage in katalog_fragen:
        teile = [frage] + [t.strip() for t in re.split(r"(?<=\?)\s+", frage)]
        for teil in dict.fromkeys(teile):
            if len(teil.split()) >= 3 and teil in flach:
                treffer.append((frage_id, teil))
    return treffer


# --- Testfall ------------------------------------------------------------------------------------

class TestfallTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp(prefix="review-test-")
        self.addCleanup(shutil.rmtree, self.tmp)
        # Der Projektordner wie im Probedurchlauf: eine Kopie von system/, sonst nichts.
        self.projekt = os.path.join(self.tmp, "system")
        shutil.copytree(SYSTEM, self.projekt, ignore=shutil.ignore_patterns("__pycache__"))
        self.eintraege = erwartet(lesen(ERWARTET))
        self.je_id = {e["id"]: e for e in self.eintraege}

    def test_bausteine_gibt_es_nicht_mehr(self):
        self.assertFalse(os.path.exists(os.path.join(FALL, "bausteine")))
        self.assertEqual(sorted(n for n in os.listdir(FALL) if n != "__pycache__"),
                         ["erwartet.md", "system"])

    def test_system_ist_kopie_mit_zwei_dateien_mehr(self):
        # tests/beispiel-system/ bleibt unverändert (test_bestand.py prüft seine Dateiliste fest);
        # system/ ist dieselbe Kopie, dazu zusammenfassung.py und betrieb.md.
        original = dateien(BEISPIEL_SYSTEM)
        self.assertEqual(dateien(SYSTEM), sorted(original + NEUE_DATEIEN))
        for rel in original:
            self.assertTrue(filecmp.cmp(os.path.join(BEISPIEL_SYSTEM, rel), os.path.join(SYSTEM, rel),
                                        shallow=False), rel)
        for rel in NEUE_DATEIEN:
            self.assertIn("erfunden", lesen(os.path.join(SYSTEM, rel)), rel)

    def test_bestand_gibt_frei_und_laesst_geheimnisse_aus(self):
        code, out, _ = run(BESTAND, self.projekt)
        self.assertEqual(code, 0)
        self.assertEqual(liste(out), [".env.example", "README.md", "betrieb.md",
                                      "konfiguration.ini", "leser.py", "pruefungen.py",
                                      "zusammenfassung.py"])

    def test_erwartet_mindestens_acht_alle_vier_ergebnisse_zwei_aus_design(self):
        text = lesen(ERWARTET)
        self.assertIn("erfunden", text)
        self.assertGreaterEqual(len(self.eintraege), 8)
        self.assertEqual(len(self.je_id), len(self.eintraege), "ID doppelt")
        self.assertEqual({e["Ergebnis"] for e in self.eintraege}, set(ERGEBNISSE))
        self.assertGreaterEqual(sum(e["Block"] == "Gestaltung" for e in self.eintraege), 2)

    def test_erwartet_ids_wie_im_katalog(self):
        katalog_fragen = fragen()
        block = {frage_id: b for frage_id, b, _ in katalog_fragen}
        reihenfolge = [frage_id for frage_id, _, _ in katalog_fragen]
        for e in self.eintraege:
            self.assertIn(e["id"], block, e["id"])
            self.assertEqual(e["Block"], block[e["id"]], e["id"])
        ids = [e["id"] for e in self.eintraege]
        self.assertEqual(ids, sorted(ids, key=reihenfolge.index), "nicht in Katalogreihenfolge")

    def test_erwartet_felder_je_ergebnis(self):
        for e in self.eintraege:
            with self.subTest(id=e["id"]):
                self.assertIn(e["Ergebnis"], ERGEBNISSE)
                self.assertTrue(e.get("Warum"))
                if e["Ergebnis"] in MIT_FUNDSTELLE:
                    self.assertTrue(e["fundstellen"])
                    rest = _FUNDSTELLE.sub("", e["Fundstelle"])
                    self.assertEqual(rest.replace(",", "").strip(), "", "Fundstelle ohne `pfad:zeile`")
                else:
                    self.assertEqual(e["Fundstelle"], "—")
                if e["Ergebnis"] == "teilweise":
                    self.assertNotIn(e["Was fehlt"], ("", "—"))
                else:
                    self.assertEqual(e["Was fehlt"], "—")

    def test_jede_fundstelle_besteht_belege(self):
        # Alle `pfad:zeile` der Datei, auch die unter „Warum“, über belege.py gegen system/.
        stellen = list(dict.fromkeys(_FUNDSTELLE.findall(lesen(ERWARTET))))
        self.assertGreaterEqual(len(stellen), 10)
        self.assertTrue({p for p, _ in stellen} <= set(liste(run(BESTAND, self.projekt)[1])))
        eingabe = "".join(f"<!-- beleg: {p}:{z} -->\n" for p, z in stellen)
        code, out, err = run(BELEGE, ".", "-", cwd=self.projekt, stdin=eingabe)
        self.assertEqual((code, err), (0, ""), out)
        zeilen = out.splitlines()
        self.assertEqual(len(zeilen), len(stellen))
        for (pfad, zeile), gezeigt in zip(stellen, zeilen):
            self.assertTrue(gezeigt.startswith(f"{pfad}:{zeile}: "), gezeigt)

    def test_system_traegt_die_erwarteten_ergebnisse(self):
        # Was erwartet.md über das System sagt, stimmt für die Dateien der Liste.
        texte = {rel: lesen(os.path.join(self.projekt, rel))
                 for rel in liste(run(BESTAND, self.projekt)[1])}
        alles = "\n".join(texte.values()).casefold()
        erg = {i: e["Ergebnis"] for i, e in self.je_id.items()}
        # U6 nicht beantwortet: nirgends ein Wort zum Abschalten (auch nicht „abgeschaltet“).
        self.assertEqual(erg["U6"], "nicht beantwortet")
        self.assertIsNone(re.search(r"schalt|stillleg|außer betrieb|betriebsende", alles))
        # W7 teilweise: Daten und Herkunft da, kein Preis.
        self.assertEqual(erg["W7"], "teilweise")
        for wort in ("preis", "kosten", "euro", "€"):
            self.assertNotIn(wort, alles)
        # U2 teilweise: Ablauf in Sätzen, kein Diagramm.
        self.assertEqual(erg["U2"], "teilweise")
        for wort in ("diagramm", "mermaid", "```"):
            self.assertNotIn(wort, alles)
        # K3 teilweise: der Betreiber steht ausdrücklich nicht im Repository.
        self.assertEqual(erg["K3"], "teilweise")
        self.assertIn("Wer ihn betreibt und wie gesichert wird,\nsteht nicht in diesem Repository.",
                      texte["README.md"])
        self.assertNotIn("ansprechperson", alles)
        # G8 teilweise: keine Prüffälle für die Zusammenfassung.
        self.assertEqual(erg["G8"], "teilweise")
        self.assertIn("Für die Zusammenfassung gibt es keine Prüffälle.", texte["betrieb.md"])
        # G7 und W3 beantwortet: Fehlerfälle und was der Leser nicht tut stehen in betrieb.md.
        self.assertEqual((erg["G7"], erg["W3"]), ("beantwortet", "beantwortet"))
        self.assertIn("\n## Wenn etwas schiefgeht\n", texte["betrieb.md"])
        self.assertIn("\n## Was der Leser nicht tut\n", texte["betrieb.md"])


# --- Skilltext -----------------------------------------------------------------------------------

class SkillTextTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.text = lesen(SKILL)
        cls.folded = cls.text.casefold()

    def flach(self, kopf):
        return " ".join(abschnitt(self.text, kopf).split())

    def test_kopf(self):
        kopf = self.text.split("\n---\n", 1)[0]
        self.assertTrue(kopf.startswith("---\n"))
        self.assertIn("\nname: review\n", kopf + "\n")
        self.assertRegex(kopf, r"\ndescription: \S")
        self.assertIn('\nargument-hint: "[--konstellation] [--warum] [--gestaltung] [--umsetzung]"', kopf)

    def test_nennt_die_drei_skripte(self):
        for name in ("leitfragen.py", "bestand.py", "belege.py"):
            self.assertIn(f"`scripts/{name}`", self.text, name)
        self.assertIn(LEITFRAGEN_AUFRUF, abschnitt(self.text, "1. Die Fragen dieses Laufs"))
        self.assertIn(BESTAND_AUFRUF, abschnitt(self.text, "2. Lesen"))
        self.assertIn(BELEGE_AUFRUF, abschnitt(self.text, "4. Fundstellen zeigt das Skript"))
        self.assertLess(self.text.index(LEITFRAGEN_AUFRUF), self.text.index(BESTAND_AUFRUF))
        self.assertLess(self.text.index(BESTAND_AUFRUF), self.text.index(BELEGE_AUFRUF))

    def aufruf(self):
        """Der Codeblock aus Abschnitt 1, der `leitfragen.py` aufruft, ohne die Zäune."""
        teil = abschnitt(self.text, "1. Die Fragen dieses Laufs")
        bloecke = re.findall(r"^```\n(.*?)^```$", teil, re.M | re.S)
        treffer = [b for b in bloecke if "leitfragen.py" in b]
        self.assertEqual(len(treffer), 1)
        return treffer[0]

    def test_argumente_nur_im_gequoteten_heredoc(self):
        # `$ARGUMENTS` ersetzt Claude Code wörtlich und überall im Skilltext. Es steht deshalb genau
        # einmal da, allein auf einer Zeile zwischen `<<'REVIEW_ARGUMENTE'` und `REVIEW_ARGUMENTE` —
        # in keiner Zeile, die die Shell auswertet.
        self.assertEqual(self.text.count("$ARGUMENTS"), 1)
        self.assertEqual(self.aufruf(), LEITFRAGEN_AUFRUF)
        zeilen = self.text.split("\n")
        nr = next(i for i, z in enumerate(zeilen) if "$ARGUMENTS" in z)
        self.assertEqual(zeilen[nr], "$ARGUMENTS")
        self.assertTrue(zeilen[nr - 1].endswith(f" - <<'{BEGRENZER}'"), zeilen[nr - 1])
        self.assertEqual(zeilen[nr + 1], BEGRENZER)
        self.assertEqual(self.text.count(BEGRENZER + "\n```"), 1)
        teil = self.flach("1. Die Fragen dieses Laufs")
        self.assertIn("Zwischen den beiden Zeilen mit `REVIEW_ARGUMENTE` stehen die Argumente, mit "
                      "denen der Mensch `/specwright:review` aufgerufen hat", teil)
        self.assertIn("Du schreibst sie nicht hinter `leitfragen.py`, und die Anführungszeichen um "
                      "`'REVIEW_ARGUMENTE'` bleiben stehen", teil)
        exit2 = teil.split("**Exit 2:**", 1)[1]
        self.assertIn("Ein Argument ist unbekannt", exit2)
        self.assertIn("Anhalten und die Meldung von stderr unverändert zeigen.", exit2)
        self.assertIn("auch nicht ohne das unbekannte Argument", exit2)

    def shell(self, argumente, cwd):
        """Der Aufruf aus dem Skilltext, so wie Claude Code ihn einsetzt, in einer echten Shell."""
        befehl = self.aufruf().replace("<plugin>", shlex.quote(ROOT)).replace("$ARGUMENTS", argumente)
        proc = subprocess.run(["bash", "-c", befehl], cwd=cwd, capture_output=True, text=True,
                              timeout=60)
        return proc.returncode, proc.stdout, proc.stderr

    def test_aufruf_aus_dem_skilltext_waehlt_richtig(self):
        with tempfile.TemporaryDirectory() as tmp:
            for argumente, erwartet_ids in (("", [i for i, _, _ in fragen()]),
                                            ("--gestaltung", [f"G{n}" for n in range(1, 13)]),
                                            ("--umsetzung --gestaltung", [i for i, b, _ in fragen()
                                                                  if b in ("Gestaltung", "Umsetzung")])):
                with self.subTest(argumente=argumente):
                    code, out, err = self.shell(argumente, tmp)
                    self.assertEqual((code, err), (0, ""))
                    self.assertEqual([z.split("\t")[0] for z in out.splitlines()], erwartet_ids)
            self.assertEqual(os.listdir(tmp), [])

    def test_aufruf_aus_dem_skilltext_je_schalter(self):
        # Entscheidung 0003: die vier Schalter wählen je ihren Block, ein früherer Name endet mit
        # Exit 2 — zur Laufzeit zusammengesetzt, damit der Baum ihn nicht wörtlich nennt.
        with tempfile.TemporaryDirectory() as tmp:
            for schalter, block, buchstabe, zahl in (("--konstellation", "K", "K", 5),
                                                      ("--warum", "Warum", "W", 10),
                                                      ("--gestaltung", "Gestaltung", "G", 12),
                                                      ("--umsetzung", "Umsetzung", "U", 14)):
                with self.subTest(schalter=schalter):
                    code, out, err = self.shell(schalter, tmp)
                    self.assertEqual((code, err), (0, ""))
                    zeilen = [z.split("\t") for z in out.splitlines()]
                    self.assertEqual([z[0] for z in zeilen],
                                     [f"{buchstabe}{n}" for n in range(1, zahl + 1)])
                    self.assertEqual({z[1] for z in zeilen}, {block})
            for schalter in ("--" + name for name in ("a" + "ct", "de" + "sign", "al" + "ign")):
                with self.subTest(schalter=schalter):
                    code, out, err = self.shell(schalter, tmp)
                    self.assertEqual((code, out), (2, ""))
                    self.assertIn(f"unbekanntes Argument: {schalter}", err)
            self.assertEqual(os.listdir(tmp), [])

    def test_aufruf_aus_dem_skilltext_wertet_nichts_aus(self):
        # Backticks, Umleitung, `;`, `|`, `&&`, `$(…)`, `${…}`, Anführungszeichen: nie Exit 0 mit einer
        # falschen Auswahl, nie eine Datei im Projektordner, nie ein anderer Befehl.
        for argumente in KEINE_AUSWAHL:
            with self.subTest(argumente=argumente), tempfile.TemporaryDirectory() as tmp:
                code, out, err = self.shell(argumente, tmp)
                self.assertEqual((code, out), (2, ""), err)
                self.assertTrue(err.startswith("leitfragen.py: unbekanntes Argument: "), err)
                self.assertEqual(os.listdir(tmp), [])

    def test_vier_schalter_wie_im_skript(self):
        teil = abschnitt(self.text, "1. Die Fragen dieses Laufs")
        for schalter, block in SWITCHES.items():
            self.assertIn(f"\n- `{schalter}` — {block}\n", teil, schalter)
        self.assertEqual(len(re.findall(r"^- `--", teil, re.M)), len(SWITCHES))
        self.assertIn("Welche Fragen ein Schalter wählt, entscheidet das Skript, nicht du.",
                      " ".join(teil.split()))

    def test_vier_ergebnisse(self):
        teil = abschnitt(self.text, "3. Je Leitfrage ein Ergebnis")
        self.assertIn("Je Frage gilt genau eines dieser vier Ergebnisse:", " ".join(teil.split()))
        self.assertEqual(re.findall(r"^- `([^`]+)` — ", teil, re.M), list(ERGEBNISSE))
        self.assertIn("**Ergebnis** ist genau eines von `beantwortet`, `teilweise`, "
                      "`nicht beantwortet` und `nicht aus dem Code beantwortbar`.",
                      self.flach("5. Antwort"))

    def test_nicht_aus_dem_code_mit_beispielen_aus_dem_katalog(self):
        teil = self.flach("3. Je Leitfrage ein Ergebnis")
        self.assertIn("— etwa K1, K5, W1, W5 oder G1.", teil)
        ids = {frage_id for frage_id, _, _ in fragen()}
        self.assertTrue(set(BEISPIELE_MENSCHEN) <= ids)
        self.assertIn("Richtet sich jeder Teil der Frage an Menschen, ist das Ergebnis "
                      "`nicht aus dem Code beantwortbar`", teil)

    def test_tabellenspalten_und_zaehlzeile(self):
        antwort = abschnitt(self.text, "5. Antwort")
        self.assertIn("\n" + SPALTEN + "\n", antwort)
        self.assertIn("\n" + ZAEHLZEILE + "\n", antwort)
        self.assertLess(antwort.index(SPALTEN), antwort.index(ZAEHLZEILE))
        flach = " ".join(antwort.split())
        self.assertIn("Zuerst die Zeilen von `bestand.py` auf stderr, wörtlich.", flach)
        self.assertIn("eine Zeile je Frage aus Abschnitt 1, in derselben Reihenfolge", flach)
        self.assertIn("Die vier Zahlen ergeben zusammen die Zahl der Fragen.", flach)

    def test_auswahlfragen_mit_beiden_optionen(self):
        regel = self.flach("Auswahlfragen")
        for option in OPTIONEN:
            self.assertIn(option, regel)
        self.assertIn("(`AskUserQuestion`)", regel)
        self.assertIn("Hast du es nicht, stellst du dieselbe Frage als nummerierte Liste im Text",
                      regel)
        self.assertIn("frei antworten (Freitext)", regel)
        self.assertLess(self.text.index("\n## Auswahlfragen\n"), self.text.index("\n## 1. "))
        danach = self.flach("6. Danach")
        self.assertIn("Die Optionen sind „Lücken mit create füllen“ und „fertig“.", danach)
        self.assertIn("Du nennst den Aufruf `/specwright:create` und dass der Mensch dort vor "
                      "Block K „bestehendes System“ wählt.", danach)
        self.assertIn("Den Skill startest du nicht selbst.", danach)

    def test_bestand_py_als_einzige_lesequelle(self):
        flach = self.flach("2. Lesen")
        self.assertIn("`bestand.py` ist deine einzige Lesequelle für das System: Du öffnest nur "
                      "Dateien aus dieser Liste", flach)
        self.assertIn("Jede andere Datei im Projektordner bleibt zu", flach)
        self.assertIn("Bittet der Mensch, eine ausgelassene Datei doch zu lesen, liest du sie "
                      "trotzdem nicht", flach)
        self.assertIn("keinen Wert in die Antwort, der wie ein Schlüssel, ein Token oder ein "
                      "Passwort aussieht", flach)
        # Kein zweiter Weg ins System: der Aufruf steht genau einmal da.
        self.assertEqual(self.text.count("scripts/bestand.py ."), 1)

    def test_keine_umleitung_in_eine_datei(self):
        flach = " ".join(self.text.split())
        self.assertIn("Das gilt auch außerhalb des Projektordners: Was ein Skript ausgibt, leitest du "
                      "nicht in eine Datei um, auch nicht vorübergehend.", flach)
        teil = self.flach("1. Die Fragen dieses Laufs")
        self.assertIn("stdout und stderr unterscheidest du am Zeilenanfang", teil)
        self.assertIn("Eine Meldung auf stderr beginnt mit `leitfragen.py:` oder `Aufruf:`.", teil)
        self.assertIn("Dafür brauchst du weder eine Datei noch einen zweiten Aufruf.", teil)
        self.assertIn("Die Zeilen auf stderr beginnen mit `bestand.py: ausgelassen:`",
                      self.flach("2. Lesen"))

    def test_zeilenanfang_wie_in_den_skripten(self):
        # Was der Skilltext über den Zeilenanfang sagt, stimmt für die Skripte selbst.
        for args, eingabe in ((("--unbekannt",), None), (("-",), "--gestaltung > x\n")):
            code, out, err = run(LEITFRAGEN, *args, stdin=eingabe)
            self.assertEqual((code, out), (2, ""))
            self.assertTrue(all(z.startswith(("leitfragen.py:", "Aufruf:"))
                                for z in err.splitlines()), err)
        code, out, err = run(LEITFRAGEN)
        self.assertEqual((code, err), (0, ""))
        for zeile in out.splitlines():
            self.assertRegex(zeile, r"^[KWGU]\d+\t(K|Warum|Gestaltung|Umsetzung)\t\S")
        with tempfile.TemporaryDirectory() as tmp:
            code, out, err = run(BESTAND, tmp)
            self.assertEqual((code, out), (0, ""))
            self.assertTrue(err.splitlines())
            self.assertTrue(all(z.startswith("bestand.py: ausgelassen:") for z in err.splitlines()), err)

    def test_fundstellen_ueber_belege_vor_der_tabelle(self):
        flach = self.flach("4. Fundstellen zeigt das Skript")
        self.assertIn("Zeilen zählst du nicht selbst.", flach)
        self.assertIn("Erst nach Exit 0 kommt die Tabelle in die Antwort.", flach)
        for code in ("**Exit 0:**", "**Exit 1:**", "**Exit 2:**"):
            self.assertIn(code, flach)
        self.assertLess(self.text.index("\n## 4. Fundstellen zeigt das Skript\n"),
                        self.text.index("\n## 5. Antwort\n"))

    def test_keine_gates(self):
        self.assertNotIn("gates.py", self.text)
        self.assertIn("Gates laufen hier nicht; dafür ist `check` da.", " ".join(self.text.split()))

    def test_keine_schreibanweisung(self):
        # Dieselbe Regel wie für `check` (tests/skilltext.py), auch für `ausgabe`: der Skill
        # schreibt keine Datei, auch keine Ausgabe.
        self.assertEqual(schreibanweisungen(self.text), [])
        self.assertEqual(schreibanweisungen(self.text, DOCUMENTS + ("ausgabe",)), [])
        self.assertIn("Du legst keine Datei an und veränderst keine, auch keine für die Antwort.",
                      " ".join(self.text.split()))

    def test_keine_bewertung(self):
        self.assertEqual(BEWERTUNG.findall(self.text), [])

    def test_kein_wort_aus_dem_alten_abgleich(self):
        for wort in ALTER_ABGLEICH:
            self.assertNotIn(wort.casefold(), self.folded, wort)

    def test_keine_leitfrage_abgeschrieben(self):
        katalog_fragen = fragen()
        self.assertEqual(len(katalog_fragen), 41)
        for nr, zeile in enumerate(self.text.split("\n"), 1):
            for frage_id, _, frage in katalog_fragen:
                self.assertNotIn(frage, zeile, f"Zeile {nr}: {frage_id}")
        self.assertEqual(abgeschrieben(self.text, katalog_fragen), [])

    def test_keine_markierungen(self):
        # Die Markierungen stehen nur in `create`, Abschnitt 7 (0011, Punkt 1).
        for marke in ("[gemessen]", "[annahme]", "[offen]"):
            self.assertNotIn(marke, self.folded)

    def test_keine_verlaufsspur(self):
        for phrase in gates.load_spuren(gates.DEFAULT_SPUREN):
            self.assertNotIn(phrase, self.folded)

    def test_kein_interner_begriff(self):
        for term in gates.load_spuren(BEGRIFFE):
            self.assertNotIn(term, self.folded)


class AbschreibRegelTest(unittest.TestCase):
    """Die Regel selbst: sie trifft eine abgeschriebene Leitfrage und lässt anderes durch."""

    FRAGEN = [("G7", "Gestaltung", "Was tut das Beispiel, wenn ein Schritt ausfällt?"),
              ("U1", "Umsetzung", "Welche Teile kommen fertig von außen? Welches Beispielmodell?")]

    def test_trifft(self):
        for text, erwartet_id in (
                ("Frage: Was tut das Beispiel, wenn ein Schritt ausfällt?", "G7"),
                ("Was tut das Beispiel,\n  wenn ein Schritt ausfällt?", "G7"),
                ("Was tut das **Beispiel**, wenn ein Schritt *ausfällt*?", "G7"),
                ("Erst: Welche Teile kommen fertig von außen? Dann weiter.", "U1")):
            self.assertIn(erwartet_id, [i for i, _ in abgeschrieben(text, self.FRAGEN)], text)

    def test_laesst_durch(self):
        for text in ("Die Fragen gibt `leitfragen.py` aus, etwa G7 und U1.",
                     "Was tut das System? Das sagt die Fundstelle.",
                     "Welches Beispielmodell?"):
            self.assertEqual(abgeschrieben(text, self.FRAGEN), [], text)


class BewertungsRegelTest(unittest.TestCase):
    """Die Regel selbst: sie trifft jedes Wort einer Bewertung und lässt Ähnliches durch."""

    def test_trifft(self):
        for satz in ("Am Ende steht eine Note.", "Gib Noten je Baustein.", "NOTE: gut",
                     "Nenne den Erfüllungsgrad.", "Das Vorhaben ist konform.",
                     "Nicht DSGVO-konform.", "Die Konformität fehlt.", "zu 80 Prozent belegt",
                     "Prozentsatz der Funde", "ein Score je Baustein", "Scoring"):
            self.assertTrue(BEWERTUNG.search(satz), satz)

    def test_laesst_durch(self):
        for satz in ("Lies die Notiz.", "Hinweis zum Fund", "notiert", "Notfall", "eine Fußnote",
                     "Notebook", "Befunde mit Belegen", "Formular"):
            self.assertIsNone(BEWERTUNG.search(satz), satz)


class EntscheidungTest(unittest.TestCase):
    def test_entscheidung_0013_ist_verlinkt(self):
        self.assertTrue(os.path.isfile(os.path.join(DECISIONS, ENTSCHEIDUNG)))
        for name in ("README.md", "AGENTS.md", os.path.join("documents", "konzept.md"),
                     os.path.join("skills", "review", "SKILL.md"),
                     os.path.join("documents", "decisions", "0011-gespraech-und-befehle.md")):
            self.assertIn(ENTSCHEIDUNG, lesen(os.path.join(ROOT, name)), name)

    def test_0013_nennt_ergebnisse_schalter_und_quelle(self):
        text = lesen(os.path.join(DECISIONS, ENTSCHEIDUNG))
        for wort in ERGEBNISSE + tuple(SWITCHES) + ("`scripts/leitfragen.py`",):
            self.assertIn(f"`{wort}`" if not wort.startswith("`") else wort, text, wort)
        for kopf in ("## Entscheidung", "## Alternativen", "## Folgen"):
            self.assertIn(f"\n{kopf}\n", text, kopf)


if __name__ == "__main__":
    unittest.main()
