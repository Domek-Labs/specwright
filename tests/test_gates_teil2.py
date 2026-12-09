"""Selbsttests der Gates, Teil 2: glossar, messweg, fallback, bias, termin (scripts/gates.py).

Vertrag: documents/decisions/0005-gates-tabellen-und-glossar.md, für bias 0006-bias-pruefung.md, für termin
0007-termine.md (Aufruf und Ausblendung wie 0004). Jedes Gate wird
gegen einen echten Verstoß (Exit 1 mit Befundzeile an der richtigen Zeile) und gegen einen sauberen
Text (Exit 0) geprüft. Alle Namen, Kennzahlen und Modelle sind erfunden und als Beispiel gedacht;
„MusterCRM“ ist der erfundene Beispieleintrag aus vorlage/glossar.md.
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
# Dazu evr-vollstaendig, gehalten-durch und rangfolge-vollstaendig (0008) und einordnung (0015)
# (tests/test_gates_teil3.py).
ALLE_GATES = ["zahl", "verlauf", "recht", "glossar", "messweg", "fallback", "bias", "termin",
              "evr-vollstaendig", "gehalten-durch", "rangfolge-vollstaendig", "einordnung"]

GLOSSAR = (
    "# Glossar (Beispiel, erfunden)\n\n"
    "| Begriff | verbindliche Schreibweise | falsche Schreibweisen | Bedeutung |\n"
    "|---|---|---|---|\n"
    "| Beispielsystem | MusterCRM | Muster-CRM, MUSTERCRM | Beispiel, erfunden |\n"
    "| Beispieldienst | Beispielbox | — | Beispiel, erfunden, ohne Fehlform |\n"
)


def kopf(baustein):
    return f"---\nbaustein: {baustein}\nsichten: [intern]\nleitfragen: [G2]\nstand: vorlage\n---\n"


def run_gate(*args):
    proc = subprocess.run([sys.executable, GATES, *args], capture_output=True, text=True)
    return proc.returncode, proc.stdout, proc.stderr


def glossar_oberhalb(path):
    """Die erste glossar.md im Verzeichnis von `path` oder darüber (wie das Gate sucht)."""
    directory = os.path.dirname(os.path.abspath(path))
    while True:
        if os.path.isfile(os.path.join(directory, "glossar.md")):
            return os.path.join(directory, "glossar.md")
        if os.path.dirname(directory) == directory:
            return None
        directory = os.path.dirname(directory)


class GateTestCase(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp(prefix="gates-test-")
        self.addCleanup(shutil.rmtree, self.tmp)

    def write(self, text, name="bausteine/99-beispiel.md"):
        path = os.path.join(self.tmp, name)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", encoding="utf-8") as fh:
            fh.write(text)
        return path

    def assertBlocked(self, gate, text, line, *extra, name="bausteine/99-beispiel.md"):
        path = self.write(text, name)
        code, out, err = run_gate(gate, *extra, path)
        self.assertEqual(code, 1, f"{gate} hätte blockieren müssen: {text!r}\n{out}{err}")
        self.assertIn(f"{path}:{line}: {gate}: ", out)
        return out

    def assertPasses(self, gate, text, *extra, name="bausteine/99-beispiel.md"):
        path = self.write(text, name)
        code, out, err = run_gate(gate, *extra, path)
        self.assertEqual(code, 0, f"{gate} hätte durchlassen müssen: {text!r}\n{out}{err}")
        self.assertEqual(out, "")


# --- glossar -------------------------------------------------------------------------------------

class TestGlossar(GateTestCase):
    def setUp(self):
        super().setUp()
        self.glossar = self.write(GLOSSAR, "glossar.md")

    def test_fehlform_blockiert(self):
        out = self.assertBlocked("glossar", "# Beispiel\n\nDaten kommen aus Muster-CRM.\n", 3)
        self.assertIn("glossar: Muster-CRM → MusterCRM", out)
        self.assertEqual(out.strip().split(": ", 2)[-1], "Muster-CRM → MusterCRM")

    def test_verbindliche_schreibweise_geht_durch(self):
        self.assertPasses("glossar", "# Beispiel\n\nDaten kommen aus MusterCRM.\n")

    def test_exakte_schreibweise(self):
        # Fehlform MUSTERCRM darf die verbindliche Form MusterCRM nicht treffen …
        self.assertPasses("glossar", "Daten kommen aus MusterCRM und mustercrm-Export.\n")
        # … die Fehlform selbst aber schon.
        out = self.assertBlocked("glossar", "Daten kommen aus MUSTERCRM.\n", 1)
        self.assertIn("MUSTERCRM → MusterCRM", out)
        self.assertNotIn("Muster-CRM →", out)

    def test_ganzes_wort_mit_bindestrich(self):
        for text in ["(Muster-CRM)", "Muster-CRM-Anbindung", "Muster-CRM.", "„MUSTERCRM“"]:
            with self.subTest(text=text):
                self.assertBlocked("glossar", f"Beispiel: {text}\n", 1)
        for text in ["XMuster-CRM", "Muster-CRMX", "MUSTERCRMS", "Super_MUSTERCRM", "MUSTERCRM2"]:
            with self.subTest(text=text):
                self.assertPasses("glossar", f"Beispiel: {text}\n")

    def test_jede_fehlform_der_zeile_ein_befund(self):
        path = self.write("Muster-CRM und MUSTERCRM in einer Zeile.\n")
        code, out, _ = run_gate("glossar", path)
        self.assertEqual(code, 1)
        self.assertEqual(out.strip().split("\n"), [
            f"{path}:1: glossar: Muster-CRM → MusterCRM",
            f"{path}:1: glossar: MUSTERCRM → MusterCRM",
        ])

    def test_leere_fehlform_wird_nicht_gesucht(self):
        # Die Zeile „Beispielbox | —“ hat keine Fehlform; ein Gedankenstrich im Text ist kein Befund.
        self.assertPasses("glossar", "Beispiel — mit Gedankenstrich und Beispielbox.\n")

    def test_glossar_aus_elternverzeichnis(self):
        self.assertBlocked("glossar", "Aus Muster-CRM.\n", 1, name="a/b/c/tief.md")

    def test_naechstes_glossar_gewinnt(self):
        self.write(GLOSSAR.replace("Muster-CRM, MUSTERCRM", "Beispielbox-Alt"), "a/glossar.md")
        # a/b/tief.md findet a/glossar.md zuerst — dort ist Muster-CRM keine Fehlform.
        self.assertPasses("glossar", "Aus Muster-CRM.\n", name="a/b/tief.md")
        self.assertBlocked("glossar", "Aus Beispielbox-Alt.\n", 1, name="a/b/tief.md")

    def test_parameter_glossar(self):
        anderes = self.write(GLOSSAR.replace("Muster-CRM, MUSTERCRM", "Beispielbox-Alt"),
                             "anderswo/eigenes-glossar.md")
        self.assertPasses("glossar", "Aus Muster-CRM.\n", "--glossar", anderes)
        self.assertBlocked("glossar", "Aus Beispielbox-Alt.\n", 1, "--glossar", anderes)

    def test_glossardatei_selbst_wird_nicht_geprueft(self):
        # Das Glossar enthält „Muster-CRM“ in seiner Tabelle; als Teil des Verzeichnisses geprüft,
        # bleibt es ohne Befund.
        self.write("Aus MusterCRM.\n")
        code, out, err = run_gate("glossar", self.tmp)
        self.assertEqual(code, 0, out + err)
        # Gegenprobe: dieselbe Tabelle in einer anderen Datei blockiert.
        self.write(GLOSSAR, "kopie-glossar.md")
        code, out, _ = run_gate("glossar", self.tmp)
        self.assertEqual(code, 1)
        self.assertIn("kopie-glossar.md:5: glossar: Muster-CRM → MusterCRM", out)
        self.assertNotIn(f"{self.glossar}:", out)

    def test_kopf_kommentar_und_codeblock_werden_nicht_geprueft(self):
        text = (
            "---\nbaustein: 99-beispiel\nsystem: Muster-CRM\n---\n"
            "<!-- Leitfrage: Läuft das über Muster-CRM? -->\n"
            "```\nquelle = MUSTERCRM\n```\n"
            "Aus MusterCRM.\n"
        )
        self.assertPasses("glossar", text)
        self.assertBlocked("glossar", text + "Aus Muster-CRM.\n", 10)


class TestGlossarAufruf(GateTestCase):
    def test_kein_glossar_auffindbar(self):
        path = self.write("Aus Muster-CRM.\n")
        self.assertIsNone(glossar_oberhalb(path), "Testvoraussetzung: keine glossar.md oberhalb")
        code, out, err = run_gate("glossar", path)
        self.assertEqual(code, 2)
        self.assertEqual(out, "")
        self.assertIn("kein Glossar", err)

    def test_glossar_ohne_spalten(self):
        self.write("| Begriff | Schreibweise |\n|---|---|\n| Beispiel | MusterCRM |\n", "glossar.md")
        path = self.write("Aus Muster-CRM.\n")
        code, _, err = run_gate("glossar", path)
        self.assertEqual(code, 2)
        self.assertIn("Spalten", err)

    def test_glossar_spalten_nur_im_kommentar(self):
        self.write("<!--\n" + GLOSSAR + "-->\n", "glossar.md")
        path = self.write("Aus Muster-CRM.\n")
        self.assertEqual(run_gate("glossar", path)[0], 2)

    def test_parameter_glossar_fehlt(self):
        path = self.write("Aus Muster-CRM.\n")
        self.assertEqual(run_gate("glossar", "--glossar", os.path.join(self.tmp, "nein.md"), path)[0], 2)
        self.assertEqual(run_gate("glossar", path, "--glossar")[0], 2)

    def test_parameter_glossar_nur_fuer_glossar(self):
        glossar = self.write(GLOSSAR, "glossar.md")
        path = self.write(kopf("24-wertekette") + "Text.\n")
        code, _, err = run_gate("messweg", "--glossar", glossar, path)
        self.assertEqual(code, 2)
        self.assertIn("--glossar gilt nur für das Gate glossar", err)
        self.assertEqual(run_gate("glossar", "--spuren", glossar, path)[0], 2)

    def test_spalten_gross_klein_und_leerraum_egal(self):
        self.write("|  Begriff | VERBINDLICHE SCHREIBWEISE |   Falsche Schreibweisen   |\n"
                   "|:---|:---:|---:|\n| Beispiel | MusterCRM | Muster-CRM |\n", "glossar.md")
        self.assertBlocked("glossar", "Aus Muster-CRM.\n", 1)


# --- messweg -------------------------------------------------------------------------------------

KENNZAHL_KOPF = "| Kennzahl | Zielwert | Messweg |\n|---|---|---|\n"


class TestMessweg(GateTestCase):
    def test_kennzahl_ohne_messweg_blockiert(self):
        text = kopf("24-wertekette") + "\n# Wertekette\n\n" + KENNZAHL_KOPF + \
            "| Beispiel: Antwortzeit | unter einer Minute | |\n"
        out = self.assertBlocked("messweg", text, 12, name="bausteine/24-wertekette.md")
        self.assertIn("messweg: Messweg fehlt: | Beispiel: Antwortzeit |", out)

    def test_leere_formen_gelten_als_leer(self):
        for leer in ["", "   ", "—", "–", "-", "…", "offen", "Offen", "[offen]", "`offen`"]:
            with self.subTest(leer=leer):
                text = kopf("24-wertekette") + KENNZAHL_KOPF + f"| Beispiel: Antwortzeit | kurz | {leer} |\n"
                self.assertBlocked("messweg", text, 9)

    def test_fehlende_zelle_gilt_als_leer(self):
        self.assertBlocked("messweg", kopf("06-abnahme") + KENNZAHL_KOPF + "| Beispiel: Quote | hoch |\n", 9)

    def test_mit_messweg_geht_durch(self):
        text = kopf("24-wertekette") + "\n# Wertekette\n\n" + KENNZAHL_KOPF + \
            "| Beispiel: Antwortzeit | kurz | Zeitstempel im Beispiel-Protokoll auswerten |\n" \
            "| Beispiel: Quote | hoch | offen bis zur Klärung mit dem Beispielkunden |\n"
        self.assertPasses("messweg", text)

    def test_zeile_ohne_kennzahl_kein_befund(self):
        text = kopf("24-wertekette") + KENNZAHL_KOPF + "| | kurz | |\n| — | kurz | — |\n"
        self.assertPasses("messweg", text)

    def test_tabelle_ohne_spalte_messweg_blockiert_an_kopfzeile(self):
        text = kopf("24-wertekette") + "\n" + "| Kennzahl | Zielwert |\n|---|---|\n| Beispiel: Quote | hoch |\n"
        out = self.assertBlocked("messweg", text, 8)
        self.assertIn("messweg: Spalte Messweg fehlt: | Kennzahl | Zielwert |", out)
        self.assertEqual(out.count("\n"), 1)

    def test_tabelle_ohne_kennzahl_wird_nicht_geprueft(self):
        self.assertPasses("messweg", kopf("06-abnahme") + "| Prüfung | Ergebnis |\n|---|---|\n| Beispiel | |\n")

    def test_06_abnahme_wird_geprueft(self):
        self.assertBlocked("messweg", kopf("06-abnahme") + KENNZAHL_KOPF + "| Beispiel: Quote | hoch | |\n", 9)

    def test_spaltenkopf_gross_klein_und_leerraum_egal(self):
        text = kopf("24-wertekette") + "|  KENNZAHL  | messweg |\n|:--|--:|\n| Beispiel: Quote |  |\n"
        self.assertBlocked("messweg", text, 9)

    def test_eingerueckte_tabelle_zaehlt(self):
        text = kopf("24-wertekette") + "   | Kennzahl | Messweg |\n   |---|---|\n   | Beispiel: Quote | |\n"
        self.assertBlocked("messweg", text, 9)

    def test_baustein_aus_kopf_nicht_aus_dateiname(self):
        schlecht = KENNZAHL_KOPF + "| Beispiel: Quote | hoch | |\n"
        self.assertPasses("messweg", kopf("05-ablauf") + schlecht, name="bausteine/24-wertekette.md")
        self.assertBlocked("messweg", kopf("24-wertekette") + schlecht, 9, name="bausteine/notiz.md")

    def test_baustein_wert_wie_yaml(self):
        # Ein YAML-Kommentar hinter dem Wert schaltet das Gate nicht ab (Critic-Befund I-1).
        schlecht = "| Kennzahl | Zielwert |\n|---|---|\n| Beispiel: Quote | hoch |\n"
        for zeile in ["baustein: 24-wertekette # Werte", "baustein: 24-wertekette\t# Werte",
                      'baustein: "24-wertekette" # Werte', "baustein: '24-wertekette'",
                      "baustein:   24-wertekette   "]:
            with self.subTest(zeile=zeile):
                self.assertBlocked("messweg", f"---\n{zeile}\n---\n" + schlecht, 4)
        for zeile in ["baustein: # 24-wertekette", "baustein: 24-wertekette#Werte",
                      'baustein: "24-wertekette # Werte"']:
            with self.subTest(zeile=zeile):
                self.assertPasses("messweg", f"---\n{zeile}\n---\n" + schlecht)

    def test_datei_ohne_baustein_im_kopf(self):
        schlecht = KENNZAHL_KOPF + "| Beispiel: Quote | hoch | |\n"
        self.assertPasses("messweg", schlecht, name="bausteine/24-wertekette.md")
        self.assertPasses("messweg", "---\nstand: vorlage\n---\n" + schlecht, name="bausteine/24-wertekette.md")
        # `baustein:` außerhalb des Kopfs zählt nicht.
        self.assertPasses("messweg", "baustein: 24-wertekette\n\n" + schlecht)

    def test_tabelle_im_kommentar_oder_codeblock_wird_nicht_geprueft(self):
        schlecht = KENNZAHL_KOPF + "| Beispiel: Quote | hoch | |\n"
        self.assertPasses("messweg", kopf("24-wertekette") + "<!--\n" + schlecht + "-->\n")
        self.assertPasses("messweg", kopf("24-wertekette") + "```\n" + schlecht + "```\n")

    def test_ohne_trennzeile_keine_tabelle(self):
        self.assertPasses("messweg", kopf("24-wertekette") + "| Kennzahl | Messweg |\n| Beispiel: Quote | |\n")

    def test_zwei_tabellen_getrennt_durch_leerzeile(self):
        text = kopf("24-wertekette") + KENNZAHL_KOPF + "| Beispiel: A | x | Protokoll |\n\n" + \
            "| Kennzahl | Zielwert |\n|---|---|\n"
        self.assertBlocked("messweg", text, 11)


# --- fallback ------------------------------------------------------------------------------------

MODELL_KOPF = "| Arbeitsschritt | Modell | Fallback | Umschaltung |\n|---|---|---|---|\n"


class TestFallback(GateTestCase):
    def test_modell_ohne_fallback_blockiert(self):
        text = kopf("17-komponenten") + "\n# Komponenten\n\n" + MODELL_KOPF + \
            "| Beispiel: Anfrage einordnen | Beispielmodell A | | |\n"
        out = self.assertBlocked("fallback", text, 12)
        self.assertIn("fallback: Fallback fehlt: | Beispiel: Anfrage einordnen |", out)

    def test_leere_formen_gelten_als_leer(self):
        for leer in ["", "—", "–", "-", "…", "offen", "[offen]"]:
            with self.subTest(leer=leer):
                text = kopf("14-betrieb-uebergabe") + MODELL_KOPF + f"| Beispiel | Beispielmodell A | {leer} | |\n"
                self.assertBlocked("fallback", text, 9)

    def test_anhalten_statt_umschalten_geht_durch(self):
        text = kopf("17-komponenten") + MODELL_KOPF + \
            "| Beispiel: Anfrage einordnen | Beispielmodell A | anhalten statt umschalten | — |\n" \
            "| Beispiel: Antwort entwerfen | Beispielmodell A | Beispielmodell B | nach drei Fehlern |\n"
        self.assertPasses("fallback", text)

    def test_zeile_ohne_modell_kein_befund(self):
        text = kopf("17-komponenten") + MODELL_KOPF + "| Beispiel: Ablage | | | |\n| Beispiel: Versand | — | | |\n"
        self.assertPasses("fallback", text)

    def test_tabelle_ohne_spalte_fallback_blockiert_an_kopfzeile(self):
        text = kopf("14-betrieb-uebergabe") + "| Arbeitsschritt | Modell |\n|---|---|\n| Beispiel | Beispielmodell A |\n"
        out = self.assertBlocked("fallback", text, 7)
        self.assertIn("fallback: Spalte Fallback fehlt: | Arbeitsschritt | Modell |", out)

    def test_nur_in_14_und_17(self):
        schlecht = MODELL_KOPF + "| Beispiel | Beispielmodell A | | |\n"
        self.assertBlocked("fallback", kopf("14-betrieb-uebergabe") + schlecht, 9)
        self.assertPasses("fallback", kopf("24-wertekette") + schlecht, name="bausteine/17-komponenten.md")
        self.assertPasses("fallback", schlecht, name="bausteine/17-komponenten.md")
        # messweg und fallback prüfen je ihre eigenen Bausteine.
        self.assertPasses("messweg", kopf("17-komponenten") + schlecht)


# --- bias ----------------------------------------------------------------------------------------

BIAS_KOPF = "| Arbeitsschritt | Modell | Fallback | Bias-Prüfung | Umschaltung |\n|---|---|---|---|---|\n"
BIAS_GUT = "Beispiel: Prüffälle mit Mails in einfacher Sprache, gegen Modell A und B"


# „nicht relevant“ in Hervorhebung, Klammer, nach Gedankenstrich oder mit geschütztem Leerzeichen.
AUSNAHME_FORMEN = ["**nicht relevant**", "nicht\u00a0relevant", "_nicht relevant_", "`nicht relevant`",
                   "*Nicht relevant*", "(nicht relevant)", "– nicht relevant", "~~nicht relevant~~",
                   "- nicht relevant", "[nicht relevant]",
                   # Anführungszeichen, Zitat, vorangestellter Text: kein Zeichen am Zellanfang zählt.
                   "> nicht relevant", "«nicht relevant»", "„nicht relevant“", '"nicht relevant"',
                   "Merkmal X: nicht relevant",
                   # Jedes Vorkommen braucht seine Begründung.
                   "Merkmal X: nicht relevant, weil Beispiel; Merkmal Y: nicht relevant",
                   # Bindestrich und unsichtbares Leerzeichen zwischen den Wörtern.
                   "nicht-relevant", "nicht\u200brelevant"]
# Nur blockierend: Das „weil“ gilt nur bis zum nächsten Vorkommen, ein angehängtes hilft dem ersten nicht.
NUR_BLOCKIEREND = ["Merkmal X: nicht relevant; Merkmal Y: nicht relevant, weil Beispiel"]


def bias_zeile(bias, modell="Beispielmodell A"):
    return f"| Beispiel: Anfrage einordnen | {modell} | Beispielmodell B | {bias} | nach drei Fehlern |\n"


class TestBias(GateTestCase):
    def test_leere_bias_pruefung_blockiert(self):
        for leer in ["", "offen", "—"]:
            with self.subTest(leer=leer):
                text = kopf("14-betrieb-uebergabe") + BIAS_KOPF + bias_zeile(BIAS_GUT) + bias_zeile(leer)
                out = self.assertBlocked("bias", text, 10)
                self.assertIn(":10: bias: Bias-Prüfung fehlt: | Beispiel: Anfrage einordnen |", out)
                self.assertNotIn(":9: bias:", out)

    def test_tabelle_ohne_spalte_bias_pruefung_blockiert_an_kopfzeile(self):
        text = kopf("17-komponenten") + "\n# Komponenten\n\n" + MODELL_KOPF + \
            "| Beispiel | Beispielmodell A | Beispielmodell B | — |\n"
        out = self.assertBlocked("bias", text, 10)
        self.assertIn("bias: Spalte Bias-Prüfung fehlt: | Arbeitsschritt | Modell | Fallback |", out)

    def test_nicht_relevant_ohne_begruendung_blockiert(self):
        for zelle in ["nicht relevant", "Nicht relevant, weil", "NICHT RELEVANT weil ", "nicht relevant – weil."]:
            with self.subTest(zelle=zelle):
                text = kopf("17-komponenten") + BIAS_KOPF + bias_zeile(zelle)
                out = self.assertBlocked("bias", text, 9)
                self.assertIn(":9: bias: Begründung fehlt: | Beispiel: Anfrage einordnen |", out)

    def test_hervorgehobenes_nicht_relevant_ohne_begruendung_blockiert(self):
        # Auch ein „weil“, auf das nur die schließende Hervorhebung folgt, ist keine Begründung.
        for zelle in AUSNAHME_FORMEN + NUR_BLOCKIEREND + ["_nicht relevant, weil_",
                                                          "**nicht relevant, weil**"]:
            with self.subTest(zelle=zelle):
                text = kopf("17-komponenten") + BIAS_KOPF + bias_zeile(zelle)
                out = self.assertBlocked("bias", text, 9)
                self.assertIn(":9: bias: Begründung fehlt: ", out)

    def test_hervorgehobenes_nicht_relevant_mit_begruendung_geht_durch(self):
        for zelle in AUSNAHME_FORMEN:
            for begruendung in [", weil nur Ziffern gelesen werden (Beispiel)",
                                " weil\u00a0Beispiel"]:
                with self.subTest(zelle=zelle, begruendung=begruendung):
                    text = kopf("17-komponenten") + BIAS_KOPF + bias_zeile(zelle + begruendung)
                    self.assertPasses("bias", text)

    def test_ausgefuellt_und_begruendet_geht_durch(self):
        for zelle in [BIAS_GUT, "nicht relevant, weil nur Ziffern abgeschrieben werden (Beispiel)",
                      "Nicht relevant weil Beispiel"]:
            with self.subTest(zelle=zelle):
                self.assertPasses("bias", kopf("14-betrieb-uebergabe") + BIAS_KOPF + bias_zeile(zelle))

    def test_zeile_ohne_modell_kein_befund(self):
        text = kopf("17-komponenten") + BIAS_KOPF + bias_zeile("", modell="—") + \
            bias_zeile("nicht relevant", modell="") + bias_zeile("offen", modell="—")
        self.assertPasses("bias", text)

    def test_nur_in_14_und_17(self):
        schlecht = BIAS_KOPF + bias_zeile("") + bias_zeile("nicht relevant") + \
            "\n| Arbeitsschritt | Modell |\n|---|---|\n| Beispiel | Beispielmodell A |\n"
        self.assertBlocked("bias", kopf("14-betrieb-uebergabe") + schlecht, 9)
        self.assertPasses("bias", kopf("24-wertekette") + schlecht, name="bausteine/17-komponenten.md")
        self.assertPasses("bias", kopf("06-abnahme") + schlecht)
        self.assertPasses("bias", schlecht, name="bausteine/14-betrieb-uebergabe.md")

    def test_bias_und_fallback_getrennt(self):
        # Fehlende Bias-Prüfung ist kein fallback-Befund, fehlender Fallback kein bias-Befund.
        self.assertPasses("fallback", kopf("17-komponenten") + BIAS_KOPF + bias_zeile(""))
        text = kopf("17-komponenten") + BIAS_KOPF + \
            f"| Beispiel | Beispielmodell A | | {BIAS_GUT} | |\n"
        self.assertPasses("bias", text)
        self.assertBlocked("fallback", text, 9)


# --- termin --------------------------------------------------------------------------------------

TERMIN_KOPF = "| Termin | Datum | Quelle | Folge bei Überschreitung |\n|---|---|---|---|\n"
ZULIEFERUNG_KOPF = "| Zulieferung | von wem | bis wann | Folge, wenn sie fehlt |\n|---|---|---|---|\n"
# Die vier Quellen, wie sie im Baustein stehen können: danach darf Text folgen.
QUELLEN_GUT = ["Vertrag (Abschnitt 4)", "gesetz", "Ereignis: Messe", "Wunsch des Auftraggebers",
               "WUNSCH", "**Vertrag** mit der Beispielfirma", "„Wunsch“ der Beispielfirma",
               # „offen“ nur als Teil eines Worts, „Annahme“ nur als Wort, nicht als Markierung.
               "Ereignis: Tag der offenen Tür", "Vertrag: Annahme des Angebots am 01.02.2027",
               "Vertrag [gemessen]"]
# Die Quelle beginnt richtig, sagt aber selbst, dass sie unsicher ist.
QUELLEN_UNKLAR = ["Vertrag?", "Vertrag [offen]", "Vertrag ([offen: bestätigen])", "Wunsch oder Vertrag?",
                  "Wunsch oder Vertrag? unklar", "Vertrag (?)", "Gesetz `offen`", "Ereignis, Tag offen",
                  "Vertrag [Annahme]", "Vertrag [Annahme: laut Beispielfirma]", "Wunsch `Annahme`"]
# „bis wann“ ohne Datum und ohne Termin der Termintabelle.
BIS_WANN_OHNE_DATUM = ["bald", "im Herbst", "tbd", "Ende Juli 2027", "KW 12", "1.12.2026",
                       "vor der Abnahme", "zwei Wochen vor Go-lives"]
BIS_WANN_UNKLAR = ["?", "15.12.2026?", "15.12.2026 [offen]", "[offen: Tag]", "Tag offen",
                   "zwei Wochen vor Go-live?"]
# Spalte Datum (Runde 3): ein Tag wie in 0004 oder ausdrücklich offen — nichts dazwischen.
DATUM_OHNE_TAG = ["im Herbst", "Q4", "bald", "März 2027", "Ende Juli", "KW 12", "1.10.2027", "tbd"]
DATUM_UNKLAR = ["01.10.2027?", "01.10.2027 [offen]", "?", "Tag offen"]
DATUM_GUT = ["offen", "—", "[offen]", "", "01.10.2027", "2027-10-01", "spätestens 01.10.2027",
             "01.10.2027 [Annahme]"]
# Datum wie in 0004 oder ein Termin der Termintabelle („Go-live“ steht dort, mit Tag).
BIS_WANN_GUT = ["15.12.2026", "2026-12-15", "bis 15.12.2026", "15.12.2026 [Annahme]",
                "2 Wochen vor Go-live", "zwei Wochen vor go-live", "vor **Go-live**", "Go-live"]
# Keine der vier am Anfang, oder das Wort ist nur der Anfang eines anderen.
QUELLEN_UNBEKANNT = ["Bauchgefühl", "laut Vertrag", "Kunde", "vertraglich", "Gesetzt vom Kunden",
                     "Wunschtermin", "Ereignisse offen"]


def termin_zeile(quelle, datum="01.03.2027", termin="Beispiel: Abnahme"):
    return f"| {termin} | {datum} | {quelle} | Beispiel: Abnahme verschiebt sich |\n"


def zulieferung_zeile(bis, was="Beispiel: Testdaten"):
    return f"| {was} | Beispielfirma | {bis} | Beispiel: Test nur mit künstlichen Daten |\n"


class TestTermin(GateTestCase):
    def test_datum_ohne_quelle_blockiert(self):
        for leer in ["", "offen", "—"]:
            with self.subTest(leer=leer):
                text = kopf("09-zulieferungen") + TERMIN_KOPF + termin_zeile("Vertrag (Abschnitt 4)") + \
                    termin_zeile(leer)
                out = self.assertBlocked("termin", text, 10)
                self.assertIn(":10: termin: Quelle fehlt: | Beispiel: Abnahme | 01.03.2027 |", out)
                self.assertNotIn(":9: termin:", out)
                self.assertEqual(len(out.splitlines()), 1, out)

    def test_quelle_unbekannt_blockiert(self):
        for quelle in QUELLEN_UNBEKANNT:
            with self.subTest(quelle=quelle):
                text = kopf("09-zulieferungen") + "\n# Zulieferungen\n\n" + TERMIN_KOPF + \
                    termin_zeile(quelle)
                out = self.assertBlocked("termin", text, 12)
                self.assertIn(f":12: termin: Quelle unbekannt: | Beispiel: Abnahme | 01.03.2027 | "
                              f"{quelle} |", out)

    def test_tabelle_mit_datum_ohne_spalte_quelle_blockiert_an_kopfzeile(self):
        text = kopf("09-zulieferungen") + "| Termin | Datum | Folge |\n|---|---|---|\n" \
            "| Beispiel: Abnahme | 01.03.2027 | Beispiel |\n"
        out = self.assertBlocked("termin", text, 7)
        self.assertIn("termin: Spalte Quelle fehlt: | Termin | Datum | Folge |", out)

    def test_zulieferung_ohne_bis_wann_blockiert(self):
        for leer in ["", "offen", "—"]:
            with self.subTest(leer=leer):
                text = kopf("09-zulieferungen") + ZULIEFERUNG_KOPF + zulieferung_zeile("15.12.2026") + \
                    zulieferung_zeile(leer)
                out = self.assertBlocked("termin", text, 10)
                self.assertIn(":10: termin: bis wann fehlt: | Beispiel: Testdaten | Beispielfirma |", out)
                self.assertNotIn(":9: termin:", out)

    def test_tabelle_mit_zulieferung_ohne_spalte_bis_wann_blockiert_an_kopfzeile(self):
        text = kopf("09-zulieferungen") + "| Zulieferung | von wem | Bis |\n|---|---|---|\n" \
            "| Beispiel: Testdaten | Beispielfirma | 15.12.2026 |\n"
        out = self.assertBlocked("termin", text, 7)
        self.assertIn("termin: Spalte bis wann fehlt: | Zulieferung | von wem | Bis |", out)

    def test_quelle_unklar_blockiert(self):
        for quelle in QUELLEN_UNKLAR:
            with self.subTest(quelle=quelle):
                text = kopf("09-zulieferungen") + TERMIN_KOPF + termin_zeile("Vertrag") + \
                    termin_zeile(quelle)
                out = self.assertBlocked("termin", text, 10)
                self.assertEqual(out.splitlines(), [
                    f"{self.tmp}/bausteine/99-beispiel.md:10: termin: Quelle unklar: "
                    f"| Beispiel: Abnahme | 01.03.2027 | {quelle} | Beispiel: Abnahme verschiebt sich |"])

    def bis_wann_text(self, bis_wann, termin="Go-live", datum="01.03.2027"):
        # Zeile 9: Termin, Zeile 13: Zulieferung.
        return (kopf("09-zulieferungen") + TERMIN_KOPF +
                termin_zeile("Vertrag", termin=termin, datum=datum) +
                "\n" + ZULIEFERUNG_KOPF + zulieferung_zeile(bis_wann))

    def test_bis_wann_ohne_datum_blockiert(self):
        for bis_wann in BIS_WANN_OHNE_DATUM:
            with self.subTest(bis_wann=bis_wann):
                out = self.assertBlocked("termin", self.bis_wann_text(bis_wann), 13)
                self.assertEqual(len(out.splitlines()), 1, out)
                self.assertIn(f":13: termin: bis wann ohne Datum: | Beispiel: Testdaten | Beispielfirma "
                              f"| {bis_wann} |", out)

    def test_bis_wann_unklar_blockiert(self):
        for bis_wann in BIS_WANN_UNKLAR:
            with self.subTest(bis_wann=bis_wann):
                out = self.assertBlocked("termin", self.bis_wann_text(bis_wann), 13)
                self.assertEqual(len(out.splitlines()), 1, out)
                self.assertIn(":13: termin: bis wann unklar: | Beispiel: Testdaten |", out)

    def test_bis_wann_mit_datum_oder_termin_geht_durch(self):
        for bis_wann in BIS_WANN_GUT:
            with self.subTest(bis_wann=bis_wann):
                self.assertPasses("termin", self.bis_wann_text(bis_wann))

    def test_relativer_termin_nur_wenn_er_in_der_termintabelle_steht(self):
        relativ = "zwei Wochen vor Go-live"
        self.assertPasses("termin", self.bis_wann_text(relativ))
        # Go-live ist kein Termin der Tabelle, steht nur im Fließtext oder ohne Datumsspalte.
        self.assertBlocked("termin", self.bis_wann_text(relativ, termin="Abnahme"), 13)
        nur_text = kopf("09-zulieferungen") + "Go-live ist geplant.\n\n" + ZULIEFERUNG_KOPF + \
            zulieferung_zeile(relativ)
        self.assertBlocked("termin", nur_text, 11)
        ohne_datum = kopf("09-zulieferungen") + "| Termin | Folge |\n|---|---|\n| Go-live | x |\n\n" + \
            ZULIEFERUNG_KOPF + zulieferung_zeile(relativ)
        self.assertBlocked("termin", ohne_datum, 13)
        # Ein Termin, dessen Zelle leer ist, zählt nicht.
        self.assertBlocked("termin", self.bis_wann_text("vor —", termin="—"), 13)

    def test_ziffern_im_relativen_termin_brauchen_ihre_markierung(self):
        # Das Gate zahl gilt auch hier: „2 Wochen“ ist eine Zahl.
        text = self.bis_wann_text("2 Wochen vor Go-live")
        self.assertPasses("termin", text)
        self.assertBlocked("zahl", text, 13)
        self.assertPasses("zahl", self.bis_wann_text("zwei Wochen vor Go-live"))

    def test_vier_quellen_gehen_durch(self):
        for quelle in QUELLEN_GUT:
            with self.subTest(quelle=quelle):
                self.assertPasses("termin", kopf("09-zulieferungen") + TERMIN_KOPF + termin_zeile(quelle))

    def test_zeile_ohne_datum_oder_zulieferung_kein_befund(self):
        text = kopf("09-zulieferungen") + TERMIN_KOPF + termin_zeile("", datum="—") + \
            termin_zeile("offen", datum="") + termin_zeile("Bauchgefühl", datum="offen") + "\n" + \
            ZULIEFERUNG_KOPF + zulieferung_zeile("", was="—") + zulieferung_zeile("offen", was="")
        self.assertPasses("termin", text)

    def test_nur_in_09(self):
        schlecht = TERMIN_KOPF + termin_zeile("") + termin_zeile("Bauchgefühl") + "\n" + \
            ZULIEFERUNG_KOPF + zulieferung_zeile("") + "\n| Termin | Datum |\n|---|---|\n| X | 01.03.2027 |\n"
        out = self.assertBlocked("termin", kopf("09-zulieferungen") + schlecht, 9)
        self.assertEqual(len(out.splitlines()), 4, out)
        self.assertPasses("termin", kopf("14-betrieb-uebergabe") + schlecht,
                          name="bausteine/09-zulieferungen.md")
        self.assertPasses("termin", kopf("21-aufwand-kalkulation") + schlecht)
        self.assertPasses("termin", schlecht, name="bausteine/09-zulieferungen.md")

    def test_datum_braucht_weiter_seine_markierung(self):
        # Das Gate zahl gilt weiter: ein Datum außerhalb der Form aus 0004 ist eine Zahl. Seit
        # Runde 3 blockiert termin es in der Spalte Datum außerdem als „Datum ohne Tag“.
        text = kopf("09-zulieferungen") + TERMIN_KOPF + termin_zeile("Wunsch der Beispielfirma",
                                                                     datum="März 2027")
        self.assertIn(":9: termin: Datum ohne Tag: ", self.assertBlocked("termin", text, 9))
        self.assertBlocked("zahl", text, 9)
        self.assertPasses("zahl", text.replace("März 2027", "März 2027 [offen]"))
        self.assertPasses("zahl", text.replace("März 2027", "31.03.2027"))
        self.assertPasses("termin", text.replace("März 2027", "31.03.2027"))

    def test_datum_ohne_tag_blockiert(self):
        for datum in DATUM_OHNE_TAG:
            with self.subTest(datum=datum):
                text = kopf("09-zulieferungen") + TERMIN_KOPF + termin_zeile("Vertrag", datum=datum)
                out = self.assertBlocked("termin", text, 9)
                self.assertEqual(out.splitlines(), [
                    f"{self.tmp}/bausteine/99-beispiel.md:9: termin: Datum ohne Tag: "
                    f"| Beispiel: Abnahme | {datum} | Vertrag | Beispiel: Abnahme verschiebt sich |"])

    def test_datum_unklar_blockiert(self):
        for datum in DATUM_UNKLAR:
            with self.subTest(datum=datum):
                text = kopf("09-zulieferungen") + TERMIN_KOPF + termin_zeile("Vertrag", datum=datum)
                out = self.assertBlocked("termin", text, 9)
                self.assertEqual(len(out.splitlines()), 1, out)
                self.assertIn(":9: termin: Datum unklar: ", out)

    def test_datum_mit_tag_oder_offen_geht_durch(self):
        # Ein ehrlich offener Termin bleibt erlaubt; seine Quelle wird dann nicht geprüft.
        for datum in DATUM_GUT:
            with self.subTest(datum=datum):
                text = kopf("09-zulieferungen") + TERMIN_KOPF + termin_zeile("Vertrag", datum=datum)
                self.assertPasses("termin", text)

    def test_relatives_bis_wann_nur_auf_termin_mit_tag(self):
        # `vor Go-live` zählt nur, wenn Go-live selbst einen Tag hat (Parent-Befund Runde 3).
        self.assertPasses("termin", self.bis_wann_text("vor Go-live", datum="01.10.2027"))
        for datum in ["offen", "—", "[offen]", ""]:
            with self.subTest(datum=datum):
                out = self.assertBlocked("termin", self.bis_wann_text("vor Go-live", datum=datum), 13)
                self.assertEqual(len(out.splitlines()), 1, out)
                self.assertIn(":13: termin: bis wann ohne Datum: ", out)
        for datum in ["im Herbst", "01.10.2027?"]:
            with self.subTest(datum=datum):
                out = self.assertBlocked("termin", self.bis_wann_text("vor Go-live", datum=datum), 13)
                self.assertIn(":9: termin: Datum ", out)
                self.assertIn(":13: termin: bis wann ohne Datum: ", out)


# --- Vorlage -------------------------------------------------------------------------------------

class TestVorlage(GateTestCase):
    def test_vorlage_besteht_alle_sechs_gates(self):
        for gate in ALLE_GATES:
            with self.subTest(gate=gate):
                code, out, err = run_gate(gate, VORLAGE)
                self.assertEqual(code, 0, out + err)

    def test_vorlage_hat_leere_tabellen_mit_festen_spalten(self):
        soll = {
            "06-abnahme": "| Kennzahl | Zielwert | Messweg |",
            "24-wertekette": "| Kennzahl | Zielwert | Messweg |",
            "14-betrieb-uebergabe": "| Arbeitsschritt | Modell | Fallback | Bias-Prüfung | Umschaltung |",
            "17-komponenten": "| Arbeitsschritt | Modell | Fallback | Bias-Prüfung | Umschaltung |",
            "09-zulieferungen": "| Zulieferung | von wem | bis wann | Folge, wenn sie fehlt |",
            # 0008; in 24 steht die Wertetabelle davor (test_vorlage_24_wertetabelle_...).
            "26-werte-im-system": "| EVR | Wert | Anforderung | Bedrohung | Gegenmaßnahme | "
                                  "gehalten durch | Schaden | Kennzahl | Zielwert | Messweg |",
            "27-prompt-spezifikation": "| Wert | Haltung | Prüffrage |",
        }
        for name, kopfzeile in soll.items():
            with self.subTest(baustein=name):
                with open(os.path.join(VORLAGE, "bausteine", name + ".md"), encoding="utf-8") as fh:
                    lines = fh.read().rstrip("\n").split("\n")
                # Kopf- und Trennzeile als letzte Zeilen, keine Datenzeile.
                self.assertEqual(lines[-2], kopfzeile)
                self.assertRegex(lines[-1], r"^\|(---\|)+$")

    def test_vorlagentabelle_wird_vom_gate_erkannt(self):
        # Eine Datenzeile ohne Messweg/Fallback in einer Kopie der Vorlage blockiert.
        for gate, name, zeile in [
            ("messweg", "06-abnahme", "| Beispiel: Quote | hoch | |\n"),
            ("messweg", "24-wertekette", "| Beispiel: Quote | hoch | |\n"),
            ("fallback", "14-betrieb-uebergabe", "| Beispiel | Beispielmodell A | | |\n"),
            ("fallback", "17-komponenten", "| Beispiel | Beispielmodell A | | |\n"),
            ("bias", "14-betrieb-uebergabe", "| Beispiel | Beispielmodell A | Beispielmodell B | | |\n"),
            ("bias", "17-komponenten", "| Beispiel | Beispielmodell A | Beispielmodell B | | |\n"),
            ("termin", "09-zulieferungen", "| Beispiel: Testdaten | Beispielfirma | | |\n"),
            # 0008: Baustein 26, je eine leere Pflichtzelle.
            ("messweg", "26-werte-im-system",
             "| E1 | Beispiel | Beispiel | Beispiel | Beispiel | code | ja | Beispiel | keine | |\n"),
            ("evr-vollstaendig", "26-werte-im-system",
             "| E1 | Beispiel | Beispiel | | Beispiel | code | ja | Beispiel | keine | Beispiel |\n"),
            ("gehalten-durch", "26-werte-im-system",
             "| E1 | Beispiel | Beispiel | Beispiel | Beispiel | prompt | ja | Beispiel | keine | "
             "Beispiel |\n"),
        ]:
            with self.subTest(baustein=name):
                with open(os.path.join(VORLAGE, "bausteine", name + ".md"), encoding="utf-8") as fh:
                    text = fh.read()
                nr = text.count("\n") + 1
                self.assertBlocked(gate, text + zeile, nr, name=f"kopie/{name}.md")


    def test_vorlage_09_hat_beide_tabellen_leer_mit_gate_kommentar(self):
        with open(os.path.join(VORLAGE, "bausteine", "09-zulieferungen.md"), encoding="utf-8") as fh:
            lines = fh.read().rstrip("\n").split("\n")
        for kopfzeile in ("| Termin | Datum | Quelle | Folge bei Überschreitung |",
                          "| Zulieferung | von wem | bis wann | Folge, wenn sie fehlt |"):
            with self.subTest(kopfzeile=kopfzeile):
                i = lines.index(kopfzeile)
                self.assertRegex(lines[i + 1], r"^\|(---\|)+$")
                # keine Datenzeile; darüber die Kommentarzeile mit dem Namen des Gates
                self.assertFalse(lines[i + 2:i + 3] and lines[i + 2].startswith("|"))
                self.assertRegex(lines[i - 1], r"^<!-- .*Gate termin .*-->$")

    def test_vorlage_24_wertetabelle_wird_vom_gate_erkannt(self):
        # 0008: eine Zeile ohne Rang direkt unter der Trennzeile der Wertetabelle blockiert.
        with open(os.path.join(VORLAGE, "bausteine", "24-wertekette.md"), encoding="utf-8") as fh:
            text = fh.read()
        kopfzeile = "| Wert | Rang | Begründung |\n|---|---|---|\n"
        self.assertEqual(text.count(kopfzeile), 1)
        nr = text[:text.index(kopfzeile)].count("\n") + 3
        kopie = text.replace(kopfzeile, kopfzeile + "| Beispiel: Richtigkeit | | Beispiel |\n")
        out = self.assertBlocked("rangfolge-vollstaendig", kopie, nr, name="kopie/24-wertekette.md")
        self.assertIn(f":{nr}: rangfolge-vollstaendig: Rang fehlt: ", out)

    def test_termintabelle_der_vorlage_wird_vom_gate_erkannt(self):
        # Eine Zeile mit Datum ohne Quelle direkt unter der Trennzeile der Termintabelle blockiert.
        with open(os.path.join(VORLAGE, "bausteine", "09-zulieferungen.md"), encoding="utf-8") as fh:
            text = fh.read()
        kopfzeile = "| Termin | Datum | Quelle | Folge bei Überschreitung |\n|---|---|---|---|\n"
        self.assertEqual(text.count(kopfzeile), 1)
        nr = text[:text.index(kopfzeile)].count("\n") + 3
        kopie = text.replace(kopfzeile, kopfzeile + termin_zeile(""))
        out = self.assertBlocked("termin", kopie, nr, name="kopie/09-zulieferungen.md")
        self.assertIn(f":{nr}: termin: Quelle fehlt: ", out)



# --- glossar fehlt (Entscheidung 0005) -----------------------------------------------------------

BEISPIEL_BAUSTEINE = os.path.join(ROOT, "tests", "beispiel", "documents", "bausteine")
EINORDNUNG = ("29-einordnung-ai-act.md", "30-einordnung-kurz.md")


class TestGlossarFehlt(GateTestCase):
    """`alle` ohne auffindbares Glossar und ohne --glossar: das Gate glossar entfällt mit Hinweis auf
    stderr (0005). Das erfundene Vorhaben hat nur 29 und 30, kopiert aus tests/beispiel, kein
    Glossar — wie classify an einem Bestandssystem ohne create-Lauf."""

    def setUp(self):
        super().setUp()
        self.assertIsNone(glossar_oberhalb(os.path.join(self.tmp, "x.md")),
                          "über dem Temp-Verzeichnis liegt eine glossar.md")
        self.pfade = []
        for name in EINORDNUNG:
            with open(os.path.join(BEISPIEL_BAUSTEINE, name), encoding="utf-8") as fh:
                self.pfade.append(self.write(fh.read(), f"documents/bausteine/{name}"))

    def test_classify_ohne_glossar_exit_0_mit_hinweis(self):
        code, out, err = run_gate("alle", *self.pfade)
        self.assertEqual((code, out), (0, ""), err)
        self.assertIn("gates.py: glossar: entfällt — kein Glossar gefunden", err)

    def test_befund_der_uebrigen_gates_bleibt_exit_1(self):
        zahl = self.write(kopf("01-zweck") + "\nEs geht um 12 Anfragen.\n",
                          "documents/bausteine/01-zweck.md")
        code, out, err = run_gate("alle", *self.pfade, zahl)
        self.assertEqual(code, 1, err)
        self.assertEqual(out, f"{zahl}:8: zahl: Es geht um 12 Anfragen.\n")
        self.assertIn("glossar: entfällt", err)

    def test_gate_glossar_allein_bleibt_exit_2(self):
        code, out, err = run_gate("glossar", self.pfade[0])
        self.assertEqual((code, out), (2, ""))
        self.assertIn("kein Glossar gefunden", err)
        self.assertNotIn("entfällt", err)

    def test_explizites_fehlendes_glossar_bleibt_exit_2(self):
        fehlt = os.path.join(self.tmp, "nicht", "da.md")
        code, out, err = run_gate("alle", "--glossar", fehlt, *self.pfade)
        self.assertEqual((code, out), (2, ""), err)
        self.assertIn(f"gates.py: glossar: Datei nicht lesbar: {fehlt}", err)
        self.assertNotIn("entfällt", err)

    def test_mit_glossar_blockiert_verstoss(self):
        self.write(GLOSSAR, "documents/glossar.md")
        path = self.write(kopf("01-zweck") + "\nDaten kommen aus Muster-CRM.\n",
                          "documents/bausteine/01-zweck.md")
        code, out, err = run_gate("alle", *self.pfade, path)
        self.assertEqual(code, 1, err)
        self.assertEqual(out, f"{path}:8: glossar: Muster-CRM → MusterCRM\n")
        self.assertNotIn("entfällt", err)

    def test_mit_glossar_sauberer_text_geht_durch(self):
        self.write(GLOSSAR, "documents/glossar.md")
        path = self.write(kopf("01-zweck") + "\nDaten kommen aus MusterCRM.\n",
                          "documents/bausteine/01-zweck.md")
        self.assertEqual(run_gate("alle", *self.pfade, path), (0, "", ""))


if __name__ == "__main__":
    unittest.main()
