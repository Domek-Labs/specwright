"""Selbsttests für den Skill `export`: `vorschlag.py` und `zusammenstellen.py` so, wie der Skill sie
am Beispielvorhaben aufruft, und der Skilltext `skills/export/SKILL.md`.

Vertrag: documents/decisions/0009-zusammenstellen.md, 0011-gespraech-und-befehle.md,
0010-hooks-und-intern.md, — für den Einseiter —
0014-einseiter.md und — für die Einordnung zum EU AI Act sowie `vollstaendig` —
0015-einordnung-ai-act.md, — für die Lösungsskizze mit Schätzung (`schaetzung.yaml`) —
0019-schaetzmodus.md; der Skill nutzt beide Skripte unverändert. Alle Inhalte
sind erfunden und als Beispiel gedacht.
"""
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCRIPTS = os.path.join(ROOT, "scripts")
sys.path.insert(0, SCRIPTS)

import gates  # noqa: E402

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from skilltext import SchreibregelTest, abschnitt, schreibanweisungen  # noqa: E402,F401

VORSCHLAG = os.path.join(SCRIPTS, "vorschlag.py")
ZUSAMMENSTELLEN = os.path.join(SCRIPTS, "zusammenstellen.py")
SKILL = os.path.join(ROOT, "skills", "export", "SKILL.md")
BEGRIFFE = os.path.join(ROOT, "vorlage", "intern-begriffe.txt")
BEISPIEL = os.path.join(ROOT, "tests", "beispiel")
DATUM = "2026-11-17"
HINWEIS = "endkunde nur, wenn der Generalunternehmer es weitergeben will"
FALSCH = "21-aufwand-kalkulation"


def run(script, *args, cwd=None, env=None):
    proc = subprocess.run([sys.executable, script, *args], capture_output=True, text=True, cwd=cwd,
                          env=env)
    return proc.returncode, proc.stdout, proc.stderr


# zusammenstellen.py ohne Browser im PATH (0017): Markdown und HTML, kein PDF, ein Hinweis auf stderr.
OHNE_BROWSER = dict(os.environ, PATH=os.devnull)
PDF_HINWEIS = ("zusammenstellen.py: pdf: entfällt — kein Browser im PATH (chromium, "
               "chromium-browser, google-chrome); das HTML ist geschrieben\n")


def geschrieben(ausgabe, name):
    """stdout von zusammenstellen.py nach Exit 0: Pfad des Markdowns, dann des HTMLs (0017)."""
    return "".join(os.path.join(ausgabe, f"{name}-{DATUM}{e}") + "\n" for e in (".md", ".html"))


def snapshot(top):
    """{relativer pfad: inhalt} aller Dateien unter `top` (None für Verzeichnisse)."""
    result = {}
    for root, dirs, names in os.walk(top):
        for name in dirs:
            result[os.path.relpath(os.path.join(root, name), top)] = None
        for name in names:
            path = os.path.join(root, name)
            with open(path, "rb") as fh:
                result[os.path.relpath(path, top)] = fh.read()
    return result


class KopieTestCase(unittest.TestCase):
    """Jeder Test arbeitet an einer frischen Kopie von tests/beispiel/ — wie der Probedurchlauf."""

    def setUp(self):
        self.tmp = tempfile.mkdtemp(prefix="export-test-")
        self.addCleanup(shutil.rmtree, self.tmp)
        self.project = os.path.join(self.tmp, "vorhaben")
        shutil.copytree(BEISPIEL, self.project)
        self.docs = os.path.join(self.project, "documents")
        self.ausgabe = os.path.join(self.project, "ausgabe")

    def vorschlag(self):
        # Aufruf wie im Skill: im Projektordner, Argument `documents`.
        return run(VORSCHLAG, "documents", cwd=self.project)

    def zusammenstellen(self, name):
        # Aufruf wie im Skill, nur mit festem Datum: ohne --ausgabe, Ziel also <projekt>/ausgabe/.
        return run(ZUSAMMENSTELLEN, f"documents/zusammenstellungen/{name}.yaml", "--datum", DATUM,
                   cwd=self.project, env=OHNE_BROWSER)


# --- vorschlag.py --------------------------------------------------------------------------------

class VorschlagTest(KopieTestCase):
    def test_beispiel_subunternehmer(self):
        self.assertEqual(self.vorschlag(), (0, "auftraggeber\nintern\n", HINWEIS + "\n"))

    def test_kopie_direkt(self):
        with open(os.path.join(self.docs, "vorhaben.yaml"), "w", encoding="utf-8") as fh:
            fh.write("# Beispiel, erfunden\nkonstellation: direkt\n")
        self.assertEqual(self.vorschlag(), (0, "endkunde\nintern\n", ""))

    def test_regel_des_skills_trennt_hinweis_von_vorschlag(self):
        # Die Regel aus SKILL.md, Abschnitt 1: ein Vorschlag ist eine stdout-Zeile ohne Leerzeichen
        # mit passender *.yaml. Auch wenn stderr in der Ausgabe vor stdout steht, fällt der Hinweis
        # heraus.
        proc = subprocess.run([sys.executable, VORSCHLAG, "documents"], cwd=self.project,
                              stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
        zeilen = proc.stdout.splitlines()
        self.assertIn(HINWEIS, zeilen)
        namen = [z for z in zeilen if z and " " not in z and os.path.isfile(
            os.path.join(self.docs, "zusammenstellungen", z + ".yaml"))]
        self.assertEqual(namen, ["auftraggeber", "intern"])

    def test_ohne_vorhaben_exit_2(self):
        os.remove(os.path.join(self.docs, "vorhaben.yaml"))
        code, out, err = self.vorschlag()
        self.assertEqual((code, out), (2, ""))
        self.assertIn("vorhaben.yaml fehlt", err)


# --- zusammenstellen.py --------------------------------------------------------------------------

class ZusammenstellenTest(KopieTestCase):
    def test_jede_vorgeschlagene_geht_durch(self):
        code, out, err = self.vorschlag()
        self.assertEqual(code, 0, err)
        namen = out.split()
        self.assertEqual(namen, ["auftraggeber", "intern"])
        before = snapshot(self.docs)
        for name in namen:
            code, out, err = self.zusammenstellen(name)
            self.assertEqual(code, 0, out + err)
            ziel = os.path.join(self.ausgabe, f"{name}-{DATUM}.md")
            self.assertEqual(out, geschrieben(self.ausgabe, name))
            self.assertTrue(os.path.isfile(ziel))
        self.assertEqual(sorted(os.listdir(self.ausgabe)),
                         [f"auftraggeber-{DATUM}.html", f"auftraggeber-{DATUM}.md",
                          f"intern-{DATUM}.html", f"intern-{DATUM}.md"])
        self.assertEqual(snapshot(self.docs), before)

    def test_endkunde_geht_durch(self):
        # Die dritte Standardsicht — vorgeschlagen bei `direkt`, wählbar bei `subunternehmer`.
        code, out, err = self.zusammenstellen("endkunde")
        self.assertEqual(code, 0, out + err)
        self.assertEqual(out, geschrieben(self.ausgabe, "endkunde"))

    def test_falsche_zusammenstellung_blockiert_ohne_datei(self):
        with open(os.path.join(self.docs, "zusammenstellungen", "endkunde.yaml"),
                  encoding="utf-8") as fh:
            text = fh.read()
        self.assertIn(", 30-einordnung-kurz]", text)
        falsch = text.replace(", 30-einordnung-kurz]", f", 30-einordnung-kurz, {FALSCH}]")
        with open(os.path.join(self.docs, "zusammenstellungen", "endkunde-falsch.yaml"), "w",
                  encoding="utf-8") as fh:
            fh.write(falsch)
        before = snapshot(self.docs)
        code, out, err = self.zusammenstellen("endkunde-falsch")
        self.assertEqual((code, err), (1, ""), out)
        baustein = os.path.join(self.docs, "bausteine", FALSCH + ".md")
        lines = out.splitlines()
        self.assertIn(f"{baustein}:3: sicht: {FALSCH} nicht für endkunde", lines)
        self.assertTrue(any(": intern-begriffe: " in line for line in lines), out)
        self.assertTrue(all(re.match(r"^/.+:\d+: [a-z-]+: ", line) for line in lines), out)
        self.assertFalse(os.path.exists(self.ausgabe))
        self.assertEqual(snapshot(self.docs), before)

    def test_einseiter_als_uebrige_wahl_neben_auftraggeber(self):
        # Der Weg aus SKILL.md, Abschnitt 2: vorgeschlagen werden auftraggeber und intern, übrig sind
        # einseiter, endkunde und vollstaendig, alphabetisch — fünf Wahlmöglichkeiten,
        # also eine Liste im Text. Gewählt: auftraggeber
        # und der Einseiter; beide Dateien liegen danach nebeneinander, documents/ bleibt unverändert.
        code, out, err = self.vorschlag()
        self.assertEqual(code, 0, err)
        vorgeschlagen = out.split()
        uebrig = sorted(n[:-len(".yaml")] for n in os.listdir(os.path.join(self.docs, "zusammenstellungen"))
                        if n.endswith(".yaml") and n[:-len(".yaml")] not in vorgeschlagen)
        self.assertEqual(vorgeschlagen + uebrig,
                         ["auftraggeber", "intern", "einseiter", "endkunde", "vollstaendig"])
        before = snapshot(self.docs)
        for name in ("auftraggeber", "einseiter"):
            code, out, err = self.zusammenstellen(name)
            self.assertEqual((code, err), (0, PDF_HINWEIS), out)
            self.assertEqual(out, geschrieben(self.ausgabe, name))
        self.assertEqual(sorted(os.listdir(self.ausgabe)),
                         [f"auftraggeber-{DATUM}.html", f"auftraggeber-{DATUM}.md",
                          f"einseiter-{DATUM}.html", f"einseiter-{DATUM}.md"])
        with open(os.path.join(self.ausgabe, f"einseiter-{DATUM}.md"), encoding="utf-8") as fh:
            zeilen = fh.read().split("\n")
        # Zwischen Titel und erstem Feld steht die Lesehilfe (0016), wenn Markierungen vorkommen.
        self.assertEqual(zeilen[0], "# Vorhaben auf einer Seite")
        self.assertEqual(next(z for z in zeilen if z.startswith("## ")), "## Zweck und Grenzen")
        self.assertEqual(snapshot(self.docs), before)

    # Einordnung zum EU AI Act, alles Vorhandene (0015).

    def fassung(self, name):
        """Die Zeilen der Ausgabe von `name`, nach Exit 0 ohne Warnung (nur der PDF-Hinweis)."""
        code, out, err = self.zusammenstellen(name)
        self.assertEqual((code, err), (0, PDF_HINWEIS), out)
        with open(out.splitlines()[0], encoding="utf-8") as fh:
            return fh.read().split("\n")

    def test_einordnung_in_auftraggeber_endkunde_und_einseiter(self):
        voll, kurz = "# Einordnung nach KI-Verordnung", "# Einordnung nach KI-Verordnung, Kurzfassung"
        tabelle = "| Schritt | Antwort | Begründung | Fundstelle |"
        auftraggeber = self.fassung("auftraggeber")
        for zeile in (voll, kurz, tabelle):
            self.assertIn(zeile, auftraggeber)
        endkunde = self.fassung("endkunde")
        self.assertIn(kurz, endkunde)
        self.assertNotIn(voll, endkunde)
        self.assertNotIn(tabelle, endkunde)
        einseiter = self.fassung("einseiter")
        feld = einseiter.index("## Einordnung EU AI Act")
        self.assertEqual(einseiter[feld + 1:feld + 3], ["", "Vorläufige Klasse: fachlich prüfen lassen"])

    def test_falsche_klasse_erreicht_weder_endkunde_noch_einseiter(self):
        # Critic-Befund B1: Die Tabelle in 29 sagt Hochrisiko, 29 und 30 schreiben beide „minimales
        # Risiko“. endkunde und Einseiter führen nur 30 — sie halten trotzdem an, ebenso das Gate auf 30.
        bausteine = os.path.join(self.docs, "bausteine")
        pfad29 = os.path.join(bausteine, "29-einordnung-ai-act.md")
        pfad30 = os.path.join(bausteine, "30-einordnung-kurz.md")
        with open(pfad29, encoding="utf-8") as fh:
            text29 = fh.read()
        with open(pfad30, encoding="utf-8") as fh:
            text30 = fh.read()
        falsch = {"| hochrisiko | nein |": "| hochrisiko | ja: beschaeftigung |",
                  "| transparenz | offen |": "| transparenz | nein |",
                  "Vorläufige Klasse: fachlich prüfen lassen": "Vorläufige Klasse: minimales Risiko"}
        for alt, neu in falsch.items():
            self.assertEqual(text29.count(alt), 1, alt)
            text29 = text29.replace(alt, neu)
        with open(pfad29, "w", encoding="utf-8") as fh:
            fh.write(text29)
        with open(pfad30, "w", encoding="utf-8") as fh:
            fh.write(text30.replace("Vorläufige Klasse: fachlich prüfen lassen", "Vorläufige Klasse: minimales Risiko"))
        befund = (f"{pfad30}:19: einordnung: Vorläufige Klasse passt nicht zur Tabelle in 29-einordnung-ai-act "
                  "(einordnung.py: Hochrisiko (Anhang III, beschaeftigung)): Vorläufige Klasse: minimales Risiko")
        before = snapshot(self.docs)
        for name in ("endkunde", "einseiter"):
            with self.subTest(name=name):
                code, out, err = self.zusammenstellen(name)
                self.assertEqual((code, err), (1, ""), out)
                self.assertIn(befund, out.splitlines())
                self.assertFalse(os.path.exists(self.ausgabe))
        code, out, err = run(os.path.join(SCRIPTS, "gates.py"), "einordnung", pfad30)
        self.assertEqual((code, err), (1, ""), out)
        self.assertIn(befund, out.splitlines())
        self.assertEqual(snapshot(self.docs), before)

    def test_vollstaendig_nimmt_alles_ausser_vorlage(self):
        bausteine = os.path.join(self.docs, "bausteine")
        namen = sorted(n for n in os.listdir(bausteine) if n.endswith(".md"))
        self.assertEqual(len(namen), 30)

        def ueberschrift(name):
            with open(os.path.join(bausteine, name), encoding="utf-8") as fh:
                return next(z for z in fh.read().split("\n") if z.startswith("# "))

        alle = [ueberschrift(name) for name in namen]
        self.assertEqual([z for z in self.fassung("vollstaendig") if z.startswith("# ")],
                         ["# Vollständige Fassung"] + alle)
        os.remove(os.path.join(self.ausgabe, f"vollstaendig-{DATUM}.md"))
        # Ein Baustein bekommt wieder `stand: vorlage`: Er fällt heraus, die übrigen 29 bleiben.
        pfad = os.path.join(bausteine, "05-ablauf.md")
        with open(pfad, encoding="utf-8") as fh:
            text = fh.read()
        self.assertEqual(text.count("\nstand: 2026-11-17\n"), 1)
        with open(pfad, "w", encoding="utf-8") as fh:
            fh.write(text.replace("\nstand: 2026-11-17\n", "\nstand: vorlage\n"))
        ohne = [z for z in self.fassung("vollstaendig") if z.startswith("# ")]
        self.assertEqual(len(ohne), 1 + len(namen) - 1)
        self.assertEqual(ohne, ["# Vollständige Fassung"] + [z for z in alle if z != ueberschrift("05-ablauf.md")])

    def test_vollstaendig_mit_felder_oder_liste_exit_2(self):
        pfad = os.path.join(self.docs, "zusammenstellungen", "vollstaendig.yaml")
        with open(pfad, encoding="utf-8") as fh:
            text = fh.read()
        for fall, falsch, meldung in (
                ("felder", text + "felder: [Beispiel]\nfeld_a: [01-zweck]\n",
                 "`felder` und `feld_…` gibt es nur mit `format: einseiter`"),
                ("liste", text.replace("bausteine: []", "bausteine: [01-zweck]"),
                 "mit `format: vollstaendig` bleibt `bausteine` leer")):
            with self.subTest(fall=fall):
                self.assertNotEqual(falsch, text)
                with open(pfad, "w", encoding="utf-8") as fh:
                    fh.write(falsch)
                code, out, err = self.zusammenstellen("vollstaendig")
                self.assertEqual((code, out), (2, ""), err)
                self.assertIn(meldung, err)
                self.assertFalse(os.path.exists(self.ausgabe))

    def test_fehlende_zusammenstellung_exit_2(self):
        code, out, err = self.zusammenstellen("gibt-es-nicht")
        self.assertEqual((code, out), (2, ""))
        self.assertIn("Zusammenstellung fehlt", err)
        self.assertFalse(os.path.exists(self.ausgabe))


# --- Lösungsskizze mit Schätzung (0019) ----------------------------------------------------------

class SchaetzungTest(unittest.TestCase):
    """`schaetzung.yaml` aus dem erfundenen Beispiel unter tests/beispiel-schaetzung/, nachdem
    `create --estimate` die Schätz-Bausteine geschrieben hat — aufgerufen wie im Skill `export`."""

    def setUp(self):
        from test_schaetzung import durchgehen, projekt_aus_beispiel
        self.tmp = tempfile.mkdtemp(prefix="export-schaetzung-")
        self.addCleanup(shutil.rmtree, self.tmp)
        self.project = projekt_aus_beispiel(self.tmp)
        durchgehen(self.project)
        self.docs = os.path.join(self.project, "documents")
        self.ausgabe = os.path.join(self.project, "ausgabe")

    def zusammenstellen(self, name):
        return run(ZUSAMMENSTELLEN, f"documents/zusammenstellungen/{name}.yaml", "--datum", DATUM,
                   cwd=self.project, env=OHNE_BROWSER)

    def test_schaetzung_steht_zur_wahl(self):
        # Der Weg aus SKILL.md, Abschnitt 2: vorgeschlagen werden endkunde und intern (direkt),
        # schaetzung steht unter den übrigen.
        code, out, err = run(VORSCHLAG, "documents", cwd=self.project)
        self.assertEqual((code, out, err), (0, "endkunde\nintern\n", ""))
        uebrig = sorted(n[:-len(".yaml")] for n in os.listdir(os.path.join(self.docs,
                                                                            "zusammenstellungen"))
                        if n[:-len(".yaml")] not in out.split())
        self.assertIn("schaetzung", uebrig)

    def test_markdown_ohne_sicht_oder_leckbefund(self):
        before = snapshot(self.docs)
        code, out, err = self.zusammenstellen("schaetzung")
        # Exit 0, auf stderr nur der PDF-Hinweis: kein Sicht-, Leck- oder Gate-Befund.
        self.assertEqual((code, err), (0, PDF_HINWEIS), out)
        self.assertEqual(out, geschrieben(self.ausgabe, "schaetzung"))
        with open(os.path.join(self.ausgabe, f"schaetzung-{DATUM}.md"), encoding="utf-8") as fh:
            text = fh.read()
        self.assertIn("| Pos. | Inhalt | Annahme | Ansatz PT | Spanne PT |", text)
        self.assertNotIn("<!--", text)
        self.assertEqual(snapshot(self.docs), before)

    def test_dieselben_bausteine_fuer_den_endkunden_blockieren(self):
        # Gegenprobe: Mit der Sicht endkunde hält die Sichtprüfung an — 17 und 21 sind nicht für
        # ihn; deshalb ist schaetzung.yaml intern.
        pfad = os.path.join(self.docs, "zusammenstellungen", "schaetzung.yaml")
        with open(pfad, encoding="utf-8") as fh:
            text = fh.read()
        with open(os.path.join(self.docs, "zusammenstellungen", "schaetzung-endkunde.yaml"), "w",
                  encoding="utf-8") as fh:
            fh.write(text.replace("sicht: intern", "sicht: endkunde"))
        code, out, err = self.zusammenstellen("schaetzung-endkunde")
        self.assertEqual((code, err), (1, ""), out)
        baustein = os.path.join(self.docs, "bausteine", FALSCH + ".md")
        self.assertIn(f"{baustein}:3: sicht: {FALSCH} nicht für endkunde", out.splitlines())
        self.assertFalse(os.path.exists(self.ausgabe))


# --- Skilltext -----------------------------------------------------------------------------------

# Die Schreibregel und ihr Test `SchreibregelTest` stehen in tests/skilltext.py;
# importiert, damit `SchreibregelTest` hier genau einmal läuft.


class SkillTextTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        with open(SKILL, encoding="utf-8") as fh:
            cls.text = fh.read()
        cls.folded = cls.text.casefold()

    def test_kopf(self):
        kopf = self.text.split("\n---\n", 1)[0]
        self.assertTrue(kopf.startswith("---\n"))
        self.assertIn("\nname: export\n", kopf + "\n")
        self.assertRegex(kopf, r"\ndescription: \S")

    def test_nennt_die_aufrufe(self):
        self.assertIn("python3 <plugin>/scripts/vorschlag.py documents\n", self.text)
        self.assertIn("python3 <plugin>/scripts/zusammenstellen.py "
                      "documents/zusammenstellungen/<name>.yaml\n", self.text)

    def test_beschreibt_die_exit_codes(self):
        vorschlag = abschnitt(self.text, "1. Vorschlag ermitteln")
        self.assertIn("scripts/vorschlag.py", vorschlag)
        for code in ("**Exit 0:**", "**Exit 2:**"):
            self.assertIn(code, vorschlag)
        self.assertIn("`create`", vorschlag.split("**Exit 2:**", 1)[1])
        zusammen = abschnitt(self.text, "3. Zusammenstellen")
        self.assertIn("scripts/zusammenstellen.py", zusammen)
        for code in ("**Exit 0:**", "**Exit 1:**", "**Exit 2:**"):
            self.assertIn(code, zusammen)
        exit1 = zusammen.split("**Exit 1:**", 1)[1].split("**Exit 2:**", 1)[0]
        self.assertIn("**unverändert**", exit1)
        self.assertIn("nicht erneut auf", exit1)

    def test_bietet_alle_zusammenstellungen_an(self):
        wahl = abschnitt(self.text, "2. Für wen?")
        self.assertIn("`documents/zusammenstellungen/`", wahl)
        self.assertIn("*.yaml", wahl)
        flach = " ".join(wahl.split())
        self.assertIn("alphabetisch und ohne die schon vorgeschlagenen", flach)
        self.assertIn("stderr", wahl)
        self.assertIn("wörtlich", wahl)

    def test_nennt_den_einseiter(self):
        wahl = " ".join(abschnitt(self.text, "2. Für wen?").split())
        self.assertIn("**Einseiter:**", wahl)
        self.assertIn("`einseiter`", wahl)
        self.assertIn("`vorschlag.py` schlägt ihn nie vor", wahl)
        self.assertIn("Was auf die Seite kommt, wählt das Skript nach fester Regel, nicht du.", wahl)
        self.assertIn("`documents/decisions/0014-einseiter.md`", self.text)

    def test_trennt_vorschlag_und_hinweis(self):
        vorschlag = abschnitt(self.text, "1. Vorschlag ermitteln")
        exit0 = vorschlag.split("**Exit 0:**", 1)[1].split("**Exit 2:**", 1)[0]
        for satz in ("Lies stdout und stderr getrennt.",
                     "Ein Vorschlag ist eine Zeile auf stdout ohne Leerzeichen, zu der es "
                     "`documents/zusammenstellungen/<name>.yaml` gibt",
                     "nie ein Vorschlag"):
            self.assertIn(satz, " ".join(exit0.split()))

    def test_warnungen_von_stderr_werden_wiedergegeben(self):
        # 0010: Bei `intern` stehen Gate-Befunde als Warnung auf stderr, auch bei Exit 0.
        zusammen = abschnitt(self.text, "3. Zusammenstellen")
        exit0 = " ".join(zusammen.split("**Exit 0:**", 1)[1].split("**Exit 1:**", 1)[0].split())
        self.assertIn("Steht außerdem etwas auf stderr", exit0)
        self.assertIn("Gib jede dieser Zeilen **unverändert** wieder, genau wie sie auf stderr steht",
                      exit0)
        exit1 = " ".join(zusammen.split("**Exit 1:**", 1)[1].split("**Exit 2:**", 1)[0].split())
        self.assertIn("gib sie ebenso unverändert wieder", exit1)

    def test_exit_1_ohne_befundzeile_wie_exit_2(self):
        zusammen = abschnitt(self.text, "3. Zusammenstellen")
        exit1 = " ".join(zusammen.split("**Exit 1:**", 1)[1].split("**Exit 2:**", 1)[0].split())
        self.assertIn("Steht bei Exit 1 keine Befundzeile auf stdout", exit1)
        self.assertIn("behandle es wie Exit 2.", exit1)

    def test_hinweis_nicht_im_text(self):
        # Der Hinweis kommt von vorschlag.py; eine Abschrift im Skill liefe ihm davon.
        self.assertNotIn(HINWEIS.casefold(), self.folded)

    def test_keine_verlaufsspur(self):
        for phrase in gates.load_spuren(gates.DEFAULT_SPUREN):
            self.assertNotIn(phrase, self.folded)

    def test_kein_interner_begriff(self):
        for term in gates.load_spuren(BEGRIFFE):
            self.assertNotIn(term, self.folded)

    def test_keine_markierungen(self):
        for marke in ("[gemessen]", "[annahme]", "[offen]"):
            self.assertNotIn(marke, self.folded)

    def test_keine_schreibanweisung_unter_documents(self):
        self.assertEqual(schreibanweisungen(self.text), [])

    # Auswahlfragen (0011).

    def test_mehrfachauswahl_in_alter_reihenfolge(self):
        wahl = abschnitt(self.text, "2. Für wen?")
        self.assertLess(wahl.index("**Zuerst**"), wahl.index("**Danach**"))
        flach = " ".join(wahl.split())
        self.assertIn("Über das Werkzeug ist es eine Mehrfachauswahl", flach)
        self.assertIn("Die Reihenfolge der Optionen ist die oben genannte.", flach)

    def test_grenze_von_vier_optionen(self):
        flach = " ".join(abschnitt(self.text, "2. Für wen?").split())
        self.assertIn("Das Werkzeug fasst höchstens vier Optionen.", flach)
        self.assertIn("Sind es mehr als vier Wahlmöglichkeiten, stellst du die Frage als "
                      "nummerierte Liste im Text, auch wenn das Werkzeug da ist", flach)

    def test_hinweis_steht_vor_der_auswahl(self):
        wahl = abschnitt(self.text, "2. Für wen?")
        flach = " ".join(wahl.split())
        self.assertIn("gib es wörtlich und als Zitat wieder, bevor du die Auswahl zeigst.", flach)
        self.assertIn("Der Hinweis von `vorschlag.py` steht in beiden Fällen vor der Auswahl.", flach)
        self.assertLess(wahl.index("**Hinweis:**"), wahl.index("Mehrfachauswahl"))


if __name__ == "__main__":
    unittest.main()
