"""Selbsttests: Vorschläge unter `documents/vorschlaege/` gehören nicht zum Ergebnis.

Vertrag: documents/decisions/0012-bestand-und-eingangsdokumente.md. Im Modus „aus
Eingangsdokumenten vorbefüllen“ legt `create` je Baustein einen Vorschlag unter
`documents/vorschlaege/<baustein>.md` ab, bevor der Mensch ihn bestätigt hat. Kein Skript darf ihn
wie einen Baustein oder eine Spezifikation behandeln:

- `bestand.py` zählt den Ordner zu den eigenen Arbeitsdateien (sonst läse der Modus Bestand ihn als
  `spec`) — geändert in `scripts/bestand.py`;
- `zusammenstellen.py` liest nur `<D>/bausteine/<kennung>.md`, eine Kennung mit `/` ist ein
  Aufruffehler — schon so gebaut, hier festgehalten;
- `gates.py alle documents/bausteine` geht nur durch diesen Ordner — schon so gebaut, hier
  festgehalten; `gates.py zahl` auf eine Vorschlagsdatei prüft sie wie jede andere Datei;
- die Hooks prüfen nur Bausteine und sperren nur `ausgabe/` — eine Vorschlagsdatei löst keines aus.

Jeder Ausschluss läuft gegen einen Projektordner mit Vorschlagsdatei und gegen einen sauberen ohne.
Alle Inhalte sind erfunden und als Beispiel gedacht.
"""
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCRIPTS = os.path.join(ROOT, "scripts")
BESTAND = os.path.join(SCRIPTS, "bestand.py")
GATES = os.path.join(SCRIPTS, "gates.py")
ZUSAMMENSTELLEN = os.path.join(SCRIPTS, "zusammenstellen.py")
NACH = os.path.join(SCRIPTS, "hook_nach_schreiben.py")
VOR = os.path.join(SCRIPTS, "hook_vor_schreiben.py")
DATUM = "2026-11-17"
# Ohne Browser im PATH (0017): kein PDF, nie ein echter Druck.
OHNE_BROWSER = dict(os.environ, PATH=os.devnull)

GLOSSAR = (
    "# Glossar (Beispiel, erfunden)\n\n"
    "| Begriff | verbindliche Schreibweise | falsche Schreibweisen | Bedeutung |\n"
    "|---|---|---|---|\n"
    "| Beispielsystem | MusterCRM | Muster-CRM | Beispiel, erfunden |\n"
)
# Ein Satz, der nur im Vorschlag steht, und eine Zahl ohne Markierung darin: Läse ein Skript den
# Vorschlag, stünde der Satz in der Ausgabe bzw. meldete das Gate zahl einen Befund.
VORSCHLAGSTEXT = "Nur im Vorschlag, erfunden: das Beispielsystem hat 40 Nutzer."
VORSCHLAG = (f"{VORSCHLAGSTEXT} <!-- quelle: eingang/briefing-beispiel.md -->\n\n"
             "Offene Leitfragen:\n\n- W2: wer das Beispielsystem betreibt\n")
SAUBER = "Ein sauberer Satz als Beispiel."


def baustein(kennung, rumpf, stand=DATUM):
    return (f"---\nbaustein: {kennung}\nsichten: [intern, auftraggeber, endkunde]\n"
            f"leitfragen: [W1]\nstand: {stand}\n---\n\n# Beispiel, erfunden\n\n{rumpf}\n")


def run(argv, stdin=None, env=None, cwd=None):
    proc = subprocess.run([sys.executable, *argv], input=stdin, capture_output=True, text=True,
                          env=env, cwd=cwd, timeout=60)
    return proc.returncode, proc.stdout, proc.stderr


class ProjektTestCase(unittest.TestCase):
    """Ein Projektordner mit einem bestätigten Baustein; `vorschlag()` legt daneben einen Vorschlag
    ab, wie ihn `create` im Modus Vorbefüllen anlegt."""

    def setUp(self):
        self.tmp = os.path.realpath(tempfile.mkdtemp(prefix="vorbefuellen-test-"))
        self.addCleanup(shutil.rmtree, self.tmp)
        self.docs = os.path.join(self.tmp, "documents")
        self.write("documents/glossar.md", GLOSSAR)
        self.write("documents/bausteine/01-zweck.md", baustein("01-zweck", SAUBER))

    def write(self, rel, text):
        path = os.path.join(self.tmp, rel)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", encoding="utf-8") as fh:
            fh.write(text)
        return path

    def vorschlag(self, kennung="01-zweck"):
        return self.write(f"documents/vorschlaege/{kennung}.md", VORSCHLAG)


# --- bestand.py ----------------------------------------------------------------------------------

class BestandTest(ProjektTestCase):
    def setUp(self):
        super().setUp()
        self.write("documents/PRD.md", "# Beispiel, erfunden: Anforderungen\n")

    def listing(self):
        code, out, err = run([BESTAND, self.tmp])
        self.assertEqual(code, 0, err)
        return [zeile.split("\t", 1) for zeile in out.splitlines()], err.splitlines()

    def test_vorschlag_wird_nicht_als_spezifikation_gelesen(self):
        self.vorschlag()
        self.vorschlag("02-nutzer")
        zeilen, err = self.listing()
        # Ohne den Ausschluss stünden beide Vorschläge als `spec` in der Liste.
        self.assertEqual(zeilen, [["spec", "documents/PRD.md"]])
        self.assertFalse(any("vorschlaege" in pfad for _, pfad in zeilen))
        # Bausteine (1), Glossar (1) und die zwei Vorschläge.
        self.assertEqual(err, ["bestand.py: ausgelassen: eigene Arbeitsdatei: 4"])

    def test_sauberer_projektordner(self):
        zeilen, err = self.listing()
        self.assertEqual(zeilen, [["spec", "documents/PRD.md"]])
        self.assertEqual(err, ["bestand.py: ausgelassen: eigene Arbeitsdatei: 2"])

    def test_gleichnamiger_ordner_tiefer_im_baum_gehoert_zum_system(self):
        self.write("modul/documents/vorschlaege/hilfe.md", "# Beispiel, erfunden: Teil des Systems\n")
        zeilen, _ = self.listing()
        self.assertIn(["code", "modul/documents/vorschlaege/hilfe.md"], zeilen)


# --- zusammenstellen.py --------------------------------------------------------------------------

class ZusammenstellenTest(ProjektTestCase):
    def zusammenstellung(self, name, sicht, kennungen, format_=None):
        zeilen = f"# Beispiel, erfunden\ntitel: Beispielfassung\nsicht: {sicht}\n"
        if format_:
            zeilen += f"format: {format_}\n"
        return self.write(f"documents/zusammenstellungen/{name}.yaml",
                          zeilen + f"bausteine: [{', '.join(kennungen)}]\n")

    def compose(self, yaml):
        ausgabe = os.path.join(self.tmp, "ausgabe-test")
        code, out, err = run([ZUSAMMENSTELLEN, yaml, "--ausgabe", ausgabe, "--datum", DATUM],
                             env=OHNE_BROWSER)
        texte = ""
        if os.path.isdir(ausgabe):
            for name in sorted(os.listdir(ausgabe)):
                with open(os.path.join(ausgabe, name), encoding="utf-8") as fh:
                    texte += fh.read()
        return code, out, err, texte

    def assertOhneVorschlag(self, yaml):
        code, out, err, texte = self.compose(yaml)
        self.assertEqual(code, 0, out + err)
        self.assertIn(SAUBER, texte)
        self.assertNotIn("Nur im Vorschlag", texte)
        self.assertNotIn("vorschlaege", out + err)

    def test_kundensicht_mit_vorschlag_enthaelt_keinen_vorschlagstext(self):
        # endkunde blockiert bei jedem Gate-Befund: Die Zahl im Vorschlag hielte die Ausgabe an,
        # wenn er gelesen würde.
        self.vorschlag()
        self.assertOhneVorschlag(self.zusammenstellung("endkunde", "endkunde", ["01-zweck"]))

    def test_vollstaendig_mit_vorschlag_nimmt_nur_bausteine(self):
        # format: vollstaendig nimmt jeden bearbeiteten Baustein — auch der Vorschlag eines
        # Bausteins, den es dort nicht gibt, kommt nicht hinein.
        self.vorschlag()
        self.vorschlag("02-nutzer")
        self.assertOhneVorschlag(self.zusammenstellung("vollstaendig", "intern", [], "vollstaendig"))

    def test_kennung_als_pfad_in_den_vorschlagsordner_ist_ein_aufruffehler(self):
        self.vorschlag()
        yaml = self.zusammenstellung("endkunde", "endkunde", ["../vorschlaege/01-zweck"])
        code, out, err, texte = self.compose(yaml)
        self.assertEqual((code, out, texte), (2, "", ""), err)
        self.assertIn("unzulässige Kennung (Pfad statt Name)", err)

    def test_sauberer_projektordner(self):
        self.assertOhneVorschlag(self.zusammenstellung("endkunde", "endkunde", ["01-zweck"]))


# --- gates.py ------------------------------------------------------------------------------------

class GatesTest(ProjektTestCase):
    def gates(self, *args):
        return run([GATES, *args], cwd=self.tmp)

    def test_alle_bausteine_sieht_den_vorschlag_nicht(self):
        self.vorschlag()
        code, out, err = self.gates("alle", "documents/bausteine")
        self.assertEqual((code, out), (0, ""), err)
        self.assertNotIn("vorschlaege", err)

    def test_alle_bausteine_meldet_weiter_einen_verstoss_im_baustein(self):
        self.vorschlag()
        self.write("documents/bausteine/02-nutzer.md", baustein("02-nutzer", "Es dauert 12 Tage."))
        code, out, err = self.gates("alle", "documents/bausteine")
        self.assertEqual(code, 1, err)
        self.assertEqual([zeile.split(":", 1)[0] for zeile in out.splitlines()],
                         ["documents/bausteine/02-nutzer.md"])

    def test_sauberer_projektordner(self):
        self.assertEqual(self.gates("alle", "documents/bausteine"), (0, "", ""))

    def test_zahl_prueft_die_vorschlagsdatei(self):
        # Der Skill ruft `gates.py zahl` auf jede Vorschlagsdatei auf (0012): unmarkierte Zahl → 1.
        pfad = os.path.relpath(self.vorschlag(), self.tmp)
        code, out, _ = self.gates("zahl", pfad)
        self.assertEqual(code, 1)
        self.assertEqual(out, f"{pfad}:1: zahl: {VORSCHLAG.splitlines()[0]}\n")

    def test_zahl_laesst_einen_gekennzeichneten_vorschlag_durch(self):
        # Die Quelle steht im Kommentar und zählt nicht; die Zahl trägt ihre Markierung.
        pfad = self.write("documents/vorschlaege/01-zweck.md",
                          VORSCHLAG.replace("40 Nutzer.", "40 Nutzer [Annahme]."))
        self.assertEqual(self.gates("zahl", os.path.relpath(pfad, self.tmp)), (0, "", ""))


# --- Hooks ---------------------------------------------------------------------------------------

class HooksTest(ProjektTestCase):
    def hook(self, skript, ziel, ereignis):
        env = dict(os.environ, CLAUDE_PROJECT_DIR=self.tmp)
        daten = {"cwd": self.tmp, "hook_event_name": ereignis, "tool_name": "Write",
                 "tool_input": {"file_path": ziel, "content": "Beispiel, erfunden"}}
        return run([skript], stdin=json.dumps(daten), env=env, cwd=ROOT)

    def test_vorschlagsdatei_loest_keine_baustein_gates_aus(self):
        # Ein Vorschlag mit unmarkierter Zahl: Der Hook nach dem Schreiben prüft nur Bausteine.
        ziel = self.vorschlag()
        self.assertEqual(self.hook(NACH, ziel, "PostToolUse"), (0, "", ""))

    def test_vorschlagsdatei_wird_nicht_gesperrt(self):
        ziel = os.path.join(self.docs, "vorschlaege", "02-nutzer.md")
        self.assertEqual(self.hook(VOR, ziel, "PreToolUse"), (0, "", ""))

    def test_baustein_daneben_loest_die_gates_weiter_aus(self):
        ziel = self.write("documents/bausteine/02-nutzer.md", baustein("02-nutzer", "Es dauert 12 Tage."))
        code, out, err = self.hook(NACH, ziel, "PostToolUse")
        self.assertEqual((code, out), (2, ""), err)
        self.assertIn("zahl: Es dauert 12 Tage.", err)


if __name__ == "__main__":
    unittest.main()
