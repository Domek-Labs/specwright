"""Selbsttests der Gates, Teil 1: zahl, verlauf, recht (scripts/gates.py).

Vertrag: documents/decisions/0004-gates-aufruf-und-ausnahmen.md. Jedes Gate wird gegen einen echten Verstoß
(Exit 1 mit Befundzeile an der richtigen Zeile) und gegen einen sauberen Text (Exit 0) geprüft.
Alle Texte sind erfunden und als Beispiel gedacht.
"""
import os
import shutil
import subprocess
import sys
import tempfile
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
GATES = os.path.join(ROOT, "scripts", "gates.py")
SPUREN = os.path.join(ROOT, "scripts", "verlaufsspuren.txt")
VORLAGE = os.path.join(ROOT, "vorlage")

KOPF = "---\nbaustein: 99-beispiel\nsichten: [intern]\nleitfragen: [W6]\nstand: vorlage\n---\n"
# Kopf mit echten, unmarkierten Zahlen: belegt, dass das Ausblenden des Kopfs wirkt.
KOPF_MIT_ZAHL = "---\nbaustein: 99-beispiel\nversion: 3\numfang: 10 Anfragen\n---\n"


def run_gate(*args, script=GATES):
    proc = subprocess.run([sys.executable, script, *args], capture_output=True, text=True)
    return proc.returncode, proc.stdout, proc.stderr


class GateTestCase(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp(prefix="gates-test-")
        self.addCleanup(shutil.rmtree, self.tmp)

    def write(self, text, name="99-beispiel.md"):
        path = os.path.join(self.tmp, name)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", encoding="utf-8") as fh:
            fh.write(text)
        return path

    def assertBlocked(self, gate, text, line, *extra):
        path = self.write(text)
        code, out, err = run_gate(gate, *extra, path)
        self.assertEqual(code, 1, f"{gate} hätte blockieren müssen: {text!r}\n{out}{err}")
        self.assertIn(f"{path}:{line}: {gate}: ", out)
        return out

    def assertPasses(self, gate, text, *extra):
        path = self.write(text)
        code, out, err = run_gate(gate, *extra, path)
        self.assertEqual(code, 0, f"{gate} hätte durchlassen müssen: {text!r}\n{out}{err}")
        self.assertEqual(out, "")


class TestZahl(GateTestCase):
    def test_unmarkierte_zahl_blockiert(self):
        out = self.assertBlocked("zahl", "# Beispiel\n\nWir hatten früher 10 Anfragen pro Woche.\n", 3)
        self.assertEqual(out.strip().split(": ", 2)[-1], "Wir hatten früher 10 Anfragen pro Woche.")

    def test_markierte_zahl_geht_durch(self):
        self.assertPasses("zahl", "Wir hatten früher 10 Anfragen pro Woche [Annahme].\n")
        self.assertPasses("zahl", "Antwortzeit 2,5 Sekunden [gemessen].\n")
        self.assertPasses("zahl", "Rund 1.000 Nutzer `offen`.\n")
        self.assertPasses("zahl", "Rund 1.000 Nutzer [ANNAHME].\n")

    def test_markierung_nur_als_ganzes_wort_in_klammern(self):
        self.assertBlocked("zahl", "Wir hatten 10 Anfragen [Annahmen].\n", 1)
        self.assertBlocked("zahl", "Wir hatten 10 Anfragen, Annahme.\n", 1)
        self.assertBlocked("zahl", "Das ist offen: 10 Anfragen.\n", 1)

    def test_markierung_gilt_nur_fuer_dieselbe_zeile(self):
        self.assertBlocked("zahl", "Wir hatten 10 Anfragen.\n[Annahme]\n", 1)

    def test_ausnahmen_gehen_durch(self):
        text = (
            "## 3.1 Ziele\n"
            "Details siehe 3.1 und Kapitel 4, Abschnitt 2.3.\n"
            "Kürzel A6, Kürzel L12, K3 und B2B.\n"
            "Bestätigt am 17.11.2026, Rechtsstand 2026-11-17.\n"
            "Nach Art. 50 AI Act und § 3 Abs. 2 Nr. 1 lit. a.\n"
            "Steht in Baustein 05-ablauf und 18-risiken.\n"
            "1. erster Punkt\n"
            "2) zweiter Punkt\n"
        )
        self.assertPasses("zahl", text)

    def test_leitfragen_ids_gehen_durch(self):
        # Entscheidung 0003: die IDs der Blöcke Warum, Gestaltung und Umsetzung sind Kürzel wie
        # jedes andere — am Zeilenanfang, im Satz und in einer Tabellenzelle. Die Kürzel-Beispiele
        # aus 0004 (`A6`, `L12`) bleiben gültig.
        for text in ("W3 fragt nach dem Umfang.\n", "G12: Haltung und Prüffrage.\n",
                     "U14 steht in 28-einfuehrung-akzeptanz.\n", "Siehe W10, G7 und U1.\n",
                     "| U13 | laufende Kosten |\n", "A6 und L12 bleiben Kürzel.\n"):
            with self.subTest(text=text):
                self.assertPasses("zahl", text)
        # Eine echte Zahl daneben blockiert weiter.
        self.assertBlocked("zahl", "W3: 12 Nutzer am ersten Tag.\n", 1)

    def test_zahlen_neben_ausnahmen_blockieren(self):
        self.assertBlocked("zahl", "3.1 Mio. Zugriffe im Monat.\n", 1)
        self.assertBlocked("zahl", "Wir rechnen mit 3.1 Mio. Zugriffen.\n", 1)
        self.assertBlocked("zahl", "Speicher: 10GB.\n", 1)
        self.assertBlocked("zahl", "1.000 Nutzer am ersten Tag.\n", 1)
        self.assertBlocked("zahl", "## Ziele 2027\n", 1)
        self.assertBlocked("zahl", "| Kosten | 500 Euro |\n", 1)

    def test_bausteinkennung_nur_fuer_echte_bausteine(self):
        self.assertPasses("zahl", "Steht in 05-ablauf.\n")
        self.assertBlocked("zahl", "Wir sparen 10-fach.\n", 1)
        self.assertBlocked("zahl", "Eine 24-stündige Erreichbarkeit.\n", 1)
        self.assertBlocked("zahl", "Eine 12-monatige Laufzeit.\n", 1)
        self.assertBlocked("zahl", "Steht in 99-beispiel.\n", 1)

    def test_zahl_im_yaml_kopf_wird_nicht_geprueft(self):
        self.assertPasses("zahl", KOPF_MIT_ZAHL + "\n# Beispiel\n")
        # Gegenprobe: dieselben Kopfzeilen außerhalb des Kopfs blockieren.
        self.assertBlocked("zahl", "# Beispiel\n" + KOPF_MIT_ZAHL.replace("---\n", ""), 3)

    def test_kopf_kommentar_und_codeblock_werden_nicht_geprueft(self):
        text = (
            KOPF_MIT_ZAHL
            + "\n# Beispiel\n\n"
            "<!--\nLeitfrage: Wie viele der 10 Anfragen kommen per Mail?\n-->\n"
            "Text <!-- 42 inline --> ohne Zahl.\n"
            "```\nretry = 3\n```\n"
            "~~~\ntimeout = 30\n~~~\n"
        )
        self.assertPasses("zahl", text)

    def test_text_nach_codezaun_wird_wieder_geprueft(self):
        self.assertBlocked("zahl", "~~~\nretry = 3\n~~~\nWir hatten 10 Anfragen.\n", 4)

    def test_zeilennummer_bezieht_sich_auf_originaldatei(self):
        text = KOPF + "\n<!--\nKommentar 1\nKommentar 2\n-->\nWir hatten 10 Anfragen.\n"
        self.assertBlocked("zahl", text, 12)


class TestVerlauf(GateTestCase):
    def test_korrektur_vom_blockiert(self):
        text = KOPF + "\n# Beispiel\n\nKorrektur vom 17.11.2026: Text angepasst.\n"
        self.assertBlocked("verlauf", text, 10)

    def test_alle_startphrasen_blockieren(self):
        for phrase in ["Korrektur vom", "entschieden am", "zuvor stand", "ursprünglich",
                       "neu begründet", "bisher nicht", "Stand vorher"]:
            with self.subTest(phrase=phrase):
                self.assertBlocked("verlauf", f"Beispiel: {phrase.upper()} hier.\n", 1)

    def test_verlauf_prueft_auch_kommentare(self):
        self.assertBlocked("verlauf", "# Beispiel\n<!-- ursprünglich anders -->\n", 2)

    def test_sauberer_text_geht_durch(self):
        self.assertPasses("verlauf", KOPF + "\n# Beispiel\n\nDer Ablauf hat drei Schritte.\n")

    def test_yaml_kopf_wird_nicht_geprueft(self):
        kopf = KOPF.replace("stand: vorlage", "stand: ursprünglich")
        self.assertPasses("verlauf", kopf + "\nDer Ablauf hat drei Schritte.\n")

    def test_neue_phrase_per_parameter_ohne_codeaenderung(self):
        text = "Beispiel: Fassung zwei ersetzt den Text.\n"
        self.assertPasses("verlauf", text)
        liste = os.path.join(self.tmp, "spuren.txt")
        with open(SPUREN, encoding="utf-8") as fh:
            inhalt = fh.read()
        with open(liste, "w", encoding="utf-8") as fh:
            fh.write(inhalt + "\n# Beispiel-Erweiterung\n\nFassung zwei\n")
        self.assertBlocked("verlauf", text, 1, "--spuren", liste)

    def test_neue_phrase_in_verlaufsspuren_txt_ohne_codeaenderung(self):
        # Kopie von Skript und Liste: belegt, dass verlaufsspuren.txt neben dem Skript die
        # Standardquelle ist und eine eingetragene Phrase ohne Codeänderung blockiert.
        scripts = os.path.join(self.tmp, "scripts")
        os.makedirs(scripts)
        script = shutil.copy(GATES, scripts)
        shutil.copy(SPUREN, scripts)
        text = "Beispiel: Fassung zwei ersetzt den Text.\n"
        path = self.write(text)
        self.assertEqual(run_gate("verlauf", path, script=script)[0], 0)
        with open(os.path.join(scripts, "verlaufsspuren.txt"), "a", encoding="utf-8") as fh:
            fh.write("Fassung zwei\n")
        code, out, _ = run_gate("verlauf", path, script=script)
        self.assertEqual(code, 1)
        self.assertIn(f"{path}:1: verlauf: ", out)


RECHT_OHNE = (
    KOPF
    + "\n# Randbedingungen\n\n"
    "Die Kennzeichnung folgt Art. 50 AI Act.\n"
    "Weitere Pflichten ergeben sich daraus.\n"
)
RECHT_MIT = RECHT_OHNE + "\nRechtsstand 17.11.2026 — keine Rechtsberatung.\n"


class TestRecht(GateTestCase):
    def test_ohne_rechtsstand_blockiert(self):
        self.assertBlocked("recht", RECHT_OHNE, 10)

    def test_mit_rechtsstand_und_hinweis_geht_durch_recht_und_zahl(self):
        self.assertPasses("recht", RECHT_MIT)
        self.assertPasses("zahl", RECHT_MIT)

    def test_eins_von_beiden_fehlt_blockiert(self):
        self.assertBlocked("recht", RECHT_OHNE + "\nRechtsstand 17.11.2026.\n", 10)
        self.assertBlocked("recht", RECHT_OHNE + "\nKeine Rechtsberatung.\n", 10)
        self.assertBlocked("recht", RECHT_OHNE + "\nRechtsstand vorläufig, keine Rechtsberatung.\n", 10)

    def test_erste_ausloeserzeile_je_absatz(self):
        text = (
            "Erster Absatz ohne Bezug,\n"
            "dann die DSGVO,\n"
            "dann § 3 im selben Absatz.\n"
            "\n"
            "Zweiter Absatz: die Rechtsgrundlage fehlt.\n"
            "\n"
            "Dritter Absatz ohne Auslöser.\n"
        )
        path = self.write(text)
        code, out, _ = run_gate("recht", path)
        self.assertEqual(code, 1)
        lines = out.strip().split("\n")
        self.assertEqual([l.split(":")[1] for l in lines], ["2", "5"])

    def test_ausloeser_im_kommentar_zaehlt_nicht(self):
        self.assertPasses("recht", "# Beispiel\n<!-- Gilt die DSGVO? -->\n\nKein Bezug im Text.\n")

    def test_text_ohne_ausloeser_geht_durch(self):
        self.assertPasses("recht", KOPF + "\n# Ablauf\n\nDer Ablauf hat drei Schritte.\n")


class TestAufruf(GateTestCase):
    def test_unbekanntes_gate(self):
        path = self.write("Text.\n")
        code, out, err = run_gate("unbekannt", path)
        self.assertEqual(code, 2)
        self.assertIn("unbekanntes Gate", err)

    def test_kein_gate(self):
        self.assertEqual(run_gate()[0], 2)

    def test_kein_pfad(self):
        code, _, err = run_gate("zahl")
        self.assertEqual(code, 2)
        self.assertIn("kein Pfad", err)

    def test_fehlender_pfad(self):
        code, _, err = run_gate("zahl", os.path.join(self.tmp, "gibt-es-nicht.md"))
        self.assertEqual(code, 2)
        self.assertIn("Pfad fehlt", err)

    def test_leere_phrasenliste(self):
        path = self.write("Text.\n")
        liste = os.path.join(self.tmp, "leer.txt")
        with open(liste, "w", encoding="utf-8") as fh:
            fh.write("# nur Kommentar\n\n")
        code, _, err = run_gate("verlauf", "--spuren", liste, path)
        self.assertEqual(code, 2)
        self.assertIn("keine Phrase", err)

    def test_spuren_nur_fuer_verlauf(self):
        path = self.write("Text.\n")
        self.assertEqual(run_gate("zahl", "--spuren", SPUREN, path)[0], 2)

    def test_verzeichnis_rekursiv_nur_md(self):
        self.write("Wir hatten 10 Anfragen.\n", name=os.path.join("a", "b", "tief.md"))
        self.write("Wir hatten 10 Anfragen.\n", name=os.path.join("a", "notiz.txt"))
        code, out, _ = run_gate("zahl", self.tmp)
        self.assertEqual(code, 1)
        self.assertIn("tief.md:1: zahl: ", out)
        self.assertNotIn("notiz.txt", out)


class TestVorlage(unittest.TestCase):
    def test_vorlage_besteht_alle_gates(self):
        # Dazu einordnung (0015): die leere Tabelle in 29 gibt keinen Befund.
        for gate in ["zahl", "verlauf", "recht", "einordnung"]:
            with self.subTest(gate=gate):
                code, out, err = run_gate(gate, VORLAGE)
                self.assertEqual(code, 0, out + err)


if __name__ == "__main__":
    unittest.main()
