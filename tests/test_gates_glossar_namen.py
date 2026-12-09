"""Selbsttests: verbindliche Schreibweisen aus dem Glossar als Ausnahme vom Gate `zahl`.

Vertrag: documents/decisions/0004-gates-aufruf-und-ausnahmen.md (Punkt 5; Glossarsuche wie
0005, Punkt 7). Ein Name mit Ziffer (`Bitrix24`, `n8n`) aus der Spalte „verbindliche Schreibweise“
ist als ganzes Wort mit exakter Schreibweise ausgenommen; jede andere Zahl derselben Zeile braucht
weiter ihre Markierung; ohne Glossar gelten nur die übrigen Ausnahmen. Alle Texte sind erfunden und als
Beispiel gedacht.
"""
import os
import shutil
import subprocess
import sys
import tempfile
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
GATES = os.path.join(ROOT, "scripts", "gates.py")
VORLAGE = os.path.join(ROOT, "vorlage")


def glossar(*zeilen):
    """Ein Glossar im Vorlageformat mit den Zeilen (Begriff, Schreibweise, Fehlformen)."""
    return ("# Glossar (Beispiel, erfunden)\n\n"
            "| Begriff | verbindliche Schreibweise | falsche Schreibweisen | Bedeutung |\n"
            "|---|---|---|---|\n"
            "| Beispielsystem | MusterCRM | Muster-CRM | Beispiel, erfunden |\n"
            + "".join(f"| {begriff} | {name} | {fehl} | Beispiel, erfunden |\n"
                      for begriff, name, fehl in zeilen))


MIT_NAMEN = glossar(("CRM des Beispiels", "Bitrix24", "Bitrix 24"),
                    ("Automatisierung des Beispiels", "n8n", "—"))
# Baustein im Vorlageformat; die Rumpfzeile steht in Zeile 8.
KOPF = "---\nbaustein: 99-beispiel\nsichten: [intern]\nleitfragen: [K3]\nstand: vorlage\n---\n\n"
ZEILE = 8


def run_gate(*args):
    proc = subprocess.run([sys.executable, GATES, *args], capture_output=True, text=True)
    return proc.returncode, proc.stdout, proc.stderr


class GlossarNamenTestCase(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp(prefix="gates-glossar-namen-")
        self.addCleanup(shutil.rmtree, self.tmp)
        self.d = os.path.join(self.tmp, "documents")

    def write(self, name, text):
        path = os.path.join(self.d, name)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", encoding="utf-8") as fh:
            fh.write(text)
        return path

    def baustein(self, zeile):
        return self.write("bausteine/99-beispiel.md", KOPF + zeile + "\n")

    def assertZahlPasses(self, zeile, *extra):
        path = self.baustein(zeile)
        code, out, err = run_gate("zahl", *extra, path)
        self.assertEqual(code, 0, f"zahl hätte durchlassen müssen: {zeile!r}\n{out}{err}")
        self.assertEqual(out, "")

    def assertZahlBlocked(self, zeile, *extra):
        path = self.baustein(zeile)
        code, out, err = run_gate("zahl", *extra, path)
        self.assertEqual(code, 1, f"zahl hätte blockieren müssen: {zeile!r}\n{out}{err}")
        self.assertIn(f"{path}:{ZEILE}: zahl: {zeile}", out)


class TestNameImGlossar(GlossarNamenTestCase):
    def setUp(self):
        super().setUp()
        self.write("glossar.md", MIT_NAMEN)

    def test_bitrix24_im_glossar_geht_durch(self):
        self.assertZahlPasses("Vorgang in Bitrix24 anlegen")

    def test_n8n_im_glossar_geht_durch(self):
        self.assertZahlPasses("Der Ablauf läuft in n8n.")

    def test_beide_namen_und_satzzeichen(self):
        self.assertZahlPasses("Aus n8n wird ein Vorgang in Bitrix24, dann (Bitrix24-Pipeline).")

    def test_name_mit_menge_blockiert(self):
        self.assertZahlBlocked("Bitrix24 mit 3 Pipelines")

    def test_name_mit_markierter_menge_geht_durch(self):
        self.assertZahlPasses("Bitrix24 mit 3 Pipelines [Annahme]")

    def test_name_als_anfang_eines_laengeren_worts_blockiert(self):
        self.assertZahlBlocked("Vorgang in Bitrix240 anlegen")
        self.assertZahlBlocked("Vorgang in XBitrix24 anlegen")
        self.assertZahlBlocked("Version Bitrix24.5 im Beispiel")

    def test_andere_schreibweise_blockiert(self):
        # Exakte Schreibweise wie die Schreibweisenregel aus 0005: `bitrix24` ist nicht der Name.
        # (`N8N` wäre schon ein Kürzel nach 0004 und taugt hier nicht als Gegenprobe.)
        self.assertZahlBlocked("Vorgang in bitrix24 anlegen")
        self.assertZahlBlocked("Der Ablauf läuft in n8N.")

    def test_name_in_tabellenzeile_geht_durch(self):
        self.assertZahlPasses("| Bitrix24 | n8n | Beispiel |")

    def test_naechstes_glossar_gewinnt(self):
        # Ein Glossar näher an der Datei ohne die Zeile: der Name ist dort nicht ausgenommen.
        self.write("bausteine/glossar.md", glossar())
        self.assertZahlBlocked("Vorgang in Bitrix24 anlegen")


class TestOhneName(GlossarNamenTestCase):
    def test_ohne_glossar_blockiert(self):
        self.assertZahlBlocked("Vorgang in Bitrix24 anlegen")
        self.assertZahlBlocked("Der Ablauf läuft in n8n.")

    def test_glossar_ohne_die_zeile_blockiert(self):
        self.write("glossar.md", glossar())
        self.assertZahlBlocked("Vorgang in Bitrix24 anlegen")
        self.assertZahlBlocked("Der Ablauf läuft in n8n.")

    def test_name_nur_als_fehlform_ist_keine_ausnahme(self):
        # Ausgenommen ist nur die verbindliche Schreibweise, nicht eine Fehlform.
        self.write("glossar.md", glossar(("CRM des Beispiels", "BitrixVierundzwanzig", "Bitrix24")))
        self.assertZahlBlocked("Vorgang in Bitrix24 anlegen")

    def test_glossar_ohne_tabelle_kein_aufruffehler_fuer_zahl(self):
        # Den Aufruffehler meldet das Gate `glossar`; `zahl` prüft dann wie ohne Glossar.
        self.write("glossar.md", "# Glossar\n\nNoch leer, Bitrix24 als Beispiel.\n")
        self.assertZahlBlocked("Vorgang in Bitrix24 anlegen")


class TestAlle(GlossarNamenTestCase):
    def test_alle_reicht_glossar_an_zahl_weiter(self):
        # Das Glossar liegt außerhalb des Ordners und wird nur über --glossar gefunden.
        anderswo = os.path.join(self.tmp, "anderswo", "glossar.md")
        os.makedirs(os.path.dirname(anderswo))
        with open(anderswo, "w", encoding="utf-8") as fh:
            fh.write(MIT_NAMEN)
        path = self.baustein("Vorgang in Bitrix24 anlegen, Ablauf in n8n.")
        code, out, err = run_gate("alle", "--glossar", anderswo, path)
        self.assertEqual(code, 0, out + err)
        self.assertEqual(out, "")
        # Gegenprobe: ohne --glossar findet `alle` kein Glossar — zahl blockiert, glossar entfällt.
        code, out, err = run_gate("alle", path)
        self.assertEqual(code, 1, out + err)
        self.assertIn(f"{path}:{ZEILE}: zahl: ", out)
        self.assertIn("glossar: entfällt", err)

    def test_alle_sucht_das_naechste_glossar_auch_fuer_zahl(self):
        self.write("glossar.md", MIT_NAMEN)
        path = self.baustein("Vorgang in Bitrix24 anlegen")
        code, out, err = run_gate("alle", path)
        self.assertEqual(code, 0, out + err)
        path = self.baustein("Bitrix24 mit 3 Pipelines")
        code, out, err = run_gate("alle", path)
        self.assertEqual(code, 1, out + err)
        self.assertIn(f"{path}:{ZEILE}: zahl: Bitrix24 mit 3 Pipelines", out)

    def test_glossar_option_bleibt_fuer_zahl_allein_ein_aufruffehler(self):
        # --glossar gilt einzeln weiter nur für `glossar` (0005, Punkt 1); `zahl` bekommt es
        # über `alle`.
        path = self.write("glossar.md", MIT_NAMEN)
        code, _, err = run_gate("zahl", "--glossar", path, self.baustein("Ein Satz."))
        self.assertEqual(code, 2, err)


class TestVorlage(unittest.TestCase):
    def test_vorlage_besteht_alle_gates(self):
        code, out, err = run_gate("alle", os.path.join(VORLAGE, "bausteine"))
        self.assertEqual(code, 0, out + err)


if __name__ == "__main__":
    unittest.main()
