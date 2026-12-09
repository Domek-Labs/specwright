"""Selbsttests für die Unabhängigkeitsprüfung `werkzeug/naehe.py`.

Vertrag: documents/decisions/0021-leckpruefung-und-naehe.md. Die Referenz ist erfunden: ein Ordner
mit einer `.md`-Datei und einer kleinen `.xlsx`, die der Test selbst baut (Inline-Strings und ein
Shared String). Jede Messung läuft gegen einen echten Verstoß (Exit 1) und gegen einen sauberen Baum
(Exit 0); geprüft wird auch, dass die Ausgabe nie Text der Referenz enthält.
"""
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
import zipfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
NAEHE = os.path.join(ROOT, "werkzeug", "naehe.py")
AUSNAHMEN = os.path.join(ROOT, "werkzeug", "naehe-ausnahmen.txt")

GIT_ENV = dict(os.environ, GIT_AUTHOR_NAME="Beispiel", GIT_AUTHOR_EMAIL="dev@beispiel.test",
               GIT_COMMITTER_NAME="Beispiel", GIT_COMMITTER_EMAIL="dev@beispiel.test",
               GIT_CONFIG_GLOBAL=os.devnull, GIT_CONFIG_SYSTEM=os.devnull)
OHNE_CI = {k: v for k, v in os.environ.items() if k != "CI"}

# Das Markerwort steht in der erfundenen Referenz und in der gemeinsamen Wortfolge; in der Ausgabe
# darf es nie auftauchen.
MARKER = "zauberwortprobe"
REFERENZ_MD = (
    "# Erfundene Beispielreferenz\n"
    "\n"
    f"Die Prüfstelle {MARKER} misst jeden Morgen die Wasserqualität am Beispielsee.\n"
    "| Nr. | Frage |\n"
    "| 1 | Welche Pumpe am Beispielsee fördert nachts das meiste Wasser? |\n"
)
XLSX_FRAGE = "Wie wird die Beispielanlage im Winter gewartet und geprüft"
XLSX_GETEILT = "Der Beispielbrunnen liefert sauberes Wasser für sieben Dörfer"

GEMEINSAME_ZEILE = f"Bei uns gilt: {MARKER} misst jeden Morgen die Wasserqualität.\n"
KONZEPT_KOPF = "# Konzept\n\n## 3. Leitfragen\n\n| ID | Frage | fließt in |\n|---|---|---|\n"


def xlsx_bauen(pfad):
    """Eine kleine .xlsx mit Kopfzeile (Spalte B heißt „Frage“), einer Inline-Zelle ohne `?` in der
    Fragespalte und einem Shared String."""
    blatt = (
        '<?xml version="1.0" encoding="UTF-8"?>'
        '<worksheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main"><sheetData>'
        '<row r="1"><c r="A1" t="inlineStr"><is><t>Nr.</t></is></c>'
        '<c r="B1" t="inlineStr"><is><t>Frage</t></is></c></row>'
        f'<row r="2"><c r="A2" t="inlineStr"><is><t>1</t></is></c>'
        f'<c r="B2" t="inlineStr"><is><t>{XLSX_FRAGE}</t></is></c></row>'
        '<row r="3"><c r="A3" t="s"><v>0</v></c></row>'
        '</sheetData></worksheet>'
    )
    geteilt = (
        '<?xml version="1.0" encoding="UTF-8"?>'
        '<sst xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main" count="1">'
        f'<si><t>{XLSX_GETEILT}</t></si></sst>'
    )
    with zipfile.ZipFile(pfad, "w") as z:
        z.writestr("xl/worksheets/sheet1.xml", blatt)
        z.writestr("xl/sharedStrings.xml", geteilt)


class Naehe(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, self.tmp)
        self.referenz = os.path.join(self.tmp, "referenz")
        os.makedirs(self.referenz)
        with open(os.path.join(self.referenz, "unterlage.md"), "w") as f:
            f.write(REFERENZ_MD)
        xlsx_bauen(os.path.join(self.referenz, "vorlage.xlsx"))

    def repo(self, dateien):
        repo = os.path.join(self.tmp, "repo")
        os.makedirs(repo)
        subprocess.run(["git", "init", "-q", repo], check=True, env=GIT_ENV)
        for pfad, inhalt in dateien.items():
            voll = os.path.join(repo, pfad)
            os.makedirs(os.path.dirname(voll), exist_ok=True)
            with open(voll, "w") as f:
                f.write(inhalt)
        subprocess.run(["git", "-C", repo, "add", "-A"], check=True, env=GIT_ENV)
        return repo

    def naehe(self, repo, *args, env=None, referenz=None):
        return subprocess.run(
            [sys.executable, NAEHE, "--referenz", referenz or self.referenz, "--repo", repo, *args],
            capture_output=True, text=True, env=env or OHNE_CI)

    def assertOhneReferenztext(self, proc):
        ausgabe = (proc.stdout + proc.stderr).lower()
        for wort in (MARKER, "wasserqualität", "beispielanlage", "beispielbrunnen", "pumpe"):
            self.assertNotIn(wort, ausgabe)

    def test_sauberer_baum(self):
        repo = self.repo({
            "notiz.md": "Ein ganz eigener Text über Zugfahrpläne und Bahnsteige.\n",
            "documents/konzept.md": KONZEPT_KOPF + "| K1 | Wer bestellt die Bahnsteigkarten? | 01 |\n",
        })
        proc = self.naehe(repo)
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        self.assertRegex(proc.stdout, r"^leitfrage K1: ratio \d\.\d\d stamm \d\.\d\d naechste ")
        self.assertOhneReferenztext(proc)

    def test_gemeinsame_folge_blockiert_ohne_referenztext(self):
        repo = self.repo({"notiz.md": "Kopf\n" + GEMEINSAME_ZEILE})
        proc = self.naehe(repo)
        self.assertEqual(proc.returncode, 1)
        self.assertIn("notiz.md:2: folge: unterlage.md:3\n", proc.stdout)
        self.assertOhneReferenztext(proc)

    def test_folge_aus_xlsx_shared_string(self):
        repo = self.repo({"notiz.md": "Bei uns: liefert sauberes Wasser für sieben Dörfer.\n"})
        proc = self.naehe(repo)
        self.assertEqual(proc.returncode, 1)
        self.assertIn("notiz.md:1: folge: vorlage.xlsx:sheet1!A3\n", proc.stdout)
        self.assertOhneReferenztext(proc)

    def test_folge_auf_der_ausnahmeliste_geht_durch(self):
        ausnahmen = os.path.join(self.tmp, "ausnahmen.txt")
        with open(ausnahmen, "w") as f:
            f.write(f"# erfundene Ausnahme\n{MARKER} misst jeden Morgen die Wasserqualität\n")
        repo = self.repo({"notiz.md": GEMEINSAME_ZEILE})
        self.assertEqual(self.naehe(repo).returncode, 1)
        proc = self.naehe(repo, "--ausnahmen", ausnahmen)
        self.assertEqual(proc.returncode, 0, proc.stdout)

    def test_mitgelieferte_ausnahmen_lesbar(self):
        repo = self.repo({"notiz.md": "Nach Art. 6 Abs. 3 der Verordnung (EU) 2024/1689 gilt.\n"})
        referenz = os.path.join(self.tmp, "gesetz.md")
        with open(referenz, "w") as f:
            f.write("Siehe Art. 6 Abs. 3 der Verordnung (EU) 2024/1689.\n")
        proc = self.naehe(repo, "--ausnahmen", AUSNAHMEN, referenz=referenz)
        self.assertEqual(proc.returncode, 0, proc.stdout)

    def test_wendung_im_eigenen_satz_blockiert_weiter(self):
        # Die Wendung allein macht einen gemeinsamen Satz nicht frei.
        satz = "Die Prüfstelle misst nach Art. 6 Abs. 3 jeden Morgen den Pegel.\n"
        repo = self.repo({"notiz.md": satz})
        referenz = os.path.join(self.tmp, "satz.md")
        with open(referenz, "w") as f:
            f.write(satz)
        proc = self.naehe(repo, "--ausnahmen", AUSNAHMEN, referenz=referenz)
        self.assertEqual(proc.returncode, 1)
        self.assertIn("notiz.md:1: folge: satz.md:1\n", proc.stdout)

    def test_leitfrage_nahe_an_fragespalte_blockiert(self):
        # Umformuliert, sodass keine Fünf-Wort-Folge gleich ist: Es blockiert allein die Leitfrage.
        repo = self.repo({
            "documents/konzept.md": KONZEPT_KOPF
            + "| K1 | Wie wird eine Beispielanlage über Winter gewartet oder geprüft? | 01 |\n",
        })
        proc = self.naehe(repo)
        self.assertEqual(proc.returncode, 1)
        self.assertRegex(proc.stdout, r"leitfrage K1: ratio 0\.[6-9]\d stamm \d\.\d\d "
                                      r"naechste vorlage\.xlsx:sheet1!B2")
        self.assertNotIn(": folge: ", proc.stdout)
        self.assertOhneReferenztext(proc)

    def test_leitfrage_nahe_an_fragezeile_im_markdown(self):
        repo = self.repo({
            "documents/konzept.md": KONZEPT_KOPF
            + "| K1 | Welche Pumpe beim Beispielsee fördert tagsüber das meiste Wasser? | 01 |\n",
        })
        proc = self.naehe(repo)
        self.assertEqual(proc.returncode, 1)
        self.assertNotIn(": folge: ", proc.stdout)
        self.assertRegex(proc.stdout, r"leitfrage K1: ratio 0\.[6-9]\d stamm \d\.\d\d "
                                      r"naechste unterlage\.md:5")
        self.assertOhneReferenztext(proc)

    def eigene_referenz(self, name, zeilen):
        pfad = os.path.join(self.tmp, name)
        with open(pfad, "w") as f:
            f.write("# Erfundene Beispielreferenz\n" + "".join(z + "\n" for z in zeilen))
        return pfad

    def test_stammueberdeckung_allein_blockiert_und_zeigt_ihre_stelle(self):
        # Zeile 2 hat das höhere Verhältnis, Zeile 3 dieselben Stämme in anderer Ordnung. Das
        # Verhältnis bleibt unter 0,60; es blockiert die Stammüberdeckung, und `naechste` nennt
        # Zeile 3.
        referenz = self.eigene_referenz("stamm.md", [
            "Welche Firma liefert die Pumpen für die Kläranlage jährlich?",
            "Jährlich überwacht eine Behörde Abwasserwerte, genehmigt sie auch Kläranlagen?",
        ])
        repo = self.repo({"documents/konzept.md": KONZEPT_KOPF + "| K1 | Welche Behörde genehmigt "
                          "die Kläranlage und überwacht ihre Abwasserwerte jährlich? | 01 |\n"})
        proc = self.naehe(repo, referenz=referenz)
        self.assertEqual(proc.returncode, 1, proc.stdout + proc.stderr)
        self.assertRegex(proc.stdout, r"leitfrage K1: ratio 0\.[0-5]\d stamm 1\.00 "
                                      r"naechste stamm\.md:3\n")
        self.assertNotIn(": folge: ", proc.stdout)
        self.assertNotIn("abwasser", proc.stdout.lower())

    def test_kurze_stelle_zaehlt_nicht(self):
        # Unter vier Wörtern zählt eine Stelle weder für Verhältnis noch Stämme — hier wäre das
        # Verhältnis sonst über 0,60.
        referenz = self.eigene_referenz("kurz.md", ["Wer genehmigt Kläranlagen?"])
        repo = self.repo({"documents/konzept.md": KONZEPT_KOPF
                          + "| K1 | Wer genehmigt Kläranlagen jährlich? | 01 |\n"})
        proc = self.naehe(repo, referenz=referenz)
        self.assertEqual(proc.returncode, 0, proc.stdout)
        self.assertIn("leitfrage K1: ratio 0.00 stamm 0.00 naechste -\n", proc.stdout)

    def test_wenige_staemme_zaehlen_nicht(self):
        # Zwei Stämme, beide gemeinsam: ohne Untergrenze wäre die Überdeckung 1,00.
        referenz = self.eigene_referenz("wenig.md", ["Wer genehmigt eigentlich Kläranlagen hier?"])
        repo = self.repo({"documents/konzept.md": KONZEPT_KOPF + "| K1 | Welche Behörde genehmigt "
                          "neue Kläranlagen im Bezirk und prüft deren Betrieb? | 01 |\n"})
        proc = self.naehe(repo, referenz=referenz)
        self.assertEqual(proc.returncode, 0, proc.stdout)
        self.assertRegex(proc.stdout, r"leitfrage K1: ratio 0\.[0-5]\d stamm 0\.00 ")

    def test_ohne_nimmt_datei_aus(self):
        repo = self.repo({"notiz.md": GEMEINSAME_ZEILE, "andere.md": "Eigener Text.\n"})
        self.assertEqual(self.naehe(repo).returncode, 1)
        proc = self.naehe(repo, "--ohne", "notiz.md")
        self.assertEqual(proc.returncode, 0, proc.stdout)

    def test_ohne_konzept_laesst_leitfragen_weg(self):
        repo = self.repo({"documents/konzept.md": KONZEPT_KOPF + f"| K1 | {XLSX_FRAGE}? | 01 |\n"})
        proc = self.naehe(repo, "--ohne", "documents/konzept.md")
        self.assertEqual(proc.returncode, 0, proc.stdout)
        self.assertNotIn("leitfrage", proc.stdout)

    def test_zeige_in_der_ci_verboten(self):
        repo = self.repo({"notiz.md": GEMEINSAME_ZEILE})
        proc = self.naehe(repo, "--zeige", env=dict(OHNE_CI, CI="1"))
        self.assertEqual(proc.returncode, 2)
        self.assertEqual(proc.stdout, "")
        self.assertOhneReferenztext(proc)
        leer = self.naehe(repo, "--zeige", env=dict(OHNE_CI, CI=""))
        self.assertEqual(leer.returncode, 2)
        self.assertEqual(leer.stdout, "")

    def test_zeige_lokal_zeigt_den_text(self):
        repo = self.repo({"notiz.md": GEMEINSAME_ZEILE})
        proc = self.naehe(repo, "--zeige")
        self.assertEqual(proc.returncode, 1)
        self.assertIn(MARKER, proc.stdout.lower())

    def test_fehlende_referenz(self):
        repo = self.repo({"notiz.md": "Eigener Text.\n"})
        proc = self.naehe(repo, referenz=os.path.join(self.tmp, "gibt-es-nicht"))
        self.assertEqual(proc.returncode, 2)
        ohne_argument = subprocess.run([sys.executable, NAEHE, "--repo", repo],
                                       capture_output=True, text=True, env=OHNE_CI)
        self.assertEqual(ohne_argument.returncode, 2)


if __name__ == "__main__":
    unittest.main()
