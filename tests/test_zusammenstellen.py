"""Selbsttests des Zusammenstellens (scripts/zusammenstellen.py).

Vertrag: documents/decisions/0009-zusammenstellen.md, für die Bausteine 24, 26 und 27, ihre Gates
und den geplanten Halter mit Vorgang 0008-werte-im-system.md, für die Arbeitsfassung `intern`
0010-hooks-und-intern.md, für das Format `einseiter` (Einseiter) und den Dateinamen 0014-einseiter.md, für das Gate einordnung
(Bausteine 29 und 30) 0015-einordnung-ai-act.md, für das Feld `markierungen` (Lesehilfe und Ausblenden)
0016-markierungen-im-export.md, für HTML und PDF 0017-html-pdf-und-druckbild.md. Jede Prüfung —
Sicht, Leck (Gates und interne Begriffe), Sperrordner `bausteine` — wird gegen einen echten Verstoß
(Exit 1 bzw. 2, Befund an der Quellstelle, nichts geschrieben) und gegen einen sauberen Fall (Exit 0,
Markdown und HTML geschrieben, auf stderr nur der PDF-Hinweis, denn die Tests laufen ohne Browser im
PATH) geprüft. Ein Gate-Befund in `intern` warnt nur: Exit 0, Dateien geschrieben, Befund auf
stderr — dieselben Bausteine blockieren in jeder anderen Sicht.
Alle Inhalte sind erfunden und als Beispiel gedacht.
"""
import datetime
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCRIPT = os.path.join(ROOT, "scripts", "zusammenstellen.py")
sys.path.insert(0, os.path.join(ROOT, "scripts"))

import ausgabe_html  # noqa: E402  (HTML und PDF, 0017)
import zusammenstellen  # noqa: E402  (SICHTEN, warns_only, run und die Markierungsfunktionen)

GATES = os.path.join(ROOT, "scripts", "gates.py")
VORLAGE = os.path.join(ROOT, "vorlage")
BEISPIEL = os.path.join(ROOT, "tests", "beispiel")
DATUM = "2026-11-17"
# Kopfzeilen der festen Tabellen von 26 und 27 (Entscheidung 0008).
KOPF_26 = ("| EVR | Wert | Anforderung | Bedrohung | Gegenmaßnahme | gehalten durch | Schaden | "
           "Kennzahl | Zielwert | Messweg |")
KOPF_27 = "| Wert | Haltung | Prüffrage |"

GLOSSAR = (
    "# Glossar (Beispiel, erfunden)\n\n"
    "| Begriff | verbindliche Schreibweise | falsche Schreibweisen | Bedeutung |\n"
    "|---|---|---|---|\n"
    "| Beispielsystem | MusterCRM | Muster-CRM | Beispiel, erfunden |\n"
)

ALLE = "[intern, auftraggeber, endkunde]"


def baustein(kennung, rumpf, sichten=ALLE):
    """Ein Baustein im Vorlageformat: 5 Zeilen Kopf, Überschrift, Leitfragen-Kommentar, Rumpf."""
    return (f"---\nbaustein: {kennung}\nsichten: {sichten}\nleitfragen: [W1]\nstand: vorlage\n---\n"
            f"\n# Beispiel {kennung[3:]}\n\n<!--\nLeitfrage, erfunden: Was ist hier zu sagen?\n-->\n"
            f"\n{rumpf}\n")


# Zeile, in der der Rumpf in baustein() steht: Kopf 1–6, Leerzeile 7, Überschrift 8, Leerzeile 9,
# Kommentar 10–12, Leerzeile 13, Rumpf ab 14.
RUMPF_ZEILE = 14


# Ohne Browser im PATH (0017): kein PDF, ein Hinweis auf stderr. So hängt kein Test davon ab, ob
# auf dem Rechner oder im CI-Runner ein Chromium liegt; PDF-Tests setzen eine Attrappe in den PATH.
OHNE_BROWSER = dict(os.environ, PATH=os.devnull)
PDF_HINWEIS = ("zusammenstellen.py: pdf: entfällt — kein Browser im PATH (chromium, "
               "chromium-browser, google-chrome); das HTML ist geschrieben\n")


def run(*args, env=None):
    proc = subprocess.run([sys.executable, SCRIPT, *args], capture_output=True, text=True,
                          env=OHNE_BROWSER if env is None else env)
    return proc.returncode, proc.stdout, proc.stderr


def ausgaben(directory, name, endungen=(".md", ".html")):
    """Die Pfade der Ausgabe `<name>-<DATUM>` in `directory`, je Endung, in Schreibreihenfolge."""
    return [os.path.join(directory, f"{name}-{DATUM}{endung}") for endung in endungen]


def stdout_von(directory, name, endungen=(".md", ".html")):
    """stdout nach Exit 0: je geschriebene Datei ihr Pfad auf einer Zeile (0017)."""
    return "".join(path + "\n" for path in ausgaben(directory, name, endungen))


def dateien(name, endungen=(".md", ".html")):
    """Die Dateinamen der Ausgabe `<name>-<DATUM>`, sortiert wie `sorted(os.listdir(…))`."""
    return sorted(f"{name}-{DATUM}{endung}" for endung in endungen)


class ZusammenstellenTestCase(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp(prefix="zusammenstellen-test-")
        self.addCleanup(shutil.rmtree, self.tmp)
        self.d = os.path.join(self.tmp, "documents")
        self.out = os.path.join(self.tmp, "ausgabe-test")
        self.write("glossar.md", GLOSSAR)

    def write(self, name, text):
        path = os.path.join(self.d, name)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", encoding="utf-8") as fh:
            fh.write(text)
        return path

    def add(self, kennung, rumpf="Ein sauberer Satz als Beispiel.", sichten=ALLE):
        return self.write(f"bausteine/{kennung}.md", baustein(kennung, rumpf, sichten))

    def zusammenstellung(self, sicht, kennungen, titel="Beispielfassung", name=None):
        return self.write(f"zusammenstellungen/{name or sicht}.yaml",
                          f"# Beispiel, erfunden\ntitel: {titel}\nsicht: {sicht}\n"
                          f"bausteine: [{', '.join(kennungen)}]\n")

    def compose(self, yaml, *extra, ausgabe=None):
        return run(yaml, "--ausgabe", ausgabe or self.out, "--datum", DATUM, *extra)

    def assertNothingWritten(self, directory=None):
        directory = directory or self.out
        self.assertEqual(os.listdir(directory) if os.path.isdir(directory) else [], [])

    def assertBlocked(self, yaml, *needles):
        code, out, err = self.compose(yaml)
        self.assertEqual(code, 1, f"hätte blockieren müssen\n{out}{err}")
        for needle in needles:
            self.assertIn(needle, out)
        self.assertNothingWritten()
        return out

    def assertWritten(self, yaml, sicht):
        code, out, err = self.compose(yaml)
        self.assertEqual(code, 0, f"hätte schreiben müssen\n{out}{err}")
        self.assertEqual(err, PDF_HINWEIS, "ein sauberer Fall warnt nicht, nur der PDF-Hinweis")
        target = os.path.join(self.out, f"{sicht}-{DATUM}.md")
        self.assertEqual(out, stdout_von(self.out, sicht))
        self.assertEqual(sorted(os.listdir(self.out)), dateien(sicht))
        with open(target, encoding="utf-8") as fh:
            return fh.read()

    def assertWarnedInIntern(self, kennungen, *needles):
        """0010: In `intern` warnen die Gate-Befunde nur — Exit 0, Datei geschrieben, jeder Befund auf
        stderr, nichts davon auf stdout. Dieselben Bausteine blockieren in jeder anderen Sicht mit
        denselben Befunden auf stdout. Liefert stderr des Laufs für `intern`."""
        code, out, err = self.compose(self.zusammenstellung("intern", kennungen))
        target = os.path.join(self.out, f"intern-{DATUM}.md")
        self.assertEqual(code, 0, f"hätte schreiben und warnen müssen\n{out}{err}")
        self.assertEqual(out, stdout_von(self.out, "intern"))
        self.assertEqual(sorted(os.listdir(self.out)), dateien("intern"))
        for needle in needles:
            self.assertIn(needle, err)
        for path in ausgaben(self.out, "intern"):
            os.remove(path)
        for sicht in zusammenstellen.SICHTEN:
            if sicht != "intern":
                self.assertBlocked(self.zusammenstellung(sicht, kennungen), *needles)
        # Vor den Warnungen steht der PDF-Hinweis (0017); zurück kommen nur die Warnungen.
        self.assertTrue(err.startswith(PDF_HINWEIS), err)
        return err[len(PDF_HINWEIS):]


# --- Sichtprüfung --------------------------------------------------------------------------------

class TestSicht(ZusammenstellenTestCase):
    def test_interner_baustein_in_endkunde_blockiert(self):
        self.add("01-zweck")
        path = self.add("21-aufwand-kalkulation", "Ein Satz ohne interne Wörter.", "[intern]")
        yaml = self.zusammenstellung("endkunde", ["01-zweck", "21-aufwand-kalkulation"])
        self.assertBlocked(yaml, f"{path}:3: sicht: 21-aufwand-kalkulation nicht für endkunde")

    def test_alle_sichtverstoesse_werden_gemeldet(self):
        self.add("01-zweck")
        a = self.add("19-risiken-intern", sichten="[intern]")
        b = self.add("21-aufwand-kalkulation", sichten="[intern]")
        yaml = self.zusammenstellung("auftraggeber",
                                     ["19-risiken-intern", "01-zweck", "21-aufwand-kalkulation"])
        out = self.assertBlocked(yaml, f"{a}:3: sicht: 19-risiken-intern nicht für auftraggeber",
                                 f"{b}:3: sicht: 21-aufwand-kalkulation nicht für auftraggeber")
        self.assertEqual(out.count(": sicht: "), 2)

    def test_erlaubter_baustein_geht_durch(self):
        self.add("21-aufwand-kalkulation", "Ein Satz ohne interne Wörter.", "[intern]")
        self.assertWritten(self.zusammenstellung("intern", ["21-aufwand-kalkulation"]), "intern")


# --- Leckprüfung: interne Begriffe ---------------------------------------------------------------

class TestInternBegriffe(ZusammenstellenTestCase):
    def test_stundensatz_in_endkunde_blockiert_mit_quellzeile(self):
        self.add("01-zweck")
        path = self.add("02-nutzer", "Der Stundensatz liegt bei Beispielwert.")
        yaml = self.zusammenstellung("endkunde", ["01-zweck", "02-nutzer"])
        self.assertBlocked(yaml, f"{path}:{RUMPF_ZEILE}: intern-begriffe: Stundensatz: "
                                 "Der Stundensatz liegt bei Beispielwert.")

    def test_stundensatz_in_intern_geht_durch(self):
        self.add("02-nutzer", "Der Stundensatz liegt bei Beispielwert.")
        text = self.assertWritten(self.zusammenstellung("intern", ["02-nutzer"]), "intern")
        self.assertIn("Der Stundensatz liegt bei Beispielwert.", text)

    def test_gross_klein_egal_und_wortfolge(self):
        path = self.add("02-nutzer", "STUNDENSATZ als Beispiel.\n\nDas bleibt Nur  Intern, erfunden.")
        yaml = self.zusammenstellung("auftraggeber", ["02-nutzer"])
        self.assertBlocked(yaml, f"{path}:{RUMPF_ZEILE}: intern-begriffe: Stundensatz: ",
                           f"{path}:{RUMPF_ZEILE + 2}: intern-begriffe: nur intern: ")

    def test_nur_ganze_woerter(self):
        self.add("02-nutzer", "Der Stundensatzrechner und die Margenta-Farbe, nur international.")
        self.assertWritten(self.zusammenstellung("endkunde", ["02-nutzer"]), "endkunde")

    def test_unterstrich_hervorhebung_blockiert(self):
        path = self.add("02-nutzer", "Die _Marge_ beträgt Beispielwert.\n\n__Stundensatz__ als Beispiel.")
        self.assertBlocked(self.zusammenstellung("endkunde", ["02-nutzer"]),
                           f"{path}:{RUMPF_ZEILE}: intern-begriffe: Marge: ",
                           f"{path}:{RUMPF_ZEILE + 2}: intern-begriffe: Stundensatz: ")

    def test_hervorhebung_im_wort_blockiert(self):
        path = self.add("02-nutzer", "Der Stunden**satz** als Beispiel.")
        self.assertBlocked(self.zusammenstellung("endkunde", ["02-nutzer"]),
                           f"{path}:{RUMPF_ZEILE}: intern-begriffe: Stundensatz: ")

    def test_bedingter_trennstrich_im_wort_blockiert(self):
        path = self.add("02-nutzer", "Der Stunden­satz als Beispiel.")
        out = self.assertBlocked(self.zusammenstellung("endkunde", ["02-nutzer"]),
                                 f"{path}:{RUMPF_ZEILE}: intern-begriffe: Stundensatz: ")
        self.assertIn("Stunden­satz", out)  # die Befundzeile zeigt die Quelle unverändert

    def test_nullbreites_leerzeichen_im_wort_blockiert(self):
        path = self.add("02-nutzer", "Die Mar​ge als Beispiel.")
        self.assertBlocked(self.zusammenstellung("endkunde", ["02-nutzer"]),
                           f"{path}:{RUMPF_ZEILE}: intern-begriffe: Marge: ")

    def test_unterstrich_trennt_bezeichner(self):
        path = self.add("02-nutzer", "Das Feld `marge_prozent` als Beispiel.")
        self.assertBlocked(self.zusammenstellung("endkunde", ["02-nutzer"]),
                           f"{path}:{RUMPF_ZEILE}: intern-begriffe: Marge: ")

    def test_html_tag_im_wort_blockiert(self):
        path = self.add("02-nutzer", "Der Stunden<b></b>satz als Beispiel.")
        self.assertBlocked(self.zusammenstellung("endkunde", ["02-nutzer"]),
                           f"{path}:{RUMPF_ZEILE}: intern-begriffe: Stundensatz: ")

    def test_html_tag_als_trenner_blockiert(self):
        path = self.add("02-nutzer", "Die Marge<br>Beispieltext.")
        self.assertBlocked(self.zusammenstellung("endkunde", ["02-nutzer"]),
                           f"{path}:{RUMPF_ZEILE}: intern-begriffe: Marge: ")

    def test_spitze_klammern_im_codespan_blockieren(self):
        path = self.add("02-nutzer", "Formel `<Stundensatz> x Stunden` als Beispiel.")
        self.assertBlocked(self.zusammenstellung("endkunde", ["02-nutzer"]),
                           f"{path}:{RUMPF_ZEILE}: intern-begriffe: Stundensatz: ")

    def test_spitze_klammern_im_codeblock_blockieren(self):
        path = self.add("02-nutzer", "```\n<Stundensatz>\n```")
        self.assertBlocked(self.zusammenstellung("endkunde", ["02-nutzer"]),
                           f"{path}:{RUMPF_ZEILE + 1}: intern-begriffe: Stundensatz: ")

    def test_autolink_blockiert(self):
        path = self.add("02-nutzer", "Siehe <https://example.com/kalkulation> als Beispiel.")
        self.assertBlocked(self.zusammenstellung("endkunde", ["02-nutzer"]),
                           f"{path}:{RUMPF_ZEILE}: intern-begriffe: Kalkulation: ")

    def test_begriff_in_spitzen_klammern_mit_leerraum_blockiert(self):
        path = self.add("02-nutzer", "Preisformel <Kosten plus Marge> als Beispiel.")
        self.assertBlocked(self.zusammenstellung("endkunde", ["02-nutzer"]),
                           f"{path}:{RUMPF_ZEILE}: intern-begriffe: Marge: ")

    def test_html_entitaet_im_wort_blockiert(self):
        path = self.add("02-nutzer", "Der Stunden&shy;satz als Beispiel.")
        self.assertBlocked(self.zusammenstellung("endkunde", ["02-nutzer"]),
                           f"{path}:{RUMPF_ZEILE}: intern-begriffe: Stundensatz: ")

    def test_vergleichskopie_aendert_die_ausgabe_nicht(self):
        self.add("02-nutzer", "Ein _Beispiel_ mit <b>Tag</b> und Trenn­strich.")
        text = self.assertWritten(self.zusammenstellung("endkunde", ["02-nutzer"]), "endkunde")
        self.assertIn("Ein _Beispiel_ mit <b>Tag</b> und Trenn­strich.", text)

    def test_wortfolge_mit_geschuetztem_leerzeichen_blockiert(self):
        path = self.add("02-nutzer", "Das bleibt nur intern, erfunden.")
        self.assertBlocked(self.zusammenstellung("endkunde", ["02-nutzer"]),
                           f"{path}:{RUMPF_ZEILE}: intern-begriffe: nur intern: ")

    def test_wortfolge_ueber_zeilenumbruch_blockiert_an_der_ersten_zeile(self):
        path = self.add("02-nutzer", "Beispieltext, das bleibt nur\nintern, erfunden.")
        self.assertBlocked(self.zusammenstellung("endkunde", ["02-nutzer"]),
                           f"{path}:{RUMPF_ZEILE}: intern-begriffe: nur intern: Beispieltext, das bleibt nur")

    def test_befund_nennt_schreibweise_der_liste(self):
        self.write("intern-begriffe.txt", "SonderKondition\n")
        self.add("02-nutzer", "Eine sonderkondition als Beispiel.")
        self.assertBlocked(self.zusammenstellung("endkunde", ["02-nutzer"]),
                           "intern-begriffe: SonderKondition: Eine sonderkondition als Beispiel.")

    def test_begriff_im_kommentar_geht_nicht_in_die_ausgabe_und_blockiert_nicht(self):
        self.add("02-nutzer", "Sauber. <!-- Kalkulation, erfunden --> Ende.")
        text = self.assertWritten(self.zusammenstellung("endkunde", ["02-nutzer"]), "endkunde")
        self.assertNotIn("Kalkulation", text)
        self.assertIn("Sauber.  Ende.", text)

    def test_begriff_im_codeblock_blockiert(self):
        path = self.add("02-nutzer", "```\nMarge im Beispielcode\n```")
        self.assertBlocked(self.zusammenstellung("endkunde", ["02-nutzer"]),
                           f"{path}:{RUMPF_ZEILE + 1}: intern-begriffe: Marge: ")

    def test_projektliste_erweitert_die_pluginliste(self):
        self.add("02-nutzer", "Das Beispielwort Sonderkondition steht hier.")
        yaml = self.zusammenstellung("endkunde", ["02-nutzer"])
        code, out, err = self.compose(yaml)
        self.assertEqual(code, 0, out + err)
        for path in ausgaben(self.out, "endkunde"):
            os.remove(path)
        self.write("intern-begriffe.txt", "# Projektliste, Beispiel\nSonderkondition\n")
        self.assertBlocked(yaml, "intern-begriffe: Sonderkondition: ")

    def test_projektliste_ersetzt_die_pluginliste_nicht(self):
        self.write("intern-begriffe.txt", "Sonderkondition\n")
        self.add("02-nutzer", "Die Marge als Beispiel.")
        self.assertBlocked(self.zusammenstellung("endkunde", ["02-nutzer"]),
                           "intern-begriffe: Marge: ")


# --- Leckprüfung: Gates aus gates.py -------------------------------------------------------------

class TestGates(ZusammenstellenTestCase):
    def test_zahl_und_verlauf_mit_quelldatei_und_zeile(self):
        self.add("01-zweck")
        path = self.add("02-nutzer",
                        "Es kommen 40 Anfragen als Beispiel.\n\nKorrektur vom Beispieltag, erfunden.")
        yaml = self.zusammenstellung("endkunde", ["01-zweck", "02-nutzer"])
        self.assertBlocked(yaml, f"{path}:{RUMPF_ZEILE}: zahl: Es kommen 40 Anfragen als Beispiel.",
                           f"{path}:{RUMPF_ZEILE + 2}: verlauf: Korrektur vom Beispieltag, erfunden.")

    def test_markierte_zahl_geht_durch(self):
        self.add("02-nutzer", "Es kommen 40 [Annahme] Anfragen als Beispiel.")
        self.assertWritten(self.zusammenstellung("endkunde", ["02-nutzer"]), "endkunde")

    def test_zahl_im_titel_zeigt_auf_die_zusammenstellung(self):
        self.add("02-nutzer")
        yaml = self.zusammenstellung("endkunde", ["02-nutzer"], titel="Fassung 3 als Beispiel")
        self.assertBlocked(yaml, f"{yaml}:2: zahl: titel: Fassung 3 als Beispiel")

    def test_glossar_aus_projektordner(self):
        path = self.add("02-nutzer", "Wir nutzen Muster-CRM als Beispiel.")
        self.assertBlocked(self.zusammenstellung("endkunde", ["02-nutzer"]),
                           f"{path}:{RUMPF_ZEILE}: glossar: Muster-CRM → MusterCRM")

    def test_name_mit_ziffer_aus_dem_glossar_ist_fuer_zahl_ausgenommen(self):
        # 0004: Eine verbindliche Schreibweise mit Ziffer ist ein Name, keine Menge — im Export wie
        # in `gates.py alle`. Ohne die Glossarzeile blockiert dieselbe Zeile, eine Menge daneben
        # auch.
        path = self.add("02-nutzer", "Vorgang in Bitrix24 anlegen, Ablauf in n8n.")
        yaml = self.zusammenstellung("endkunde", ["02-nutzer"])
        self.assertBlocked(yaml, f"{path}:{RUMPF_ZEILE}: zahl: ")
        self.write("glossar.md", GLOSSAR + "| Beispiel-CRM | Bitrix24 | Bitrix 24 | erfunden |\n"
                                 "| Automatisierung | n8n | — | erfunden |\n")
        self.assertWritten(yaml, "endkunde")
        for name in os.listdir(self.out):
            os.remove(os.path.join(self.out, name))
        path = self.add("02-nutzer", "Bitrix24 mit 3 Pipelines als Beispiel.")
        self.assertBlocked(yaml,
                           f"{path}:{RUMPF_ZEILE}: zahl: Bitrix24 mit 3 Pipelines als Beispiel.")

    def test_recht_je_baustein(self):
        path = self.add("02-nutzer", "Rechtsgrundlage ist ein Beispiel.")
        self.assertBlocked(self.zusammenstellung("endkunde", ["02-nutzer"]),
                           f"{path}:{RUMPF_ZEILE}: recht: Rechtsgrundlage ist ein Beispiel.")

    def test_recht_sauber_geht_durch(self):
        self.add("02-nutzer", "Rechtsgrundlage ist ein Beispiel. Rechtsstand 17.11.2026, "
                              "keine Rechtsberatung.")
        self.assertWritten(self.zusammenstellung("endkunde", ["02-nutzer"]), "endkunde")

    def test_recht_wird_nicht_ueber_bausteingrenzen_erfuellt(self):
        # Rechtsstand steht nur im zweiten Baustein: der erste bleibt ein Befund.
        path = self.add("01-zweck", "Rechtsgrundlage ist ein Beispiel.")
        self.add("02-nutzer", "Rechtsstand 17.11.2026, keine Rechtsberatung.")
        self.assertBlocked(self.zusammenstellung("endkunde", ["01-zweck", "02-nutzer"]),
                           f"{path}:{RUMPF_ZEILE}: recht: ")

    def test_messweg_und_fallback_je_baustein(self):
        a = self.add("06-abnahme", "| Kennzahl | Messweg |\n|---|---|\n| Beispielquote | — |")
        b = self.add("17-komponenten", "| Schritt | Modell | Fallback |\n|---|---|---|\n"
                                       "| Beispielschritt | Beispielmodell | offen |", "[intern]")
        self.assertWarnedInIntern(["06-abnahme", "17-komponenten"],
                                  f"{a}:{RUMPF_ZEILE + 2}: messweg: Messweg fehlt: ",
                                  f"{b}:{RUMPF_ZEILE + 2}: fallback: Fallback fehlt: ")

    def test_bias_je_baustein(self):
        a = self.add("14-betrieb-uebergabe", "| Schritt | Modell | Fallback | Bias-Prüfung |\n"
                                             "|---|---|---|---|\n"
                                             "| Beispielschritt | Beispielmodell | Beispielmodell B | — |",
                     "[intern]")
        b = self.add("17-komponenten", "| Schritt | Modell | Fallback |\n|---|---|---|\n"
                                       "| Beispielschritt | Beispielmodell | Beispielmodell B |", "[intern]")
        err = self.assertWarnedInIntern(
            ["14-betrieb-uebergabe", "17-komponenten"],
            f"{a}:{RUMPF_ZEILE + 2}: bias: Bias-Prüfung fehlt: | Beispielschritt |",
            f"{b}:{RUMPF_ZEILE}: bias: Spalte Bias-Prüfung fehlt: | Schritt | Modell | Fallback |")
        self.assertNotIn("fallback:", err)

    def test_bias_sauber_geht_durch(self):
        self.add("17-komponenten", "| Schritt | Modell | Fallback | Bias-Prüfung |\n|---|---|---|---|\n"
                                   "| Beispielschritt | Beispielmodell | Beispielmodell B | "
                                   "nicht relevant, weil nur Ziffern gelesen werden |", "[intern]")
        self.assertWritten(self.zusammenstellung("intern", ["17-komponenten"]), "intern")

    TERMIN_SCHLECHT = ("| Termin | Datum | Quelle |\n|---|---|---|\n"
                       "| Beispielabnahme | 01.03.2027 | Bauchgefühl |\n\n"
                       "| Zulieferung | von wem | bis wann |\n|---|---|---|\n"
                       "| Beispieldaten | Beispielfirma | — |")

    def test_termin_je_baustein(self):
        # Gate termin (0007) je Baustein wie bias: nur in 09, Befund an der Quellzeile.
        a = self.add("09-zulieferungen", self.TERMIN_SCHLECHT)
        self.add("10-annahmen", self.TERMIN_SCHLECHT)
        out = self.assertBlocked(
            self.zusammenstellung("endkunde", ["09-zulieferungen", "10-annahmen"]),
            f"{a}:{RUMPF_ZEILE + 2}: termin: Quelle unbekannt: | Beispielabnahme | 01.03.2027 |",
            f"{a}:{RUMPF_ZEILE + 6}: termin: bis wann fehlt: | Beispieldaten | Beispielfirma |")
        self.assertEqual(out.count(": termin: "), 2, out)
        self.assertNotIn("10-annahmen.md", out)

    def test_termin_sauber_geht_durch(self):
        self.add("09-zulieferungen", "| Termin | Datum | Quelle |\n|---|---|---|\n"
                                     "| Beispielabnahme | 01.03.2027 | Vertrag (Abschnitt 4) |\n\n"
                                     "| Zulieferung | von wem | bis wann |\n|---|---|---|\n"
                                     "| Beispieldaten | Beispielfirma | 15.12.2026 |")
        self.assertWritten(self.zusammenstellung("endkunde", ["09-zulieferungen"]), "endkunde")

    def test_messweg_sauber_geht_durch(self):
        self.add("06-abnahme", "| Kennzahl | Messweg |\n|---|---|\n| Beispielquote | Beispielzählung |")
        self.assertWritten(self.zusammenstellung("intern", ["06-abnahme"]), "intern")

    # Werte im System (0008): evr-vollstaendig und gehalten-durch in 26, rangfolge-vollstaendig in
    # 24, messweg auch in 26, der Abgleich 24 ↔ 26 nur, wenn beide zusammengestellt werden.
    WERTE_GUT = ("| Wert | Rang | Begründung |\n|---|---|---|\n"
                 "| Beispielwert Richtigkeit | 1 | geht vor |\n"
                 "| Beispielwert Ruhe | 2 | danach |")
    EVR_GUT = ("| EVR | Wert | Bedrohung | Gegenmaßnahme | gehalten durch | Schaden | Kennzahl | "
               "Messweg |\n|---|---|---|---|---|---|---|---|\n"
               "| E1 | Beispielwert Richtigkeit | Beispiel | Beispiel | code | ja | Beispiel | Beispiel |\n"
               "| E2 | Beispielwert Ruhe | Beispiel | Beispiel | prompt | nein | Beispiel | Beispiel |")

    def test_werte_gates_je_baustein(self):
        a = self.add("24-wertekette", self.WERTE_GUT.replace("| 2 |", "| 1 |"))
        b = self.add("26-werte-im-system", self.EVR_GUT
                     .replace("| Beispiel | Beispiel | code |", "| Beispiel | — | code |")
                     .replace("prompt | nein", "prompt | ja")
                     .replace("| E2 | Beispielwert Ruhe |", "| E2 | Beispielwert Fehlt |"))
        err = self.assertWarnedInIntern(
            ["24-wertekette", "26-werte-im-system"],
            f"{a}:{RUMPF_ZEILE + 3}: rangfolge-vollstaendig: Rang 1 doppelt, auch Zeile "
            f"{RUMPF_ZEILE + 2}: | Beispielwert Ruhe |",
            f"{b}:{RUMPF_ZEILE + 2}: evr-vollstaendig: Gegenmaßnahme fehlt: | E1 |",
            f"{b}:{RUMPF_ZEILE + 3}: gehalten-durch: nur prompt bei Schaden (Grundsatz: Regel mit "
            f"Schaden ist Code): | E2 |",
            f"{b}:{RUMPF_ZEILE + 3}: rangfolge-vollstaendig: Wert nicht in der Rangfolge: | E2 |")
        self.assertEqual(len(err.splitlines()), 4, err)

    def test_messweg_in_26_je_baustein(self):
        b = self.add("26-werte-im-system", self.EVR_GUT.replace("| ja | Beispiel | Beispiel |",
                                                                "| ja | Beispiel | |"))
        err = self.assertWarnedInIntern(["26-werte-im-system"],
                                        f"{b}:{RUMPF_ZEILE + 2}: messweg: Messweg fehlt: | E1 |")
        self.assertEqual(len(err.splitlines()), 1, err)

    def test_werte_sauber_geht_durch(self):
        # Auch der Rang im fertigen Text, ohne Kopf, ist für zahl kein Befund.
        self.add("24-wertekette", self.WERTE_GUT)
        self.add("26-werte-im-system", self.EVR_GUT)
        text = self.assertWritten(
            self.zusammenstellung("intern", ["24-wertekette", "26-werte-im-system"]), "intern")
        self.assertIn("| Beispielwert Richtigkeit | 1 | geht vor |", text)

    def test_geplanter_halter_mit_vorgang_steht_im_auftraggeber_export(self):
        # 0008: Ein geplanter Halter mit Vorgang ist eine dokumentierte Lücke — kein Befund, der
        # Vermerk steht im Ausgabedokument. Ohne Vorgang blockiert dieselbe Zeile weiter.
        mit_vorgang = "[offen: code (Beispiel Opt-out, #124)]"
        self.add("26-werte-im-system", self.EVR_GUT.replace("| code | ja |", f"| {mit_vorgang} | ja |")
                 .replace("| prompt | nein |", "| prompt, [offen: gate (Beispielsperre, #123)] | ja |"))
        text = self.assertWritten(self.zusammenstellung("auftraggeber", ["26-werte-im-system"]),
                                  "auftraggeber")
        self.assertIn(mit_vorgang, text)
        self.assertIn("[offen: gate (Beispielsperre, #123)]", text)
        for path in ausgaben(self.out, "auftraggeber"):
            os.remove(path)
        b = self.add("26-werte-im-system", self.EVR_GUT.replace(
            "| code | ja |", "| [offen: code (Beispiel Opt-out)] | ja |"))
        self.assertBlocked(self.zusammenstellung("auftraggeber", ["26-werte-im-system"]),
                           f"{b}:{RUMPF_ZEILE + 2}: gehalten-durch: gehalten durch offen: | E1 |")

    def test_rangfolge_abgleich_nur_wenn_26_in_der_zusammenstellung(self):
        self.add("24-wertekette", self.WERTE_GUT)
        b = self.add("26-werte-im-system", self.EVR_GUT.replace("| E2 | Beispielwert Ruhe |",
                                                                "| E2 | Beispielwert Fehlt |"))
        # 26 liegt im Ordner, steht aber nicht in der Zusammenstellung: kein Abgleich.
        self.assertWritten(self.zusammenstellung("intern", ["24-wertekette"]), "intern")
        os.remove(os.path.join(self.out, f"intern-{DATUM}.md"))
        self.assertWarnedInIntern(["24-wertekette", "26-werte-im-system"],
                                  f"{b}:{RUMPF_ZEILE + 3}: rangfolge-vollstaendig: Wert nicht in der "
                                  f"Rangfolge: | E2 |")
        # 26 allein, ohne 24 in der Zusammenstellung: ebenfalls kein Abgleich.
        self.assertWritten(self.zusammenstellung("intern", ["26-werte-im-system"]), "intern")


    # Einordnung nach EU AI Act (0015): Gate einordnung je Baustein in 29, Abgleich 30 ↔ 29 im selben
    # Ordner — auch wenn 29 nicht in der Zusammenstellung steht.
    @staticmethod
    def einordnung(klasse="minimales Risiko", transparenz="nein"):
        return ("| Schritt | Antwort | Begründung | Fundstelle |\n|---|---|---|---|\n"
                "| rolle | betreiber | Beispiel | 01-zweck |\n| verboten | nein | Beispiel | 01-zweck |\n"
                "| hochrisiko | nein | Beispiel | 01-zweck |\n| ausnahme | nein | Beispiel | — |\n"
                f"| transparenz | {transparenz} | Beispiel | 01-zweck |\n| gpai | nein | Beispiel | — |\n\n"
                f"Vorläufige Klasse: {klasse}\n\nRechtsstand 18.11.2026. Erste Einschätzung, keine "
                "Rechtsberatung.")

    @staticmethod
    def kurz(klasse="minimales Risiko"):
        return (f"Vorläufige Klasse: {klasse}\n\nTransparenzpflichten: keine.\n\nRechtsstand 18.11.2026. "
                "Erste Einschätzung, keine Rechtsberatung.")

    def test_einordnung_je_baustein(self):
        a = self.add("29-einordnung-ai-act", self.einordnung(klasse="verboten (Art. 5)"))
        err = self.assertWarnedInIntern(
            ["29-einordnung-ai-act"],
            f"{a}:{RUMPF_ZEILE + 9}: einordnung: Vorläufige Klasse passt nicht zur Tabelle "
            f"(einordnung.py: minimales Risiko): Vorläufige Klasse: verboten (Art. 5)")
        self.assertEqual(len(err.splitlines()), 1, err)

    def test_einordnung_sauber_geht_durch(self):
        self.add("29-einordnung-ai-act", self.einordnung())
        self.add("30-einordnung-kurz", self.kurz())
        for sicht in zusammenstellen.SICHTEN:
            kennungen = ["30-einordnung-kurz"] + (["29-einordnung-ai-act"] if sicht != "endkunde" else [])
            with self.subTest(sicht=sicht):
                text = self.assertWritten(self.zusammenstellung(sicht, kennungen), sicht)
                self.assertIn("Vorläufige Klasse: minimales Risiko", text)
                for path in ausgaben(self.out, sicht):
                    os.remove(path)

    def test_kurzfassung_gegen_29_im_ordner(self):
        # endkunde bekommt nur 30; 29 liegt im Ordner und hält eine abweichende Kurzfassung trotzdem an.
        self.add("29-einordnung-ai-act", self.einordnung())
        b = self.add("30-einordnung-kurz", self.kurz(klasse="Transparenzpflichten (Art. 50)"))
        self.assertBlocked(self.zusammenstellung("endkunde", ["30-einordnung-kurz"]),
                           f"{b}:{RUMPF_ZEILE}: einordnung: Vorläufige Klasse passt nicht zur Tabelle "
                           f"in 29-einordnung-ai-act (einordnung.py: minimales Risiko): Vorläufige Klasse: "
                           f"Transparenzpflichten (Art. 50)")
        # Ohne 29 im Ordner ist ein ausgefülltes 30 ein Befund.
        os.remove(os.path.join(self.d, "bausteine", "29-einordnung-ai-act.md"))
        self.assertBlocked(self.zusammenstellung("endkunde", ["30-einordnung-kurz"]),
                           f"{b}:{RUMPF_ZEILE}: einordnung: 30-einordnung-kurz ohne "
                           f"29-einordnung-ai-act im selben Ordner")


# --- Arbeitsfassung `intern` (Entscheidung 0010) -------------------------------------------------

class TestArbeitsfassung(ZusammenstellenTestCase):
    """Gate-Befunde blockieren jede Sicht außer `intern`; dort warnen sie auf stderr, und die Fassung
    wird geschrieben. Sicht, Codezaun und Kommentarrest blockieren auch in `intern`."""

    ZAHL = "Es dauert 12 Tage als Beispiel."

    def test_unmarkierte_zahl_blockiert_auftraggeber_und_endkunde(self):
        path = self.add("02-nutzer", self.ZAHL)
        for sicht in ("auftraggeber", "endkunde"):
            code, out, err = self.compose(self.zusammenstellung(sicht, ["02-nutzer"]))
            self.assertEqual((code, err), (1, ""), f"{sicht}: {out}")
            self.assertEqual(out, f"{path}:{RUMPF_ZEILE}: zahl: {self.ZAHL}\n", sicht)
            self.assertNothingWritten()

    def test_unmarkierte_zahl_in_intern_schreibt_und_warnt(self):
        path = self.add("02-nutzer", self.ZAHL)
        code, out, err = self.compose(self.zusammenstellung("intern", ["02-nutzer"]))
        target = os.path.join(self.out, f"intern-{DATUM}.md")
        self.assertEqual((code, out), (0, stdout_von(self.out, "intern")), err)
        self.assertEqual(err, PDF_HINWEIS + f"{path}:{RUMPF_ZEILE}: zahl: {self.ZAHL}\n")
        with open(target, encoding="utf-8") as fh:
            self.assertIn(self.ZAHL, fh.read())

    def test_sauberer_baustein_in_intern_ohne_warnung(self):
        # Auf stderr steht nur der PDF-Hinweis (0017), keine Befundzeile.
        self.add("02-nutzer")
        code, out, err = self.compose(self.zusammenstellung("intern", ["02-nutzer"]))
        self.assertEqual((code, out, err), (0, stdout_von(self.out, "intern"), PDF_HINWEIS))

    def test_sicht_blockiert_auch_intern(self):
        path = self.add("02-nutzer", self.ZAHL, "[auftraggeber, endkunde]")
        code, out, err = self.compose(self.zusammenstellung("intern", ["02-nutzer"]))
        self.assertEqual(code, 1, out + err)
        self.assertEqual(out, f"{path}:3: sicht: 02-nutzer nicht für intern\n")
        # Der Gate-Befund bleibt eine Warnung, auch wenn die Fassung aus anderem Grund blockiert.
        self.assertEqual(err, f"{path}:{RUMPF_ZEILE}: zahl: {self.ZAHL}\n")
        self.assertNothingWritten()

    def test_offener_codezaun_blockiert_auch_intern(self):
        path = self.add("01-zweck", "Beispiel\n\n```\ncode, erfunden")
        code, out, err = self.compose(self.zusammenstellung("intern", ["01-zweck"]))
        self.assertEqual((code, err), (1, ""), out)
        self.assertEqual(out, f"{path}:{RUMPF_ZEILE + 2}: codezaun: nicht geschlossen\n")
        self.assertNothingWritten()

    def test_kommentarrest_blockiert_auch_intern(self):
        a = self.add("01-zweck", "Text <!-<!-- x -->-")
        b = self.add("02-nutzer", "Preis 4800 Euro als Beispiel.")
        code, out, err = self.compose(self.zusammenstellung("intern", ["01-zweck", "02-nutzer"]))
        self.assertEqual(code, 1, out + err)
        self.assertEqual(out, f"{a}:{RUMPF_ZEILE}: kommentar: Rest in der Ausgabe\n")
        self.assertEqual(err, f"{b}:{RUMPF_ZEILE}: zahl: Preis 4800 Euro als Beispiel.\n")
        self.assertNothingWritten()

    def test_regel_nennt_keine_sicht_ausser_intern(self):
        # Jede Sicht außer `intern` blockiert, auch eine, die es noch nicht gibt; nur Gate-Befunde
        # warnen, und nur in `intern`.
        for sicht in [s for s in zusammenstellen.SICHTEN if s != "intern"] + ["kuenftige-sicht"]:
            for rule in zusammenstellen.gates.GATES:
                self.assertFalse(zusammenstellen.warns_only(sicht, rule), (sicht, rule))
        for rule in zusammenstellen.gates.GATES:
            self.assertTrue(zusammenstellen.warns_only("intern", rule), rule)
        for rule in ("sicht", "codezaun", "kommentar", "intern-begriffe"):
            self.assertFalse(zusammenstellen.warns_only("intern", rule), rule)


# --- Zusammenfügen und Schreiben -----------------------------------------------------------------

class TestAusgabe(ZusammenstellenTestCase):
    def test_saubere_ausgabe(self):
        self.add("01-zweck", "Erster Beispieltext.")
        self.add("02-nutzer", "Zweiter Beispieltext.")
        text = self.assertWritten(self.zusammenstellung("endkunde", ["01-zweck", "02-nutzer"]),
                                  "endkunde")
        self.assertTrue(text.startswith("# Beispielfassung\n"), text)
        self.assertNotIn("---", text)
        self.assertNotIn("<!--", text)
        self.assertNotIn("Leitfrage", text)
        self.assertEqual(text, "# Beispielfassung\n\n# Beispiel zweck\n\nErster Beispieltext.\n\n"
                               "# Beispiel nutzer\n\nZweiter Beispieltext.\n")

    def test_reihenfolge_folgt_der_zusammenstellung(self):
        for kennung in ("01-zweck", "02-nutzer", "03-ziele-nichtziele"):
            self.add(kennung, f"Text aus {kennung[3:]}.")
        text = self.assertWritten(
            self.zusammenstellung("endkunde", ["03-ziele-nichtziele", "02-nutzer", "01-zweck"]),
            "endkunde")
        positions = [text.index(f"Text aus {name}.") for name in ("ziele-nichtziele", "nutzer", "zweck")]
        self.assertEqual(positions, sorted(positions), text)

    def test_vorhandene_datei_wird_ueberschrieben(self):
        os.makedirs(self.out)
        with open(os.path.join(self.out, f"endkunde-{DATUM}.md"), "w", encoding="utf-8") as fh:
            fh.write("alter Stand, erfunden\n")
        self.add("01-zweck", "Neuer Beispieltext.")
        text = self.assertWritten(self.zusammenstellung("endkunde", ["01-zweck"]), "endkunde")
        self.assertIn("Neuer Beispieltext.", text)

    def test_symlink_am_zielnamen_wird_ersetzt_nicht_durchschrieben(self):
        victim = self.add("09-zulieferungen", "Unberührt, Beispiel.")
        with open(victim, encoding="utf-8") as fh:
            before = fh.read()
        os.makedirs(self.out)
        os.symlink(victim, os.path.join(self.out, f"endkunde-{DATUM}.md"))
        self.add("01-zweck", "Neuer Beispieltext.")
        self.assertWritten(self.zusammenstellung("endkunde", ["01-zweck"]), "endkunde")
        self.assertFalse(os.path.islink(os.path.join(self.out, f"endkunde-{DATUM}.md")))
        with open(victim, encoding="utf-8") as fh:
            self.assertEqual(fh.read(), before)

    def test_ohne_ausgabe_und_datum_standardwerte(self):
        self.add("01-zweck")
        yaml = self.zusammenstellung("endkunde", ["01-zweck"])
        code, out, err = run(yaml)
        self.assertEqual(code, 0, out + err)
        heute = datetime.date.today().isoformat()
        targets = [os.path.join(self.tmp, "ausgabe", f"endkunde-{heute}{endung}")
                   for endung in (".md", ".html")]
        self.assertEqual(out.splitlines(), targets)
        for target in targets:
            self.assertTrue(os.path.isfile(target))

    def test_blockiert_hinterlaesst_kein_verzeichnis_und_keine_temporaerdatei(self):
        self.add("02-nutzer", "Die Marge als Beispiel.")
        code, out, err = run(self.zusammenstellung("endkunde", ["02-nutzer"]), "--datum", DATUM)
        self.assertEqual(code, 1, out + err)
        self.assertFalse(os.path.exists(os.path.join(self.tmp, "ausgabe")))


# --- Ohne Glossar (0009) -------------------------------------------------------------------------

class TestOhneGlossar(ZusammenstellenTestCase):
    """Fehlt `<D>/glossar.md`, entfällt die Glossar-Prüfung mit Hinweis auf stderr; alles andere prüft
    das Skript wie sonst (Entscheidung 0009)."""

    HINWEIS = "zusammenstellen.py: glossar: entfällt — kein Glossar gefunden"

    def setUp(self):
        super().setUp()
        os.remove(os.path.join(self.d, "glossar.md"))

    def test_nur_29_und_30_aus_dem_beispiel_ohne_glossar_wird_geschrieben(self):
        # Ein Vorhaben, das nur über `classify` Bausteine bekommen hat: 29 und 30, kein Glossar.
        for name in ("29-einordnung-ai-act.md", "30-einordnung-kurz.md"):
            os.makedirs(os.path.join(self.d, "bausteine"), exist_ok=True)
            shutil.copy(os.path.join(BEISPIEL, "documents", "bausteine", name),
                        os.path.join(self.d, "bausteine", name))
        yaml = self.zusammenstellung("auftraggeber", ["29-einordnung-ai-act", "30-einordnung-kurz"])
        code, out, err = self.compose(yaml)
        self.assertEqual(code, 0, f"hätte schreiben müssen\n{out}{err}")
        target = os.path.join(self.out, f"auftraggeber-{DATUM}.md")
        self.assertEqual(out, stdout_von(self.out, "auftraggeber"))
        self.assertTrue(os.path.isfile(target))
        self.assertIn("glossar: entfällt", err)
        self.assertEqual(err.count(self.HINWEIS), 1, err)
        self.assertNotIn("Aufruf:", err)

    def test_sauberer_baustein_ohne_glossar_mit_hinweis(self):
        self.add("01-zweck", "Wir nutzen Muster-CRM als Beispiel.")
        code, out, err = self.compose(self.zusammenstellung("endkunde", ["01-zweck"]))
        self.assertEqual(code, 0, out + err)
        self.assertTrue(os.path.isfile(os.path.join(self.out, f"endkunde-{DATUM}.md")))
        self.assertNotIn("glossar:", out)
        # Die eine Hinweiszeile zum Glossar, danach nur der PDF-Hinweis (0017).
        self.assertEqual(len(err.splitlines()), 2, f"nur die zwei Hinweiszeilen\n{err}")
        self.assertTrue(err.startswith(self.HINWEIS), err)
        self.assertTrue(err.endswith("\n" + PDF_HINWEIS), err)
        self.assertIn(self.d, err)

    def test_interner_begriff_aus_projektliste_blockiert_weiter(self):
        self.write("intern-begriffe.txt", "# Projektliste, Beispiel\nSonderkondition\n")
        path = self.add("02-nutzer", "Eine Sonderkondition als Beispiel.")
        out = self.assertBlocked(self.zusammenstellung("endkunde", ["02-nutzer"]),
                                 f"{path}:{RUMPF_ZEILE}: intern-begriffe: Sonderkondition: ")
        self.assertNotIn("glossar:", out)

    def test_zahl_blockiert_weiter(self):
        path = self.add("02-nutzer", "Es sind 40 Nutzer im Beispiel.")
        self.assertBlocked(self.zusammenstellung("endkunde", ["02-nutzer"]),
                           f"{path}:{RUMPF_ZEILE}: zahl: ")

    def test_mit_glossar_unveraendert(self):
        # Gegenprobe: Liegt das Glossar wieder da, blockiert die falsche Schreibweise in einer
        # Kunden-Sicht, ein sauberer Baustein geht ohne Hinweis durch.
        self.write("glossar.md", GLOSSAR)
        path = self.add("02-nutzer", "Wir nutzen Muster-CRM als Beispiel.")
        for sicht in ("auftraggeber", "endkunde"):
            code, out, err = self.compose(self.zusammenstellung(sicht, ["02-nutzer"]))
            self.assertEqual(code, 1, out + err)
            self.assertIn(f"{path}:{RUMPF_ZEILE}: glossar: Muster-CRM → MusterCRM", out)
            self.assertNotIn("entfällt", err)
            self.assertNothingWritten()
        self.add("01-zweck")
        self.assertWritten(self.zusammenstellung("endkunde", ["01-zweck"]), "endkunde")


# --- Aufruffehler --------------------------------------------------------------------------------

class TestAufruffehler(ZusammenstellenTestCase):
    def assertUsage(self, yaml, *extra, ausgabe=None, needle=""):
        code, out, err = self.compose(yaml, *extra, ausgabe=ausgabe)
        self.assertEqual(code, 2, f"hätte Exit 2 geben müssen\n{out}{err}")
        self.assertEqual(out, "")
        self.assertIn(needle, err)
        return err

    def test_ausgabe_in_bausteine_exit_2(self):
        self.add("01-zweck")
        yaml = self.zusammenstellung("endkunde", ["01-zweck"])
        before = sorted(os.listdir(os.path.join(self.d, "bausteine")))
        for ausgabe in (os.path.join(self.d, "bausteine"),
                        os.path.join(self.d, "bausteine", "unter", "tiefer")):
            self.assertUsage(yaml, ausgabe=ausgabe, needle="bausteine")
        self.assertEqual(sorted(os.listdir(os.path.join(self.d, "bausteine"))), before)
        self.assertFalse(os.path.exists(os.path.join(self.d, "bausteine", "unter")))

    def test_ausgabe_ueber_symlink_in_bausteine_exit_2(self):
        self.add("01-zweck")
        link = os.path.join(self.tmp, "harmlos")
        os.symlink(os.path.join(self.d, "bausteine"), link)
        self.assertUsage(self.zusammenstellung("endkunde", ["01-zweck"]), ausgabe=link,
                         needle="bausteine")
        self.assertEqual(os.listdir(os.path.join(self.d, "bausteine")), ["01-zweck.md"])

    def test_ausgabe_neben_bausteine_geht_durch(self):
        self.add("01-zweck")
        yaml = self.zusammenstellung("endkunde", ["01-zweck"])
        ausgabe = os.path.join(self.d, "bausteine", "..", "bausteine-export")
        code, out, err = self.compose(yaml, ausgabe=ausgabe)
        self.assertEqual(code, 0, out + err)

    def test_fehlende_bausteindatei_exit_2(self):
        self.add("01-zweck")
        self.assertUsage(self.zusammenstellung("endkunde", ["01-zweck", "02-nutzer"]),
                         needle="Bausteindatei fehlt")
        self.assertNothingWritten()

    def test_kennung_mit_pfad_exit_2(self):
        self.write("x.md", baustein("../x", "Beispiel."))
        self.assertUsage(self.zusammenstellung("endkunde", ["../x"]), needle="Kennung")
        self.assertNothingWritten()

    def test_kopf_passt_nicht_zur_kennung_exit_2(self):
        self.write("bausteine/02-nutzer.md", baustein("01-zweck", "Beispiel."))
        self.assertUsage(self.zusammenstellung("endkunde", ["02-nutzer"]), needle="baustein:")

    def test_unbekannte_sicht_exit_2(self):
        self.add("01-zweck")
        self.assertUsage(self.zusammenstellung("kunde", ["01-zweck"]), needle="unbekannte sicht")

    def test_ungueltiges_datum_exit_2(self):
        self.add("01-zweck")
        yaml = self.zusammenstellung("endkunde", ["01-zweck"])
        code, out, err = run(yaml, "--ausgabe", self.out, "--datum", "2026-02-30")
        self.assertEqual(code, 2, out + err)
        self.assertNothingWritten()

    def test_glossar_als_verzeichnis_exit_2(self):
        # 0009: Nur das Fehlen entfällt. Ein `glossar.md`, das da ist, aber nicht lesbar (hier ein
        # Verzeichnis — Leserechte halten nicht, wenn die Tests als root laufen), bleibt Exit 2.
        os.remove(os.path.join(self.d, "glossar.md"))
        os.mkdir(os.path.join(self.d, "glossar.md"))
        self.add("01-zweck")
        err = self.assertUsage(self.zusammenstellung("endkunde", ["01-zweck"]),
                               needle="Datei nicht lesbar")
        self.assertIn("glossar.md", err)
        self.assertNotIn("entfällt", err)
        self.assertNothingWritten()

    def test_glossar_als_symlink_ins_leere_exit_2(self):
        # 0009, Punkt 3: „fehlt“ heißt „Pfad existiert nicht“ (lexists) — ein Symlink, der ins Leere
        # zeigt, ist da, aber nicht lesbar, und bleibt Exit 2 statt still zu entfallen.
        os.remove(os.path.join(self.d, "glossar.md"))
        os.symlink(os.path.join(self.tmp, "gibt-es-nicht.md"), os.path.join(self.d, "glossar.md"))
        self.add("01-zweck")
        err = self.assertUsage(self.zusammenstellung("endkunde", ["01-zweck"]),
                               needle="Datei nicht lesbar")
        self.assertNotIn("entfällt", err)
        self.assertNothingWritten()


# --- Vorlage und Doku ----------------------------------------------------------------------------

class TestNichtsVerdeckt(ZusammenstellenTestCase):
    """Das Zusammenfügen darf spätere Bausteine nicht vor den Gates verstecken."""

    def test_offener_codezaun_ist_ein_befund(self):
        path = self.add("01-zweck", "Beispiel\n\n```\ncode, erfunden")
        self.add("02-nutzer", "Ein sauberer Satz als Beispiel.")
        self.assertBlocked(self.zusammenstellung("endkunde", ["01-zweck", "02-nutzer"]),
                           f"{path}:{RUMPF_ZEILE + 2}: codezaun: nicht geschlossen")

    def test_geschlossener_codezaun_geht_durch(self):
        self.add("01-zweck", "Beispiel\n\n```\ncode, erfunden\n```")
        self.assertWritten(self.zusammenstellung("endkunde", ["01-zweck"]), "endkunde")

    def test_codezaun_erst_durch_kommentarentfernung_offen(self):
        # In der Quelle steht `<!--` im Codeblock (kein Kommentar); entfernt würde der Zaun offen.
        path = self.add("01-zweck", "```\n<!--\n```\n-->")
        self.assertBlocked(self.zusammenstellung("endkunde", ["01-zweck"]),
                           f"{path}:{RUMPF_ZEILE}: codezaun: nicht geschlossen")

    def test_zahl_nach_offenem_zaun_wird_je_baustein_gefunden(self):
        self.add("01-zweck", "Beispiel\n\n```\ncode, erfunden")
        b = self.add("02-nutzer", "Preis 4800 Euro als Beispiel.")
        self.assertBlocked(self.zusammenstellung("endkunde", ["01-zweck", "02-nutzer"]),
                           f"{b}:{RUMPF_ZEILE}: zahl: Preis 4800 Euro als Beispiel.")

    def test_glossar_nach_offenem_zaun_wird_je_baustein_gefunden(self):
        self.add("01-zweck", "Beispiel\n\n```\ncode, erfunden")
        b = self.add("02-nutzer", "Wir nutzen Muster-CRM als Beispiel.")
        self.assertBlocked(self.zusammenstellung("endkunde", ["01-zweck", "02-nutzer"]),
                           f"{b}:{RUMPF_ZEILE}: glossar: Muster-CRM → MusterCRM")

    def test_verlauf_im_kommentar_wird_je_baustein_gefunden(self):
        path = self.add("02-nutzer", "Sauber. <!-- Korrektur vom Beispieltag -->")
        self.assertBlocked(self.zusammenstellung("endkunde", ["02-nutzer"]),
                           f"{path}:{RUMPF_ZEILE}: verlauf: ")

    def test_zusammengesetzter_kommentar_ist_ein_befund(self):
        a = self.add("01-zweck", "Text <!-<!-- x -->-")
        b = self.add("02-nutzer", "Preis 4800 Euro als Beispiel.")
        self.assertBlocked(self.zusammenstellung("endkunde", ["01-zweck", "02-nutzer"]),
                           f"{a}:{RUMPF_ZEILE}: kommentar: Rest in der Ausgabe",
                           f"{b}:{RUMPF_ZEILE}: zahl: ")

    def test_pfeil_im_diagramm_geht_durch(self):
        self.add("05-ablauf", "```mermaid\nflowchart LR\n  Anfrage --> Antwort\n```")
        text = self.assertWritten(self.zusammenstellung("endkunde", ["05-ablauf"]), "endkunde")
        self.assertIn("Anfrage --> Antwort", text)


# --- Belege aus dem Modus Bestand (Entscheidung 0012) --------------------------------------------

def run_gates(*args):
    proc = subprocess.run([sys.executable, GATES, *args], capture_output=True, text=True)
    return proc.returncode, proc.stdout, proc.stderr


class TestBeleg(ZusammenstellenTestCase):
    """`[gemessen]` mit `<!-- beleg: <pfad>:<zeile> -->` besteht die Gates, und der Kommentar wird
    beim Zusammenstellen ganz entfernt — die Ausgabe wird geschrieben und enthält keinen Beleg (ein
    Kommentarrest `<!--` wäre ein Befund und keine geschriebene Ausgabe)."""

    TEXT = ("Das Beispielsystem nutzt Beispielmodell A [gemessen] <!-- beleg: app.py:3 -->; "
            "nach 20 Sekunden [gemessen] <!-- beleg: app.py:3 --> <!-- beleg: konfiguration.ini:7 --> "
            "übernimmt Beispielmodell B.")
    TABELLE = ("| Arbeitsschritt | Modell | Fallback | Bias-Prüfung | Umschaltung |\n"
               "|---|---|---|---|---|\n"
               "| Beispielschritt | Beispielmodell A [gemessen] <!-- beleg: konfiguration.ini:5 --> "
               "| Beispielmodell B [gemessen] <!-- beleg: konfiguration.ini:6 --> "
               "| Prüffälle zu Sprache und Absender [gemessen] <!-- beleg: pruefungen.py:12 --> "
               "| nach 20 Sekunden [gemessen] <!-- beleg: konfiguration.ini:7 --> |")

    def test_beleg_besteht_gates_alle(self):
        a = self.add("12-loesungsueberblick", self.TEXT)
        b = self.add("17-komponenten", self.TABELLE, "[intern]")
        self.assertEqual(run_gates("alle", a, b), (0, "", ""))

    def test_ausgabe_enthaelt_keinen_beleg(self):
        self.add("12-loesungsueberblick", self.TEXT)
        self.add("17-komponenten", self.TABELLE, "[intern]")
        text = self.assertWritten(
            self.zusammenstellung("intern", ["12-loesungsueberblick", "17-komponenten"]), "intern")
        for rest in ("beleg:", "app.py", "konfiguration.ini", "<!--", "-->"):
            self.assertNotIn(rest, text)
        self.assertIn("Das Beispielsystem nutzt Beispielmodell A [gemessen] ; nach 20 Sekunden "
                      "[gemessen]   übernimmt Beispielmodell B.", text)
        self.assertIn("| Beispielschritt | Beispielmodell A [gemessen]  | Beispielmodell B [gemessen]  ",
                      text)

    def test_beleg_ersetzt_keine_markierung(self):
        # Ohne `[gemessen]` bleibt die Zahl unmarkiert: der Kommentar zählt für das Gate nicht.
        path = self.add("12-loesungsueberblick",
                        "Nach 20 Sekunden übernimmt Beispielmodell B. <!-- beleg: app.py:3 -->")
        code, out, err = run_gates("alle", path)
        self.assertEqual(code, 1, err)
        self.assertEqual(out, f"{path}:{RUMPF_ZEILE}: zahl: Nach 20 Sekunden übernimmt Beispielmodell "
                              "B. <!-- beleg: app.py:3 -->\n")
        self.assertWarnedInIntern(["12-loesungsueberblick"], f"{path}:{RUMPF_ZEILE}: zahl: ")


class TestScanComments(unittest.TestCase):
    """gates.scan_comments: die Gates behalten die Spalten (keep_width=True), Entscheidung 0009."""

    def setUp(self):
        sys.path.insert(0, os.path.join(ROOT, "scripts"))
        self.addCleanup(sys.path.remove, os.path.join(ROOT, "scripts"))
        import gates
        self.gates = gates

    def test_visible_lines_behaelt_die_spalten(self):
        self.assertEqual(self.gates.visible_lines("Foo<!-- -->bar", True), ["Foo        bar"])

    def test_glossar_trifft_nicht_ueber_einen_kommentar_hinweg(self):
        entries = [(re.compile(r"(?<!\w)Foobar(?!\w)"), "Foobar", "FooBar")]
        self.assertEqual(self.gates.check_glossar("Foo<!-- -->bar", entries), [])
        self.assertEqual(self.gates.check_glossar("Foobar", entries), [(1, "Foobar → FooBar")])

    def test_ohne_keep_width_wird_entfernt(self):
        self.assertEqual(self.gates.scan_comments("Foo<!-- -->bar", False, keep_width=False),
                         ("Foobar", False))


class TestVorlage(unittest.TestCase):
    def test_alle_standard_zusammenstellungen_laufen_sauber(self):
        out = tempfile.mkdtemp(prefix="zusammenstellen-vorlage-")
        self.addCleanup(shutil.rmtree, out)
        for sicht in ("endkunde", "auftraggeber", "intern"):
            yaml = os.path.join(VORLAGE, "zusammenstellungen", f"{sicht}.yaml")
            code, stdout, stderr = run(yaml, "--ausgabe", out, "--datum", DATUM)
            self.assertEqual(code, 0, f"{sicht}: {stdout}{stderr}")
            self.assertTrue(os.path.isfile(os.path.join(out, f"{sicht}-{DATUM}.md")))
        self.assertEqual(sorted(os.listdir(out)),
                         sorted(f"{s}-{DATUM}{e}" for s in ("endkunde", "auftraggeber", "intern")
                                for e in (".md", ".html")))

    def test_pluginliste_blockiert_kalkulation_aus_der_vorlage(self):
        # Der Gutfall oben ist nur aussagekräftig, wenn die Liste greift: Baustein 21 der Vorlage
        # mit freigegebener Sicht würde über „Kalkulation“ blockiert.
        tmp = tempfile.mkdtemp(prefix="zusammenstellen-vorlage-")
        self.addCleanup(shutil.rmtree, tmp)
        d = os.path.join(tmp, "documents")
        shutil.copytree(os.path.join(VORLAGE, "bausteine"), os.path.join(d, "bausteine"))
        shutil.copy(os.path.join(VORLAGE, "glossar.md"), d)
        path = os.path.join(d, "bausteine", "21-aufwand-kalkulation.md")
        with open(path, encoding="utf-8") as fh:
            text = fh.read().replace("sichten: [intern]", f"sichten: {ALLE}")
        with open(path, "w", encoding="utf-8") as fh:
            fh.write(text)
        os.makedirs(os.path.join(d, "zusammenstellungen"))
        yaml = os.path.join(d, "zusammenstellungen", "endkunde.yaml")
        with open(yaml, "w", encoding="utf-8") as fh:
            fh.write("titel: Beispiel\nsicht: endkunde\nbausteine: [21-aufwand-kalkulation]\n")
        code, out, err = run(yaml, "--ausgabe", os.path.join(tmp, "out"), "--datum", DATUM)
        self.assertEqual(code, 1, out + err)
        self.assertIn(f"{path}:8: intern-begriffe: Kalkulation: # Aufwand und Kalkulation", out)

    def vorlage_kopie(self):
        """Kopie von vorlage/bausteine und vorlage/glossar.md unter <tmp>/documents/."""
        tmp = tempfile.mkdtemp(prefix="zusammenstellen-vorlage-")
        self.addCleanup(shutil.rmtree, tmp)
        d = os.path.join(tmp, "documents")
        shutil.copytree(os.path.join(VORLAGE, "bausteine"), os.path.join(d, "bausteine"))
        shutil.copy(os.path.join(VORLAGE, "glossar.md"), d)
        os.makedirs(os.path.join(d, "zusammenstellungen"))
        return tmp, d

    def compose_kopie(self, tmp, d, sicht, bausteine):
        yaml = os.path.join(d, "zusammenstellungen", f"{sicht}.yaml")
        with open(yaml, "w", encoding="utf-8") as fh:
            fh.write(f"titel: Beispiel\nsicht: {sicht}\nbausteine: [{', '.join(bausteine)}]\n")
        return run(yaml, "--ausgabe", os.path.join(tmp, "out"), "--datum", DATUM)

    def test_26_und_27_in_den_standard_zusammenstellungen(self):
        # intern führt 26 und 27, auftraggeber nur 26, endkunde keins von beiden (0008).
        listen = {}
        for sicht in ("intern", "auftraggeber", "endkunde"):
            with open(os.path.join(VORLAGE, "zusammenstellungen", f"{sicht}.yaml"),
                      encoding="utf-8") as fh:
                zeile = next(z for z in fh.read().split("\n") if z.startswith("bausteine: ["))
            listen[sicht] = [b.strip() for b in zeile[len("bausteine: ["):-1].split(",")]
        # Dahinter stehen 28-einfuehrung-akzeptanz, 29 und 30.
        self.assertEqual(listen["intern"][-5:-3], ["26-werte-im-system", "27-prompt-spezifikation"])
        self.assertIn("26-werte-im-system", listen["auftraggeber"])
        self.assertNotIn("27-prompt-spezifikation", listen["auftraggeber"])
        for kennung in ("24-wertekette", "26-werte-im-system", "27-prompt-spezifikation"):
            self.assertNotIn(kennung, listen["endkunde"])

    def test_beispiel_ausgaben_mit_26_und_27(self):
        # Das Beispielvorhaben, zusammengestellt: 26 in intern und auftraggeber, 27 nur in intern,
        # endkunde ohne beide.
        tmp = tempfile.mkdtemp(prefix="zusammenstellen-beispiel-")
        self.addCleanup(shutil.rmtree, tmp)
        projekt = os.path.join(tmp, "vorhaben")
        shutil.copytree(BEISPIEL, projekt)
        texte = {}
        for sicht in ("intern", "auftraggeber", "endkunde"):
            yaml = os.path.join(projekt, "documents", "zusammenstellungen", f"{sicht}.yaml")
            code, out, err = run(yaml, "--ausgabe", os.path.join(tmp, "out"), "--datum", DATUM)
            self.assertEqual(code, 0, f"{sicht}: {out}{err}")
            with open(out.splitlines()[0], encoding="utf-8") as fh:
                texte[sicht] = fh.read().split("\n")
        self.assertIn(KOPF_26, texte["intern"])
        self.assertIn(KOPF_27, texte["intern"])
        self.assertIn(KOPF_26, texte["auftraggeber"])
        self.assertNotIn(KOPF_27, texte["auftraggeber"])
        self.assertNotIn("# Prompt-Spezifikation", texte["auftraggeber"])
        for zeile in (KOPF_26, KOPF_27, "# Werte im System", "# Prompt-Spezifikation"):
            self.assertNotIn(zeile, texte["endkunde"])

    def test_27_in_auftraggeber_oder_endkunde_blockiert(self):
        tmp, d = self.vorlage_kopie()
        pfad = os.path.join(d, "bausteine", "27-prompt-spezifikation.md")
        for sicht in ("auftraggeber", "endkunde"):
            with self.subTest(sicht=sicht):
                code, out, err = self.compose_kopie(tmp, d, sicht, ["01-zweck", "27-prompt-spezifikation"])
                self.assertEqual((code, err), (1, ""), out)
                self.assertIn(f"{pfad}:3: sicht: 27-prompt-spezifikation nicht für {sicht}",
                              out.splitlines())
                self.assertFalse(os.path.exists(os.path.join(tmp, "out")))
        code, out, err = self.compose_kopie(tmp, d, "intern", ["01-zweck", "27-prompt-spezifikation"])
        self.assertEqual(code, 0, out + err)

    def test_26_in_endkunde_blockiert(self):
        tmp, d = self.vorlage_kopie()
        pfad = os.path.join(d, "bausteine", "26-werte-im-system.md")
        code, out, err = self.compose_kopie(tmp, d, "endkunde", ["01-zweck", "26-werte-im-system"])
        self.assertEqual((code, err), (1, ""), out)
        self.assertEqual(out.splitlines(), [f"{pfad}:3: sicht: 26-werte-im-system nicht für endkunde"])
        self.assertFalse(os.path.exists(os.path.join(tmp, "out")))
        code, out, err = self.compose_kopie(tmp, d, "auftraggeber", ["01-zweck", "26-werte-im-system"])
        self.assertEqual(code, 0, out + err)

    def test_entscheidung_0009_ist_verlinkt(self):
        self.assertTrue(os.path.isfile(
            os.path.join(ROOT, "documents", "decisions", "0009-zusammenstellen.md")))
        for name in ("README.md", os.path.join("documents", "konzept.md"),
                     os.path.join("scripts", "zusammenstellen.py")):
            with open(os.path.join(ROOT, name), encoding="utf-8") as fh:
                self.assertIn("0009-zusammenstellen.md", fh.read(), name)


# --- Einseiter (Entscheidung 0014) ---------------------------------------------------------------

EINSEITER = "einseiter"
# Die elf Feldnamen in der Reihenfolge der Vorlage.
EINSEITER_FELDER = ["Zweck und Grenzen", "Beteiligte und Betroffene", "Ablauf und Daten", "Lösungsweg",
                    "Werte und Anforderungen", "Abnahme", "Was schiefgehen kann",
                    "Termine und Zulieferungen", "Betrieb und laufende Kosten", "Annahme im Betrieb",
                    "Einordnung EU AI Act"]
_TRENNZEILE = re.compile(r"^\|(?:\s*:?-+:?\s*\|)+\s*$")
_FELD_ZEILE = re.compile(r"^(feld_[a-z]+): \[(.*)\]$", re.M)


def felder_der_ausgabe(text):
    """{Feldname: [Zeilen ohne Leerzeilen]} aus einem Einseiter, dazu die Feldnamen in Folge. Jeder
    Block steht auf einer Zeile (0014)."""
    felder = {}
    namen = []
    aktuell = None
    for line in text.split("\n"):
        if line.startswith("## "):
            aktuell = line[3:]
            namen.append(aktuell)
            felder[aktuell] = []
        elif aktuell is not None and line.strip():
            felder[aktuell].append(line)
    return namen, felder


def inhaltszeilen_der_ausgabe(zeilen):
    """Blöcke eines Felds — je eine Zeile — ohne Kopf- und Trennzeile einer Tabelle (sie zählen nicht,
    0014)."""
    return [z for i, z in enumerate(zeilen)
            if not _TRENNZEILE.match(z) and not (i + 1 < len(zeilen) and _TRENNZEILE.match(zeilen[i + 1]))]


def ohne_kommentare(text):
    return re.sub(r"<!--.*?-->", "", text, flags=re.S)


def bloecke_der_quelle(text):
    """Die Markdown-Blöcke eines Bausteins in der Vergleichsform aus 0014: Leerraum zusammengefasst,
    bei einem Zitat ohne das `>` der Folgezeilen. Unabhängig vom Skript, grob: Absatz bis zur
    Leerzeile, Listenpunkt mit Folgezeilen, Zitat, jede Tabellenzeile einzeln; Kopf und Codeblöcke
    fallen weg."""
    zeilen = ohne_kommentare(text).split("\n")
    if zeilen and zeilen[0] == "---":
        zeilen = zeilen[zeilen.index("---", 1) + 1:]
    bloecke, aktuell, im_code = [], None, False
    for zeile in zeilen:
        roh = zeile.strip()
        if roh.startswith(("```", "~~~")):
            im_code, aktuell = not im_code, None
            continue
        if im_code or not roh:
            aktuell = None
            continue
        if roh.startswith(("|", "#")):
            bloecke.append([roh])
            aktuell = None
        elif re.match(r"^(?:[-*+]|\d+[.)])\s", roh) or (roh.startswith(">") and not (
                aktuell and aktuell[0].startswith(">"))):
            aktuell = [roh]
            bloecke.append(aktuell)
        elif aktuell is not None:
            aktuell.append(re.sub(r"^>\s?", "", roh) if aktuell[0].startswith(">") else roh)
        else:
            aktuell = [roh]
            bloecke.append(aktuell)
    return {" ".join(" ".join(b).split()) for b in bloecke}


class TestEinseiter(ZusammenstellenTestCase):
    """Der Einseiter an erfundenen Bausteinen: genau welche Zeilen, wie viele, `[offen]`, Dateiname
    und Aufruffehler der YAML."""

    def einseiter(self, felder, name="einseiter-beispiel", sicht="auftraggeber", bausteine=None,
                  extra=""):
        """Eine Zusammenstellung `format: einseiter`; `felder` ist [(name, [kennung, ...])]."""
        if bausteine is None:
            bausteine = []
            for _, kennungen in felder:
                bausteine += [k for k in kennungen if k not in bausteine]
        zeilen = ["# Beispiel, erfunden", "titel: Beispielfassung", f"sicht: {sicht}",
                  "format: einseiter", f"felder: [{', '.join(n for n, _ in felder)}]"]
        zeilen += [f"feld_{'abcdefghijklmnopqrstuvwxyz'[i]}: [{', '.join(k)}]"
                   for i, (_, k) in enumerate(felder)]
        zeilen.append(f"bausteine: [{', '.join(bausteine)}]")
        return self.write(f"zusammenstellungen/{name}.yaml", "\n".join(zeilen) + "\n" + extra)

    def beispiel_bausteine(self):
        self.add("01-zweck", "## Abschnitt\n\nFolgende Punkte, Beispiel:\n\n- Erster Punkt, Beispiel,\n"
                             "  mit Fortsetzung.\n- Zweiter Punkt, Beispiel.\n\n"
                             "[offen: noch zu klären]\n\n```mermaid\nflowchart LR\n    A --> B\n```\n\n"
                             "---\n\nEin Absatz, Beispiel,\nüber zwei Zeilen.")
        self.add("02-nutzer", "| Spalte | Wert |\n|---|---|\n| — | — |\n| Beispielzeile | eins |\n"
                              "| [offen] | offen |\n| Zweite Beispielzeile | zwei |\n\n"
                              "- Punkt eins, Beispiel.\n- Punkt zwei, Beispiel.\n- Punkt drei, Beispiel.")
        self.add("03-ziele-nichtziele", "## Nur eine Überschrift\n\n[offen]\n\n| Spalte | Wert |\n"
                                        "|---|---|\n| — | offen |")

    FELDER = [("Erstes Feld", ["01-zweck", "02-nutzer"]), ("Zweites Feld", ["02-nutzer"]),
              ("Leeres Feld", ["03-ziele-nichtziele"])]
    # Unter dem Titel steht die Lesehilfe (0016) — hier nur zu `[offen]`, dem leeren Feld.
    ERWARTET = ("# Beispielfassung\n\n"
                "Lesehilfe zu den Markierungen:\n\n- [offen] — noch zu klären\n\n"
                "## Erstes Feld\n\n"
                "- Erster Punkt, Beispiel, mit Fortsetzung.\n- Zweiter Punkt, Beispiel.\n\n"
                "Ein Absatz, Beispiel, über zwei Zeilen.\n\n"
                "| Spalte | Wert |\n|---|---|\n| Beispielzeile | eins |\n\n"
                "## Zweites Feld\n\n"
                "| Spalte | Wert |\n|---|---|\n| Zweite Beispielzeile | zwei |\n\n"
                "- Punkt eins, Beispiel.\n- Punkt zwei, Beispiel.\n- Punkt drei, Beispiel.\n\n"
                "## Leeres Feld\n\n"
                "[offen]\n")

    def assertEinseiterWritten(self, yaml, name="einseiter-beispiel"):
        code, out, err = self.compose(yaml)
        self.assertEqual((code, err), (0, PDF_HINWEIS), out)
        target = os.path.join(self.out, f"{name}-{DATUM}.md")
        self.assertEqual(out, stdout_von(self.out, name))
        with open(target, encoding="utf-8") as fh:
            return fh.read()

    def test_genau_diese_zeilen(self):
        # Überschriften, Kommentare, Codeblock samt Zaun, Trennlinie, Kopf- und Trennzeile, leere
        # Tabellenzeilen, `[offen]`-Blöcke und eine Einleitung mit `:` zählen nicht; ein Listenpunkt
        # mit Folgezeile und ein Absatz über zwei Zeilen sind je ein Block auf einer Zeile; Kopf- und
        # Trennzeile stehen vor einer übernommenen Tabellenzeile; höchstens vier Blöcke, auch über
        # zwei Bausteine hinweg. Das zweite Feld überspringt die Tabellenzeile, die das erste schon
        # zeigt, und füllt mit den nächsten auf.
        self.beispiel_bausteine()
        self.assertEqual(self.assertEinseiterWritten(self.einseiter(self.FELDER)), self.ERWARTET)

    def test_hoechstens_vier_zeilen_je_feld(self):
        self.add("02-nutzer", "\n".join(f"- Punkt {wort}, Beispiel." for wort in
                                        ("eins", "zwei", "drei", "vier", "fünf", "sechs")))
        text = self.assertEinseiterWritten(self.einseiter([("Ein Feld", ["02-nutzer"])]))
        _, felder = felder_der_ausgabe(text)
        self.assertEqual(felder["Ein Feld"], [f"- Punkt {wort}, Beispiel." for wort in
                                              ("eins", "zwei", "drei", "vier")])
        self.assertNotIn("fünf", text)

    def test_leeres_feld_zeigt_genau_offen(self):
        self.add("01-zweck", "<!-- nur ein Kommentar, Beispiel -->\n\n[offen: Beispiel]")
        self.add("03-ziele-nichtziele", "## Ziele\n\n## Nichtziele")
        self.add("02-nutzer", "Eine Zeile, Beispiel.")
        text = self.assertEinseiterWritten(self.einseiter(
            [("Leer", ["01-zweck", "03-ziele-nichtziele"]), ("Voll", ["02-nutzer"])]))
        _, felder = felder_der_ausgabe(text)
        self.assertEqual(felder, {"Leer": ["[offen]"], "Voll": ["Eine Zeile, Beispiel."]})

    def test_block_statt_zeile(self):
        # Absatz über drei Zeilen, Listenpunkte mit eingerückter Folgezeile, Zitat über zwei Zeilen:
        # je ein Block, die Zeilen mit einem Leerzeichen verbunden, die Wörter unverändert. Gezählt
        # werden Blöcke, nicht Zeilen — der fünfte Block fällt weg.
        self.add("01-zweck", "Ein Absatz, der als Beispiel\nüber drei Zeilen\n   geht.\n\n"
                             "- Ein Punkt, Beispiel,\n  mit Folgezeile.\n- Ein zweiter Punkt,\n"
                             "  ebenso.\n\n> Ein Zitat, Beispiel,\n> über zwei Zeilen.\n\nFünfter Block, Beispiel.")
        text = self.assertEinseiterWritten(self.einseiter([("Feld", ["01-zweck"])]))
        self.assertEqual(text, "# Beispielfassung\n\n## Feld\n\n"
                               "Ein Absatz, der als Beispiel über drei Zeilen geht.\n\n"
                               "- Ein Punkt, Beispiel, mit Folgezeile.\n- Ein zweiter Punkt, ebenso.\n\n"
                               "> Ein Zitat, Beispiel, über zwei Zeilen.\n")

    def test_block_der_auf_doppelpunkt_umbricht_zaehlt(self):
        # Ein Listenpunkt, dessen erste Zeile zufällig auf `:` endet, ist als Block kein Einleiter.
        self.add("09-zulieferungen", "- Fix ist der Termin. Nachgeben muss der Umfang:\n"
                                     "  was fehlt, kommt später, Beispiel.")
        text = self.assertEinseiterWritten(self.einseiter([("Zeitplan", ["09-zulieferungen"])]))
        _, felder = felder_der_ausgabe(text)
        self.assertEqual(felder["Zeitplan"], ["- Fix ist der Termin. Nachgeben muss der Umfang: was fehlt, "
                                              "kommt später, Beispiel."])

    def test_gleicher_block_mit_anderem_umbruch_nur_einmal(self):
        # Doppelt ist ein Block mit demselben Text, gleich wie er umbrochen ist.
        self.add("01-zweck", "Derselbe Absatz als\nBeispiel, erfunden.")
        self.add("03-ziele-nichtziele", "Derselbe Absatz\nals Beispiel,\nerfunden.\n\nEin anderer Absatz, Beispiel.")
        text = self.assertEinseiterWritten(self.einseiter(
            [("Erstes", ["01-zweck"]), ("Zweites", ["03-ziele-nichtziele"])]))
        _, felder = felder_der_ausgabe(text)
        self.assertEqual(felder, {"Erstes": ["Derselbe Absatz als Beispiel, erfunden."],
                                  "Zweites": ["Ein anderer Absatz, Beispiel."]})

    def test_keine_zeile_zweimal_auf_der_seite(self):
        # Drei Felder aus demselben Baustein: das erste nimmt die ersten vier Blöcke, das zweite die
        # nächsten, für das dritte bleibt nichts Neues.
        self.add("02-nutzer", "\n".join(f"- Punkt {wort}, Beispiel." for wort in
                                        ("eins", "zwei", "drei", "vier", "fünf", "sechs")))
        text = self.assertEinseiterWritten(self.einseiter(
            [("Erstes", ["02-nutzer"]), ("Zweites", ["02-nutzer"]), ("Drittes", ["02-nutzer"])]))
        _, felder = felder_der_ausgabe(text)
        self.assertEqual(felder, {
            "Erstes": [f"- Punkt {w}, Beispiel." for w in ("eins", "zwei", "drei", "vier")],
            "Zweites": ["- Punkt fünf, Beispiel.", "- Punkt sechs, Beispiel."],
            "Drittes": ["[offen]"]})

    def test_gleicher_text_aus_zwei_bausteinen_nur_einmal(self):
        # Doppelt ist der Text der Zeile (ohne Leerraum am Rand), nicht die Stelle in einer Datei.
        self.add("01-zweck", "Gleiche Zeile, Beispiel.")
        self.add("03-ziele-nichtziele", "  Gleiche Zeile, Beispiel.\n\nAndere Zeile, Beispiel.")
        text = self.assertEinseiterWritten(self.einseiter(
            [("Feld", ["01-zweck", "03-ziele-nichtziele"]), ("Noch eins", ["03-ziele-nichtziele"])]))
        _, felder = felder_der_ausgabe(text)
        self.assertEqual(felder, {"Feld": ["Gleiche Zeile, Beispiel.", "Andere Zeile, Beispiel."],
                                  "Noch eins": ["[offen]"]})

    def test_tabellenkopf_gilt_nicht_als_doppelt(self):
        # Zwei Felder aus derselben Tabelle: beide zeigen Kopf- und Trennzeile, die Zeilen nur einmal.
        zeilen = [f"| Beispiel {w} | erfunden |" for w in ("eins", "zwei", "drei", "vier", "fünf")]
        self.add("02-nutzer", "| Spalte | Wert |\n|---|---|\n" + "\n".join(zeilen))
        text = self.assertEinseiterWritten(self.einseiter([("Vorn", ["02-nutzer"]), ("Hinten", ["02-nutzer"])]))
        _, felder = felder_der_ausgabe(text)
        self.assertEqual(felder, {"Vorn": ["| Spalte | Wert |", "|---|---|"] + zeilen[:4],
                                  "Hinten": ["| Spalte | Wert |", "|---|---|", zeilen[4]]})

    def test_zeile_mit_doppelpunkt_am_ende_zaehlt_nicht(self):
        # Eine Einleitung, die auf `:` endet, sagt ohne das Folgende nichts: Sie fällt weg, die
        # nächsten Zeilen rücken nach. Hat ein Feld nur solche Zeilen, steht `[offen]`.
        self.add("06-abnahme", "Durchführbare Prüfungen, Beispiel:\n\n- Erste Prüfung, Beispiel.\n"
                               "- Zweite Prüfung, Beispiel.\n\nNoch eine Einleitung, Beispiel:  ")
        self.add("03-ziele-nichtziele", "Nur eine Einleitung, Beispiel:")
        text = self.assertEinseiterWritten(self.einseiter(
            [("Prüfungen", ["06-abnahme"]), ("Leer", ["03-ziele-nichtziele"])]))
        _, felder = felder_der_ausgabe(text)
        self.assertEqual(felder, {"Prüfungen": ["- Erste Prüfung, Beispiel.", "- Zweite Prüfung, Beispiel."],
                                  "Leer": ["[offen]"]})
        self.assertNotIn("Einleitung", text)

    def test_doppelpunkt_im_satz_und_in_tabellen_zaehlt(self):
        # Gegenfall: Ein Doppelpunkt mitten in der Zeile ändert nichts, und eine Tabellenzeile wird
        # ganz übernommen, auch wenn sie ohne Randstrich auf `:` endet.
        self.add("18-risiken", "Gegenmaßnahme: ein Satz als Beispiel.\n\n| Risiko | Hinweis |\n|---|---|\n"
                               "| Beispielrisiko | siehe unten:")
        text = self.assertEinseiterWritten(self.einseiter([("Risiken", ["18-risiken"])]))
        _, felder = felder_der_ausgabe(text)
        self.assertEqual(felder["Risiken"], ["Gegenmaßnahme: ein Satz als Beispiel.", "| Risiko | Hinweis |",
                                             "|---|---|", "| Beispielrisiko | siehe unten:"])

    def test_dateiname_nach_der_zusammenstellung(self):
        self.add("01-zweck", "Eine Zeile, Beispiel.")
        self.assertEinseiterWritten(self.einseiter([("Feld", ["01-zweck"])], name="einseiter-beispiel"))
        self.assertEqual(sorted(os.listdir(self.out)), dateien("einseiter-beispiel"))

    def test_dateiname_auch_ohne_format(self):
        # Gilt für jede Zusammenstellung: Name der Datei, nicht die Sicht.
        self.add("01-zweck", "Eine Zeile, Beispiel.")
        code, out, err = self.compose(self.zusammenstellung("endkunde", ["01-zweck"],
                                                            name="rueckfragen"))
        self.assertEqual((code, err), (0, PDF_HINWEIS), out)
        self.assertEqual(sorted(os.listdir(self.out)), dateien("rueckfragen"))

    def test_keine_ueberschrift_und_kein_offener_zaun_aus_dem_inhalt(self):
        self.add("05-ablauf", "```mermaid\nflowchart TD\n    A --> B\n    B --> C\n```\n\n"
                              "Unterstrichene Überschrift, Beispiel\n===\n\nText, Beispiel.\n\n---\n\n"
                              "# Überschrift im Text\n\nNoch ein Text, Beispiel.")
        text = self.assertEinseiterWritten(self.einseiter([("Ablauf", ["05-ablauf"])]))
        self.assertNotIn("```", text)
        self.assertEqual([z for z in text.split("\n") if z.startswith("#")],
                         ["# Beispielfassung", "## Ablauf"])
        _, felder = felder_der_ausgabe(text)
        self.assertEqual(felder["Ablauf"], ["Text, Beispiel.", "Noch ein Text, Beispiel."])
        self.assertNotIn("Unterstrichene", text)

    def test_ganzer_baustein_wird_geprueft_nicht_nur_der_auszug(self):
        # Der fünfte und sechste Absatz landen nicht auf der Seite und blockieren trotzdem.
        rumpf = "\n\n".join(f"Absatz {wort}, Beispiel." for wort in ("eins", "zwei", "drei", "vier"))
        path = self.add("02-nutzer", rumpf + "\n\nDer Stundensatz als Beispiel.\n\nEs sind 40 Anfragen.")
        yaml = self.einseiter([("Feld", ["02-nutzer"])])
        self.assertBlocked(yaml, f"{path}:{RUMPF_ZEILE + 8}: intern-begriffe: Stundensatz: ",
                           f"{path}:{RUMPF_ZEILE + 10}: zahl: Es sind 40 Anfragen.")
        # Gegenfall: ohne die beiden Zeilen geht derselbe Einseiter durch.
        self.add("02-nutzer", rumpf)
        self.assertEinseiterWritten(yaml)

    def test_feldname_wird_im_auszug_geprueft(self):
        self.add("01-zweck", "Eine Zeile, Beispiel.")
        yaml = self.einseiter([("Marge und Ziele", ["01-zweck"])])
        self.assertBlocked(yaml, f"{yaml}:5: intern-begriffe: Marge: ")

    def test_rangtabelle_bleibt_mit_kopf_ausgenommen(self):
        # Die Zelle Rang ist für `zahl` nur neben der Spalte Wert ausgenommen (0008) — deshalb steht
        # die Kopfzeile mit auf der Seite.
        self.add("24-wertekette", "| Wert | Rang | Begründung |\n|---|---|---|\n"
                                  "| Beispielwert | 1 | erfunden |", "[intern, auftraggeber]")
        text = self.assertEinseiterWritten(self.einseiter([("Werte", ["24-wertekette"])]))
        self.assertIn("| Wert | Rang | Begründung |\n|---|---|---|\n| Beispielwert | 1 | erfunden |\n",
                      text)

    def assertUsage(self, yaml, needle):
        code, out, err = self.compose(yaml)
        self.assertEqual((code, out), (2, ""), err)
        self.assertIn(needle, err)
        self.assertNothingWritten()

    def test_yaml_fehler_exit_2(self):
        self.beispiel_bausteine()
        gut = self.einseiter(self.FELDER)
        with open(gut, encoding="utf-8") as fh:
            text = fh.read()
        faelle = {
            "feld_b fehlt": (text.replace("feld_b: [02-nutzer]\n", ""), "Feld `feld_b` fehlt"),
            "nicht in bausteine": (text.replace("feld_b: [02-nutzer]", "feld_b: [02-nutzer, 04-anforderungen]"),
                                   "`feld_b` nennt 04-anforderungen, das nicht in `bausteine` steht"),
            "ein Schlüssel zu viel": (text + "feld_d: [01-zweck]\n",
                                      "`feld_d` gehört zu keinem Namen in `felder`"),
            "doppelt": (text.replace("feld_b: [02-nutzer]", "feld_b: [02-nutzer, 02-nutzer]"),
                        "`feld_b` nennt 02-nutzer doppelt"),
            "leeres Feld": (text.replace("feld_b: [02-nutzer]", "feld_b: []"),
                            "`feld_b` ist keine Liste mit Bausteinen"),
            "unbekanntes format": (text.replace("format: einseiter", "format: zweiseiter"),
                                   "unbekanntes format: zweiseiter"),
            "felder fehlt": (re.sub(r"(?m)^felder: .*\n", "", text), "Feld `felder` fehlt"),
            "ohne format": (text.replace("format: einseiter\n", ""),
                            "gibt es nur mit `format: einseiter`"),
            "zu viele Namen": (text.replace("felder: [", "felder: [" + ", ".join(
                f"Name {b}" for b in "abcdefghijklmnopqrstuvwxyz") + ", "),
                "`felder` hat zu viele Einträge: 29"),
        }
        for fall, (falsch, needle) in faelle.items():
            with self.subTest(fall=fall):
                self.assertUsage(self.write("zusammenstellungen/einseiter-falsch.yaml", falsch), needle)
        # Gegenfall: die unveränderte YAML.
        self.assertEqual(self.assertEinseiterWritten(gut), self.ERWARTET)


class TestEinseiterDerVorlage(unittest.TestCase):
    """Der Einseiter der Vorlage an einer Kopie des Beispielvorhabens und an der leeren Vorlage."""

    def setUp(self):
        self.tmp = tempfile.mkdtemp(prefix="zusammenstellen-einseiter-")
        self.addCleanup(shutil.rmtree, self.tmp)
        self.projekt = os.path.join(self.tmp, "vorhaben")
        shutil.copytree(BEISPIEL, self.projekt)
        self.docs = os.path.join(self.projekt, "documents")
        self.ausgabe = os.path.join(self.projekt, "ausgabe")
        with open(self.yaml_pfad(EINSEITER), encoding="utf-8") as fh:
            self.einseiter_text = fh.read()

    def yaml_pfad(self, name):
        return os.path.join(self.docs, "zusammenstellungen", f"{name}.yaml")

    def baustein_pfad(self, kennung):
        return os.path.join(self.docs, "bausteine", f"{kennung}.md")

    def compose(self, name):
        return run(self.yaml_pfad(name), "--datum", DATUM)

    def schreibe(self, path, text):
        with open(path, "w", encoding="utf-8") as fh:
            fh.write(text)
        return path

    def ersetze(self, path, alt, neu):
        with open(path, encoding="utf-8") as fh:
            text = fh.read()
        self.assertEqual(text.count(alt), 1, alt)
        return self.schreibe(path, text.replace(alt, neu))

    def assertBlockiert(self, name, *needles):
        code, out, err = self.compose(name)
        self.assertEqual((code, err), (1, ""), out)
        for needle in needles:
            self.assertIn(needle, out)
        self.assertFalse(os.path.exists(self.ausgabe))
        return out

    def test_beispiel_elf_felder_hoechstens_vier_zeilen_woertlich(self):
        code, out, err = self.compose(EINSEITER)
        self.assertEqual((code, err), (0, PDF_HINWEIS), out)
        ziel = os.path.join(self.ausgabe, f"{EINSEITER}-{DATUM}.md")
        self.assertEqual(out, stdout_von(self.ausgabe, EINSEITER))
        with open(ziel, encoding="utf-8") as fh:
            text = fh.read()
        self.assertTrue(text.startswith("# Vorhaben auf einer Seite\n"), text)
        namen, felder = felder_der_ausgabe(text)
        self.assertEqual(namen, EINSEITER_FELDER)
        zuordnung = dict(_FELD_ZEILE.findall(self.einseiter_text))
        self.assertEqual(len(zuordnung), 11)
        for i, name in enumerate(namen):
            kennungen = [k.strip() for k in zuordnung[f"feld_{'abcdefghijklm'[i]}"].split(",")]
            quellen = set()
            for kennung in kennungen:
                with open(self.baustein_pfad(kennung), encoding="utf-8") as fh:
                    quellen |= bloecke_der_quelle(fh.read())
            with self.subTest(feld=name):
                self.assertLessEqual(len(inhaltszeilen_der_ausgabe(felder[name])), 4, felder[name])
                self.assertTrue(felder[name])
                for block in felder[name]:
                    self.assertIn(" ".join(block.split()), quellen, f"{name}: {block}")
        # Kein Block zweimal auf der Seite, keine Einleitung mit `:` außerhalb einer Tabelle.
        alle = [" ".join(z.split()) for name in namen for z in inhaltszeilen_der_ausgabe(felder[name])]
        self.assertEqual(len(alle), len(set(alle)), [z for z in alle if alle.count(z) > 1])
        self.assertEqual([z for z in alle if z.endswith(":") and not z.startswith("|")], [])

    def test_auftraggeber_fassung_desselben_tages_bleibt(self):
        code, out, err = self.compose("auftraggeber")
        self.assertEqual(code, 0, out + err)
        auftraggeber = os.path.join(self.ausgabe, f"auftraggeber-{DATUM}.md")
        self.assertEqual(out, stdout_von(self.ausgabe, "auftraggeber"))
        with open(auftraggeber, "rb") as fh:
            vorher = fh.read()
        stat_vorher = os.stat(auftraggeber)
        code, out, err = self.compose(EINSEITER)
        self.assertEqual(code, 0, out + err)
        self.assertEqual(sorted(os.listdir(self.ausgabe)),
                         sorted(dateien("auftraggeber") + dateien(EINSEITER)))
        with open(auftraggeber, "rb") as fh:
            self.assertEqual(fh.read(), vorher)
        self.assertEqual(os.stat(auftraggeber).st_mtime_ns, stat_vorher.st_mtime_ns)

    def test_vorlage_alle_felder_offen(self):
        out_dir = os.path.join(self.tmp, "vorlage-out")
        code, out, err = run(os.path.join(VORLAGE, "zusammenstellungen", f"{EINSEITER}.yaml"),
                             "--ausgabe", out_dir, "--datum", DATUM)
        self.assertEqual((code, err), (0, PDF_HINWEIS), out)
        with open(os.path.join(out_dir, f"{EINSEITER}-{DATUM}.md"), encoding="utf-8") as fh:
            namen, felder = felder_der_ausgabe(fh.read())
        self.assertEqual(namen, EINSEITER_FELDER)
        self.assertEqual(felder, {name: ["[offen]"] for name in EINSEITER_FELDER})

    def test_feld_mit_internem_baustein_blockiert(self):
        for kennung in ("19-risiken-intern", "21-aufwand-kalkulation", "23-offene-punkte-intern",
                        "25-einschaetzung-beteiligte"):
            with self.subTest(baustein=kennung):
                text = self.einseiter_text.replace("feld_g: [18-risiken]", f"feld_g: [18-risiken, {kennung}]")
                text = text.replace("bausteine: [", f"bausteine: [{kennung}, ")
                self.schreibe(self.yaml_pfad("einseiter-falsch"), text)
                self.assertBlockiert("einseiter-falsch",
                                     f"{self.baustein_pfad(kennung)}:3: sicht: {kennung} nicht für auftraggeber")
        # Gegenfall: die Standard-YAML.
        code, out, err = self.compose(EINSEITER)
        self.assertEqual((code, err), (0, PDF_HINWEIS), out)

    def test_interner_begriff_in_zugeordnetem_baustein_blockiert(self):
        pfad = self.baustein_pfad("18-risiken")
        with open(pfad, encoding="utf-8") as fh:
            original = fh.read()
        zeilen = original.split("\n")
        erste = next(i for i, z in enumerate(zeilen) if z.startswith("- **"))
        for wo, text, nr in (
                ("auf der Seite", original.replace("Am härtesten", "Laut Stundensatz am härtesten", 1),
                 erste + 1),
                ("nicht auf der Seite", original.rstrip("\n") + "\n\nDer Stundensatz ist ein Beispiel.\n",
                 len(original.rstrip("\n").split("\n")) + 2)):
            with self.subTest(wo=wo):
                self.schreibe(pfad, text)
                self.assertBlockiert(EINSEITER, f"{pfad}:{nr}: intern-begriffe: Stundensatz: ")
        # Gegenfall: ohne den Begriff.
        self.schreibe(pfad, original)
        code, out, err = self.compose(EINSEITER)
        self.assertEqual((code, err), (0, PDF_HINWEIS), out)

    def test_yaml_fehler_am_einseiter_exit_2(self):
        faelle = {
            "feld_i fehlt": (self.einseiter_text.replace("feld_i: [14-betrieb-uebergabe]\n", ""),
                             "Feld `feld_i` fehlt (für Betrieb und laufende Kosten)"),
            "nicht in bausteine": (self.einseiter_text.replace("feld_i: [14-betrieb-uebergabe]",
                                                            "feld_i: [14-betrieb-uebergabe, 15-zugang-sicherung]"),
                                   "`feld_i` nennt 15-zugang-sicherung, das nicht in `bausteine` steht"),
        }
        for fall, (text, needle) in faelle.items():
            with self.subTest(fall=fall):
                self.assertNotEqual(text, self.einseiter_text)
                self.schreibe(self.yaml_pfad("einseiter-falsch"), text)
                code, out, err = self.compose("einseiter-falsch")
                self.assertEqual((code, out), (2, ""), err)
                self.assertIn(needle, err)
                self.assertFalse(os.path.exists(self.ausgabe))
        # Gegenfall: die Standard-YAML.
        code, out, err = self.compose(EINSEITER)
        self.assertEqual((code, err), (0, PDF_HINWEIS), out)

    def test_gate_befund_in_zugeordnetem_baustein_blockiert(self):
        # EVR E3 ohne Messweg in 26 — 26 landet im Beispiel gar nicht auf der Seite (06 und 24 füllen
        # Kennzahlen und Werte), blockiert aber trotzdem (0010, 0014).
        pfad = self.ersetze(self.baustein_pfad("26-werte-im-system"),
                            "| Netzprotokoll des Rechenzentrums, Abfrage beim Betreiber |", "|  |")
        with open(pfad, encoding="utf-8") as fh:
            nr = next(i for i, z in enumerate(fh.read().split("\n"), 1) if z.startswith("| E3 |"))
        self.assertBlockiert(EINSEITER, f"{pfad}:{nr}: messweg: ")
        # In der Arbeitsfassung warnt derselbe Befund nur (0010) — der Einseiter ist keine.
        code, out, err = self.compose("intern")
        self.assertEqual(code, 0, out + err)
        self.assertIn(f"{pfad}:{nr}: messweg: ", err)


# --- Markierungen im fertigen Dokument (Entscheidung 0016) ----------------------------------------

SATZ_GEMESSEN = "- [gemessen] — im Code oder in den Projektdokumenten belegt"
SATZ_ANNAHME = "- [Annahme] — Aussage aus dem Gespräch, nicht durch eine Datei belegt"
SATZ_OFFEN = "- [offen] — noch zu klären"
RUMPF_MARKIERT = ("Die Anwendung speichert Profile [gemessen].\n"
                  "Antwortzeit unter 2 Sekunden [Annahme], im Mittel.\n\n"
                  "- [Annahme] Ein Punkt, Beispiel.\n"
                  "- Ein Punkt ([gemessen]) mit Klammer.")


class TestMarkierungen(ZusammenstellenTestCase):
    """Lesehilfe (`zeigen`, Standard) und Ausblenden an erfundenen Bausteinen; die Leckprüfung sieht
    den Text vor dem Ausblenden."""

    def mit_markierungen(self, sicht, kennungen, wert=None, name="markiert"):
        zeilen = ["# Beispiel, erfunden", "titel: Beispielfassung", f"sicht: {sicht}",
                  f"bausteine: [{', '.join(kennungen)}]"]
        if wert is not None:
            zeilen.append(f"markierungen: {wert}")
        return self.write(f"zusammenstellungen/{name}.yaml", "\n".join(zeilen) + "\n")

    def test_lesehilfe_nur_zu_vorkommenden_markierungen(self):
        # Ohne Feld `markierungen`: unter dem Titel die Sätze zu [gemessen] und [Annahme], nicht der
        # zu [offen] — der kommt im Dokument nicht vor.
        self.add("01-zweck", RUMPF_MARKIERT)
        text = self.assertWritten(self.mit_markierungen("auftraggeber", ["01-zweck"]), "markiert")
        zeilen = text.split("\n")
        self.assertEqual(zeilen[:7], ["# Beispielfassung", "", "Lesehilfe zu den Markierungen:", "",
                                      SATZ_GEMESSEN, SATZ_ANNAHME, ""])
        self.assertNotIn(SATZ_OFFEN, zeilen)
        self.assertIn("Die Anwendung speichert Profile [gemessen].", zeilen)

    def test_zeigen_ausdruecklich_wie_ohne_feld(self):
        self.add("01-zweck", RUMPF_MARKIERT + "\n\nDer Starttermin ist [offen].")
        ohne = self.assertWritten(self.mit_markierungen("auftraggeber", ["01-zweck"]), "markiert")
        os.remove(os.path.join(self.out, f"markiert-{DATUM}.md"))
        mit = self.assertWritten(self.mit_markierungen("auftraggeber", ["01-zweck"], "zeigen"),
                                 "markiert")
        self.assertEqual(mit, ohne)
        self.assertIn(SATZ_OFFEN, mit.split("\n"))

    def test_ohne_markierung_keine_lesehilfe(self):
        self.add("01-zweck")
        text = self.assertWritten(self.mit_markierungen("auftraggeber", ["01-zweck"]), "markiert")
        self.assertNotIn("Lesehilfe", text)
        self.assertEqual(text.split("\n")[:3], ["# Beispielfassung", "", "# Beispiel zweck"])

    def test_ausblenden(self):
        self.add("01-zweck", RUMPF_MARKIERT + "\n\nDer Starttermin ist [offen].")
        text = self.assertWritten(self.mit_markierungen("auftraggeber", ["01-zweck"], "ausblenden"),
                                  "markiert")
        zeilen = text.split("\n")
        for zeile in ("Die Anwendung speichert Profile.", "Antwortzeit unter 2 Sekunden, im Mittel.",
                      "- Ein Punkt, Beispiel.", "- Ein Punkt mit Klammer.",
                      "Der Starttermin ist offen."):
            self.assertIn(zeile, zeilen)
        self.assertNotIn("[gemessen]", text)
        self.assertNotIn("[Annahme]", text)
        self.assertNotIn("[offen]", text)
        self.assertNotIn("Lesehilfe", text)
        self.assertIsNone(re.search(r"[ \t][.,;:!?)]", text), text)
        self.assertNotIn("  ", text)

    def test_ausblenden_im_einseiter(self):
        # Auch der Einseiter: das leere Feld zeigt das Wort „offen“, keine Lesehilfe (0016).
        self.add("01-zweck", "Die Anwendung speichert Profile [gemessen].")
        self.add("02-nutzer", "[offen]")
        self.write("zusammenstellungen/einseiter.yaml",
                   "titel: Beispielfassung\nsicht: auftraggeber\nformat: einseiter\n"
                   "felder: [Erstes Feld, Leeres Feld]\nfeld_a: [01-zweck]\nfeld_b: [02-nutzer]\n"
                   "bausteine: [01-zweck, 02-nutzer]\nmarkierungen: ausblenden\n")
        text = self.assertWritten(os.path.join(self.d, "zusammenstellungen", "einseiter.yaml"), "einseiter")
        self.assertEqual(text, "# Beispielfassung\n\n## Erstes Feld\n\n"
                               "Die Anwendung speichert Profile.\n\n## Leeres Feld\n\noffen\n")

    def test_leckpruefung_vor_dem_ausblenden(self):
        # Ein interner Begriff blockiert die Kundenfassung auch mit `ausblenden`: Befund der
        # Begriffsprüfung (Regel intern-begriffe), Exit 1, nichts geschrieben.
        path = self.add("01-zweck", "Der Stundensatz [Annahme] liegt bei Beispielwert.")
        yaml = self.mit_markierungen("endkunde", ["01-zweck"], "ausblenden")
        blocking, _, written = zusammenstellen.run([yaml, "--ausgabe", self.out, "--datum", DATUM])
        self.assertIsNone(written)
        self.assertIn(f"{path}:{RUMPF_ZEILE}: intern-begriffe: Stundensatz: "
                      "Der Stundensatz [Annahme] liegt bei Beispielwert.", blocking)
        self.assertBlocked(yaml, "intern-begriffe: Stundensatz")

    MERMAID = ("```mermaid\nflowchart LR\n    A[Upload] --> B[offen]\n    B --> C[gemessen]\n"
               "    C --> D[Annahme: Prüfung]\n```")

    def test_codeblock_bleibt_beim_ausblenden_unveraendert(self):
        # Ein Mermaid-Diagramm ist Code (Zaunregel der Gates, 0004/0009): `B[offen]` bleibt ein
        # Knoten, nichts darin wird ausgeblendet; außerhalb des Zauns wirkt das Ausblenden weiter.
        self.add("01-zweck", "Ein Satz [gemessen].\n\n" + self.MERMAID)
        text = self.assertWritten(self.mit_markierungen("auftraggeber", ["01-zweck"], "ausblenden"),
                                  "markiert")
        self.assertIn("\n" + self.MERMAID + "\n", text)
        self.assertIn("\nEin Satz.\n", text)

    def test_marke_nur_im_codeblock_gibt_keine_lesehilfe(self):
        self.add("01-zweck", "Ein Satz ohne Markierung.\n\n" + self.MERMAID)
        text = self.assertWritten(self.mit_markierungen("auftraggeber", ["01-zweck"]), "markiert")
        self.assertNotIn("Lesehilfe", text)
        self.assertIn("\n" + self.MERMAID + "\n", text)

    def test_unbekannter_wert_exit_2(self):
        self.add("01-zweck", RUMPF_MARKIERT)
        code, out, err = self.compose(self.mit_markierungen("auftraggeber", ["01-zweck"], "verstecken"))
        self.assertEqual((code, out), (2, ""), err)
        self.assertIn("unbekannter Wert für markierungen: verstecken (erlaubt: zeigen, ausblenden)", err)
        self.assertNothingWritten()

    def test_ohne_markierungen_je_zeile(self):
        # Der Leerraum um eine entfernte Markierung, an der Funktion selbst.
        for roh, erwartet in (
                ("[gemessen] Am Anfang.", "Am Anfang."),
                ("  - [Annahme] eingerückt", "  - eingerückt"),
                ("Vor dem Punkt [gemessen].", "Vor dem Punkt."),
                ("Am Ende [Annahme]", "Am Ende"),
                ("Zwei [gemessen] [Annahme] hintereinander.", "Zwei hintereinander."),
                ("Mitten [ANNAHME] im Satz", "Mitten im Satz"),
                ("| Zeile | drei [gemessen] |", "| Zeile | drei |"),
                ("In Backticks `Annahme`, auch.", "In Backticks, auch."),
                ("Wert `[gemessen]` hier.", "Wert hier."),
                ("x ( [gemessen] ) y", "x y"),
                ("Noch [Offen] und [offen: Tag bestätigen].", "Noch Offen und offen: Tag bestätigen."),
                ("Termin [Annahme: laut Gespräch] fest.", "Termin (laut Gespräch) fest."),
                ("Ohne Markierung, unverändert  so.", "Ohne Markierung, unverändert  so."),
                ("[Annahmen] ist keine Markierung.", "[Annahmen] ist keine Markierung.")):
            with self.subTest(roh=roh):
                self.assertEqual(zusammenstellen.ohne_markierungen(roh), erwartet)

    def test_entscheidung_0016_nennt_0009_und_0012(self):
        with open(os.path.join(ROOT, "documents", "decisions", "0016-markierungen-im-export.md"),
                  encoding="utf-8") as fh:
            text = fh.read()
        self.assertIn("0009-zusammenstellen.md", text)
        self.assertIn("0012-bestand-und-eingangsdokumente.md", text)



# --- HTML und PDF (0017) --------------------------------------------------------------------------

# Eine Attrappe für den Browser: protokolliert ihre Argumente und schreibt, wie Chromium, eine Datei an
# den Pfad aus `--print-to-pdf=…` — oder endet mit dem eingestellten Exit, ohne zu schreiben.
ATTRAPPE = """#!{python}
import sys
with open({log!r}, "a", encoding="utf-8") as fh:
    fh.write("\\n".join(sys.argv[1:]) + "\\n")
if {code} != 0:
    sys.exit({code})
for arg in sys.argv[1:]:
    if arg.startswith("--print-to-pdf="):
        with open(arg.split("=", 1)[1], "wb") as fh:
            fh.write(b"%PDF-1.4 Beispiel, erfunden\\n")
"""

MERMAID = "```mermaid\nflowchart LR\n    A[Mail, Beispiel] --> B[Vorschlag]\n```"
TABELLE = "| Spalte | Wert |\n|---|---|\n| Beispielzeile | eins |"


def text_der_seite(seite):
    """Der sichtbare Text in <main> einer erzeugten Seite: Tags entfernt, Entitäten aufgelöst. Das
    Inhaltsverzeichnis (0017) zählt nicht mit — es wiederholt nur die Überschriften."""
    rumpf = seite.split("<main>", 1)[1].split("</main>", 1)[0]
    rumpf = re.sub(r'(?s)<nav class="inhalt".*?</nav>', " ", rumpf)
    return ausgabe_html.html.unescape(re.sub(r"<[^>]+>", " ", rumpf))


class TestHtmlUndPdf(ZusammenstellenTestCase):
    def attrappe(self, name="chromium", code=0):
        """Ein Verzeichnis nur mit der Attrappe `name`; liefert (env mit diesem PATH, Protokollpfad)."""
        verzeichnis = os.path.join(self.tmp, f"pfad-{name}-{code}")
        os.makedirs(verzeichnis)
        log = os.path.join(self.tmp, f"aufrufe-{name}-{code}.log")
        pfad = os.path.join(verzeichnis, name)
        with open(pfad, "w", encoding="utf-8") as fh:
            fh.write(ATTRAPPE.format(python=sys.executable, log=log, code=code))
        os.chmod(pfad, 0o755)
        return dict(os.environ, PATH=verzeichnis), log

    def beispiel(self, sicht="auftraggeber"):
        self.add("01-zweck", "Ein Satz mit **Fett** und `Code`, Beispiel.\n\n" + TABELLE + "\n\n"
                 + MERMAID)
        return self.zusammenstellung(sicht, ["01-zweck"])

    def seite(self, name):
        with open(os.path.join(self.out, f"{name}-{DATUM}.html"), encoding="utf-8") as fh:
            return fh.read()

    # AC „HTML entsteht“.

    def test_html_entsteht_mit_titel_tabelle_und_mermaid(self):
        self.assertWritten(self.beispiel(), "auftraggeber")
        seite = self.seite("auftraggeber")
        self.assertTrue(seite.startswith("<!doctype html>\n"), seite[:80])
        self.assertIn("<h1>Beispielfassung</h1>", seite)
        self.assertIn("<table>", seite)
        self.assertIn("<th>Spalte</th>", seite)
        self.assertIn("<td>Beispielzeile</td>", seite)
        self.assertIn('<div class="mermaid">flowchart LR\n    A[Mail, Beispiel] --&gt; B[Vorschlag]'
                      "</div>", seite)
        self.assertIn("<strong>Fett</strong>", seite)
        self.assertIn("<code>Code</code>", seite)
        # Kopfzeile mit Titel und Stand, Druck-CSS für A4, Mermaid aus fester Fassung.
        self.assertIn("<span>Stand 2026-11-17</span>", seite)
        self.assertIn("size: A4", seite)
        self.assertIn('content: "Stand 2026-11-17"', seite)
        self.assertIn(f'src="{ausgabe_html.MERMAID_URL}"', seite)
        self.assertIn("mermaid@10.9.1", ausgabe_html.MERMAID_URL)

    def test_html_aus_dem_fertigen_text(self):
        # Lesehilfe und Ausblenden (0016) wirken auf das HTML genauso wie auf das Markdown.
        self.add("01-zweck", RUMPF_MARKIERT)
        self.write("zusammenstellungen/aus.yaml", "titel: Beispielfassung\nsicht: auftraggeber\n"
                   "bausteine: [01-zweck]\nmarkierungen: ausblenden\n")
        self.assertWritten(os.path.join(self.d, "zusammenstellungen", "aus.yaml"), "aus")
        seite = text_der_seite(self.seite("aus"))
        self.assertNotIn("[gemessen]", seite)
        self.assertNotIn("Lesehilfe", seite)
        for path in ausgaben(self.out, "aus"):
            os.remove(path)
        self.assertWritten(self.zusammenstellung("auftraggeber", ["01-zweck"]), "auftraggeber")
        seite = text_der_seite(self.seite("auftraggeber"))
        self.assertIn(zusammenstellen.LESEHILFE_TITEL, seite)
        self.assertIn("[gemessen]", seite)

    def test_ohne_mermaid_kein_skript(self):
        self.add("01-zweck")
        self.assertWritten(self.zusammenstellung("auftraggeber", ["01-zweck"]), "auftraggeber")
        self.assertNotIn("<script", self.seite("auftraggeber"))

    def test_nichts_wird_verschluckt(self):
        # Die volle Fassung des Beispielvorhabens: Jedes Wort des Markdowns steht in derselben
        # Reihenfolge als Text im HTML — außer der Sprachangabe eines Codezauns und der Nummer
        # eines nummerierten Listenpunkts, die zu Markup werden.
        projekt = os.path.join(self.tmp, "vorhaben")
        shutil.copytree(BEISPIEL, projekt)
        yaml = os.path.join(projekt, "documents", "zusammenstellungen", "vollstaendig.yaml")
        code, out, err = run(yaml, "--ausgabe", self.out, "--datum", DATUM)
        self.assertEqual(code, 0, out + err)
        md_pfad, html_pfad = out.splitlines()
        with open(md_pfad, encoding="utf-8") as fh:
            md = fh.read()
        with open(html_pfad, encoding="utf-8") as fh:
            seite = fh.read()
        self.assertIn('<div class="mermaid">', seite)
        md = re.sub(r"(?m)^( {0,3})(`{3,}|~{3,})[ \t]*\S*", "", md)
        md = re.sub(r"(?m)^( *)\d{1,9}[.)](?=[ \t])", "", md)
        # Die Richtung eines breiten Diagramms ist im Druck eine andere (0017); das Wort danach ist
        # deshalb nicht Teil des Vergleichs.
        richtung = re.compile(r"(?m)^([ \t]*(?:flowchart|graph)[ \t]+)(?:LR|RL|TB|TD|BT)\b")
        woerter = re.compile(r"\w+")
        self.assertEqual(woerter.findall(richtung.sub(r"\1", text_der_seite(seite))),
                         woerter.findall(richtung.sub(r"\1", md)))

    # AC „Kein Fremdpaket“.

    def test_nur_standardbibliothek(self):
        eigene = {os.path.splitext(n)[0] for n in os.listdir(os.path.join(ROOT, "scripts"))
                  if n.endswith(".py")}
        for name in ("zusammenstellen.py", "ausgabe_html.py"):
            with open(os.path.join(ROOT, "scripts", name), encoding="utf-8") as fh:
                zeilen = [z for z in fh.read().split("\n") if re.match(r"^(import|from) ", z)]
            self.assertTrue(zeilen, name)
            for zeile in zeilen:
                modul = zeile.split()[1].split(".")[0]
                with self.subTest(datei=name, zeile=zeile):
                    self.assertTrue(modul in sys.stdlib_module_names or modul in eigene, zeile)

    def test_fremdpaket_wuerde_auffallen(self):
        # Gegenprobe für die Prüfung oben: `import markdown` ist weder Standardbibliothek noch eigen.
        self.assertNotIn("markdown", sys.stdlib_module_names)
        self.assertFalse(os.path.exists(os.path.join(ROOT, "scripts", "markdown.py")))

    # AC „PDF optional“.

    def test_ohne_browser_html_kein_pdf_hinweis(self):
        code, out, err = self.compose(self.beispiel())
        self.assertEqual((code, out, err), (0, stdout_von(self.out, "auftraggeber"), PDF_HINWEIS))
        self.assertEqual(sorted(os.listdir(self.out)), dateien("auftraggeber"))

    def test_mit_attrappe_entsteht_das_pdf(self):
        env, log = self.attrappe()
        code, out, err = run(self.beispiel(), "--ausgabe", self.out, "--datum", DATUM, env=env)
        self.assertEqual((code, err), (0, ""), out)
        endungen = (".md", ".html", ".pdf")
        self.assertEqual(out, stdout_von(self.out, "auftraggeber", endungen))
        self.assertEqual(sorted(os.listdir(self.out)), dateien("auftraggeber", endungen))
        md, seite, pdf = ausgaben(self.out, "auftraggeber", endungen)
        with open(pdf, "rb") as fh:
            self.assertTrue(fh.read().startswith(b"%PDF"))
        with open(log, encoding="utf-8") as fh:
            argumente = fh.read().split("\n")
        self.assertIn("--headless", argumente)
        self.assertIn("file://" + os.path.realpath(seite), argumente)
        self.assertTrue(any(a.startswith("--virtual-time-budget=") for a in argumente), argumente)
        self.assertTrue(any(a.startswith("--user-data-dir=") for a in argumente), argumente)

    def test_google_chrome_wird_auch_gefunden(self):
        env, _ = self.attrappe("google-chrome")
        code, out, err = run(self.beispiel(), "--ausgabe", self.out, "--datum", DATUM, env=env)
        self.assertEqual((code, err), (0, ""), out)
        self.assertTrue(os.path.isfile(os.path.join(self.out, f"auftraggeber-{DATUM}.pdf")))

    def test_misslungener_druck_ist_kein_fehler(self):
        env, _ = self.attrappe(code=3)
        code, out, err = run(self.beispiel(), "--ausgabe", self.out, "--datum", DATUM, env=env)
        self.assertEqual((code, out), (0, stdout_von(self.out, "auftraggeber")), err)
        self.assertTrue(err.startswith("zusammenstellen.py: pdf: entfällt — Browser endete mit "
                                       "Exit 3 ("), err)
        self.assertEqual(len(err.splitlines()), 1, err)
        self.assertEqual(sorted(os.listdir(self.out)), dateien("auftraggeber"))

    def test_veraltetes_pdf_wird_entfernt(self):
        env, _ = self.attrappe()
        yaml = self.beispiel()
        self.assertEqual(run(yaml, "--ausgabe", self.out, "--datum", DATUM, env=env)[0], 0)
        self.assertIn(f"auftraggeber-{DATUM}.pdf", os.listdir(self.out))
        code, out, err = self.compose(yaml)
        self.assertEqual(code, 0, out + err)
        self.assertTrue(err.startswith(PDF_HINWEIS), err)
        self.assertIn("ist entfernt", err)
        self.assertEqual(sorted(os.listdir(self.out)), dateien("auftraggeber"))

    # AC „Blockiert bleibt blockiert“.

    def test_leckbefund_schreibt_weder_md_noch_html_noch_pdf(self):
        env, log = self.attrappe()
        path = self.add("02-nutzer", "Die Marge als Beispiel.\n\n" + MERMAID)
        yaml = self.zusammenstellung("endkunde", ["02-nutzer"])
        code, out, err = run(yaml, "--ausgabe", self.out, "--datum", DATUM, env=env)
        self.assertEqual((code, err), (1, ""), out)
        self.assertIn(f"{path}:{RUMPF_ZEILE}: intern-begriffe: Marge: ", out)
        self.assertNothingWritten()
        self.assertFalse(os.path.exists(log), "der Browser darf gar nicht aufgerufen werden")

    def test_entscheidung_0017_nennt_0009_und_mermaid(self):
        with open(os.path.join(ROOT, "documents", "decisions", "0017-html-pdf-und-druckbild.md"),
                  encoding="utf-8") as fh:
            text = fh.read()
        self.assertIn("0009-zusammenstellen.md", text)
        self.assertIn(ausgabe_html.MERMAID_URL, text)


class TestUmwandlung(unittest.TestCase):
    """Die Markdown-Umwandlung in scripts/ausgabe_html.py an einzelnen Blöcken."""

    def html(self, text):
        return "\n".join(ausgabe_html.bloecke(text.split("\n")))

    def test_ueberschriften_und_absatz(self):
        self.assertEqual(self.html("# Eins\n\n### Drei\n\nZeile eins\nZeile zwei"),
                         "<h1>Eins</h1>\n<h3>Drei</h3>\n<p>Zeile eins\nZeile zwei</p>")

    def test_rohes_html_bleibt_text(self):
        self.assertEqual(self.html("Ein <script>alert(1)</script> & Beispiel"),
                         "<p>Ein &lt;script&gt;alert(1)&lt;/script&gt; &amp; Beispiel</p>")

    def test_unbekanntes_bleibt_text(self):
        self.assertEqual(self.html("Ein [Link](https://beispiel.invalid) und *kursiv*."),
                         "<p>Ein [Link](https://beispiel.invalid) und *kursiv*.</p>")

    def test_fett_und_code(self):
        self.assertEqual(ausgabe_html.inline("**fett** __auch__ `**nicht** <b>` ein_wort_"),
                         "<strong>fett</strong> <strong>auch</strong> "
                         "<code>**nicht** &lt;b&gt;</code> ein_wort_")

    def test_listen_verschachtelt_und_nummeriert(self):
        self.assertEqual(self.html("- eins\n  weiter\n  - innen\n- zwei\n\n3. drei\n4. vier"),
                         "<ul><li>eins\nweiter<ul><li>innen</li></ul></li><li>zwei</li></ul>"
                         '<ol start="3"><li>drei</li><li>vier</li></ol>')

    def test_tabelle_mit_ausrichtung_und_maskiertem_strich(self):
        self.assertEqual(
            self.html("| A | B |\n|:--|--:|\n| x \\| y | `a|b` |"),
            '<table>\n<thead><tr><th style="text-align: left">A</th>'
            '<th style="text-align: right">B</th></tr></thead>\n<tbody>\n'
            '<tr><td style="text-align: left">x | y</td>'
            '<td style="text-align: right"><code>a|b</code></td></tr>\n</tbody></table>')

    def test_strich_ohne_trennzeile_ist_absatz(self):
        self.assertEqual(self.html("| nur | eine Zeile |"), "<p>| nur | eine Zeile |</p>")

    def test_codeblock_maskiert_und_zitat(self):
        self.assertEqual(self.html("```python\nif a < b:\n    pass\n```\n\n> Zitat **fett**"),
                         '<pre><code class="language-python">if a &lt; b:\n    pass</code></pre>\n'
                         "<blockquote>\n<p>Zitat <strong>fett</strong></p>\n</blockquote>")

    def test_mermaid_als_div(self):
        self.assertEqual(self.html("~~~mermaid\nA --> B[offen]\n~~~"),
                         '<div class="mermaid">A --&gt; B[offen]</div>')

    def test_trennlinie(self):
        self.assertEqual(self.html("oben\n\n---\n\nunten"), "<p>oben</p>\n<hr>\n<p>unten</p>")

    def test_titel_im_css_maskiert(self):
        seite = ausgabe_html.dokument('# Titel "mit" </style> @@STAND@@\n', "2026-11-17")
        self.assertIn('content: "Titel \\"mit\\" \\3C /style> @@STAND@@"', seite)
        self.assertEqual(seite.count("</style>"), 1)
        self.assertIn("<title>Titel &quot;mit&quot; &lt;/style&gt; @@STAND@@</title>", seite)



# --- Management Summary (Entscheidung 0018) -------------------------------------------------------

SUMMARY = "# Management Summary"
VORSCHLAG = os.path.join(ROOT, "scripts", "vorschlag.py")
KOPF_22 = "| Punkt | Wer klärt | Folge, solange er offen bleibt |\n|---|---|---|\n"
KOPF_09 = "| Termin | Datum | Quelle | Folge bei Überschreitung |\n|---|---|---|---|\n"
ZWECK_MIT_ABSCHNITTEN = (
    "Eine Einleitung außerhalb der Abschnitte, Beispiel.\n\n"
    "## Wer das Problem hat\n\n"
    "Die Sachbearbeitung im Beispielamt tippt Anträge ab.\n\n"
    "### Genauer\n\n"
    "Jeder Antrag kommt als Papier, Beispiel.\n\n"
    "Ein dritter Block im Abschnitt, Beispiel.\n\n"
    "## Woran man merkt, dass es gelöst ist\n\n"
    "- Zu jedem Antrag liegt ein Vorschlag bereit, Beispiel.\n\n"
    "## Weiteres\n\n"
    "Ein Satz nach den Abschnitten, Beispiel.")
RISIKEN_MIT_ABSCHNITT = (
    "Ein allgemeines Risiko vorweg, Beispiel.\n\n"
    "## Was das Vorhaben sicher scheitern ließe\n\n"
    "- Die Daten des Beispielamts kommen nicht, Beispiel.\n\n"
    "## Kleinere Risiken\n\n"
    "- Ein kleines Risiko, Beispiel.")


def zeile_22(punkt, wer):
    return f"| {punkt} | {wer} | Die Arbeit wartet, Beispiel |"


def zeile_09(termin, datum):
    return f"| {termin} | {datum} | Vertrag: Beispielvertrag | Keine, Beispiel |"


def summary_von(text):
    """Die Zeilen der Management Summary: ab ihrer Überschrift bis vor die nächste `# `-Zeile."""
    zeilen = text.split("\n")
    start = zeilen.index(SUMMARY)
    ende = next((i for i in range(start + 1, len(zeilen)) if zeilen[i].startswith("# ")),
                len(zeilen))
    return zeilen[start:ende]


def punkt_von(summary, titel):
    """Die Zeilen unter `## <titel>` in der Summary bis zur nächsten Überschrift; None ohne Punkt."""
    if f"## {titel}" not in summary:
        return None
    start = summary.index(f"## {titel}") + 1
    ende = next((i for i in range(start, len(summary)) if summary[i].startswith("#")), len(summary))
    return [z for z in summary[start:ende] if z.strip()]


def datenzeilen(zeilen):
    """Die Tabellenzeilen ohne Kopf- und Trennzeile."""
    tabelle = [z for z in zeilen if z.startswith("|")]
    return [z for z in tabelle if not _TRENNZEILE.match(z)][1:]


class TestManagementSummary(ZusammenstellenTestCase):
    """Feld `zusammenfassung` (0018): Auswahl nach fester Regel, nur aus Bausteinen der
    Zusammenstellung, vor der Leckprüfung eingefügt. Alle Inhalte erfunden, als Beispiel."""

    def vorhaben(self, sicht, kennungen, wert="ja", name="summary", extra=""):
        zeilen = ["# Beispiel, erfunden", "titel: Beispielfassung", f"sicht: {sicht}",
                  f"bausteine: [{', '.join(kennungen)}]"]
        if wert is not None:
            zeilen.append(f"zusammenfassung: {wert}")
        return self.write(f"zusammenstellungen/{name}.yaml", "\n".join(zeilen) + "\n" + extra)

    def alle_quellen(self, rumpf_22=None, rumpf_09=None):
        self.add("01-zweck", ZWECK_MIT_ABSCHNITTEN)
        self.add("09-zulieferungen", rumpf_09 or KOPF_09 + zeile_09("Abnahme, Beispiel", "15.12.2026"))
        self.add("18-risiken", RISIKEN_MIT_ABSCHNITT)
        self.add("22-offene-punkte", rumpf_22 or KOPF_22 + zeile_22("Formularfrage, Beispiel",
                                                                    "Wasserverband"))
        self.add("29-einordnung-ai-act", TestGates.einordnung())
        self.add("30-einordnung-kurz", TestGates.kurz())
        return ["01-zweck", "09-zulieferungen", "18-risiken", "22-offene-punkte",
                "30-einordnung-kurz"]

    # AC „Seite entsteht“.

    def test_seite_entsteht_nach_dem_titel(self):
        kennungen = self.alle_quellen()
        text = self.assertWritten(self.vorhaben("auftraggeber", kennungen), "summary")
        zeilen = text.split("\n")
        self.assertEqual(zeilen[:3], ["# Beispielfassung", "", SUMMARY])
        summary = summary_von(text)
        self.assertIn("Vorläufige Klasse: minimales Risiko", summary)
        self.assertIn("Transparenzpflichten: keine.", summary)
        self.assertIn(zeile_09("Abnahme, Beispiel", "15.12.2026"), summary)
        self.assertIn(zeile_22("Formularfrage, Beispiel", "Wasserverband"), summary)
        self.assertEqual([z for z in summary if z.startswith("## ")],
                         ["## Worum es geht", "## Einordnung EU AI Act", "## Was zu tun ist",
                          "## Termine", "## Größte Risiken"])
        # Danach folgen die Bausteine wie bisher.
        self.assertEqual(zeilen[len(summary) + 2], "# Beispiel zweck")

    def test_ohne_feld_oder_mit_nein_keine_seite(self):
        kennungen = self.alle_quellen()
        for wert in (None, "nein"):
            with self.subTest(wert=wert):
                text = self.assertWritten(self.vorhaben("auftraggeber", kennungen, wert), "summary")
                self.assertNotIn("Management Summary", text)
                self.assertEqual(text.split("\n")[:3], ["# Beispielfassung", "", "# Beispiel zweck"])
                for path in ausgaben(self.out, "summary"):
                    os.remove(path)

    def test_nach_der_lesehilfe_und_seitenumbruch_im_html(self):
        # Mit Markierung steht die Lesehilfe zuerst; im HTML beginnt nach der Summary eine neue
        # Seite, genau vor dem ersten Baustein — auch, wenn die Lesehilfe Zeilen einschiebt.
        kennungen = self.alle_quellen(rumpf_09=KOPF_09 + zeile_09("Abnahme, Beispiel", "15.12.2026")
                                      + "\n" + zeile_09("Ausschuss, Beispiel", "[offen]"))
        text = self.assertWritten(self.vorhaben("auftraggeber", kennungen), "summary")
        zeilen = text.split("\n")
        self.assertEqual(zeilen[:2], ["# Beispielfassung", ""])
        self.assertEqual(zeilen[2], zusammenstellen.LESEHILFE_TITEL)
        self.assertLess(zeilen.index(SATZ_OFFEN), zeilen.index(SUMMARY))
        with open(os.path.join(self.out, f"summary-{DATUM}.html"), encoding="utf-8") as fh:
            seite = fh.read()
        self.assertEqual(seite.count('<div class="seitenumbruch"></div>'), 1)
        # Nach dem Umbruch das Inhaltsverzeichnis (0017), dann der erste Baustein.
        self.assertRegex(seite, r'(?s)<div class="seitenumbruch"></div>\n<nav class="inhalt"[^>]*>'
                         r'(?:(?!</nav>).)*</nav>\n<h1 id="baustein-1" class="baustein">'
                         r"Beispiel zweck</h1>")
        self.assertNotIn('href="#baustein-0"', seite)
        self.assertNotIn(">Management Summary</a>", seite)
        self.assertLess(seite.index("<h1>Management Summary</h1>"),
                        seite.index('<div class="seitenumbruch">'))
        self.assertIn("div.seitenumbruch { break-after: page;", seite)

    def test_ohne_summary_kein_seitenumbruch(self):
        kennungen = self.alle_quellen()
        self.assertWritten(self.vorhaben("auftraggeber", kennungen, None), "summary")
        with open(os.path.join(self.out, f"summary-{DATUM}.html"), encoding="utf-8") as fh:
            self.assertNotIn('<div class="seitenumbruch">', fh.read())

    # AC „Nur aus der Zusammenstellung“.

    def test_baustein_ausserhalb_der_zusammenstellung_wird_nicht_zitiert(self):
        kennungen = [k for k in self.alle_quellen() if k != "18-risiken"]
        text = self.assertWritten(self.vorhaben("auftraggeber", kennungen), "summary")
        summary = "\n".join(summary_von(text))
        self.assertNotIn("Größte Risiken", summary)
        self.assertNotIn("Beispielamts kommen nicht", text)
        self.assertNotIn("Ein allgemeines Risiko vorweg", text)

    # AC „Filter Auftraggeber“.

    FILTER_22 = KOPF_22 + "\n".join([
        zeile_22("Formularfrage, Beispiel", "Wasserverband"),
        zeile_22("Serverfrage, Beispiel", "Rechenzentrum"),
        zeile_22("Leitungsfrage, Beispiel", "Wasserverbandsleitung"),
        zeile_22("Vertragsfrage, Beispiel", "der Auftraggeber")])

    def filter_zeilen(self, sicht, liste=True):
        kennungen = self.alle_quellen(rumpf_22=self.FILTER_22)
        self.write("vorhaben.yaml", "konstellation: subunternehmer\n"
                   + ("auftraggeber: [Wasserverband]\n" if liste else ""))
        text = self.assertWritten(self.vorhaben(sicht, kennungen, name=sicht), sicht)
        return datenzeilen(punkt_von(summary_von(text), "Was zu tun ist")), text

    def test_filter_auftraggeber(self):
        zeilen, text = self.filter_zeilen("auftraggeber")
        # Wasserverband als ganzes Wort und das Wort Auftraggeber; nicht Rechenzentrum, nicht
        # Wasserverbandsleitung (Wortgrenze).
        self.assertEqual(zeilen, [zeile_22("Formularfrage, Beispiel", "Wasserverband"),
                                  zeile_22("Vertragsfrage, Beispiel", "der Auftraggeber")])
        # Der Baustein selbst bleibt ganz im Dokument.
        self.assertIn(zeile_22("Serverfrage, Beispiel", "Rechenzentrum"), text.split("\n"))

    def test_andere_sicht_oder_ohne_liste_alle_zeilen(self):
        alle = datenzeilen(self.FILTER_22.split("\n"))
        zeilen, _ = self.filter_zeilen("endkunde")
        self.assertEqual(zeilen, alle)
        for path in ausgaben(self.out, "endkunde"):
            os.remove(path)
        zeilen, _ = self.filter_zeilen("auftraggeber", liste=False)
        self.assertEqual(zeilen, alle)

    def test_vorhaben_mit_liste_bleibt_fuer_vorschlag_lesbar(self):
        self.write("vorhaben.yaml", "konstellation: subunternehmer\nauftraggeber: [Wasserverband]\n")
        proc = subprocess.run([sys.executable, VORSCHLAG, self.d], capture_output=True, text=True)
        self.assertEqual((proc.returncode, proc.stdout), (0, "auftraggeber\nintern\n"), proc.stderr)

    def test_auftraggeber_ohne_liste_ist_aufruffehler(self):
        kennungen = self.alle_quellen()
        self.write("vorhaben.yaml", "konstellation: subunternehmer\nauftraggeber: Wasserverband\n")
        code, out, err = self.compose(self.vorhaben("auftraggeber", kennungen))
        self.assertEqual((code, out), (2, ""), err)
        self.assertIn("`auftraggeber` ist keine Liste", err)
        self.assertNothingWritten()

    # AC „Abschnittsregel und Rückfall“.

    def test_ohne_abschnitte_die_ersten_bloecke(self):
        self.add("01-zweck", "Erster Absatz, Beispiel.\n\nZweiter Absatz, Beispiel.")
        text = self.assertWritten(self.vorhaben("auftraggeber", ["01-zweck"]), "summary")
        self.assertEqual(punkt_von(summary_von(text), "Worum es geht"),
                         ["Erster Absatz, Beispiel.", "Zweiter Absatz, Beispiel."])

    def test_mit_abschnitten_nur_deren_bloecke(self):
        self.add("01-zweck", ZWECK_MIT_ABSCHNITTEN)
        self.add("18-risiken", RISIKEN_MIT_ABSCHNITT)
        text = self.assertWritten(self.vorhaben("auftraggeber", ["01-zweck", "18-risiken"]), "summary")
        summary = summary_von(text)
        # Eine tiefere Überschrift (###) beendet den Abschnitt nicht; höchstens zwei Blöcke je
        # Abschnitt; die Einleitung davor und der Abschnitt danach fehlen.
        self.assertEqual(punkt_von(summary, "Worum es geht"),
                         ["Die Sachbearbeitung im Beispielamt tippt Anträge ab.",
                          "Jeder Antrag kommt als Papier, Beispiel.",
                          "- Zu jedem Antrag liegt ein Vorschlag bereit, Beispiel."])
        self.assertEqual(punkt_von(summary, "Größte Risiken"),
                         ["- Die Daten des Beispielamts kommen nicht, Beispiel."])

    def test_abschnitt_gross_klein_und_leerraum_egal(self):
        self.add("18-risiken", "Vorweg, Beispiel.\n\n##   was das VORHABEN sicher scheitern ließe  ##"
                               "\n\nDas Risiko im Abschnitt, Beispiel.")
        text = self.assertWritten(self.vorhaben("auftraggeber", ["18-risiken"]), "summary")
        self.assertEqual(punkt_von(summary_von(text), "Größte Risiken"),
                         ["Das Risiko im Abschnitt, Beispiel."])

    # AC „Termine sortiert“.

    def test_termine_nach_jahr_monat_tag(self):
        rumpf = KOPF_09 + "\n".join([zeile_09("Erster, Beispiel", "15.01.2027"),
                                     zeile_09("Zweiter, Beispiel", "15.12.2026"),
                                     zeile_09("Ohne Tag, Beispiel", "[offen]"),
                                     zeile_09("Dritter, Beispiel", "02.12.2027")])
        self.add("09-zulieferungen", rumpf)
        text = self.assertWritten(self.vorhaben("auftraggeber", ["09-zulieferungen"]), "summary")
        self.assertEqual(datenzeilen(punkt_von(summary_von(text), "Termine")),
                         [zeile_09("Zweiter, Beispiel", "15.12.2026"),
                          zeile_09("Erster, Beispiel", "15.01.2027"),
                          zeile_09("Dritter, Beispiel", "02.12.2027")])

    def test_termine_nur_aus_der_tabelle_mit_spalte_datum(self):
        # Die zweite Tabelle („bis wann“) zählt nicht, auch wenn sie ein Datum trägt.
        rumpf = (KOPF_09 + zeile_09("Termin, Beispiel", "15.12.2026") + "\n\n"
                 "| Zulieferung | von wem | bis wann | Folge, wenn sie fehlt |\n|---|---|---|---|\n"
                 "| Liste, Beispiel | Beispielamt | 01.12.2026 | Keine, Beispiel |")
        self.add("09-zulieferungen", rumpf)
        text = self.assertWritten(self.vorhaben("auftraggeber", ["09-zulieferungen"]), "summary")
        self.assertEqual(datenzeilen(punkt_von(summary_von(text), "Termine")),
                         [zeile_09("Termin, Beispiel", "15.12.2026")])

    # AC „Höchstmengen“.

    def test_hoechstens_fuenf_je_punkt(self):
        namen = ["eins", "zwei", "drei", "vier", "fünf", "sechs", "sieben", "acht"]
        rumpf_22 = KOPF_22 + "\n".join(zeile_22(f"Frage {n}, Beispiel", "Wasserverband")
                                       for n in namen)
        rumpf_09 = KOPF_09 + "\n".join(zeile_09(f"Termin {n}, Beispiel", f"{tag:02d}.12.2026")
                                       for tag, n in enumerate(namen, 1))
        kennungen = self.alle_quellen(rumpf_22=rumpf_22, rumpf_09=rumpf_09)
        text = self.assertWritten(self.vorhaben("auftraggeber", kennungen), "summary")
        summary = summary_von(text)
        offen = datenzeilen(punkt_von(summary, "Was zu tun ist"))
        termine = datenzeilen(punkt_von(summary, "Termine"))
        self.assertEqual(offen, [zeile_22(f"Frage {n}, Beispiel", "Wasserverband") for n in namen[:5]])
        self.assertEqual(termine, [zeile_09(f"Termin {n}, Beispiel", f"{tag:02d}.12.2026")
                                   for tag, n in enumerate(namen[:5], 1)])

    # AC „Fehlende Quelle“.

    def test_ohne_30_kein_punkt_einordnung(self):
        kennungen = [k for k in self.alle_quellen() if k != "30-einordnung-kurz"]
        text = self.assertWritten(self.vorhaben("auftraggeber", kennungen), "summary")
        summary = summary_von(text)
        self.assertNotIn("## Einordnung EU AI Act", summary)
        self.assertNotIn("Vorläufige Klasse", text)
        for titel in ("Worum es geht", "Was zu tun ist", "Termine", "Größte Risiken"):
            self.assertIsNotNone(punkt_von(summary, titel), titel)

    def test_ohne_jeden_punkt_keine_seite(self):
        # Nur Bausteine, aus denen keine Regel zitiert, oder Quellen ohne Inhalt: keine Seite.
        self.add("02-nutzer")
        self.add("22-offene-punkte", KOPF_22.rstrip("\n"))
        text = self.assertWritten(self.vorhaben("auftraggeber", ["02-nutzer", "22-offene-punkte"]),
                                  "summary")
        self.assertNotIn("Management Summary", text)

    # AC „Leckprüfung“.

    def test_interner_begriff_in_zitierter_zeile_blockiert(self):
        kennungen = self.alle_quellen(rumpf_22=KOPF_22 + zeile_22("Kalkulation offen, Beispiel",
                                                                  "Wasserverband"))
        yaml = self.vorhaben("endkunde", kennungen)
        pfad = os.path.join(self.d, "bausteine", "22-offene-punkte.md")
        self.assertBlocked(yaml, f"{pfad}:{RUMPF_ZEILE + 2}: intern-begriffe: Kalkulation: "
                                 f"{zeile_22('Kalkulation offen, Beispiel', 'Wasserverband')}")
        # Die Leckprüfung hat die Summary gesehen: Das Dokument, das sie prüft, enthält sie schon
        # samt der zitierten Zeile. (Der Begriff steht auch im Baustein selbst; dass die Prüfung
        # die Summary mit prüft und nicht nur den Baustein, zeigt erst dieser Blick.)
        gesehen = []
        echt = zusammenstellen.leak_findings

        def spion(doc, *args):
            gesehen.append([line for line, _, _ in doc])
            return echt(doc, *args)

        zusammenstellen.leak_findings = spion
        self.addCleanup(setattr, zusammenstellen, "leak_findings", echt)
        blocking, _, written = zusammenstellen.run([yaml, "--ausgabe", self.out, "--datum", DATUM])
        self.assertIsNone(written)
        self.assertTrue(any("Kalkulation" in line for line in blocking), blocking)
        self.assertTrue(gesehen)
        zeilen = gesehen[0]
        self.assertIn(SUMMARY, zeilen)
        ende = next(i for i in range(zeilen.index(SUMMARY) + 1, len(zeilen))
                    if zeilen[i].startswith("# "))
        self.assertIn(zeile_22("Kalkulation offen, Beispiel", "Wasserverband"),
                      zeilen[zeilen.index(SUMMARY):ende])

    def test_sauberer_text_geht_durch_in_jeder_sicht(self):
        kennungen = self.alle_quellen()
        for sicht in zusammenstellen.SICHTEN:
            with self.subTest(sicht=sicht):
                text = self.assertWritten(self.vorhaben(sicht, kennungen, name=sicht), sicht)
                self.assertIn(SUMMARY, text.split("\n"))
                for path in ausgaben(self.out, sicht):
                    os.remove(path)

    # Aufruffehler.

    def test_unbekannter_wert_ist_aufruffehler(self):
        self.add("01-zweck")
        code, out, err = self.compose(self.vorhaben("auftraggeber", ["01-zweck"], "vielleicht"))
        self.assertEqual((code, out), (2, ""), err)
        self.assertIn("unbekannter Wert für zusammenfassung: vielleicht (erlaubt: ja, nein)", err)
        self.assertNothingWritten()

    def test_nicht_mit_einseiter(self):
        self.add("01-zweck")
        yaml = self.vorhaben("auftraggeber", ["01-zweck"],
                             extra="format: einseiter\nfelder: [Ziel]\nfeld_a: [01-zweck]\n")
        code, out, err = self.compose(yaml)
        self.assertEqual((code, out), (2, ""), err)
        self.assertIn("gibt es nicht mit `format: einseiter`", err)
        self.assertNothingWritten()

    # Vorlagen.

    def test_vorlagen(self):
        def lies(*teile):
            with open(os.path.join(VORLAGE, *teile), encoding="utf-8") as fh:
                return fh.read().split("\n")

        for sicht, erwartet in (("auftraggeber", True), ("endkunde", True), ("intern", False)):
            with self.subTest(sicht=sicht):
                self.assertEqual("zusammenfassung: ja" in lies("zusammenstellungen", f"{sicht}.yaml"),
                                 erwartet)
        self.assertIn("## Wer das Problem hat", lies("bausteine", "01-zweck.md"))
        self.assertIn("## Woran man merkt, dass es gelöst ist", lies("bausteine", "01-zweck.md"))
        self.assertIn("## Was das Vorhaben sicher scheitern ließe", lies("bausteine", "18-risiken.md"))
        self.assertIn(KOPF_22.split("\n")[0], lies("bausteine", "22-offene-punkte.md"))

    def test_entscheidung_0018_nennt_0014(self):
        with open(os.path.join(ROOT, "documents", "decisions", "0018-management-summary.md"),
                  encoding="utf-8") as fh:
            self.assertIn("0014-einseiter.md", fh.read())


class TestSeitenumbruch(unittest.TestCase):
    def test_umbruch_zwischen_den_bloecken(self):
        seite = ausgabe_html.dokument("# Titel\n\nA\n\nB\n", DATUM, umbruch=3)
        self.assertIn('<h1>Titel</h1>\n<p>A</p>\n<div class="seitenumbruch"></div>\n<p>B</p>', seite)

    def test_ohne_umbruch_wie_bisher(self):
        self.assertEqual(ausgabe_html.dokument("# Titel\n\nA\n\nB\n", DATUM),
                         ausgabe_html.dokument("# Titel\n\nA\n\nB\n", DATUM, None))
        self.assertNotIn('<div class="seitenumbruch">',
                         ausgabe_html.dokument("# Titel\n\nA\n\nB\n", DATUM))


# --- Druckbild (Entscheidung 0017) ----------------------------------------------------------------

def css_der_seite(seite):
    """Das CSS im <style> einer erzeugten Seite."""
    return seite.split("<style>", 1)[1].split("</style>", 1)[0]


def regel(css, selektor):
    """Die Deklarationen aller Regeln mit genau diesem Selektor (Leerraum zusammengefasst), mit `;`
    verbunden, oder None, wenn es keine gibt. Verschachtelte Blöcke (@page, @media) zählen ihre
    inneren Regeln mit."""
    treffer = [" ".join(m.group(2).split()) for m in re.finditer(r"([^{};]+)\{([^{}]*)\}", css)
               if " ".join(m.group(1).split()) == selektor]
    return "; ".join(treffer) if treffer else None


def tabellen_ohne_kopf(seite):
    """Die Zahl der Tabellen in <main>, deren erstes Kind kein <thead> ist."""
    rumpf = seite.split("<main>", 1)[1]
    return len(re.findall(r"<table[^>]*>(?!\n?<thead>)", rumpf))


_MARKE_TEST = re.compile(r"(?i)\[(?:gemessen|annahme|offen)(?::[^\]\n]*)?\]")


def blanke_markierungen(seite):
    """Markierungen in <main> außerhalb von <span class="markierung">, <pre>, <code> und
    <div class="mermaid"> — die als Klartext im Fließtext stehen."""
    rumpf = seite.split("<main>", 1)[1].split("</main>", 1)[0]
    for muster in (r'<span class="markierung">[^<]*</span>', r"(?s)<pre>.*?</pre>",
                   r"(?s)<code[^>]*>.*?</code>", r'(?s)<div class="mermaid">.*?</div>'):
        rumpf = re.sub(muster, " ", rumpf)
    return _MARKE_TEST.findall(rumpf)


def h1_nach_titel(md):
    """Die Texte der H1 eines Markdown-Texts außerhalb von Codeblöcken, ohne Titel und ohne die
    Management Summary — die Baustein-Überschriften in der Reihenfolge der Zusammenstellung."""
    zeilen, im_code = [], False
    for zeile in md.split("\n"):
        if re.match(r"^ {0,3}(`{3,}|~{3,})", zeile):
            im_code = not im_code
            continue
        if not im_code and zeile.startswith("# "):
            zeilen.append(zeile[2:].strip())
    return [z for z in zeilen[1:] if z != "Management Summary"]


# Zehn erfundene Schritte für ein breites Diagramm (0017), als Beispiel.
ZEHN_SCHRITTE = ["Anfrage", "Prüfung", "Zuordnung", "Entwurf", "Freigabe", "Versand", "Rückmeldung",
                 "Auswertung", "Bericht", "Abschluss"]


def erzwungene_umbrueche(css):
    """Die Regeln, die eine neue Seite erzwingen, als Menge (Selektor, "davor"|"danach")."""
    treffer = set()
    for m in re.finditer(r"([^{};]+)\{([^{}]*)\}", css):
        selektor, rumpf = " ".join(m.group(1).split()), m.group(2)
        if re.search(r"break-before: (?:page|always)", rumpf):
            treffer.add((selektor, "davor"))
        if re.search(r"break-after: (?:page|always)", rumpf):
            treffer.add((selektor, "danach"))
    return treffer


def alle_ueberschriften_bleiben(css):
    """Ob jede Überschrift h1–h6 eine Regel mit `break-after: avoid` hat."""
    ebenen = set()
    for m in re.finditer(r"([^{};]+)\{([^{}]*)\}", css):
        if "break-after: avoid" in m.group(2):
            ebenen |= {s.strip() for s in m.group(1).split(",")}
    return {f"h{n}" for n in range(1, 7)} <= ebenen


def diagramm_hoehe_mm(css):
    """Die Höchsthöhe des gezeichneten Diagramms in mm, oder None."""
    svg = regel(css, "div.mermaid svg")
    m = re.search(r"max-height: (\d+(?:\.\d+)?)mm", svg or "")
    return float(m.group(1)) if m else None


class TestDruckbild(ZusammenstellenTestCase):
    """Druckbild der HTML-Ausgabe (0017). Alle Inhalte erfunden, als Beispiel."""

    def seite_von(self, yaml, name):
        code, out, err = self.compose(yaml)
        self.assertEqual(code, 0, out + err)
        with open(os.path.join(self.out, f"{name}-{DATUM}.html"), encoding="utf-8") as fh:
            return fh.read()

    def voll(self):
        """Markdown und HTML der vollen Fassung des Beispielvorhabens."""
        projekt = os.path.join(self.tmp, "vorhaben")
        shutil.copytree(BEISPIEL, projekt)
        yaml = os.path.join(projekt, "documents", "zusammenstellungen", "vollstaendig.yaml")
        code, out, err = run(yaml, "--ausgabe", self.out, "--datum", DATUM)
        self.assertEqual(code, 0, out + err)
        md_pfad, html_pfad = out.splitlines()
        with open(md_pfad, encoding="utf-8") as fh, open(html_pfad, encoding="utf-8") as fh2:
            return fh.read(), fh2.read()

    # AC „Diagramm nicht umgebrochen“.

    def test_diagramm_bricht_nicht_und_passt_auf_die_seite(self):
        self.add("01-zweck", "## Ablauf, Beispiel\n\n" + MERMAID)
        seite = self.seite_von(self.zusammenstellung("auftraggeber", ["01-zweck"]), "auftraggeber")
        self.assertIn('<h2>Ablauf, Beispiel</h2>\n<div class="mermaid">', seite)
        css = css_der_seite(seite)
        self.assertIn("break-inside: avoid", regel(css, "div.mermaid"))
        svg = regel(css, "div.mermaid svg")
        self.assertIsNotNone(svg, "das gezeichnete Diagramm (SVG) braucht eine eigene Regel")
        self.assertIn("break-inside: avoid", svg)
        # Auf die Seitenhöhe verkleinert: A4 ist 297 mm hoch, die Ränder oben und unten 20 + 18 mm.
        hoehe = re.search(r"max-height: (\d+(?:\.\d+)?)mm", svg)
        self.assertIsNotNone(hoehe, svg)
        self.assertLessEqual(float(hoehe.group(1)), 297 - 20 - 18)
        self.assertIn("height: auto", svg)
        # Die Überschrift unmittelbar vor dem Diagramm bleibt bei ihm — eine eigene Regel, nicht
        # nur die allgemeine für alle Überschriften.
        vor = regel(css, ":is(h1, h2, h3, h4, h5, h6):has(+ div.mermaid)")
        self.assertIsNotNone(vor)
        self.assertIn("break-after: avoid", vor)

    def test_ohne_regel_faellt_es_auf(self):
        # Gegenprobe: Fehlt die Regel für das SVG oder die für die Überschrift, findet `regel` nichts.
        css = css_der_seite(ausgabe_html.dokument("# T\n", DATUM))
        ohne = re.sub(r"div\.mermaid svg \{[^}]*\}", "", css)
        self.assertIsNone(regel(ohne, "div.mermaid svg"))
        ohne = re.sub(r":is\([^)]*\):has\(\+ div\.mermaid\) \{[^}]*\}", "", css)
        self.assertIsNone(regel(ohne, ":is(h1, h2, h3, h4, h5, h6):has(+ div.mermaid)"))
        self.assertIsNotNone(regel(css, "div.mermaid svg"))

    # AC „Tabellenkopf wiederholt“.

    def test_jede_tabelle_hat_einen_kopf_der_sich_wiederholt(self):
        md, seite = self.voll()
        self.assertGreater(seite.count("<table"), 3)
        self.assertEqual(tabellen_ohne_kopf(seite), 0)
        self.assertIn("display: table-header-group", regel(css_der_seite(seite), "thead"))

    def test_kopf_als_normale_zeile_faellt_auf(self):
        kaputt = "<main>\n<table>\n<tbody>\n<tr><th>A</th></tr>\n</tbody></table>\n</main>"
        self.assertEqual(tabellen_ohne_kopf(kaputt), 1)
        heil = "<main>\n<table>\n<thead><tr><th>A</th></tr></thead>\n</table>\n</main>"
        self.assertEqual(tabellen_ohne_kopf(heil), 0)

    def test_lange_und_breite_tabellen_kleiner_nie_unter_8_pt(self):
        def tabelle(spalten, zeilen):
            kopf = "| " + " | ".join(f"S{n}" for n in range(spalten)) + " |"
            trenn = "|" + "---|" * spalten
            rumpf = ["| " + " | ".join("x" for _ in range(spalten)) + " |" for _ in range(zeilen)]
            return "\n".join(ausgabe_html.bloecke([kopf, trenn] + rumpf))
        self.assertTrue(tabelle(2, 3).startswith("<table>\n"))
        self.assertTrue(tabelle(2, ausgabe_html.TABELLE_LANG).startswith('<table class="klein">'))
        self.assertTrue(tabelle(2, ausgabe_html.TABELLE_LANG - 1).startswith("<table>\n"))
        self.assertTrue(tabelle(ausgabe_html.TABELLE_BREIT, 1).startswith('<table class="klein">'))
        css = ausgabe_html.CSS
        self.assertIn("font-size", regel(css, "table.klein"))
        groessen = [float(g) for g in re.findall(r"font(?:-size)?: (\d+(?:\.\d+)?)pt", css)]
        self.assertTrue(groessen)
        self.assertGreaterEqual(min(groessen), 8, groessen)
        # Spaltenbreiten nach Inhalt, lange Wörter brechen in der Zelle um.
        self.assertIn("table-layout: auto", regel(css, "table"))
        self.assertIn("overflow-wrap: break-word", regel(css, "th, td"))

    # AC „Inhaltsverzeichnis“ und Gliederung.

    def test_inhaltsverzeichnis_je_baustein_in_der_reihenfolge(self):
        md, seite = self.voll()
        erwartet = h1_nach_titel(md)
        self.assertGreater(len(erwartet), 5)
        nav = re.search(r'(?s)<nav class="inhalt"[^>]*>(.*?)</nav>', seite)
        self.assertIsNotNone(nav, "kein Inhaltsverzeichnis")
        eintraege = re.findall(r'<li><a href="#(baustein-\d+)">(.*?)</a></li>', nav.group(1))
        self.assertEqual([ausgabe_html.html.unescape(re.sub(r"<[^>]+>", "", t))
                          for _, t in eintraege], erwartet)
        for nr, (ziel, _) in enumerate(eintraege, 1):
            self.assertEqual(ziel, f"baustein-{nr}")
            self.assertEqual(seite.count(f'id="{ziel}"'), 1, ziel)
        # Das Verzeichnis steht vor der ersten Baustein-Überschrift, nach dem Titel.
        self.assertLess(seite.index("<h1>Vollständige Fassung</h1>"), nav.start())
        self.assertLess(nav.end(), seite.index('<h1 id="baustein-1"'))

    def test_ohne_verzeichnis_faellt_es_auf(self):
        # Gegenprobe: ein Dokument mit nur einem Baustein bekommt kein Verzeichnis; der Test oben
        # fände dort keins.
        seite = ausgabe_html.dokument("# Titel\n\n# Ein Baustein\n\nText.\n", DATUM)
        self.assertNotIn('<nav class="inhalt"', seite)
        self.assertIn("<h1>Ein Baustein</h1>", seite)

    def test_baustein_gegliedert_titel_nicht(self):
        seite = ausgabe_html.dokument("# Titel\n\nVorweg.\n\n# Eins\n\nA\n\n# Zwei\n\n> # Zitat\n",
                                      DATUM)
        self.assertIn("<h1>Titel</h1>", seite)
        self.assertIn('<h1 id="baustein-1" class="baustein">Eins</h1>', seite)
        self.assertIn('<h1 id="baustein-2" class="baustein">Zwei</h1>', seite)
        self.assertIn("<blockquote>\n<h1>Zitat</h1>", seite)  # nicht auf oberster Ebene
        self.assertEqual(seite.count("<li><a href="), 2)

    # AC „Kein Umbruch je Baustein“ (0017).

    def test_umbruch_nur_nach_summary_und_verzeichnis(self):
        css = css_der_seite(ausgabe_html.dokument("# T\n\n# Eins\n\nA\n\n# Zwei\n\nB\n", DATUM))
        self.assertEqual(erzwungene_umbrueche(css),
                         {("nav.inhalt", "danach"), ("div.seitenumbruch", "danach")})
        self.assertNotIn("break-before", regel(css, "h1.baustein") or "")  # nur Bildschirm
        # Mit Management Summary: Umbruch nach ihr und nach dem Verzeichnis, sonst keiner im Rumpf.
        text = "# Titel\n\n# Management Summary\n\nKurz.\n\n# Eins\n\nA\n\n# Zwei\n\nB\n"
        seite = ausgabe_html.dokument(text, DATUM, umbruch=6)
        rumpf = seite.split("<main>", 1)[1]
        self.assertEqual(rumpf.count('<div class="seitenumbruch">'), 1)
        self.assertEqual(rumpf.count('<nav class="inhalt"'), 1)
        self.assertLess(rumpf.index('<div class="seitenumbruch">'), rumpf.index('<nav class="inhalt"'))

    def test_umbruch_je_baustein_faellt_auf(self):
        # Gegenprobe: die Regel aus 0017 wieder eingesetzt, oder der Umbruch nach dem Verzeichnis
        # entfernt — beides fände der Test oben.
        css = ausgabe_html.CSS
        zurueck = css + "\nh1.baustein { break-before: page; page-break-before: always; }\n"
        self.assertIn(("h1.baustein", "davor"), erzwungene_umbrueche(zurueck))
        ohne = css.replace("break-after: page; page-break-after: always; }", "}", 1)
        self.assertNotIn(("nav.inhalt", "danach"), erzwungene_umbrueche(ohne))
        self.assertIn(("nav.inhalt", "danach"), erzwungene_umbrueche(css))

    # AC „Überschrift bleibt beim Inhalt“ (0017).

    def test_ueberschriften_bleiben_beim_inhalt(self):
        css = ausgabe_html.CSS
        self.assertTrue(alle_ueberschriften_bleiben(css))
        # Gegenprobe: ohne die Regel steht keine Überschrift mehr fest bei ihrem Inhalt.
        ohne = re.sub(r"h1, h2, h3, h4, h5, h6 \{[^}]*\}", "", css)
        self.assertFalse(alle_ueberschriften_bleiben(ohne))

    # AC „Diagramm ungeteilt“, Höchsthöhe (0017).

    def test_diagramm_hoechstens_120_mm(self):
        self.assertEqual(diagramm_hoehe_mm(ausgabe_html.CSS), 120)
        self.assertEqual(ausgabe_html.DIAGRAMM_HOEHE_MM, 120)
        # Weniger als eine halbe Seite: Satzspiegel A4 297 mm minus 20 + 18 mm Rand.
        self.assertLess(diagramm_hoehe_mm(ausgabe_html.CSS), (297 - 20 - 18) / 2)
        # Gegenprobe mit der alten Höhe aus 0017 und ohne Regel.
        self.assertEqual(diagramm_hoehe_mm(ausgabe_html.CSS.replace("120mm", "225mm")), 225)
        self.assertIsNone(diagramm_hoehe_mm(re.sub(r"div\.mermaid svg \{[^}]*\}", "",
                                                   ausgabe_html.CSS)))

    # AC „Breites Diagramm lesbar“ (0017).

    def test_breites_diagramm_wird_gedreht(self):
        zeilen = [f"    N{n}[{name}] --> N{n + 1}[{nach}]" for n, (name, nach) in
                  enumerate(zip(ZEHN_SCHRITTE, ZEHN_SCHRITTE[1:]))]
        for kopf in ("flowchart LR", "flowchart RL", "graph LR", "%%{init: {}}%%\nflowchart LR"):
            with self.subTest(kopf=kopf):
                quelle = kopf + "\n" + "\n".join(zeilen)
                self.assertEqual(len(set(re.findall(r"N\d+", quelle))), 10)
                block = ausgabe_html.bloecke(["```mermaid"] + quelle.split("\n") + ["```"])[0]
                erwartet = re.sub(r"(LR|RL)$", "TB", kopf) + "\n" + "\n".join(zeilen)
                self.assertEqual(block, f'<div class="mermaid">{ausgabe_html.html.escape(erwartet)}'
                                        "</div>")
        # Ein Diagramm in Richtung TB, ein schmales LR und eine Kette, die von oben nach unten noch
        # kleiner würde (26 Knoten), bleiben, wie sie sind.
        for quelle in ("flowchart TB\n" + "\n".join(zeilen),
                       "flowchart LR\n    A[Mail, Beispiel] --> B[Vorschlag]",
                       "flowchart LR\n" + "\n".join(f"    N{n} --> N{n + 1}" for n in range(25))):
            with self.subTest(quelle=quelle.split("\n")[0]):
                self.assertEqual(ausgabe_html.druckrichtung(quelle), quelle)

    def test_breite_geschaetzt_wie_gemessen(self):
        # Die Schätzung liegt nah an der in Chromium gemessenen Breite (Mermaid 10.9.1): zehn Knoten
        # in einer Reihe 1271 px, zwei Knoten mit 1 und 40 Zeichen 408 px — und nie darunter.
        kette = "flowchart LR\n" + "\n".join(
            f"    N{n}[{a}] --> N{n + 1}[{b}]" for n, (a, b) in
            enumerate(zip(ZEHN_SCHRITTE, ZEHN_SCHRITTE[1:])))
        self.assertTrue(1271 <= ausgabe_html.diagrammgroesse(kette)[0] <= 1271 * 1.15)
        zwei = "flowchart LR\n    A[x] --> B[" + "x" * 40 + "]"
        self.assertTrue(408 <= ausgabe_html.diagrammgroesse(zwei)[0] <= 408 * 1.15)
        # Kantentext, Klassen und Stilzeilen sind keine Knoten.
        mit = kette + "\n    N9 -- Beispiel --> N0\n    N0:::wichtig\n    style N0 fill:#eee"
        self.assertEqual(ausgabe_html.diagrammgroesse(mit), ausgabe_html.diagrammgroesse(kette))

    def test_ohne_drehung_faellt_es_auf(self):
        # Gegenprobe: Ohne `druckrichtung` stünde das breite Diagramm weiter in Richtung LR.
        quelle = "flowchart LR\n" + "\n".join(f"    N{n}[{a}] --> N{n + 1}[{b}]" for n, (a, b) in
                                              enumerate(zip(ZEHN_SCHRITTE, ZEHN_SCHRITTE[1:])))
        self.assertNotEqual(ausgabe_html.druckrichtung(quelle), quelle)
        quer, hoch = ausgabe_html.druckschrift(quelle)
        self.assertLess(quer, ausgabe_html.MINDESTSCHRIFT_PT)
        self.assertGreater(hoch, quer)

    def test_mit_summary_zaehlt_erst_nach_dem_umbruch(self):
        text = "# Titel\n\n# Management Summary\n\nKurz.\n\n# Eins\n\nA\n\n# Zwei\n\nB\n"
        seite = ausgabe_html.dokument(text, DATUM, umbruch=6)
        self.assertIn("<h1>Management Summary</h1>", seite)
        self.assertIn('<div class="seitenumbruch"></div>\n<nav class="inhalt"', seite)
        self.assertEqual(re.findall(r'<a href="#baustein-\d+">([^<]*)</a>', seite),
                         ["Eins", "Zwei"])

    # AC „Markierungen dezent“.

    def test_markierungen_in_eigener_klasse(self):
        self.add("01-zweck", RUMPF_MARKIERT + "\n\nNoch [offen: Termin, Beispiel] und `[gemessen]`."
                 "\n\n```text\nB[offen]\n```\n\n" + MERMAID.replace("B[Vorschlag]", "B[offen]"))
        seite = self.seite_von(self.zusammenstellung("auftraggeber", ["01-zweck"]), "auftraggeber")
        self.assertIn('<span class="markierung">[gemessen]</span>', seite)
        self.assertIn('<span class="markierung">[Annahme]</span>', seite)
        self.assertIn('<span class="markierung">[offen: Termin, Beispiel]</span>', seite)
        self.assertEqual(blanke_markierungen(seite), [])
        # In Codeblöcken, Inline-Code und Diagrammen bleibt die Klammer Code.
        self.assertIn("<pre><code class=\"language-text\">B[offen]</code></pre>", seite)
        self.assertIn("<code>[gemessen]</code>", seite)
        self.assertIn("--&gt; B[offen]</div>", seite)
        regel_m = regel(css_der_seite(seite), "span.markierung")
        self.assertIn("color:", regel_m)
        self.assertIn("font-size: 8pt", regel_m)

    def test_markierung_als_klartext_faellt_auf(self):
        self.assertEqual(blanke_markierungen("<main><p>Wert [gemessen].</p></main>"),
                         ["[gemessen]"])
        self.assertEqual(blanke_markierungen(
            '<main><p>Wert <span class="markierung">[gemessen]</span>.</p></main>'), [])

    # Kopf- und Fußzeile.

    def test_fusszeile_seite_x_von_y(self):
        css = ausgabe_html.CSS
        self.assertIn('content: "Seite " counter(page) " von " counter(pages)',
                      regel(css, "@bottom-right"))
        self.assertIn("@@TITEL@@", regel(css, "@top-left"))
        self.assertIn("@@STAND@@", regel(css, "@top-right"))

    def test_absaetze_und_listen_mit_abstand(self):
        css = ausgabe_html.CSS
        self.assertIn("margin", regel(css, "p"))
        self.assertIn("padding-left", regel(css, "ul, ol"))

    def test_entscheidung_0017_nennt_druckbild_und_summary(self):
        with open(os.path.join(ROOT, "documents", "decisions", "0017-html-pdf-und-druckbild.md"),
                  encoding="utf-8") as fh:
            text = fh.read()
        self.assertIn("0018-management-summary.md", text)
        self.assertIn(f"höchstens {ausgabe_html.DIAGRAMM_HOEHE_MM} mm hoch", text)


if __name__ == "__main__":
    unittest.main()
