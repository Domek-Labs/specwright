"""Selbsttests für den Skill `create`: `gates.py alle`, `anlegen.py`, `vorschlag.py`, der Skilltext
`skills/create/SKILL.md` und das Beispielvorhaben unter `tests/beispiel/`.

Vertrag: documents/decisions/0011-gespraech-und-befehle.md, — für
den Modus „bestehendes System“ — 0012-bestand-und-eingangsdokumente.md, — für Termine und Zulieferungen —
0007-termine.md, — für die Werte — 0008-werte-im-system.md und — für den Modus „aus
Eingangsdokumenten vorbefüllen“ — 0012-bestand-und-eingangsdokumente.md und — für den Modus
Schätzung (`--estimate`) — 0019-schaetzmodus.md. Jede Prüfung läuft gegen einen echten Verstoß
(Exit 1 bzw. 2) und gegen einen sauberen Fall (Exit 0).
Alle Inhalte sind erfunden und als Beispiel gedacht.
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

import anlegen  # noqa: E402
import gates  # noqa: E402
from leitfragen import katalog  # noqa: E402

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from skilltext import abschnitt  # noqa: E402
from test_review import abgeschrieben  # noqa: E402  (dieselbe Regel wie für `review`)

GATES = os.path.join(SCRIPTS, "gates.py")
ANLEGEN = os.path.join(SCRIPTS, "anlegen.py")
VORSCHLAG = os.path.join(SCRIPTS, "vorschlag.py")
ZUSAMMENSTELLEN = os.path.join(SCRIPTS, "zusammenstellen.py")
VORLAGE = os.path.join(ROOT, "vorlage")
SKILL = os.path.join(ROOT, "skills", "create", "SKILL.md")
KONZEPT = os.path.join(ROOT, "documents", "konzept.md")
BEGRIFFE = os.path.join(VORLAGE, "intern-begriffe.txt")
BEISPIEL = os.path.join(ROOT, "tests", "beispiel")
BEISPIEL_DOCS = os.path.join(BEISPIEL, "documents")
BEISPIEL_BAUSTEINE = os.path.join(BEISPIEL_DOCS, "bausteine")
DATUM = "2026-11-17"
MODUS_BESTAND = "7. Modus Bestand"
MODUS_VORBEFUELLEN = "8. Modus Vorbefüllen"
MODUS_SCHAETZUNG = "9. Modus Schätzung"

GLOSSAR = (
    "# Glossar (Beispiel, erfunden)\n\n"
    "| Begriff | verbindliche Schreibweise | falsche Schreibweisen | Bedeutung |\n"
    "|---|---|---|---|\n"
    "| Beispielsystem | MusterCRM | Muster-CRM | Beispiel, erfunden |\n"
)
HINWEIS = "endkunde nur, wenn der Generalunternehmer es weitergeben will"


def run(script, *args, env=None):
    proc = subprocess.run([sys.executable, script, *args], capture_output=True, text=True, env=env)
    return proc.returncode, proc.stdout, proc.stderr


# zusammenstellen.py ohne Browser im PATH (0017): Markdown und HTML, kein PDF, nie ein echter Druck.
OHNE_BROWSER = dict(os.environ, PATH=os.devnull)


def write(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(text)
    return path


def snapshot(top):
    """{relativer pfad: (art, inhalt bzw. ziel, mtime_ns)} für alles unter `top`, ohne Symlinks
    zu folgen."""
    result = {}
    for root, dirs, names in os.walk(top):
        for name in dirs + names:
            path = os.path.join(root, name)
            rel = os.path.relpath(path, top)
            st = os.lstat(path)
            if os.path.islink(path):
                result[rel] = ("link", os.readlink(path), st.st_mtime_ns)
            elif os.path.isdir(path):
                result[rel] = ("dir", None, None)
            else:
                with open(path, "rb") as fh:
                    result[rel] = ("file", fh.read(), st.st_mtime_ns)
    return result


def vorlage_files():
    """Relative Zielpfade unter documents/, wie anlegen.py sie anlegen soll."""
    bausteine = sorted(n for n in os.listdir(os.path.join(VORLAGE, "bausteine")) if n.endswith(".md"))
    zusammen = sorted(n for n in os.listdir(os.path.join(VORLAGE, "zusammenstellungen"))
                      if n.endswith(".yaml"))
    return ([os.path.join("bausteine", n) for n in bausteine] + ["glossar.md"]
            + [os.path.join("zusammenstellungen", n) for n in zusammen])


class TempTestCase(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp(prefix="create-test-")
        self.addCleanup(shutil.rmtree, self.tmp)


# --- gates.py alle -------------------------------------------------------------------------------

class GatesAlleTest(TempTestCase):
    def setUp(self):
        super().setUp()
        write(os.path.join(self.tmp, "glossar.md"), GLOSSAR)

    def baustein(self, name, rumpf, kennung="01-zweck"):
        return write(os.path.join(self.tmp, "bausteine", name),
                     f"---\nbaustein: {kennung}\nsichten: [intern]\nleitfragen: [W1]\n"
                     f"stand: {DATUM}\n---\n\n# Beispiel\n\n{rumpf}\n")

    def test_verstoss_gegen_zwei_gates_meldet_beide(self):
        # Zeile 10: unmarkierte Zahl (zahl), Zeile 12: Verlaufsspur (verlauf).
        path = self.baustein("01-zweck.md", "Es geht um 12 Anfragen.\n\nKorrektur vom Montag.")
        code, out, err = run(GATES, "alle", path)
        self.assertEqual(code, 1, err)
        self.assertIn(f"{path}:10: zahl: Es geht um 12 Anfragen.", out)
        self.assertIn(f"{path}:12: verlauf: Korrektur vom Montag.", out)
        self.assertEqual(len(out.splitlines()), 2, out)

    def test_saubere_datei_geht_durch(self):
        path = self.baustein("01-zweck.md", "Ein sauberer Satz mit 12 Anfragen [Annahme] in MusterCRM.")
        self.assertEqual(run(GATES, "alle", path), (0, "", ""))

    def test_alle_zwoelf_gates_laufen(self):
        self.assertEqual(gates.GATES, ("zahl", "verlauf", "recht", "glossar", "messweg",
                                       "fallback", "bias", "termin", "evr-vollstaendig",
                                       "gehalten-durch", "rangfolge-vollstaendig", "einordnung"))
        self.baustein("01-zweck.md", "Es geht um 12 Anfragen.\n\nKorrektur vom Montag.\n\n"
                                     "Die DSGVO gilt.\n\nWir nutzen Muster-CRM.")
        self.baustein("06-abnahme.md", "| Kennzahl | Messweg |\n|---|---|\n| Quote | — |",
                      kennung="06-abnahme")
        self.baustein("14-betrieb-uebergabe.md",
                      "| Modell | Fallback | Bias-Prüfung |\n|---|---|---|\n| Typ A | — | offen |",
                      kennung="14-betrieb-uebergabe")
        self.baustein("09-zulieferungen.md", "| Termin | Datum | Quelle |\n|---|---|---|\n"
                                             "| Abnahme | 01.03.2027 | — |", kennung="09-zulieferungen")
        self.baustein("24-wertekette.md", "| Wert | Rang |\n|---|---|\n| Beispielwert | |",
                      kennung="24-wertekette")
        self.baustein("26-werte-im-system.md",
                      "| EVR | Wert | Bedrohung | Gegenmaßnahme | gehalten durch | Schaden | Kennzahl "
                      "| Messweg |\n|---|---|---|---|---|---|---|---|\n"
                      "| E1 | Anderer Wert | Beispiel | — | prompt | ja | Beispielquote | Zählung |",
                      kennung="26-werte-im-system")
        self.baustein("29-einordnung-ai-act.md", "| Schritt | Antwort |\n|---|---|\n| rolle | offen |",
                      kennung="29-einordnung-ai-act")
        code, out, err = run(GATES, "alle", os.path.join(self.tmp, "bausteine"))
        self.assertEqual(code, 1, err)
        gefunden = sorted({line.split(": ")[1] for line in out.splitlines()})
        self.assertEqual(gefunden, sorted(gates.GATES), out)
        self.assertEqual(len(gefunden), 12, out)

    def test_termin_verstoss_allein_gibt_exit_1(self):
        # Zulieferung ohne „bis wann“: nur termin meldet, und alle gibt Exit 1.
        path = self.baustein("09-zulieferungen.md",
                             "| Zulieferung | von wem | bis wann |\n|---|---|---|\n"
                             "| Beispieldaten | Beispielfirma | offen |",
                             kennung="09-zulieferungen")
        code, out, err = run(GATES, "alle", path)
        self.assertEqual(code, 1, err)
        self.assertEqual(out, f"{path}:12: termin: bis wann fehlt: "
                              "| Beispieldaten | Beispielfirma | offen |\n")
        sauber = self.baustein("09-zulieferungen.md",
                               "| Zulieferung | von wem | bis wann |\n|---|---|---|\n"
                               "| Beispieldaten | Beispielfirma | 15.12.2026 |",
                               kennung="09-zulieferungen")
        self.assertEqual(run(GATES, "alle", sauber), (0, "", ""))

    def test_bias_verstoss_allein_gibt_exit_1(self):
        # Fallback da, Bias-Prüfung fehlt: nur bias meldet, und alle gibt Exit 1.
        path = self.baustein("17-komponenten.md",
                             "| Modell | Fallback | Bias-Prüfung |\n|---|---|---|\n"
                             "| Beispielmodell A | Beispielmodell B | nicht relevant |",
                             kennung="17-komponenten")
        code, out, err = run(GATES, "alle", path)
        self.assertEqual(code, 1, err)
        self.assertEqual(out, f"{path}:12: bias: Begründung fehlt: "
                              "| Beispielmodell A | Beispielmodell B | nicht relevant |\n")

    def test_spuren_geht_an_verlauf(self):
        liste = write(os.path.join(self.tmp, "spuren.txt"), "# Beispiel, erfunden\nalte Fassung\n")
        path = self.baustein("01-zweck.md", "Die alte Fassung war anders.\n\nKorrektur vom Montag.")
        code, out, err = run(GATES, "alle", "--spuren", liste, path)
        self.assertEqual(code, 1, err)
        self.assertEqual(out, f"{path}:10: verlauf: Die alte Fassung war anders.\n")

    def test_glossar_geht_an_glossar(self):
        anderes = write(os.path.join(self.tmp, "anderes", "glossar.md"),
                        GLOSSAR.replace("Muster-CRM", "Beispiel-App"))
        path = self.baustein("01-zweck.md", "Wir nutzen Muster-CRM und die Beispiel-App.")
        code, out, err = run(GATES, "alle", "--glossar", anderes, path)
        self.assertEqual(code, 1, err)
        self.assertEqual(out, f"{path}:10: glossar: Beispiel-App → MusterCRM\n")

    def test_aufruffehler_eines_gates_gibt_2_und_die_uebrigen_befunde(self):
        # Eine Phrasenliste, die fehlt: das Gate verlauf kann nicht laufen, die übrigen schon.
        fehlt = os.path.join(self.tmp, "spuren-fehlt.txt")
        path = self.baustein("01-zweck.md", "Es geht um 12 Anfragen.")
        code, out, err = run(GATES, "alle", "--spuren", fehlt, path)
        self.assertEqual(code, 2)
        self.assertEqual(out, f"{path}:10: zahl: Es geht um 12 Anfragen.\n")
        self.assertIn("gates.py: verlauf: Phrasenliste nicht lesbar", err)

    def test_ohne_glossar_entfaellt_das_gate_und_die_uebrigen_befunde_bleiben(self):
        # Kein glossar.md im Verzeichnis oder darüber: das Gate glossar entfällt (0005), kein Exit 2.
        ohne = tempfile.mkdtemp(prefix="create-ohne-glossar-")
        self.addCleanup(shutil.rmtree, ohne)
        path = write(os.path.join(ohne, "x.md"), "Es geht um 12 Anfragen.\n")
        code, out, err = run(GATES, "alle", path)
        self.assertEqual(code, 1, err)
        self.assertEqual(out, f"{path}:1: zahl: Es geht um 12 Anfragen.\n")
        self.assertIn("gates.py: glossar: entfällt — kein Glossar gefunden", err)

    def test_fehlender_pfad_gibt_2(self):
        code, out, err = run(GATES, "alle", os.path.join(self.tmp, "fehlt.md"))
        self.assertEqual((code, out), (2, ""))
        self.assertIn("Pfad fehlt", err)

    def test_einzelnes_gate_unveraendert(self):
        path = self.baustein("01-zweck.md", "Korrektur vom Montag.")
        self.assertEqual(run(GATES, "zahl", path), (0, "", ""))
        self.assertEqual(run(GATES, "zahl", "--spuren", path, path)[0], 2)


# --- anlegen.py ----------------------------------------------------------------------------------

class AnlegenTest(TempTestCase):
    def setUp(self):
        super().setUp()
        self.project = os.path.join(self.tmp, "vorhaben")
        os.mkdir(self.project)
        self.docs = os.path.join(self.project, "documents")

    def anlegen(self):
        return run(ANLEGEN, self.project)

    def assertUnchanged(self, before, code_expected=1):
        code, out, err = self.anlegen()
        self.assertEqual(code, code_expected, out + err)
        self.assertEqual(snapshot(self.tmp), before)
        return out

    def test_leerer_ordner_bekommt_die_vorlage(self):
        code, out, err = self.anlegen()
        self.assertEqual(code, 0, err)
        erwartet = vorlage_files()
        # 30 Bausteine und sechs Zusammenstellungen. Der Rechtsstand unter vorlage/recht/ bleibt im Plugin und wird nicht
        # kopiert.
        self.assertEqual(len([p for p in erwartet if p.startswith("bausteine")]), 30)
        self.assertEqual(len([p for p in erwartet if p.startswith("zusammenstellungen")]), 6)
        self.assertIn(os.path.join("zusammenstellungen", "schaetzung.yaml"), erwartet)
        angelegt = sorted(os.path.relpath(p, self.docs) for p in out.splitlines())
        self.assertEqual(angelegt, sorted(erwartet))
        for rel in erwartet:
            src = os.path.join(VORLAGE, rel)
            with open(src, "rb") as a, open(os.path.join(self.docs, rel), "rb") as b:
                self.assertEqual(a.read(), b.read(), rel)
        dateien = sorted(rel for rel, (art, _, _) in snapshot(self.docs).items() if art == "file")
        self.assertEqual(dateien, sorted(erwartet))
        self.assertFalse(os.path.exists(os.path.join(self.docs, "recht")))

    def test_zweiter_aufruf_aendert_nichts(self):
        self.assertEqual(self.anlegen()[0], 0)
        befuellt = os.path.join(self.docs, "bausteine", "01-zweck.md")
        with open(befuellt, "a", encoding="utf-8") as fh:
            fh.write("\nBefüllter Text, Beispiel.\n")
        before = snapshot(self.tmp)
        out = self.assertUnchanged(before)
        self.assertIn(f"{befuellt}: anlegen: Baustein vorhanden", out)

    def test_eigener_baustein_im_unterordner_blockiert(self):
        eigen = write(os.path.join(self.docs, "bausteine", "alt", "99-eigen.md"), "Beispiel\n")
        before = snapshot(self.tmp)
        out = self.assertUnchanged(before)
        self.assertEqual(out, f"{eigen}: anlegen: Baustein vorhanden\n")

    def test_vorhandenes_glossar_wird_nicht_ueberschrieben(self):
        glossar = write(os.path.join(self.docs, "glossar.md"), "# Eigenes Glossar, Beispiel\n")
        before = snapshot(self.tmp)
        out = self.assertUnchanged(before)
        self.assertEqual(out, f"{glossar}: anlegen: vorhanden\n")

    def test_symlink_am_zielnamen_wird_nicht_durchschrieben(self):
        aussen = write(os.path.join(self.tmp, "aussen.yaml"), "# Beispiel, außerhalb\n")
        os.makedirs(os.path.join(self.docs, "zusammenstellungen"))
        link = os.path.join(self.docs, "zusammenstellungen", "intern.yaml")
        os.symlink(aussen, link)
        before = snapshot(self.tmp)
        out = self.assertUnchanged(before)
        self.assertEqual(out, f"{link}: anlegen: vorhanden\n")

    def test_symlink_ins_leere_zaehlt_als_vorhanden(self):
        os.makedirs(os.path.join(self.docs, "bausteine"))
        link = os.path.join(self.docs, "bausteine", "01-zweck.md")
        os.symlink(os.path.join(self.tmp, "gibt-es-nicht.md"), link)
        before = snapshot(self.tmp)
        out = self.assertUnchanged(before)
        self.assertEqual(out, f"{link}: anlegen: Baustein vorhanden\n")
        self.assertFalse(os.path.exists(os.path.join(self.tmp, "gibt-es-nicht.md")))

    def test_bausteinordner_als_symlink_blockiert(self):
        aussen = os.path.join(self.tmp, "aussen")
        os.mkdir(aussen)
        os.mkdir(self.docs)
        link = os.path.join(self.docs, "bausteine")
        os.symlink(aussen, link)
        before = snapshot(self.tmp)
        out = self.assertUnchanged(before)
        self.assertEqual(out, f"{link}: anlegen: Symlink statt Verzeichnis\n")
        self.assertEqual(os.listdir(aussen), [])

    def test_datei_statt_verzeichnis_blockiert(self):
        datei = write(os.path.join(self.docs, "zusammenstellungen"), "Beispiel\n")
        before = snapshot(self.tmp)
        out = self.assertUnchanged(before)
        self.assertEqual(out, f"{datei}: anlegen: vorhanden, kein Verzeichnis\n")

    def test_andere_dateien_bleiben_unberuehrt(self):
        # Keine *.md unter bausteine/: angelegt wird; was schon da ist, bleibt, wie es ist.
        keep = write(os.path.join(self.docs, "bausteine", ".gitkeep"), "")
        notiz = write(os.path.join(self.docs, "notiz.md"), "Beispielnotiz\n")
        before = {rel: v for rel, v in snapshot(self.tmp).items() if v[0] == "file"}
        self.assertEqual(self.anlegen()[0], 0)
        after = snapshot(self.tmp)
        for rel, value in before.items():
            self.assertEqual(after[rel], value, rel)
        self.assertTrue(os.path.isfile(keep) and os.path.isfile(notiz))

    def test_schreibfehler_hinterlaesst_nichts(self):
        echt = anlegen.write_new

        def scheitert_am_glossar(path, data, made):
            if path.endswith("glossar.md"):
                raise OSError(28, "Beispiel: kein Platz", path)
            echt(path, data, made)

        before = snapshot(self.tmp)
        with mock.patch.object(anlegen, "write_new", scheitert_am_glossar), \
                mock.patch("sys.stdout"), mock.patch("sys.stderr"):
            code = anlegen.main([self.project])
        self.assertEqual(code, 2)
        self.assertEqual(snapshot(self.tmp), before)

    def test_name_entsteht_nach_der_pruefung(self):
        # Die Vorprüfung sieht nichts (nachgestellt); der Name entsteht vor dem Schreiben. O_EXCL
        # verhindert das Überschreiben, und was dieser Lauf schon angelegt hatte, wird entfernt.
        glossar = write(os.path.join(self.docs, "glossar.md"), "# Eigenes Glossar, Beispiel\n")
        before = snapshot(self.tmp)
        with mock.patch.object(anlegen, "conflicts", return_value=[]), \
                mock.patch("sys.stdout") as out, mock.patch("sys.stderr"):
            code = anlegen.main([self.project])
        self.assertEqual(code, 1)
        self.assertEqual(snapshot(self.tmp), before)
        geschrieben = "".join(c.args[0] for c in out.write.call_args_list)
        self.assertIn(f"{glossar}: anlegen: vorhanden", geschrieben)

    def test_projektordner_fehlt(self):
        code, out, err = run(ANLEGEN, os.path.join(self.tmp, "fehlt"))
        self.assertEqual((code, out), (2, ""))
        self.assertIn("Projektordner fehlt", err)
        self.assertFalse(os.path.exists(os.path.join(self.tmp, "fehlt")))

    def test_ohne_argument(self):
        self.assertEqual(run(ANLEGEN)[0], 2)
        self.assertEqual(run(ANLEGEN, self.project, self.project)[0], 2)


# --- vorschlag.py --------------------------------------------------------------------------------

class VorschlagTest(TempTestCase):
    def vorhaben(self, text):
        write(os.path.join(self.tmp, "vorhaben.yaml"), text)
        return run(VORSCHLAG, self.tmp)

    def test_beispiel_subunternehmer(self):
        code, out, err = run(VORSCHLAG, BEISPIEL_DOCS)
        self.assertEqual(code, 0, err)
        self.assertEqual(out, "auftraggeber\nintern\n")
        self.assertEqual(err, HINWEIS + "\n")

    def test_direkt(self):
        self.assertEqual(self.vorhaben("konstellation: direkt\n"), (0, "endkunde\nintern\n", ""))

    def test_eigen(self):
        self.assertEqual(self.vorhaben("# Beispiel\nkonstellation: eigen\n"), (0, "intern\n", ""))

    def test_unbekannter_wert(self):
        code, out, err = self.vorhaben("konstellation: generalunternehmer\n")
        self.assertEqual((code, out), (2, ""))
        self.assertIn("unbekannte konstellation", err)

    def test_liste_statt_wert(self):
        self.assertEqual(self.vorhaben("konstellation: [direkt, eigen]\n")[:2], (2, ""))

    def test_feld_fehlt(self):
        self.assertEqual(self.vorhaben("titel: Beispiel\n")[:2], (2, ""))

    def test_formatfehler(self):
        self.assertEqual(self.vorhaben('konstellation: "direkt"\n')[:2], (2, ""))

    def test_datei_fehlt(self):
        code, out, err = run(VORSCHLAG, self.tmp)
        self.assertEqual((code, out), (2, ""))
        self.assertIn("vorhaben.yaml fehlt", err)


# --- Skilltext -----------------------------------------------------------------------------------

class SkillTextTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        with open(SKILL, encoding="utf-8") as fh:
            cls.text = fh.read()
        cls.folded = cls.text.casefold()

    def test_kopf(self):
        kopf = self.text.split("\n---\n", 1)[0]
        self.assertTrue(kopf.startswith("---\n"))
        self.assertIn("\nname: create\n", kopf + "\n")
        self.assertRegex(kopf, r"\ndescription: \S")

    def test_nennt_die_skripte(self):
        for aufruf in ("scripts/anlegen.py", "scripts/gates.py alle", "scripts/vorschlag.py"):
            self.assertIn(aufruf, self.text)

    def test_keine_verlaufsspur(self):
        for phrase in gates.load_spuren(gates.DEFAULT_SPUREN):
            self.assertNotIn(phrase, self.folded)

    def test_kein_interner_begriff(self):
        for term in gates.load_spuren(BEGRIFFE):
            self.assertNotIn(term, self.folded)

    def test_keine_markierungen(self):
        # Nur Abschnitt 7 (Modus Bestand) nennt die Markierungen (0012), als Herkunft einer
        # Aussage; außerhalb davon wiederholt der Skilltext keine Regel des Gates zahl (0011).
        ohne_bestand = self.text.replace(abschnitt(self.text, MODUS_BESTAND), "").casefold()
        for marke in ("[gemessen]", "[annahme]", "[offen]"):
            self.assertNotIn(marke, ohne_bestand)
            self.assertIn(marke, self.folded)

    # Auswahlfragen und Zwischenstand je Baustein (0011).

    def test_passt_so_als_einziges_ja(self):
        schritte = " ".join(abschnitt(self.text, "3. Baustein für Baustein").split())
        self.assertIn("Hole die Bestätigung als Auswahl ein: „Passt so“ oder „Ändern“.", schritte)
        self.assertIn("Nur „Passt so“ gilt als ausdrückliches Ja", schritte)
        self.assertIn("Ohne dieses Ja wird nichts geschrieben", schritte)
        # Kein zweites Ja: die Wendung steht genau einmal im ganzen Text.
        self.assertEqual(" ".join(self.text.split()).count("ausdrückliches Ja"), 1)

    def test_auswahl_bei_gate_befund(self):
        schritte = abschnitt(self.text, "3. Baustein für Baustein")
        exit1 = " ".join(schritte.split("**Exit 1:**", 1)[1].split("**Exit 2:**", 1)[0].split())
        self.assertIn("„Korrektur übernehmen“ oder „anders formulieren“", exit1)

    def test_auswahl_naechster_block(self):
        block = " ".join(abschnitt(self.text, "5. Zwischenstand je Block").split())
        self.assertIn("„nächster Block“ oder „später weiter“", block)

    def test_leitfragen_bleiben_freitext(self):
        regel = " ".join(abschnitt(self.text, "Auswahlfragen").split())
        self.assertIn("Die Leitfragen gehören nicht dazu. Sie bleiben offene Fragen mit Freitext "
                      "und bekommen nie vorgegebene Antworten.", regel)

    def test_zwischenstand_je_baustein_nach_dem_gate(self):
        kopfzeile = "| Baustein | Stand | Gate | Annahmen | Lücken |"
        schritte = abschnitt(self.text, "3. Baustein für Baustein")
        gate = schritte.index("scripts/gates.py alle documents/bausteine/<baustein>.md")
        zeile = schritte.index(kopfzeile)
        self.assertLess(gate, zeile)
        self.assertIn("Nach dem Gate-Aufruf zeigst du den Zwischenstand dieses Bausteins",
                      " ".join(schritte[gate:zeile].split()))
        self.assertIn("Danach nennst du den nächsten Baustein", schritte[zeile:])
        # Die Block-Tabelle in Abschnitt 5 bleibt, mit denselben Spalten.
        self.assertIn(kopfzeile, abschnitt(self.text, "5. Zwischenstand je Block"))

    # Modus „bestehendes System“ (0012).

    def test_auswahl_neues_vorhaben_oder_bestehendes_system_vor_block_k(self):
        anlegen = " ".join(abschnitt(self.text, "1. Vorhaben anlegen").split())
        self.assertIn("Danach, vor Block K, fragst du als Auswahl: „neues Vorhaben“, "
                      "„bestehendes System“ oder „aus Eingangsdokumenten vorbefüllen“.", anlegen)
        self.assertIn("**„neues Vorhaben“:** Weiter mit Abschnitt 2; alles läuft wie unten "
                      "beschrieben.", anlegen)
        self.assertIn("**„bestehendes System“:**", anlegen)
        self.assertIn("Lies den Bestand, wie Abschnitt 7 es festlegt, dann weiter mit Abschnitt 2.",
                      anlegen)
        self.assertLess(self.text.index("„bestehendes System“"), self.text.index("\n## 2. Block K"))

    # Modus „aus Eingangsdokumenten vorbefüllen“ (0012).

    def vorbefuellen(self):
        return " ".join(abschnitt(self.text, MODUS_VORBEFUELLEN).split())

    def test_auswahl_vorbefuellen_fuehrt_zu_abschnitt_8(self):
        anlegen = " ".join(abschnitt(self.text, "1. Vorhaben anlegen").split())
        self.assertIn("**„aus Eingangsdokumenten vorbefüllen“:**", anlegen)
        self.assertIn("wie Abschnitt 8 es festlegt, dann weiter mit Abschnitt 2.", anlegen)
        self.assertLess(self.text.index("„aus Eingangsdokumenten vorbefüllen“"),
                        self.text.index("\n## 2. Block K"))
        # Ein dritter fester Wert, keine Leitfrage: die Konvention der Auswahlfragen bleibt.
        self.assertIn("„aus Eingangsdokumenten vorbefüllen“ gewählt wurde", self.vorbefuellen())

    def test_vorbefuellen_fragt_nach_den_eingangsdokumenten(self):
        teil = self.vorbefuellen()
        self.assertIn("Frag offen, welche Dateien oder welchen Ordner (etwa `eingang/`) du lesen "
                      "sollst", teil)
        self.assertIn("Du liest nur, was er nennt", teil)
        # Nur Anleitung, keine behauptete Sperre (Personendaten, technische Durchsetzung OoS).
        self.assertIn("dass das eine Absprache ist und keine Sperre: Kein Skript prüft, welche "
                      "Dateien du liest.", teil)

    def test_vorbefuellen_je_baustein_eine_vorschlagsdatei_mit_quelle(self):
        teil = self.vorbefuellen()
        self.assertIn("eine Datei `documents/vorschlaege/<baustein>.md` an, benannt wie der "
                      "Baustein, auch wenn die Unterlagen zu ihm nichts sagen.", teil)
        self.assertIn("hinter jeder Aussage ihre Quelle als Kommentar `<!-- quelle: <pfad> -->`",
                      teil)
        self.assertIn("Bis zum ersten „Passt so“ bleibt `documents/bausteine/` unberührt.", teil)

    def test_vorbefuellen_gate_zahl_je_vorschlagsdatei(self):
        teil = abschnitt(self.text, MODUS_VORBEFUELLEN)
        self.assertIn("python3 <plugin>/scripts/gates.py zahl documents/vorschlaege/<baustein>.md",
                      teil)
        flach = " ".join(teil.split())
        self.assertIn("und rufe erneut auf — so lange, bis Exit 0 kommt.", flach)
        self.assertLess(teil.index("scripts/gates.py zahl"), teil.index("**Durchgehen wie in"))

    def test_vorbefuellen_vorschlag_im_chat_und_frage_als_text(self):
        teil = self.vorbefuellen()
        self.assertIn("Zeig den Vorschlag aus seiner Datei vollständig im Chat", teil)
        self.assertIn("Der Mensch liest die Vorschlagsdateien nicht", teil)
        self.assertIn("Stell nur die Leitfragen, die der Vorschlag offen lässt", teil)
        self.assertIn("Die Bestätigung „Passt so“ oder „Ändern“ fragst du in derselben Nachricht "
                      "als Text mit den festen Antworten.", teil)
        self.assertIn("Das Auswahl-Werkzeug nimmst du in dieser Antwort nicht", teil)

    def test_vorbefuellen_schreibt_erst_nach_passt_so_und_ruft_gates_alle(self):
        teil = self.vorbefuellen()
        self.assertIn("Erst nach „Passt so“ schreibst du den Baustein und rufst die Gates auf",
                      teil)
        self.assertIn("(`gates.py alle documents/bausteine/<baustein>.md`)", teil)
        self.assertIn("Danach löschst du die Vorschlagsdatei dieses Bausteins.", teil)
        schritte = " ".join(abschnitt(self.text, "3. Baustein für Baustein").split())
        self.assertIn("Im Modus Vorbefüllen zeigst du vorher den abgelegten Vorschlag", schritte)

    def test_vorbefuellen_werte_und_einordnung_nur_kandidaten(self):
        teil = self.vorbefuellen()
        for kennung in ("24-wertekette", "26-werte-im-system", "27-prompt-spezifikation",
                        "29-einordnung-ai-act", "30-einordnung-kurz"):
            self.assertIn(f"`{kennung}`", teil)
        self.assertIn("legst du keinen Text an, nur eine Liste der Kandidaten", teil)
        self.assertIn("Die Werte fragst du einzeln wie in Abschnitt 4, und 29 und 30 füllt nur "
                      "`/specwright:classify`", teil)

    def test_entscheidung_0012_als_grundlage_fuer_eingangsdokumente(self):
        kopf = " ".join(self.text.split("\n## ", 1)[0].split())
        self.assertIn("`documents/decisions/0012-bestand-und-eingangsdokumente.md` im Plugin",
                      kopf)
        self.assertTrue(os.path.isfile(os.path.join(
            ROOT, "documents", "decisions", "0012-bestand-und-eingangsdokumente.md")))

    # Modus Schätzung, `--estimate` (0019).

    def schaetzung(self):
        return abschnitt(self.text + "\n", MODUS_SCHAETZUNG)

    def test_schaetzung_eigener_abschnitt_und_ausloeser_in_der_description(self):
        kopf = self.text.split("\n---\n", 1)[0]
        description = next(z for z in kopf.split("\n") if z.startswith("description: "))
        for wort in ("Aufwandsschätzung", "estimate", "Schätzung", "--estimate"):
            self.assertIn(wort, description)
        self.assertIn("\n## 9. Modus Schätzung\n", self.text)
        flach = " ".join(self.schaetzung().split())
        self.assertIn("Gilt, wenn der Skill mit `--estimate` aufgerufen wurde", flach)
        anlegen = " ".join(abschnitt(self.text, "1. Vorhaben anlegen").split())
        self.assertIn("Wurde der Skill mit `--estimate` aufgerufen oder will der Mensch eine "
                      "Aufwandsschätzung, stellst du diese Auswahl nicht: Es gilt der Modus "
                      "Schätzung, wie Abschnitt 9 es festlegt.", anlegen)

    def test_schaetzung_einheit_vor_der_ersten_zahl(self):
        teil = self.schaetzung()
        flach = " ".join(teil.split())
        for frage in ("in wessen Zeit geschätzt wird, als Auswahl: „eigene Zeit mit KI-Setup“ oder "
                      "„konventioneller Aufwand“", "das Raster in Personentagen",
                      "die Pauschale für Projektbegleitung in Prozent", "die Kalibrierung"):
            self.assertIn(frage, flach)
        # Der Block steht im Listenpunkt um drei Leerzeichen eingerückt, die Felder je zwei weiter.
        self.assertIn("   schaetzung:\n     zeit: eigen-mit-ki\n     raster: 0,25\n"
                      "     pauschale: 10 %\n     kalibrierung: [<projekt>, <projekt>]\n", teil)
        self.assertIn("Die Antworten kommen als Block in `documents/vorhaben.yaml`", flach)
        # Die Einheit kommt vor den Vorschlägen und vor jedem Aufruf von schaetzung.py.
        einheit = teil.index("**Die Einheit, bevor eine Zahl fällt.**")
        self.assertLess(einheit, teil.index("**Nur die Schätz-Bausteine**"))
        self.assertLess(einheit, teil.index("scripts/schaetzung.py"))

    def test_schaetzung_nur_die_schaetz_bausteine(self):
        flach = " ".join(self.schaetzung().split())
        self.assertIn("`01-zweck`, `03-ziele-nichtziele`, `04-anforderungen`, `05-ablauf`, "
                      "`10-annahmen`, `11-beteiligte`, `12-loesungsueberblick`, `17-komponenten`, "
                      "Baustein 21 (Aufwand) und `22-offene-punkte`", flach)
        self.assertIn("Die übrigen bleiben, wie sie sind", flach)
        self.assertIn("nennst du die übrigen Bausteine ausdrücklich als in diesem Modus nicht "
                      "bearbeitet", flach)
        self.assertIn("mit der Zusammenstellung `schaetzung`", flach)

    def test_schaetzung_summen_aus_dem_skript(self):
        teil = self.schaetzung()
        for aufruf in ("--summen documents/vorschlaege/21-*.md", "documents/vorschlaege/21-*.md",
                       "documents/bausteine/21-*.md"):
            self.assertIn(f"python3 <plugin>/scripts/schaetzung.py {aufruf}", teil)
        flach = " ".join(teil.split())
        self.assertIn("**Summen kommen aus dem Skript, nie von dir.**", flach)
        self.assertIn("Du rechnest keine Summe, keine Spanne und keine Pauschale selbst", flach)
        for code in ("**Exit 0:**", "**Exit 1:**", "**Exit 2:**"):
            self.assertIn(code, flach)

    # Wörter einer Rechenvorschrift — Hard Gate: Raster, Summen und Pauschale stehen in
    # scripts/schaetzung.py (0019), nicht im Skilltext.
    RECHENWOERTER = ("vielfache", "gerundet", "runden", "hälfte", "addier", "multiplizier",
                     "% von", "% der", "untere grenze", "obere grenze", "≤")

    def rechenregeln(self, text):
        return [w for w in self.RECHENWOERTER if w in text.casefold()]

    def test_schaetzung_keine_rechenregel_im_skilltext(self):
        self.assertEqual(self.rechenregeln(self.text), [])
        # Die Regel greift: ein Satz mit Rechenvorschrift würde gefunden.
        self.assertEqual(self.rechenregeln("Die Pauschale ist 10 % der Zwischensumme, gerundet."),
                         ["gerundet", "% der"])

    def test_schaetzung_fallback_und_bias_auf_dem_vorschlag_17(self):
        teil = self.schaetzung()
        for gate in ("fallback", "bias"):
            self.assertIn(f"python3 <plugin>/scripts/gates.py {gate} "
                          "documents/vorschlaege/17-komponenten.md", teil)
        flach = " ".join(teil.split())
        self.assertIn("die feste Tabelle der Vorlage mit den Spalten `Fallback` und `Bias-Prüfung`, "
                      "schon im Vorschlag ausgefüllt", flach)

    def test_schaetzung_skizze_und_positionstabelle(self):
        teil = self.schaetzung()
        self.assertIn("| Pos. | Inhalt | Annahme | Ansatz PT | Spanne PT |\n", teil)
        flach = " ".join(teil.split())
        self.assertIn("je Teil der Lösung eine Überschrift, darunter die Schrittfolge und die "
                      "technische Umsetzung dieses Teils", flach)

    def test_entscheidung_0019_als_grundlage(self):
        kopf = " ".join(self.text.split("\n## ", 1)[0].split())
        self.assertIn("`documents/decisions/0019-schaetzmodus.md` im Plugin", kopf)
        self.assertTrue(os.path.isfile(os.path.join(ROOT, "documents", "decisions",
                                                    "0019-schaetzmodus.md")))

    def test_bestand_py_als_einzige_lesequelle(self):
        bestand = " ".join(abschnitt(self.text, MODUS_BESTAND).split())
        self.assertIn("python3 <plugin>/scripts/bestand.py .", abschnitt(self.text, MODUS_BESTAND))
        self.assertIn("`bestand.py` ist deine einzige Lesequelle für den Bestand: Du öffnest nur "
                      "Dateien aus dieser Liste", bestand)
        self.assertIn("Jede andere Datei bleibt zu", bestand)
        self.assertIn("Bittet der Mensch, eine ausgelassene Datei doch zu lesen, liest du sie "
                      "trotzdem nicht", bestand)
        self.assertIn("**Exit 2:** Anhalten und die Meldung zeigen.", bestand)

    def test_drei_markierungen_und_belegformat(self):
        bestand = " ".join(abschnitt(self.text, MODUS_BESTAND).split())
        self.assertIn("`[gemessen]` — die Aussage steht in einer Datei aus der Liste. Unmittelbar "
                      "dahinter folgt der Beleg als Kommentar `<!-- beleg: <pfad>:<zeile> -->`",
                      bestand)
        self.assertIn("`[Annahme]` — du erschließt die Aussage nur", bestand)
        self.assertIn("`[offen]` — du hast im Bestand nichts dazu gefunden.", bestand)
        self.assertEqual(self.text.count("<!-- beleg:"), 1)

    def test_passt_so_als_einziges_ja_auch_im_modus_bestand(self):
        bestand = " ".join(abschnitt(self.text, MODUS_BESTAND).split())
        self.assertIn("Den Vorschlag holst du als Auswahl „Passt so“ oder „Ändern“ ein. Nur "
                      "„Passt so“ ist ein Ja; erst danach schreibst du den Baustein, dann folgt der "
                      "Gate-Aufruf.", bestand)
        schritte = " ".join(abschnitt(self.text, "3. Baustein für Baustein").split())
        self.assertIn("Im Modus Bestand zeigst du vorher den Vorschlag aus dem Bestand (Abschnitt 7) "
                      "und stellst danach nur die Leitfragen, die er offen lässt.", schritte)

    def test_belege_py_vor_jeder_bestaetigung(self):
        teil = abschnitt(self.text, MODUS_BESTAND)
        bestand = " ".join(teil.split())
        self.assertIn("python3 <plugin>/scripts/belege.py . - <<'VORSCHLAG'", teil)
        self.assertIn("Bevor du einen Vorschlag zur Bestätigung stellst — auch nach jedem „Ändern“ —, "
                      "gibst du ihn so, wie er in den Baustein käme", bestand)
        self.assertIn("Zeig diese Zeilen dem Menschen zusammen mit dem Vorschlag", bestand)
        self.assertIn("Korrigiere zuerst den Beleg", bestand)
        self.assertIn("Vorher stellst du keine Bestätigungsfrage.", bestand)
        self.assertIn("Erst wenn `belege.py` mit Exit 0 durchgelaufen ist, fragst du.", bestand)
        self.assertLess(teil.index("scripts/belege.py"), teil.index("Den Vorschlag holst du als"))
        self.assertNotIn("sieh in der Datei nach", bestand)

    def test_keine_werte_die_wie_schluessel_aussehen(self):
        bestand = " ".join(abschnitt(self.text, MODUS_BESTAND).split())
        self.assertIn("Übernimm deshalb aus einer Konfiguration keinen Wert in einen Vorschlag oder "
                      "Baustein, der wie ein Schlüssel, ein Token oder ein Passwort aussieht", bestand)

    # Termine und Zulieferungen (0007).

    def termin_punkt(self):
        teil = abschnitt(self.text, "4. Was im Gespräch gilt")
        punkt = teil.split("\n- **Termine und Zulieferungen", 1)[1].split("\n- **", 1)[0]
        return " ".join(punkt.split())

    def test_termine_quelle_mit_den_vier_quellen(self):
        punkt = self.termin_punkt()
        self.assertIn("Zu jedem genannten Datum fragst du, woher es kommt — aus einem Vertrag, einem "
                      "Gesetz, einem Ereignis oder nur aus einem Wunsch. Danach, was folgt, wenn es "
                      "nicht hält.", punkt)

    def test_termine_was_ist_fix(self):
        self.assertIn("Frag ausdrücklich, was davon feststeht — der Termin, der Umfang oder der "
                      "Aufwand — und was nachgibt", self.termin_punkt())

    def test_termine_von_wem_und_bis_wann(self):
        self.assertIn("Je Zulieferung fragst du, von wem genau sie kommt und bis wann, und was folgt, "
                      "wenn sie fehlt.", self.termin_punkt())

    def test_termine_fristen_von_aussen_mit_modellfassung(self):
        punkt = self.termin_punkt()
        self.assertIn("Frag nach Fristen, die unabhängig vom Vorhaben ablaufen", punkt)
        self.assertIn("Bei einem KI-Vorhaben fragst du immer, bis wann die gewählte Modellfassung "
                      "angeboten wird", punkt)
        # Ausdrücklich auch die Fassung des Fallbacks.
        self.assertIn("Frag das getrennt für das Hauptmodell und für das Fallback-Modell", punkt)

    def test_termine_im_herbst_ist_kein_datum(self):
        punkt = self.termin_punkt()
        self.assertIn("Ein „bald“ oder „im Herbst“ ist kein Datum. Frag nach dem Tag.", punkt)
        self.assertIn("Ob ein Eintrag reicht, meldet das Gate, nicht du.", punkt)

    def test_termine_fristen_im_bestand(self):
        bestand = " ".join(abschnitt(self.text, MODUS_BESTAND).split())
        self.assertIn("suchst du in den Dateien der Liste nach Fristen: eine Modellfassung mit Datum, "
                      "ein Lizenz- oder Vertragsende, ein Ablaufdatum in einem Cron-Eintrag", bestand)

    def test_keine_leitfrage_wortlich(self):
        # Keine Leitfrage wörtlich, ausdrücklich auch nicht U10 und U11 — dieselbe Regel wie für
        # `review` (tests/test_review.py).
        with open(KONZEPT, encoding="utf-8") as fh:
            katalog_fragen = katalog(fh.read())
        self.assertTrue({"U10", "U11"} <= {frage_id for frage_id, _, _ in katalog_fragen})
        self.assertEqual(abgeschrieben(self.text, katalog_fragen), [])
        # Die Regel greift: ein Satz aus U10 im Skilltext wird gefunden.
        u10 = next(frage for frage_id, _, frage in katalog_fragen if frage_id == "U10")
        self.assertEqual([i for i, _ in abgeschrieben(self.text + "\n" + u10, katalog_fragen)],
                         ["U10"] * 4)

    # Werte (0008).

    def werte_punkt(self):
        teil = abschnitt(self.text, "4. Was im Gespräch gilt")
        punkt = teil.split("\n- **Werte (G9 bis G12)**", 1)[1].split("\n- **", 1)[0]
        return " ".join(punkt.split())

    def test_werteprobe_drei_blickwinkel_einzeln(self):
        punkt = self.werte_punkt()
        self.assertIn("Stell die drei Blickwinkel einzeln, jeden als eigene Frage, und warte jeweils "
                      "die Antwort ab.", punkt)
        erstens, zweitens, drittens = (punkt.index(w) for w in ("Erstens die Folgen für alle "
                                                                "Beteiligten", "Zweitens die Pflichten",
                                                                "Drittens die Haltung"))
        self.assertLess(erstens, zweitens)
        self.assertLess(zweitens, drittens)
        self.assertIn("auch für Menschen, die vom System nie erfahren", punkt)
        self.assertIn("ob daraus ein Wert folgt, der in der Wertekette noch nicht steht", punkt)

    def test_g11_nachfrage_bei_schaden_nur_im_prompt(self):
        punkt = self.werte_punkt()
        self.assertIn("Soll eine Anforderung mit Schaden allein durch den Prompt gehalten werden, "
                      "fragst du nach: warum nicht im Code oder in einem Gate, und was dafür fehlt.",
                      punkt)
        # Die Regel hält das Gate; der Skilltext entscheidet nicht selbst.
        self.assertIn("Die Regel selbst hält das Gate.", punkt)
        self.assertIn("Ob ein Eintrag reicht, meldet das Gate, nicht du.", punkt)

    def test_keine_wertefrage_wortlich(self):
        with open(KONZEPT, encoding="utf-8") as fh:
            katalog_fragen = katalog(fh.read())
        self.assertTrue({"G9", "G10", "G11", "G12"} <= {frage_id for frage_id, _, _ in katalog_fragen})
        self.assertEqual(abgeschrieben(self.text, katalog_fragen), [])
        # Die Regel greift: ein Satz aus G11 im Skilltext wird gefunden.
        g11 = next(frage for frage_id, _, frage in katalog_fragen if frage_id == "G11")
        self.assertIn("G11", [i for i, _ in abgeschrieben(self.text + "\n" + g11, katalog_fragen)])

    def test_entscheidung_0008_als_grundlage(self):
        kopf = " ".join(self.text.split("\n## ", 1)[0].split())
        self.assertIn("`documents/decisions/0008-werte-im-system.md` im Plugin", kopf)

    def test_entscheidung_0007_als_grundlage(self):
        kopf = " ".join(self.text.split("\n## ", 1)[0].split())
        self.assertIn("`documents/decisions/0007-termine.md` im Plugin", kopf)

    def test_entscheidung_0012_als_grundlage(self):
        kopf = " ".join(self.text.split("\n## ", 1)[0].split())
        self.assertIn("`documents/decisions/0012-bestand-und-eingangsdokumente.md` im Plugin", kopf)


# --- Beispielvorhaben ----------------------------------------------------------------------------

def kopf(path):
    with open(path, encoding="utf-8") as fh:
        lines = fh.read().split("\n")
    end = gates.yaml_header_end(lines)
    return dict(line.split(": ", 1) for line in lines[1:end])


class BeispielTest(TempTestCase):
    def test_30_bausteine_ausgefuellt(self):
        namen = sorted(os.listdir(BEISPIEL_BAUSTEINE))
        self.assertEqual(namen, sorted(os.listdir(os.path.join(VORLAGE, "bausteine"))))
        self.assertEqual(len(namen), 30)
        for name in namen:
            k = kopf(os.path.join(BEISPIEL_BAUSTEINE, name))
            self.assertRegex(k["stand"], r"^\d{4}-\d{2}-\d{2}$", name)
            vorlage = kopf(os.path.join(VORLAGE, "bausteine", name))
            for feld in ("baustein", "sichten", "leitfragen"):
                self.assertEqual(k[feld], vorlage[feld], f"{name}: {feld}")
            with open(os.path.join(BEISPIEL_BAUSTEINE, name), encoding="utf-8") as fh:
                body = gates.visible_lines(fh.read(), True)
            # Ausgefüllt: außer Kopf, Kommentaren und Überschriften steht Text darin.
            self.assertTrue(any(line.strip() and not line.startswith("#") for line in body), name)

    def test_gates_alle_sauber(self):
        code, out, err = run(GATES, "alle", BEISPIEL_BAUSTEINE)
        self.assertEqual((code, out, err), (0, "", ""))

    def test_bias_pruefung_im_beispiel_echt_keine_ausnahme(self):
        # Je Modellzeile in 14 und 17 eine ausgefüllte Bias-Prüfung, keine „nicht relevant“-Ausnahme.
        zellen = []
        for name in ("14-betrieb-uebergabe", "17-komponenten"):
            with open(os.path.join(BEISPIEL_BAUSTEINE, name + ".md"), encoding="utf-8") as fh:
                lines = gates.visible_lines(fh.read(), True)
            for _, header, rows in gates.tables(lines):
                modell, bias = gates.column(header, "Modell"), gates.column(header, "Bias-Prüfung")
                self.assertIsNotNone(bias, name)
                zellen += [gates.cell_at(c, bias) for _, c in rows
                           if not gates.is_empty(gates.cell_at(c, modell))]
        self.assertEqual(len(zellen), 2, zellen)
        for zelle in zellen:
            self.assertFalse(gates.is_empty(zelle), zelle)
            self.assertNotRegex(zelle.casefold(), r"^nicht\s+relevant")

    def test_termine_und_zulieferungen_im_beispiel(self):
        # Baustein 09 hat beide Tabellen (0007), jede Zeile ausgefüllt, und Fristen von außen: die
        # Fassungen von Hauptmodell (Typ A) und Fallback (Typ B). Ein „bis wann“ nennt einen Termin
        # der Tabelle statt eines Datums.
        with open(os.path.join(BEISPIEL_BAUSTEINE, "09-zulieferungen.md"), encoding="utf-8") as fh:
            lines = gates.visible_lines(fh.read(), True)
        gefunden = {}
        for _, header, rows in gates.tables(lines):
            gefunden[tuple(header)] = rows
        termine = gefunden[("termin", "datum", "quelle", "folge bei überschreitung")]
        zulieferungen = gefunden[("zulieferung", "von wem", "bis wann", "folge, wenn sie fehlt")]
        for rows in (termine, zulieferungen):
            self.assertGreaterEqual(len(rows), 3)
            for _, cells in rows:
                self.assertEqual(len(cells), 4, cells)
                self.assertTrue(all(cell.strip() for cell in cells), cells)
        aussen = [c for _, c in termine if "Fassung" in c[0] and "Sprachmodell" in c[0]]
        self.assertEqual([("Typ A" in c[0], "Typ B" in c[0]) for c in aussen],
                         [(True, False), (False, True)], termine)
        for c in aussen:
            self.assertFalse(gates.is_empty(c[1]), c)
        namen = [c[0] for _, c in termine]
        relativ = [c for _, c in zulieferungen if any(name in c[2] for name in namen)]
        self.assertEqual(len(relativ), 1, zulieferungen)

    def test_werte_im_beispiel(self):
        # Drei erfundene Werte mit Rang in 24, je in 26 und 27 wieder; in 26 mindestens eine EVR mit
        # Schaden ja, gehalten durch code oder gate, und eine nur durch prompt mit Schaden nein (0008).
        def zeilen(name, *spalten):
            with open(os.path.join(BEISPIEL_BAUSTEINE, name + ".md"), encoding="utf-8") as fh:
                lines = gates.visible_lines(fh.read(), True)
            for _, header, rows in gates.tables(lines):
                cols = [gates.column(header, s) for s in spalten]
                if None not in cols:
                    return [[gates.cell_at(c, i) for i in cols] for _, c in rows]
            self.fail(f"{name}: keine Tabelle mit {spalten}")

        werte = zeilen("24-wertekette", "Wert", "Rang")
        self.assertEqual(len(werte), 3, werte)
        self.assertEqual(sorted(int(rang) for _, rang in werte), [1, 2, 3])
        namen = {wert for wert, _ in werte}
        evr = zeilen("26-werte-im-system", "Wert", "gehalten durch", "Schaden")
        self.assertEqual({wert for wert, _, _ in evr}, namen)
        halter = [({h.strip() for h in held.split(",")}, schaden) for _, held, schaden in evr]
        self.assertTrue(any(schaden == "ja" and h & {"code", "gate"} for h, schaden in halter), evr)
        self.assertIn(({"prompt"}, "nein"), halter)
        self.assertEqual({wert for wert, _, _ in zeilen("27-prompt-spezifikation", "Wert", "Haltung",
                                                        "Prüffrage")}, namen)
        for name in ("24-wertekette", "26-werte-im-system", "27-prompt-spezifikation"):
            with open(os.path.join(BEISPIEL_BAUSTEINE, name + ".md"), encoding="utf-8") as fh:
                self.assertIn("Beispielvorhabens, erfunden", fh.read(), name)

    def test_glossar_vorhaben_zusammenstellungen(self):
        self.assertTrue(os.path.isfile(os.path.join(BEISPIEL_DOCS, "glossar.md")))
        self.assertEqual(sorted(os.listdir(os.path.join(BEISPIEL_DOCS, "zusammenstellungen"))),
                         ["auftraggeber.yaml", "einseiter.yaml", "endkunde.yaml", "intern.yaml",
                          "vollstaendig.yaml"])
        with open(os.path.join(BEISPIEL_DOCS, "vorhaben.yaml"), encoding="utf-8") as fh:
            self.assertIn("\nkonstellation: subunternehmer\n", "\n" + fh.read())

    def test_zusammenstellen_auftraggeber_und_intern(self):
        for sicht in ("auftraggeber", "intern"):
            yaml = os.path.join(BEISPIEL_DOCS, "zusammenstellungen", f"{sicht}.yaml")
            code, out, err = run(ZUSAMMENSTELLEN, yaml, "--ausgabe", self.tmp, "--datum", DATUM,
                                 env=OHNE_BROWSER)
            self.assertEqual(code, 0, out + err)
            ziele = [os.path.join(self.tmp, f"{sicht}-{DATUM}{e}") for e in (".md", ".html")]
            self.assertEqual(out.splitlines(), ziele)
            for ziel in ziele:
                self.assertTrue(os.path.isfile(ziel))

    def test_einfuehrung_und_akzeptanz_im_beispiel(self):
        # Baustein 28 (0014): ausgefüllt, als Beispiel gekennzeichnet, derselbe Einseiter wie in der
        # Vorlage.
        with open(os.path.join(BEISPIEL_BAUSTEINE, "28-einfuehrung-akzeptanz.md"),
                  encoding="utf-8") as fh:
            text = fh.read()
        self.assertIn("Beispielvorhabens, erfunden", text)
        code, out, err = run(GATES, "alle", os.path.join(BEISPIEL_BAUSTEINE,
                                                         "28-einfuehrung-akzeptanz.md"))
        self.assertEqual((code, out, err), (0, "", ""))
        for name in ("einseiter.yaml", "auftraggeber.yaml", "intern.yaml"):
            with open(os.path.join(BEISPIEL_DOCS, "zusammenstellungen", name), encoding="utf-8") as a, \
                    open(os.path.join(VORLAGE, "zusammenstellungen", name), encoding="utf-8") as b:
                self.assertEqual(a.read(), b.read(), name)

    def test_einordnung_im_beispiel(self):
        # Bausteine 29 und 30 (0015): ausgefüllt, als Beispiel gekennzeichnet, stimmig mit
        # einordnung.py; vollstaendig wie in der Vorlage, nur mit dem Hinweis „erfunden“ davor.
        pfad29 = os.path.join(BEISPIEL_BAUSTEINE, "29-einordnung-ai-act.md")
        code, out, err = run(os.path.join(SCRIPTS, "einordnung.py"), pfad29)
        self.assertEqual((code, err), (3, ""), out)
        self.assertIn("klasse: fachlich prüfen lassen\n", out)
        for name in ("29-einordnung-ai-act.md", "30-einordnung-kurz.md"):
            with open(os.path.join(BEISPIEL_BAUSTEINE, name), encoding="utf-8") as fh:
                text = fh.read()
            with self.subTest(baustein=name):
                self.assertIn("Beispielvorhabens, erfunden", text)
                self.assertIn("\nVorläufige Klasse: fachlich prüfen lassen\n", text)
        code, out, err = run(GATES, "alle", pfad29,
                             os.path.join(BEISPIEL_BAUSTEINE, "30-einordnung-kurz.md"))
        self.assertEqual((code, out, err), (0, "", ""))
        with open(os.path.join(BEISPIEL_DOCS, "zusammenstellungen", "vollstaendig.yaml"),
                  encoding="utf-8") as a, \
                open(os.path.join(VORLAGE, "zusammenstellungen", "vollstaendig.yaml"),
                     encoding="utf-8") as b:
            erste, rest = a.read().split("\n", 1)
            self.assertIn("erfunden", erste)
            self.assertEqual(rest, b.read())

    def test_als_beispiel_gekennzeichnet(self):
        for rel in ("antworten.md", "documents/glossar.md", "documents/vorhaben.yaml",
                    "documents/bausteine/01-zweck.md", "documents/bausteine/29-einordnung-ai-act.md",
                    "documents/bausteine/30-einordnung-kurz.md",
                    "documents/zusammenstellungen/vollstaendig.yaml"):
            with open(os.path.join(BEISPIEL, rel), encoding="utf-8") as fh:
                self.assertIn("erfunden", fh.read(), rel)

    def test_antworten_decken_alle_leitfragen(self):
        with open(os.path.join(BEISPIEL, "antworten.md"), encoding="utf-8") as fh:
            text = fh.read()
        fragen = ([f"K{i}" for i in range(1, 6)] + [f"W{i}" for i in range(1, 11)]
                  + [f"G{i}" for i in range(1, 13)] + [f"U{i}" for i in range(1, 15)])
        for frage in fragen:
            self.assertIn(f"**{frage}**", text, frage)


if __name__ == "__main__":
    unittest.main()
