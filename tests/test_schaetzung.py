"""Selbsttests für den Modus `create --estimate`: `scripts/schaetzung.py`, der Block `schaetzung:` in
`vorhaben.yaml`, die Gates `fallback` und `bias` auf dem Vorschlag für 17-komponenten und das
erfundene Beispielvorhaben unter `tests/beispiel-schaetzung/` von Vorschlag bis Ausgabe.

Vertrag: documents/decisions/0019-schaetzmodus.md (Vorbefüllen nach 0012). Jede Regel von
`schaetzung.py` läuft gegen einen echten Verstoß (Exit 1 mit Befundzeile) und gegen einen sauberen
Baustein (Exit 0). Alle Inhalte sind erfunden und als Beispiel gedacht.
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
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import gates  # noqa: E402
from gates import UsageError  # noqa: E402
from zusammenstellen import numbered, parse_subset, read_auftraggeber  # noqa: E402
from test_zusammenstellen import ATTRAPPE  # noqa: E402  (dieselbe Browser-Attrappe wie dort)

SCHAETZUNG = os.path.join(SCRIPTS, "schaetzung.py")
GATES = os.path.join(SCRIPTS, "gates.py")
ANLEGEN = os.path.join(SCRIPTS, "anlegen.py")
VORSCHLAG = os.path.join(SCRIPTS, "vorschlag.py")
ZUSAMMENSTELLEN = os.path.join(SCRIPTS, "zusammenstellen.py")
VORLAGE = os.path.join(ROOT, "vorlage")
BEISPIEL = os.path.join(ROOT, "tests", "beispiel-schaetzung")
BEISPIEL_VORSCHLAEGE = os.path.join(BEISPIEL, "documents", "vorschlaege")
ENTSCHEIDUNG = os.path.join(ROOT, "documents", "decisions", "0019-schaetzmodus.md")
DATUM = "2026-11-30"
# Ohne Browser im PATH (0017): Markdown und HTML, kein PDF, nie ein echter Druck.
OHNE_BROWSER = dict(os.environ, PATH=os.devnull)
PDF_HINWEIS = ("zusammenstellen.py: pdf: entfällt — kein Browser im PATH (chromium, "
               "chromium-browser, google-chrome); das HTML ist geschrieben\n")

# Die Schätz-Bausteine (0019) — dieselbe Liste wie in vorlage/zusammenstellungen/schaetzung.yaml.
SCHAETZ_BAUSTEINE = ["01-zweck", "03-ziele-nichtziele", "04-anforderungen", "05-ablauf",
                     "10-annahmen", "11-beteiligte", "12-loesungsueberblick", "17-komponenten",
                     "21-aufwand-kalkulation", "22-offene-punkte"]

EINHEIT = ("# Beispiel, erfunden\nkonstellation: eigen\nschaetzung:\n  zeit: eigen-mit-ki\n"
           "  raster: 0,25\n  pauschale: 10 %\n  kalibrierung: [Beispielprojekt Alpha]\n")

KOPF = ("---\nbaustein: 21-aufwand-kalkulation\nsichten: [intern]\nleitfragen: [U3, U10, U13]\n"
        f"stand: {DATUM}\n---\n\n# Aufwand und Kalkulation\n\n")
# Die Kopfzeile der Positionstabelle steht in Zeile 10, die erste Position in Zeile 12.
POSITIONEN_KOPF = ("| Pos. | Inhalt | Annahme | Ansatz PT | Spanne PT |\n"
                   "|---|---|---|---|---|\n")
TABELLE_ZEILE = 10
ERSTE_ZEILE = 12

# Zwei Positionen, sauber: 1,0 (0,75–1,5) und 2,0 (1,5–3,0) → Zwischensumme 3,0 (2,25–4,5),
# Projektbegleitung 10 % → 0,3 → 0,25 | 0,225 → 0,25 | 0,45 → 0,5, Summe 3,25 (2,5–5,0).
POS_1 = "| 1 | Beispielteil Abholen | erfunden | 1,0 [Annahme] | 0,75–1,5 |"
POS_2 = "| 2 | Beispielteil Zuordnen | erfunden | 2,0 [Annahme] | 1,5–3,0 |"
ZWISCHEN = "| | Zwischensumme | Summe der Positionen | 3,0 [Annahme] | 2,25–4,5 |"
BEGLEITUNG = "| | Projektbegleitung | Pauschale | 0,25 [Annahme] | 0,25–0,5 |"
SUMME = "| | Summe | | 3,25 [Annahme] | 2,5–5,0 |"


def run(argv, cwd=None, env=None):
    proc = subprocess.run([sys.executable, *argv], capture_output=True, text=True, cwd=cwd,
                          env=env, timeout=120)
    return proc.returncode, proc.stdout, proc.stderr


def write(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(text)
    return path


def lesen(path):
    with open(path, encoding="utf-8") as fh:
        return fh.read()


def baustein_aus_vorschlag(vorlage_text, vorschlag_text, datum=DATUM):
    """Der Baustein, wie `create` ihn nach „Passt so“ schreibt (Abschnitt 3, Schritt 4): Kopf und
    Leitfragen-Kommentar der Vorlage, darunter der Text des Vorschlags ohne die offenen Leitfragen,
    `stand:` auf das Datum. Was in der Vorlage nach dem Kommentar steht (leere Überschriften, die
    leere feste Tabelle), ersetzt der Vorschlag — er bringt beides selbst mit."""
    kopf_und_kommentar = vorlage_text.split("\n-->\n", 1)[0] + "\n-->\n"
    kopf_und_kommentar = kopf_und_kommentar.replace("\nstand: vorlage\n", f"\nstand: {datum}\n", 1)
    rumpf = vorschlag_text.split("\nOffene Leitfragen:", 1)[0].rstrip("\n")
    return kopf_und_kommentar + "\n" + rumpf + "\n"


def projekt_aus_beispiel(tmp):
    """Baut aus tests/beispiel-schaetzung/ ein Projekt wie nach dem Modus: `anlegen.py`, dann Block K
    (vorhaben.yaml, glossar.md), dann die Vorschläge. Liefert den Projektordner."""
    projekt = os.path.join(tmp, "vorhaben")
    os.makedirs(projekt)
    code, out, err = run([ANLEGEN, projekt])
    if code != 0:
        raise AssertionError(f"anlegen.py: {code} {out} {err}")
    docs = os.path.join(projekt, "documents")
    shutil.copytree(os.path.join(BEISPIEL, "eingang"), os.path.join(projekt, "eingang"))
    for name in ("vorhaben.yaml", "glossar.md"):
        shutil.copyfile(os.path.join(BEISPIEL, "documents", name), os.path.join(docs, name))
    shutil.copytree(BEISPIEL_VORSCHLAEGE, os.path.join(docs, "vorschlaege"))
    return projekt


def durchgehen(projekt):
    """Schreibt je Vorschlag den Baustein und löscht den Vorschlag (0012, Punkt 17)."""
    docs = os.path.join(projekt, "documents")
    for kennung in SCHAETZ_BAUSTEINE:
        vorschlag = os.path.join(docs, "vorschlaege", kennung + ".md")
        ziel = os.path.join(docs, "bausteine", kennung + ".md")
        write(ziel, baustein_aus_vorschlag(lesen(ziel), lesen(vorschlag)))
        os.remove(vorschlag)


class TempTestCase(unittest.TestCase):
    def setUp(self):
        self.tmp = os.path.realpath(tempfile.mkdtemp(prefix="schaetzung-test-"))
        self.addCleanup(shutil.rmtree, self.tmp)
        self.docs = os.path.join(self.tmp, "documents")
        self.vorhaben = write(os.path.join(self.docs, "vorhaben.yaml"), EINHEIT)

    def baustein(self, *zeilen, stufen=None, ort="bausteine"):
        text = KOPF + POSITIONEN_KOPF + "\n".join(zeilen) + "\n"
        if stufen is not None:
            text += "\n| Stufe | Positionen | Ansatz PT | Spanne PT |\n|---|---|---|---|\n"
            text += "\n".join(stufen) + "\n"
        return write(os.path.join(self.docs, ort, "21-aufwand-kalkulation.md"), text)

    def schaetzung(self, *args):
        return run([SCHAETZUNG, *args])

    def assertBefund(self, path, zeile, grund, *, code=1):
        rc, out, err = self.schaetzung(path)
        self.assertEqual((rc, err), (code, ""), out)
        text = lesen(path).split("\n")[zeile - 1].strip()
        self.assertIn(f"{path}:{zeile}: schaetzung: {grund}: {text}\n", out)
        return out


# --- Gutfall -------------------------------------------------------------------------------------

class SauberTest(TempTestCase):
    def test_sauberer_baustein_exit_0(self):
        path = self.baustein(POS_1, POS_2, ZWISCHEN, BEGLEITUNG, SUMME)
        self.assertEqual(self.schaetzung(path), (0, "", ""))

    def test_vorschlag_21_aus_dem_beispiel_exit_0(self):
        # Der saubere Baustein 21 aus tests/beispiel-schaetzung/ — als Vorschlag, mit seiner Einheit.
        path = os.path.join(BEISPIEL_VORSCHLAEGE, "21-aufwand-kalkulation.md")
        self.assertEqual(self.schaetzung(path), (0, "", ""))

    def test_summen_gibt_die_werte_der_summenzeilen_aus(self):
        path = self.baustein(POS_1, POS_2)
        self.assertEqual(self.schaetzung("--summen", path), (0, (
            "Zwischensumme: Ansatz 3,0, Spanne 2,25–4,5 (Summe der Positionen)\n"
            "Projektbegleitung: Ansatz 0,25, Spanne 0,25–0,5 (10 % der Zwischensumme, je Wert auf "
            "0,25 gerundet, die Hälfte nach oben)\n"
            "Summe: Ansatz 3,25, Spanne 2,5–5,0 (Zwischensumme und Projektbegleitung)\n"), ""))

    def test_summen_auch_fuer_die_stufen(self):
        path = self.baustein(POS_1, POS_2, stufen=["| Erste Stufe [Annahme] | 1, 2 | | |"])
        code, out, err = self.schaetzung("--summen", path)
        self.assertEqual((code, err), (0, ""), out)
        self.assertIn("Stufe Erste Stufe: Ansatz 3,0, Spanne 2,25–4,5 (Positionen 1, 2)\n", out)

    def test_summen_haelt_bei_einer_falschen_position_an(self):
        path = self.baustein(POS_1.replace("1,0 [Annahme]", "0,3 [Annahme]"), POS_2)
        code, out, err = self.schaetzung("--summen", path)
        self.assertEqual((code, err), (1, ""), out)
        self.assertNotIn("Zwischensumme:", out)
        self.assertIn(": schaetzung: Ansatz 0,3 nicht im Raster 0,25", out)

    def test_pauschale_null_braucht_nur_die_summe(self):
        write(self.vorhaben, EINHEIT.replace("pauschale: 10 %", "pauschale: 0"))
        path = self.baustein(POS_1, POS_2, "| | Summe | | 3,0 [Annahme] | 2,25–4,5 |")
        self.assertEqual(self.schaetzung(path), (0, "", ""))

    def test_rundung_die_haelfte_nach_oben(self):
        # 10 % von 1,25 = 0,125, genau die Hälfte des Rasters → 0,25; von 0,75 = 0,075 → 0,0.
        path = self.baustein("| 1 | Beispielteil | erfunden | 1,25 [Annahme] | 0,75–1,25 |",
                             "| | Zwischensumme | | 1,25 [Annahme] | 0,75–1,25 |",
                             "| | Projektbegleitung | | 0,25 [Annahme] | 0,0–0,25 |",
                             "| | Summe | | 1,5 [Annahme] | 0,75–1,5 |")
        self.assertEqual(self.schaetzung(path), (0, "", ""))

    def test_stufen_sauber(self):
        path = self.baustein(POS_1, POS_2, ZWISCHEN, BEGLEITUNG, SUMME,
                             stufen=["| Erste Stufe | 1 | 1,0 [Annahme] | 0,75–1,5 |",
                                     "| Zweite Stufe | 2 | 2,0 [Annahme] | 1,5–3,0 |"])
        self.assertEqual(self.schaetzung(path), (0, "", ""))


# --- Verstöße ------------------------------------------------------------------------------------

class VerstossTest(TempTestCase):
    def test_ansatz_nicht_im_raster(self):
        # Testplan: Ansatz 0,3 bei Raster 0,25 → Exit 1 mit Befundzeile.
        path = self.baustein(POS_1.replace("| 1,0 [Annahme] | 0,75–1,5 |",
                                           "| 0,3 [Annahme] | 0,25–0,5 |"), POS_2)
        self.assertBefund(path, ERSTE_ZEILE, "Ansatz 0,3 nicht im Raster 0,25")

    def test_spannengrenze_nicht_im_raster(self):
        path = self.baustein(POS_1.replace("0,75–1,5", "0,8–1,5"), POS_2, ZWISCHEN, BEGLEITUNG,
                             SUMME)
        self.assertBefund(path, ERSTE_ZEILE, "Spannengrenze 0,8 nicht im Raster 0,25")

    def test_spanne_unter_dem_ansatz(self):
        # Testplan: Spanne 1,0–1,5 bei Ansatz 2,0 → Exit 1.
        path = self.baustein(POS_1, POS_2.replace("1,5–3,0", "1,0–1,5"))
        self.assertBefund(path, ERSTE_ZEILE + 1, "Spanne 1,0–1,5 unter dem Ansatz 2,0")

    def test_spanne_ueber_dem_ansatz(self):
        path = self.baustein(POS_1, POS_2.replace("1,5–3,0", "2,5–3,0"))
        self.assertBefund(path, ERSTE_ZEILE + 1, "Spanne 2,5–3,0 über dem Ansatz 2,0")

    def test_spanne_verkehrt(self):
        path = self.baustein(POS_1.replace("0,75–1,5", "1,5–0,75"), POS_2)
        self.assertBefund(path, ERSTE_ZEILE, "Spanne 1,5–0,75 verkehrt (untere Grenze über der "
                                             "oberen)")

    def test_summenzeile_weicht_ab(self):
        # Testplan: Summenzeile weicht von der Summe der Positionen ab → Exit 1.
        falsch = ZWISCHEN.replace("3,0 [Annahme]", "3,5 [Annahme]")
        path = self.baustein(POS_1, POS_2, falsch, BEGLEITUNG, SUMME)
        self.assertBefund(path, ERSTE_ZEILE + 2, "Summenzeile Zwischensumme falsch: erwartet "
                                                 "Ansatz 3,0, Spanne 2,25–4,5, steht Ansatz 3,5, "
                                                 "Spanne 2,25–4,5")

    def test_summe_weicht_ab(self):
        falsch = SUMME.replace("2,5–5,0", "2,5–4,5")
        path = self.baustein(POS_1, POS_2, ZWISCHEN, BEGLEITUNG, falsch)
        self.assertBefund(path, ERSTE_ZEILE + 4, "Summenzeile Summe falsch: erwartet Ansatz 3,25, "
                                                 "Spanne 2,5–5,0, steht Ansatz 3,25, Spanne 2,5–4,5")

    def test_pauschale_falsch_berechnet(self):
        # Testplan: Pauschale 10 % falsch berechnet → Exit 1. 10 % von 3,0 ist gerundet 0,25,
        # nicht 0,5.
        falsch = BEGLEITUNG.replace("0,25 [Annahme]", "0,5 [Annahme]")
        path = self.baustein(POS_1, POS_2, ZWISCHEN, falsch,
                             SUMME.replace("3,25 [Annahme]", "3,5 [Annahme]"))
        out = self.assertBefund(path, ERSTE_ZEILE + 3,
                                "Pauschale falsch: 10 % von Ansatz 3,0, Spanne 2,25–4,5 ergibt "
                                "Ansatz 0,25, Spanne 0,25–0,5, steht Ansatz 0,5, Spanne 0,25–0,5")
        self.assertIn(f"{path}:{ERSTE_ZEILE + 4}: schaetzung: Summenzeile Summe falsch", out)

    def test_summenzeile_fehlt(self):
        path = self.baustein(POS_1, POS_2, ZWISCHEN, BEGLEITUNG)
        self.assertBefund(path, TABELLE_ZEILE, "Summenzeile Summe fehlt (erwartet Ansatz 3,25, "
                                               "Spanne 2,5–5,0)")

    def test_projektbegleitung_fehlt_bei_pauschale(self):
        path = self.baustein(POS_1, POS_2, ZWISCHEN, SUMME)
        self.assertBefund(path, TABELLE_ZEILE, "Summenzeile Projektbegleitung fehlt (erwartet "
                                               "Ansatz 0,25, Spanne 0,25–0,5)")

    def test_ansatz_keine_zahl(self):
        path = self.baustein(POS_1.replace("1,0 [Annahme]", "etwa einer"), POS_2)
        self.assertBefund(path, ERSTE_ZEILE, "Ansatz keine Zahl (etwa einer)")

    def test_zeile_ohne_pos_und_ohne_summenwort(self):
        path = self.baustein(POS_1, POS_2, ZWISCHEN, BEGLEITUNG, SUMME,
                             "| | Reserve | erfunden | 1,0 [Annahme] | 1,0–1,0 |")
        self.assertBefund(path, ERSTE_ZEILE + 5, "Zeile ohne Pos. und ohne Zwischensumme, "
                                                 "Projektbegleitung, Summe am Anfang von Inhalt")

    def test_ohne_positionstabelle(self):
        path = write(os.path.join(self.docs, "bausteine", "21-aufwand-kalkulation.md"),
                     KOPF + "Nur Text, Beispiel.\n")
        self.assertBefund(path, 1, "keine Positionstabelle mit den Spalten Pos., Inhalt, Annahme, "
                                   "Ansatz PT, Spanne PT")

    def test_spalte_fehlt(self):
        path = write(os.path.join(self.docs, "bausteine", "21-aufwand-kalkulation.md"),
                     KOPF + "| Pos. | Inhalt | Ansatz PT | Spanne PT |\n|---|---|---|---|\n"
                     "| 1 | Beispielteil | 1,0 [Annahme] | 0,75–1,5 |\n")
        self.assertBefund(path, TABELLE_ZEILE, "Spalte Annahme fehlt")

    def test_stufensumme_falsch(self):
        path = self.baustein(POS_1, POS_2, ZWISCHEN, BEGLEITUNG, SUMME,
                             stufen=["| Erste Stufe | 1, 2 | 3,5 [Annahme] | 2,25–4,5 |"])
        self.assertBefund(path, ERSTE_ZEILE + 8, "Stufensumme Erste Stufe falsch: erwartet Ansatz "
                                                 "3,0, Spanne 2,25–4,5, steht Ansatz 3,5, Spanne "
                                                 "2,25–4,5")

    def test_position_in_keiner_stufe_und_unbekannte_position(self):
        path = self.baustein(POS_1, POS_2, ZWISCHEN, BEGLEITUNG, SUMME,
                             stufen=["| Erste Stufe | 1, 7 | 1,0 [Annahme] | 0,75–1,5 |"])
        out = self.assertBefund(path, ERSTE_ZEILE + 8,
                                "Position 7 gibt es in der Positionstabelle nicht")
        stufen_kopf = ERSTE_ZEILE + 6
        self.assertIn(f"{path}:{stufen_kopf}: schaetzung: Position 2 steht in keiner Stufe", out)


# --- Einheit in vorhaben.yaml --------------------------------------------------------------------

class EinheitTest(TempTestCase):
    def test_ohne_block_exit_2(self):
        write(self.vorhaben, "# Beispiel, erfunden\nkonstellation: eigen\n")
        path = self.baustein(POS_1, POS_2, ZWISCHEN, BEGLEITUNG, SUMME)
        code, out, err = self.schaetzung(path)
        self.assertEqual((code, out), (2, ""))
        self.assertIn("Block `schaetzung:` fehlt — die Einheit (zeit, raster, pauschale, "
                      "kalibrierung) steht fest, bevor geschätzt wird", err)

    def test_feld_fehlt_exit_2(self):
        write(self.vorhaben, EINHEIT.replace("  kalibrierung: [Beispielprojekt Alpha]\n", ""))
        code, out, err = self.schaetzung(self.baustein(POS_1))
        self.assertEqual((code, out), (2, ""))
        self.assertIn(f"{self.vorhaben}:3: im Block `schaetzung:` fehlt kalibrierung", err)

    def test_unbekannte_zeit_exit_2(self):
        write(self.vorhaben, EINHEIT.replace("eigen-mit-ki", "irgendwie"))
        code, out, err = self.schaetzung(self.baustein(POS_1))
        self.assertEqual((code, out), (2, ""))
        self.assertIn("unbekannte zeit: irgendwie (erlaubt: eigen-mit-ki, konventionell)", err)

    def test_raster_aus_der_einheit(self):
        # Raster 0,5: 0,75 ist dann nicht im Raster — die Regel liest die Einheit, nicht 0,25.
        write(self.vorhaben, EINHEIT.replace("raster: 0,25", "raster: 0,5"))
        path = self.baustein(POS_1, POS_2)
        self.assertBefund(path, ERSTE_ZEILE, "Spannengrenze 0,75 nicht im Raster 0,5")

    def test_vorhaben_ausdruecklich_und_falscher_baustein(self):
        anderes = write(os.path.join(self.tmp, "anderswo", "vorhaben.yaml"),
                        EINHEIT.replace("pauschale: 10 %", "pauschale: 0"))
        path = self.baustein(POS_1, POS_2, "| | Summe | | 3,0 [Annahme] | 2,25–4,5 |")
        self.assertEqual(self.schaetzung("--vorhaben", anderes, path), (0, "", ""))
        falsch = write(os.path.join(self.docs, "bausteine", "17-komponenten.md"),
                       lesen(path).replace("baustein: 21-aufwand-kalkulation",
                                           "baustein: 17-komponenten"))
        code, out, err = self.schaetzung(falsch)
        self.assertEqual((code, out), (2, ""))
        self.assertIn("Baustein 17-komponenten statt 21-aufwand-kalkulation", err)

    def test_aufruffehler(self):
        for args in ([], ["--unbekannt", "x.md"], [os.path.join(self.tmp, "fehlt.md")]):
            with self.subTest(args=args):
                code, out, err = self.schaetzung(*args)
                self.assertEqual((code, out), (2, ""))
                self.assertIn("Aufruf: python3 scripts/schaetzung.py", err)

    def test_vorschlag_py_liest_vorhaben_mit_block(self):
        # Der Block ändert nichts an der Konstellation; vorschlag.py liest ihn mit.
        write(self.vorhaben, EINHEIT.replace("konstellation: eigen", "konstellation: direkt"))
        self.assertEqual(run([VORSCHLAG, self.docs]), (0, "endkunde\nintern\n", ""))

    def test_auftraggeber_liste_neben_dem_block(self):
        # read_auftraggeber (Management Summary der Sicht auftraggeber, 0018) liest vorhaben.yaml
        # mit Block: ohne `bloecke=True` wäre das ein Aufruffehler statt der Liste.
        write(self.vorhaben, EINHEIT + "auftraggeber: [Beispielverband, Beispielamt]\n")
        self.assertEqual(read_auftraggeber(self.docs), ["Beispielverband", "Beispielamt"])

    def test_block_nur_in_vorhaben_yaml(self):
        # Köpfe und Zusammenstellungen bleiben flach (0002): ohne `bloecke` ist ein Block ein
        # Aufruffehler; mit `bloecke` gibt er ein dict, eine falsche Einrückung bleibt ein Fehler.
        zeilen = numbered(EINHEIT)
        with self.assertRaises(UsageError):
            parse_subset(zeilen, "x.yaml")
        felder = parse_subset(zeilen, "x.yaml", bloecke=True)
        self.assertEqual(felder["schaetzung"][0]["raster"], ("0,25", 5))
        self.assertEqual(felder["konstellation"], ("eigen", 2))
        for falsch in ("schaetzung:\n   raster: 0,25\n", "schaetzung:\nkonstellation: eigen\n",
                       "schaetzung:\n  raster: 0,25\n  raster: 0,5\n"):
            with self.subTest(text=falsch), self.assertRaises(UsageError):
                parse_subset(numbered(falsch), "x.yaml", bloecke=True)


# --- Gates fallback und bias auf dem Vorschlag für 17 ---------------------------------------------

class VorschlagKomponentenTest(unittest.TestCase):
    """AC: Der Vorschlag für 17-komponenten trägt `Fallback` und `Bias-Prüfung`; `gates.py fallback`
    und `gates.py bias` laufen im Modus auf dem Vorschlag (0019)."""

    def setUp(self):
        self.tmp = os.path.realpath(tempfile.mkdtemp(prefix="schaetzung-17-"))
        self.addCleanup(shutil.rmtree, self.tmp)
        self.text = lesen(os.path.join(BEISPIEL_VORSCHLAEGE, "17-komponenten.md"))

    def vorschlag(self, text, ordner="vorschlaege", name="17-komponenten.md"):
        return write(os.path.join(self.tmp, "documents", ordner, name), text)

    def gate(self, name, path):
        return run([GATES, name, path])

    def test_vorschlag_im_beispiel_hat_beide_spalten_und_ist_sauber(self):
        kopf = next(header for _, header, _ in gates.tables(gates.visible_lines(self.text, True)))
        self.assertIn("fallback", kopf)
        self.assertIn("bias-prüfung", kopf)
        path = os.path.join(BEISPIEL_VORSCHLAEGE, "17-komponenten.md")
        for name in ("fallback", "bias"):
            with self.subTest(gate=name):
                self.assertEqual(self.gate(name, path), (0, "", ""))

    def test_fallback_meldet_fehlenden_fallback_im_vorschlag(self):
        falsch = self.text.replace("Sprachmodell Typ B (Beispiel); fällt auch dieses aus: anhalten "
                                   "statt umschalten", "—")
        self.assertNotEqual(falsch, self.text)
        path = self.vorschlag(falsch)
        code, out, err = self.gate("fallback", path)
        self.assertEqual((code, err), (1, ""), out)
        self.assertRegex(out, rf"^{re.escape(path)}:6: fallback: Fallback fehlt: \| Art zuordnen")

    def test_bias_meldet_unbegruendete_ausnahme_im_vorschlag(self):
        falsch = self.text.replace("vor der Wahl mit denselben Prüffällen: Ton und Länge der Antwort "
                                   "je nach Name des Absenders", "nicht relevant")
        self.assertNotEqual(falsch, self.text)
        path = self.vorschlag(falsch)
        code, out, err = self.gate("bias", path)
        self.assertEqual((code, err), (1, ""), out)
        self.assertRegex(out, rf"^{re.escape(path)}:7: bias: Begründung fehlt: \| Antwortentwurf")

    def test_bias_meldet_fehlende_spalte_im_vorschlag(self):
        ohne = self.text.replace(" Bias-Prüfung |", " Prüfung |")
        path = self.vorschlag(ohne)
        code, out, err = self.gate("bias", path)
        self.assertEqual((code, err), (1, ""), out)
        self.assertIn(f"{path}:3: bias: Spalte Bias-Prüfung fehlt", out)

    def test_ohne_vorschlagsordner_bleibt_es_beim_kopf(self):
        # Dieselbe Datei ohne Kopf außerhalb von vorschlaege/ und ein Vorschlag mit einem Namen,
        # den es in der Vorlage nicht gibt: kein Baustein, kein Befund — wie vor 0019.
        falsch = self.text.replace("Sprachmodell Typ B (Beispiel); fällt auch dieses aus: anhalten "
                                   "statt umschalten", "—")
        for path in (self.vorschlag(falsch, ordner="notizen"),
                     self.vorschlag(falsch, name="17-beispiel.md")):
            with self.subTest(path=path):
                self.assertEqual(self.gate("fallback", path), (0, "", ""))

    def test_kopf_geht_vor_dem_dateinamen(self):
        # Ein Vorschlag mit Kopf eines anderen Bausteins zählt als dieser Baustein.
        falsch = self.text.replace("Sprachmodell Typ B (Beispiel); fällt auch dieses aus: anhalten "
                                   "statt umschalten", "—")
        path = self.vorschlag("---\nbaustein: 12-loesungsueberblick\n---\n" + falsch)
        self.assertEqual(self.gate("fallback", path), (0, "", ""))


# --- Beispielvorhaben von Vorschlag bis Ausgabe --------------------------------------------------

class DurchlaufTest(unittest.TestCase):
    def setUp(self):
        self.tmp = os.path.realpath(tempfile.mkdtemp(prefix="schaetzung-durchlauf-"))
        self.addCleanup(shutil.rmtree, self.tmp)
        self.projekt = projekt_aus_beispiel(self.tmp)
        self.docs = os.path.join(self.projekt, "documents")

    def zusammenstellen(self, env=OHNE_BROWSER):
        return run([ZUSAMMENSTELLEN, "documents/zusammenstellungen/schaetzung.yaml", "--datum",
                    DATUM], cwd=self.projekt, env=env)

    def test_vorschlaege_nur_fuer_die_schaetz_bausteine(self):
        self.assertEqual(sorted(n[:-3] for n in os.listdir(BEISPIEL_VORSCHLAEGE)), SCHAETZ_BAUSTEINE)
        yaml = parse_subset(numbered(lesen(os.path.join(VORLAGE, "zusammenstellungen",
                                                        "schaetzung.yaml"))), "schaetzung.yaml")
        self.assertEqual(yaml["sicht"][0], "intern")
        self.assertEqual(yaml["bausteine"][0], SCHAETZ_BAUSTEINE)

    def test_von_vorschlag_bis_ausgabe(self):
        vorschlaege = os.path.join(self.docs, "vorschlaege")
        # 1. Vor dem Durchgehen: zahl je Vorschlag, fallback und bias auf 17, schaetzung.py auf 21.
        self.assertEqual(run([GATES, "zahl", vorschlaege]), (0, "", ""))
        for name in ("fallback", "bias"):
            self.assertEqual(run([GATES, name, os.path.join(vorschlaege, "17-komponenten.md")]),
                             (0, "", ""))
        code, out, err = run([SCHAETZUNG, "--summen",
                              os.path.join(vorschlaege, "21-aufwand-kalkulation.md")])
        self.assertEqual((code, err), (0, ""), out)
        # Die Summenzeilen im Vorschlag sind genau die aus dem Skript.
        self.assertIn("Summe: Ansatz 8,75, Spanne 6,5–12,75 (", out)
        self.assertEqual(run([SCHAETZUNG, os.path.join(vorschlaege, "21-aufwand-kalkulation.md")]),
                         (0, "", ""))
        # Die Einheit steht in vorhaben.yaml, bevor die erste Zahl geprüft wird.
        self.assertIn("\nschaetzung:\n  zeit: eigen-mit-ki\n",
                      lesen(os.path.join(self.docs, "vorhaben.yaml")))

        # 2. Durchgehen: je „Passt so“ der Baustein, dann der Vorschlag weg; die Gates sauber.
        durchgehen(self.projekt)
        self.assertEqual(os.listdir(vorschlaege), [])
        bausteine = [os.path.join(self.docs, "bausteine", k + ".md") for k in SCHAETZ_BAUSTEINE]
        self.assertEqual(run([GATES, "alle", *bausteine]), (0, "", ""))
        self.assertEqual(run([SCHAETZUNG, bausteine[SCHAETZ_BAUSTEINE.index(
            "21-aufwand-kalkulation")]]), (0, "", ""))
        # Die übrigen Bausteine bleiben unberührt.
        for name in os.listdir(os.path.join(self.docs, "bausteine")):
            if name[:-3] not in SCHAETZ_BAUSTEINE:
                self.assertIn("\nstand: vorlage\n", lesen(os.path.join(self.docs, "bausteine",
                                                                       name)), name)

        # 3. Ausgabe: schaetzung.yaml → Markdown und HTML, ohne Warnung, nur die Schätz-Bausteine.
        code, out, err = self.zusammenstellen()
        self.assertEqual((code, err), (0, PDF_HINWEIS), out)
        ausgabe = os.path.join(self.projekt, "ausgabe")
        self.assertEqual(out.splitlines(), [os.path.join(ausgabe, f"schaetzung-{DATUM}{e}")
                                            for e in (".md", ".html")])
        text = lesen(os.path.join(ausgabe, f"schaetzung-{DATUM}.md"))
        self.assertTrue(text.startswith("# Lösungsskizze und Aufwandsschätzung\n"), text[:80])
        self.assertIn("| 5 | Prüffälle, Bias-Prüfung und Abnahme |", text)
        self.assertIn("### Teil Zuordnen und Entwurf", text)
        self.assertNotIn("quelle:", text)
        self.assertNotIn("Offene Leitfragen", text)
        self.assertNotIn("# Nutzer", text)  # 02-nutzer gehört nicht zur Schätzung
        self.assertIn("Lösungsskizze und Aufwandsschätzung", lesen(os.path.join(
            ausgabe, f"schaetzung-{DATUM}.html")))

    def test_pdf_mit_browser(self):
        # Mit einer Attrappe für den Browser entsteht daneben das PDF (0017) — ein echter Druck
        # läuft im Test nie.
        durchgehen(self.projekt)
        verzeichnis = os.path.join(self.tmp, "pfad")
        os.makedirs(verzeichnis)
        attrappe = os.path.join(verzeichnis, "chromium")
        write(attrappe, ATTRAPPE.format(python=sys.executable,
                                        log=os.path.join(self.tmp, "aufrufe.log"), code=0))
        os.chmod(attrappe, 0o755)
        code, out, err = self.zusammenstellen(env=dict(os.environ, PATH=verzeichnis))
        self.assertEqual((code, err), (0, ""), out)
        ausgabe = os.path.join(self.projekt, "ausgabe")
        self.assertEqual(out.splitlines(), [os.path.join(ausgabe, f"schaetzung-{DATUM}{e}")
                                            for e in (".md", ".html", ".pdf")])
        self.assertTrue(os.path.isfile(os.path.join(ausgabe, f"schaetzung-{DATUM}.pdf")))


# --- Beispiel, Entscheidung und Verweise ---------------------------------------------------------

class BeispielTest(unittest.TestCase):
    def test_als_beispiel_gekennzeichnet(self):
        for rel in ("eingang/anfrage-beispiel.md", "documents/vorhaben.yaml",
                    "documents/glossar.md"):
            self.assertIn("erfunden", lesen(os.path.join(BEISPIEL, rel)), rel)
        for name in os.listdir(BEISPIEL_VORSCHLAEGE):
            text = lesen(os.path.join(BEISPIEL_VORSCHLAEGE, name))
            self.assertTrue(text.startswith("<!-- Beispielvorhaben für den Schätzmodus, erfunden"),
                            name)

    def test_entscheidung_0019_mit_bezug_auf_0012(self):
        text = lesen(ENTSCHEIDUNG)
        self.assertTrue(text.startswith("# 0019 — "), text[:40])
        self.assertIn("0012-bestand-und-eingangsdokumente.md", text)
        for kopf in ("## Entscheidung", "## Alternativen", "## Folgen"):
            self.assertIn(f"\n{kopf}\n", text)

    def test_skript_verweist_auf_0019(self):
        self.assertIn("documents/decisions/0019-schaetzmodus.md", lesen(SCHAETZUNG))


if __name__ == "__main__":
    unittest.main()
