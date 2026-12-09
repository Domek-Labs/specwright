"""Selbsttests für `scripts/belege.py`: zeigt zu jedem Beleg `<!-- beleg: <pfad>:<zeile> -->` die
Zeile, auf die er zeigt, und meldet Belege, die nicht stimmen können.

Vertrag: documents/decisions/0012-bestand-und-eingangsdokumente.md, Punkte 7 und 8. Jeder Befund
läuft gegen einen echten Verstoß (Exit 1) und gegen einen sauberen Beleg (Exit 0). Alle Inhalte sind
erfunden und als Beispiel gedacht.
"""
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest import mock

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCRIPTS = os.path.join(ROOT, "scripts")
sys.path.insert(0, SCRIPTS)

import belege  # noqa: E402

BELEGE = os.path.join(SCRIPTS, "belege.py")
BEISPIEL_SYSTEM = os.path.join(ROOT, "tests", "beispiel-system")
DUMMY_ENV = "BEISPIEL_NICHT_ECHT"
# konfiguration.ini des Beispielsystems, Zeilen 5 bis 7 — der Fall, an dem eine Zeilenangabe leicht
# um eine Zeile verrutscht.
ZEILE_5 = "haupt = beispielmodell-a"
ZEILE_6 = "fallback = beispielmodell-b"
ZEILE_7 = "zeitlimit_sekunden = 20"


def run(*args, stdin=None, cwd=None):
    proc = subprocess.run([sys.executable, BELEGE, *args], capture_output=True, text=True,
                          input=stdin, cwd=cwd, timeout=60)
    return proc.returncode, proc.stdout, proc.stderr


class BelegeTestCase(unittest.TestCase):
    """Jeder Test an einer frischen Kopie von tests/beispiel-system/, dazu documents/bausteine/."""

    def setUp(self):
        self.tmp = tempfile.mkdtemp(prefix="belege-test-")
        self.addCleanup(shutil.rmtree, self.tmp)
        self.projekt = os.path.join(self.tmp, "projekt")
        shutil.copytree(BEISPIEL_SYSTEM, self.projekt,
                        ignore=shutil.ignore_patterns("__pycache__"))

    def baustein(self, rumpf, name="14-betrieb-uebergabe.md"):
        path = os.path.join(self.projekt, "documents", "bausteine", name)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", encoding="utf-8") as fh:
            fh.write("---\nbaustein: 14-betrieb-uebergabe\nsichten: [intern]\nleitfragen: [U1]\n"
                     f"stand: vorlage\n---\n\n# Beispiel, erfunden\n\n{rumpf}\n")
        return path

    def vorschlag(self, text):
        return run(self.projekt, "-", stdin=text)


class GueltigTest(BelegeTestCase):
    def test_richtiger_beleg_zeigt_die_zeile(self):
        code, out, err = self.vorschlag(
            "| Modell | Fallback |\n|---|---|\n"
            "| beispielmodell-a [gemessen] <!-- beleg: konfiguration.ini:5 --> "
            "| beispielmodell-b [gemessen] <!-- beleg: konfiguration.ini:6 --> |\n")
        self.assertEqual((code, err), (0, ""))
        self.assertEqual(out, f"konfiguration.ini:5: {ZEILE_5}\nkonfiguration.ini:6: {ZEILE_6}\n")

    def test_verrutschte_zeile_wird_sichtbar(self):
        # Um eins verschoben (Probedurchlauf des Critic): Exit 0, aber die gezeigte Zeile ist eine
        # andere — der Mensch sieht `fallback = …` neben der Aussage über das Hauptmodell.
        code, out, _ = self.vorschlag(
            "Hauptmodell beispielmodell-a [gemessen] <!-- beleg: konfiguration.ini:6 -->\n")
        self.assertEqual((code, out), (0, f"konfiguration.ini:6: {ZEILE_6}\n"))
        self.assertNotIn(ZEILE_5, out)

    def test_baustein_als_datei_und_mehrere_belege_je_zeile(self):
        path = self.baustein("Nach 20 Sekunden [gemessen] <!-- beleg: konfiguration.ini:7 --> "
                             "<!-- beleg: leser.py:35 --> übernimmt das Fallback-Modell.")
        code, out, err = run(self.projekt, path)
        self.assertEqual((code, err), (0, ""))
        self.assertEqual(out.splitlines(), [
            f"konfiguration.ini:7: {ZEILE_7}",
            "leser.py:35:         return frage_modell(abschnitt[\"haupt\"], text, zeitlimit)"])

    def test_pfad_mit_leerzeichen(self):
        with open(os.path.join(self.projekt, "notiz mit leerraum.md"), "w", encoding="utf-8") as fh:
            fh.write("# Beispiel, erfunden\nzweite Zeile\n")
        code, out, _ = self.vorschlag("Text [gemessen] <!-- beleg: notiz mit leerraum.md:2 -->\n")
        self.assertEqual((code, out), (0, "notiz mit leerraum.md:2: zweite Zeile\n"))

    def test_ohne_beleg(self):
        self.assertEqual(self.vorschlag("Ein Satz ohne Beleg [Annahme].\n"),
                         (0, "", "belege.py: kein Beleg gefunden\n"))


class BefundTest(BelegeTestCase):
    def test_zeile_gibt_es_nicht(self):
        code, out, _ = self.vorschlag("Text [gemessen] <!-- beleg: konfiguration.ini:12 -->\n")
        self.assertEqual(code, 1)
        self.assertEqual(out, "-:1: beleg: Zeile fehlt (11 Zeilen): "
                              "<!-- beleg: konfiguration.ini:12 -->\n")

    def test_leere_zeile(self):
        # Probedurchlauf C (Runde 2): `README.md:8` statt `:9` — Zeile 8 ist leer und trägt nichts.
        code, out, _ = self.vorschlag("Beispielpostfach [gemessen] <!-- beleg: README.md:8 -->\n"
                                      "Beispielpostfach [gemessen] <!-- beleg: README.md:9 -->\n")
        self.assertEqual(code, 1)
        self.assertEqual(out.splitlines(), [
            "-:1: beleg: Zeile leer: <!-- beleg: README.md:8 -->",
            "README.md:9: Der Zählerstand-Leser holt Mails aus dem Beispielpostfach, liest daraus "
            "Zählernummer, Stand und"])

    def test_letzte_zeile_gibt_es(self):
        code, out, _ = self.vorschlag("Text [gemessen] <!-- beleg: konfiguration.ini:11 -->\n")
        self.assertEqual((code, out), (0, "konfiguration.ini:11: intervall_minuten = 15\n"))

    def test_env_ist_nicht_in_der_liste_und_wird_nicht_geoeffnet(self):
        geoeffnet = []
        original = belege.file_lines

        def aufzeichnen(path):
            geoeffnet.append(os.path.relpath(path, self.projekt))
            return original(path)

        text = ("Zugang [gemessen] <!-- beleg: .env:2 -->\n"
                "Schlüssel [gemessen] <!-- beleg: deploy.key:3 -->\n"
                "Modell [gemessen] <!-- beleg: konfiguration.ini:5 -->\n")
        with mock.patch.object(belege, "file_lines", aufzeichnen), \
                mock.patch("sys.stdin") as stdin:
            stdin.read.return_value = text
            out, befunde = belege.run([self.projekt, "-"])
        self.assertEqual(befunde, 2)
        self.assertEqual(out, ["-:1: beleg: nicht in der Liste von bestand.py: "
                               "<!-- beleg: .env:2 -->",
                               "-:2: beleg: nicht in der Liste von bestand.py: "
                               "<!-- beleg: deploy.key:3 -->",
                               f"konfiguration.ini:5: {ZEILE_5}"])
        self.assertEqual(geoeffnet, ["konfiguration.ini"])
        # Auch über den Prozess: Exit 1, und der Dummy-Wert erscheint nirgends.
        code, out, err = self.vorschlag(text)
        self.assertEqual(code, 1)
        self.assertNotIn(DUMMY_ENV, out + err)

    def test_fehlende_datei_und_pfad_ausserhalb(self):
        aussen = os.path.join(self.tmp, "aussen.txt")
        with open(aussen, "w", encoding="utf-8") as fh:
            fh.write("liegt außerhalb, erfunden\n")
        code, out, _ = self.vorschlag("a <!-- beleg: fehlt.py:1 -->\n"
                                      "b <!-- beleg: ../aussen.txt:1 -->\n"
                                      f"c <!-- beleg: {aussen}:1 -->\n"
                                      "d <!-- beleg: ./leser.py:1 -->\n")
        self.assertEqual(code, 1)
        gruende = [zeile.split(": beleg: ")[1].split(": <!--")[0] for zeile in out.splitlines()]
        self.assertEqual(gruende, ["nicht in der Liste von bestand.py"] * 4)
        self.assertNotIn("außerhalb", out)

    def test_form_falsch(self):
        falsch = ["<!-- beleg: leser.py -->", "<!-- beleg leser.py:1 -->",
                  "<!--beleg: leser.py:1-->", "<!-- Beleg: leser.py:1 -->",
                  "<!-- beleg: leser.py:0 -->",
                  "<!-- beleg: leser.py:1-3 -->", "<!-- beleg: leser.py:1"]
        code, out, _ = self.vorschlag("".join(f"Text {k}\n" for k in falsch))
        self.assertEqual(code, 1)
        self.assertEqual(out.splitlines(),
                         [f"-:{nr}: beleg: Form falsch: {k}" for nr, k in enumerate(falsch, 1)])

    def test_beleg_im_codeblock(self):
        # Entschieden (0012, Punkt 8): Im Codeblock ist `<!-- … -->` Text, kein Kommentar — Befund.
        code, out, _ = self.vorschlag(
            "```ini\nhaupt = beispielmodell-a <!-- beleg: konfiguration.ini:5 -->\n```\n\n"
            "Danach [gemessen] <!-- beleg: konfiguration.ini:6 -->\n")
        self.assertEqual(code, 1)
        self.assertEqual(out.splitlines(), [
            "-:2: beleg: im Codeblock: <!-- beleg: konfiguration.ini:5 -->",
            f"konfiguration.ini:6: {ZEILE_6}"])


class AufruffehlerTest(BelegeTestCase):
    def assertUsage(self, *args, needle, stdin=None):
        code, out, err = run(*args, stdin=stdin)
        self.assertEqual((code, out), (2, ""), err)
        self.assertIn(needle, err)

    def test_ohne_baustein(self):
        self.assertUsage(self.projekt, needle="mindestens ein Baustein")

    def test_projektordner_fehlt(self):
        self.assertUsage(os.path.join(self.tmp, "fehlt"), "-", stdin="",
                         needle="Projektordner fehlt")

    def test_baustein_fehlt_ohne_documents(self):
        self.assertUsage(self.projekt, os.path.join(self.projekt, "documents", "bausteine", "x.md"),
                         needle="Baustein fehlt")

    def test_baustein_fehlt_unter_documents(self):
        os.makedirs(os.path.join(self.projekt, "documents", "bausteine"))
        self.assertUsage(self.projekt, os.path.join(self.projekt, "documents", "bausteine", "x.md"),
                         needle="Baustein fehlt")

    def test_datei_ausserhalb_von_documents_wird_nicht_gelesen(self):
        # `.env` als „Baustein“ übergeben: Aufruffehler, bevor etwas gelesen wird.
        with mock.patch("gates.read_text") as lesen:
            for name in (".env", "README.md"):
                pfad = os.path.join(self.projekt, name)
                with self.assertRaises(belege.UsageError):
                    belege.run([self.projekt, pfad])
        lesen.assert_not_called()
        self.assertUsage(self.projekt, os.path.join(self.projekt, ".env"), needle="kein Baustein")

    def test_baustein_als_symlink(self):
        ziel = self.baustein("Text.")
        verweis = os.path.join(self.projekt, "documents", "bausteine", "verweis.md")
        os.symlink(ziel, verweis)
        self.assertUsage(self.projekt, verweis, needle="kein Baustein")

    def test_stdin_zweimal(self):
        self.assertUsage(self.projekt, "-", "-", stdin="", needle="höchstens einmal")


if __name__ == "__main__":
    unittest.main()
