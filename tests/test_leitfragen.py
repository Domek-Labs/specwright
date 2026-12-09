"""Selbsttests für `scripts/leitfragen.py`: der Fragenkatalog aus Abschnitt 3 von
`documents/konzept.md`, ganz oder nach Blöcken.

Vertrag: documents/decisions/0013-review-gegen-leitfragen.md, Blöcke, IDs und Schalter nach 0003.
Die IDs vergleicht der Test mit
`leitfragen_ids` aus `tests/test_vorlage.py` — derselben Lesefunktion, die auch das Skript nutzt —
und unabhängig davon mit der festen Folge K1–K5, W1–W10, G1–G12, U1–U14. Die ergänzte Leitfrage im Kopiertest ist erfunden und als
Beispiel gedacht; ihre ID ist zweistellig (`G13`), damit auch ein Muster auffällt, das nur eine
Ziffer liest. Die Schalter
auf stdin (`-`) sind der Weg des Skills `review`: Kein Zeichen darf dort eine Bedeutung bekommen, und
eine falsche Auswahl darf nie mit Exit 0 durchgehen.
"""
import os
import shutil
import subprocess
import sys
import tempfile
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from test_vorlage import leitfragen_ids  # noqa: E402

SCRIPT = os.path.join(ROOT, "scripts", "leitfragen.py")
KONZEPT = os.path.join(ROOT, "documents", "konzept.md")

K = [f"K{n}" for n in range(1, 6)]
W = [f"W{n}" for n in range(1, 11)]
G = [f"G{n}" for n in range(1, 13)]
U = [f"U{n}" for n in range(1, 15)]
BLOCK_JE_BUCHSTABE = {"K": "K", "W": "Warum", "G": "Gestaltung", "U": "Umsetzung"}
# Frühere Schalternamen (Entscheidung 0003): zur Laufzeit zusammengesetzt, damit der Baum sie nicht
# wörtlich nennt. Sie sind unbekannte Argumente wie jedes andere.
FRUEHERE_SCHALTER = tuple("--" + name for name in ("a" + "ct", "de" + "sign", "al" + "ign"))

# Erfundene Leitfrage für den Kopiertest, mit Hervorhebung wie im Katalog und zweistelliger ID
# (`G13`, weil G10 im Katalog steht).
NEUE_ZEILE = "| G13 | Woran erkennt das **Beispiel** eine *erfundene* Frage? | SDD 6 |"
NEUE_FRAGE = "G13\tGestaltung\tWoran erkennt das Beispiel eine erfundene Frage?"

# Eingaben auf stdin, die keine Auswahl sind — Tipp- und Schreibgewohnheiten und Shell-Zeichen.
KEINE_AUSWAHL = ("`--gestaltung`", "--gestaltung > x", "--gestaltung => nur Gestaltung", "--gestaltung; touch y",
                 "--gestaltung | cat", "--gestaltung && touch w", "$(touch z)", "$(echo --gestaltung)",
                 "\"--gestaltung\"", "'--gestaltung'", "--gestaltung=1", "gestaltung", "-", "--gestaltung --",
                 "--GESTALTUNG", "–-gestaltung")


def lesen(path):
    with open(path, encoding="utf-8") as fh:
        return fh.read()


def run(*args, script=SCRIPT, cwd=None, stdin=None):
    proc = subprocess.run([sys.executable, script, *args], cwd=cwd, capture_output=True, timeout=60,
                          input=stdin if stdin is None or isinstance(stdin, bytes)
                          else stdin.encode("utf-8"))
    return proc.returncode, proc.stdout.decode("utf-8"), proc.stderr.decode("utf-8")


def ids(out):
    return [line.split("\t", 1)[0] for line in out.splitlines()]


def plugin_kopie(tmp, konzept):
    """Ein Plugin-Ordner mit `scripts/leitfragen.py` und dem Konzepttext `konzept` (None: ohne
    `documents/konzept.md`). Liefert den Pfad des kopierten Skripts."""
    os.makedirs(os.path.join(tmp, "scripts"))
    script = os.path.join(tmp, "scripts", "leitfragen.py")
    shutil.copyfile(SCRIPT, script)
    if konzept is not None:
        os.makedirs(os.path.join(tmp, "documents"))
        with open(os.path.join(tmp, "documents", "konzept.md"), "w", encoding="utf-8") as fh:
            fh.write(konzept)
    return script


class AlleFragenTest(unittest.TestCase):
    def test_ohne_schalter_41_zeilen_in_katalogreihenfolge(self):
        code, out, err = run()
        self.assertEqual((code, err), (0, ""))
        self.assertEqual(len(out.splitlines()), 41)
        self.assertEqual(ids(out), leitfragen_ids(lesen(KONZEPT)))
        self.assertEqual(ids(out), K + W + G + U)

    def test_drei_felder_je_zeile_block_passt_zur_id(self):
        _, out, _ = run()
        for line in out.splitlines():
            felder = line.split("\t")
            self.assertEqual(len(felder), 3, line)
            frage_id, block, frage = felder
            self.assertEqual(block, BLOCK_JE_BUCHSTABE[frage_id[0]], line)
            self.assertTrue(frage.strip(), line)
            self.assertEqual(frage, frage.strip(), line)

    def test_keine_hervorhebung(self):
        _, out, _ = run()
        self.assertNotIn("**", out)
        self.assertNotIn("*", out)
        zeilen = out.splitlines()
        self.assertEqual(zeilen[0], "K1\tK\tWer ist Endkunde, wer Auftraggeber, wer betreibt die "
                                    "betroffenen Systeme? Bin ich direkt beauftragt oder "
                                    "Subunternehmer?")
        self.assertIn("W8\tWarum\tWelche Gesetze, Verträge und Normen begrenzen die Lösung, und auf "
                      "welchen Rechtsstand stützt sich diese Liste? (Orientierung mit Datum, keine "
                      "Rechtsberatung)", zeilen)

    def test_liest_das_konzept_im_plugin_nicht_im_projektordner(self):
        # Im Projektordner liegt ein eigenes documents/konzept.md — es zählt nicht.
        with tempfile.TemporaryDirectory() as tmp:
            os.makedirs(os.path.join(tmp, "documents"))
            with open(os.path.join(tmp, "documents", "konzept.md"), "w", encoding="utf-8") as fh:
                fh.write("## 3. Leitfragen\n\n| X1 | Beispiel? | — |\n")
            code, out, _ = run(cwd=tmp)
        self.assertEqual(code, 0)
        self.assertEqual(ids(out), K + W + G + U)


class SchalterTest(unittest.TestCase):
    def test_je_block(self):
        for schalter, block, erwartet in (("--konstellation", "K", K), ("--warum", "Warum", W),
                                         ("--gestaltung", "Gestaltung", G), ("--umsetzung", "Umsetzung", U)):
            with self.subTest(schalter=schalter):
                code, out, err = run(schalter)
                self.assertEqual((code, err), (0, ""))
                self.assertEqual(ids(out), erwartet)
                self.assertEqual({line.split("\t")[1] for line in out.splitlines()}, {block})

    def test_zahl_je_block(self):
        for schalter, zahl in (("--konstellation", 5), ("--warum", 10), ("--gestaltung", 12),
                               ("--umsetzung", 14)):
            with self.subTest(schalter=schalter):
                self.assertEqual(len(run(schalter)[1].splitlines()), zahl)

    def test_mehrere_schalter_in_katalogreihenfolge(self):
        for args in (("--gestaltung", "--umsetzung"), ("--umsetzung", "--gestaltung")):
            with self.subTest(args=args):
                code, out, _ = run(*args)
                self.assertEqual(code, 0)
                self.assertEqual(len(out.splitlines()), 26)
                self.assertEqual(ids(out), G + U)
        self.assertEqual(ids(run("--umsetzung", "--konstellation")[1]), K + U)
        self.assertEqual(ids(run("--gestaltung", "--gestaltung")[1]), G)

    def test_alle_vier_schalter_wie_ohne_schalter(self):
        self.assertEqual(run("--umsetzung", "--gestaltung", "--warum", "--konstellation"), run())

    def test_zeilen_wie_ohne_schalter(self):
        # Ein Schalter filtert nur; jede Zeile ist dieselbe wie ohne Schalter.
        alle = run()[1].splitlines()
        self.assertEqual(run("--gestaltung")[1].splitlines(), [z for z in alle if "\tGestaltung\t" in z])

    def test_unbekanntes_argument_exit_2_ohne_stdout(self):
        for args in (("--unbekannt",), ("gestaltung",), ("--gestaltung=1",), ("-d",), ("--Gestaltung",),
                     ("--gestaltung", "--alle")):
            with self.subTest(args=args):
                code, out, err = run(*args)
                self.assertEqual((code, out), (2, ""))
                self.assertTrue(err.splitlines())
                self.assertTrue(all(z.startswith(("leitfragen.py:", "Aufruf:"))
                                    for z in err.splitlines()), err)
                self.assertIn(f"unbekanntes Argument: {args[-1]}", err)

    def test_fruehere_schalter_exit_2(self):
        # Entscheidung 0003, Punkt 3: keine Aliasse — ein früherer Name ist ein unbekanntes Argument,
        # auf der Kommandozeile wie auf stdin.
        for schalter in FRUEHERE_SCHALTER:
            for args, eingabe in (((schalter,), None), (("-",), f"{schalter}\n")):
                with self.subTest(schalter=schalter, stdin=eingabe is not None):
                    code, out, err = run(*args, stdin=eingabe)
                    self.assertEqual((code, out), (2, ""))
                    self.assertIn(f"unbekanntes Argument: {schalter}", err)


class StdinTest(unittest.TestCase):
    """`leitfragen.py -`: die Schalter kommen auf stdin, zerlegt an Leerraum, sonst nichts."""

    def setUp(self):
        self.tmp = tempfile.mkdtemp(prefix="leitfragen-stdin-")
        self.addCleanup(shutil.rmtree, self.tmp)

    def test_leeres_stdin_heisst_alle_fragen(self):
        for eingabe in ("", "\n", "  \n\t\n"):
            with self.subTest(eingabe=eingabe):
                self.assertEqual(run("-", stdin=eingabe), run())

    def test_schalter_wie_auf_der_kommandozeile(self):
        self.assertEqual(run("-", stdin="--gestaltung\n"), run("--gestaltung"))
        for eingabe in ("--gestaltung --umsetzung\n", "--umsetzung\n--gestaltung\n", "  --gestaltung\t--umsetzung  "):
            with self.subTest(eingabe=eingabe):
                code, out, err = run("-", stdin=eingabe)
                self.assertEqual((code, err), (0, ""))
                self.assertEqual(ids(out), G + U)

    def test_keine_auswahl_exit_2_ohne_stdout_ohne_datei(self):
        for eingabe in KEINE_AUSWAHL:
            with self.subTest(eingabe=eingabe):
                code, out, err = run("-", stdin=eingabe + "\n", cwd=self.tmp)
                self.assertEqual((code, out), (2, ""))
                self.assertTrue(err.startswith("leitfragen.py: unbekanntes Argument: "), err)
                self.assertTrue(all(z.startswith(("leitfragen.py:", "Aufruf:"))
                                    for z in err.splitlines()), err)
                self.assertEqual(os.listdir(self.tmp), [])

    def test_strich_nur_allein(self):
        for args in (("-", "--gestaltung"), ("--gestaltung", "-"), ("-", "-")):
            with self.subTest(args=args):
                code, out, err = run(*args, stdin="--umsetzung\n")
                self.assertEqual((code, out), (2, ""))
                self.assertIn("`-` nur allein", err)

    def test_stdin_kein_utf8_exit_2(self):
        code, out, err = run("-", stdin=b"--gestaltung \xff\n")
        self.assertEqual((code, out), (2, ""))
        self.assertIn("stdin ist kein UTF-8", err)


class KatalogKopieTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp(prefix="leitfragen-test-")
        self.addCleanup(shutil.rmtree, self.tmp)

    def test_neue_leitfrage_erscheint(self):
        text = lesen(KONZEPT)
        g12 = next(z for z in text.split("\n") if z.startswith("| G12 |"))
        self.assertEqual(text.count(g12 + "\n"), 1)
        script = plugin_kopie(self.tmp, text.replace(g12 + "\n", g12 + "\n" + NEUE_ZEILE + "\n"))
        code, out, _ = run("--gestaltung", script=script)
        self.assertEqual(code, 0)
        self.assertEqual(ids(out), G + ["G13"])
        self.assertEqual(out.splitlines()[-1], NEUE_FRAGE)
        code, out, _ = run(script=script)
        self.assertEqual(len(out.splitlines()), 42)
        self.assertEqual(ids(out), K + W + G + ["G13"] + U)

    def test_kopie_ohne_aenderung_gibt_dasselbe(self):
        script = plugin_kopie(self.tmp, lesen(KONZEPT))
        self.assertEqual(run(script=script), run())

    def test_katalog_fehlt_exit_2(self):
        script = plugin_kopie(self.tmp, None)
        code, out, err = run(script=script)
        self.assertEqual((code, out), (2, ""))
        self.assertTrue(err.startswith("leitfragen.py: Katalog nicht lesbar: "), err)

    def test_abschnitt_3_fehlt_exit_2(self):
        text = lesen(KONZEPT).replace("\n## 3. Leitfragen\n", "\n## Leitfragen\n")
        code, out, err = run(script=plugin_kopie(self.tmp, text))
        self.assertEqual((code, out), (2, ""))
        self.assertIn("Abschnitt 3 fehlt", err)

    def test_keine_frage_in_abschnitt_3_exit_2(self):
        text = "# Beispiel\n\n## 3. Leitfragen\n\nNoch keine.\n\n## 4. Weiter\n"
        code, out, err = run(script=plugin_kopie(self.tmp, text))
        self.assertEqual((code, out), (2, ""))
        self.assertIn("keine Leitfrage in Abschnitt 3", err)

    def test_zeilen_ausserhalb_von_abschnitt_3_zaehlen_nicht(self):
        text = lesen(KONZEPT) + "\n## 9. Anhang\n\n| K9 | Beispiel außerhalb? | — |\n"
        code, out, _ = run(script=plugin_kopie(self.tmp, text))
        self.assertEqual(code, 0)
        self.assertEqual(ids(out), K + W + G + U)


if __name__ == "__main__":
    unittest.main()
