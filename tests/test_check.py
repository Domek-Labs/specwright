"""Selbsttests für den Skill `check`: die Überlagerung `tests/beispiel-widersprueche/` mit ihrem
Maßstab `erwartet.md` und der Skilltext `skills/check/SKILL.md`.

Vertrag: documents/decisions/0011-gespraech-und-befehle.md; der
Skill nutzt `gates.py alle` unverändert. Ob die Durchsicht die Widersprüche findet,
zeigt der Probedurchlauf, kein Test hier. Alle Inhalte sind erfunden und als Beispiel gedacht.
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
from skilltext import DOCUMENTS, abschnitt, schreibanweisungen  # noqa: E402

GATES = os.path.join(SCRIPTS, "gates.py")
SKILL = os.path.join(ROOT, "skills", "check", "SKILL.md")
BEGRIFFE = os.path.join(ROOT, "vorlage", "intern-begriffe.txt")
BEISPIEL = os.path.join(ROOT, "tests", "beispiel")
UEBERLAGERUNG = os.path.join(ROOT, "tests", "beispiel-widersprueche")
ERWARTET = os.path.join(UEBERLAGERUNG, "erwartet.md")
BAUSTEINE = os.path.join("documents", "bausteine")

PRUEFPUNKTE = (
    "Aussagen, die sich widersprechen",
    "Festlegungen, die eine spätere Entscheidung überholt hat",
    "Kennzahlen, deren Messweg nicht erhebbar ist",
    "Begründungen, die durch eine Änderung weggefallen sind",
    "Ausnahmen, die einer Regel widersprechen, ohne benannt zu sein",
)
SPALTEN = "| Fund | Fundstellen | Wirkung | Vorschlag |"
_FUNDSTELLE = re.compile(r"`([^`\s]+):(\d+)`")


def ueberlagerungsdateien():
    """Relative Pfade aller Dateien der Überlagerung außer `erwartet.md`."""
    result = []
    for root, _, names in os.walk(UEBERLAGERUNG):
        for name in names:
            rel = os.path.relpath(os.path.join(root, name), UEBERLAGERUNG)
            if rel != "erwartet.md":
                result.append(rel)
    return sorted(result)


def ueberlagern(ziel):
    """Kopie von tests/beispiel/ nach `ziel`, überlagert mit der Überlagerung ohne erwartet.md."""
    shutil.copytree(BEISPIEL, ziel)
    for rel in ueberlagerungsdateien():
        shutil.copyfile(os.path.join(UEBERLAGERUNG, rel), os.path.join(ziel, rel))


def lesen(path):
    with open(path, encoding="utf-8") as fh:
        return fh.read()


def widersprueche(text):
    """[(überschrift, [(datei, zeile)], worin)] je Abschnitt `## ` aus erwartet.md."""
    result = []
    for teil in text.split("\n## ")[1:]:
        kopf, _, rumpf = teil.partition("\n")
        stellen = [(datei, int(zeile)) for zeile_text in rumpf.splitlines()
                   if zeile_text.startswith("- Fundstellen:")
                   for datei, zeile in _FUNDSTELLE.findall(zeile_text)]
        worin = " ".join(rumpf.split("- Worin:", 1)[1].split()) if "- Worin:" in rumpf else ""
        result.append((kopf.strip(), stellen, worin))
    return result


# --- Überlagerung --------------------------------------------------------------------------------

class UeberlagerungTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp(prefix="check-test-")
        self.addCleanup(shutil.rmtree, self.tmp)
        self.project = os.path.join(self.tmp, "vorhaben")
        ueberlagern(self.project)

    def test_gates_alle_ohne_befund(self):
        # Aufruf wie im Skill: im Projektordner, Argument documents/bausteine. Die Widersprüche
        # dürfen kein Gate auslösen — sonst käme der Fund von den Gates statt aus der Durchsicht.
        proc = subprocess.run([sys.executable, GATES, "alle", BAUSTEINE], cwd=self.project,
                              capture_output=True, text=True)
        self.assertEqual((proc.returncode, proc.stdout, proc.stderr), (0, "", ""))

    def test_jede_datei_hat_ein_geaendertes_gegenstueck(self):
        dateien = ueberlagerungsdateien()
        self.assertTrue(dateien)
        for rel in dateien:
            self.assertEqual(os.path.dirname(rel), BAUSTEINE, rel)
            original = os.path.join(BEISPIEL, rel)
            self.assertTrue(os.path.isfile(original), rel)
            self.assertNotEqual(lesen(os.path.join(UEBERLAGERUNG, rel)), lesen(original), rel)

    def test_kopf_unveraendert(self):
        # Geändert ist der Inhalt, nicht die Zuordnung: der YAML-Kopf bleibt wie im Beispiel.
        for rel in ueberlagerungsdateien():
            kopf = lesen(os.path.join(UEBERLAGERUNG, rel)).split("\n---\n", 1)[0]
            self.assertEqual(kopf, lesen(os.path.join(BEISPIEL, rel)).split("\n---\n", 1)[0], rel)

    def test_erwartet_zwei_widersprueche_mit_je_zwei_fundstellen(self):
        text = lesen(ERWARTET)
        self.assertIn("erfunden", text)
        funde = widersprueche(text)
        self.assertEqual(len(funde), 2, [kopf for kopf, _, _ in funde])
        geaendert = set(ueberlagerungsdateien())
        for kopf, stellen, worin in funde:
            self.assertEqual(len(stellen), 2, kopf)
            self.assertNotEqual(stellen[0][0], stellen[1][0], kopf)
            self.assertTrue(worin, kopf)
            for datei, zeile in stellen:
                pfad = os.path.join(self.project, datei)
                self.assertTrue(os.path.isfile(pfad), f"{kopf}: {datei}")
                zeilen = lesen(pfad).split("\n")
                self.assertTrue(1 <= zeile <= len(zeilen), f"{kopf}: {datei}:{zeile}")
                self.assertTrue(zeilen[zeile - 1].strip(), f"{kopf}: {datei}:{zeile} ist leer")
            # Mindestens eine Seite ist eine geänderte Zeile der Überlagerung; sonst stünde der
            # Widerspruch schon in tests/beispiel/.
            neu = [(datei, zeile) for datei, zeile in stellen
                   if os.path.normpath(datei) in geaendert
                   and lesen(os.path.join(self.project, datei)).split("\n")[zeile - 1]
                   not in lesen(os.path.join(BEISPIEL, datei)).split("\n")]
            self.assertTrue(neu, kopf)


# --- Skilltext -----------------------------------------------------------------------------------

class SkillTextTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.text = lesen(SKILL)
        cls.folded = cls.text.casefold()
        cls.flach = " ".join(cls.text.split())

    def test_kopf(self):
        kopf = self.text.split("\n---\n", 1)[0]
        self.assertTrue(kopf.startswith("---\n"))
        self.assertIn("\nname: check\n", kopf + "\n")
        self.assertRegex(kopf, r"\ndescription: \S")

    def test_nennt_den_aufruf(self):
        self.assertIn("scripts/gates.py alle", self.text)
        self.assertIn("python3 <plugin>/scripts/gates.py alle documents/bausteine\n", self.text)

    def test_gates_zuerst_mit_exit_codes(self):
        gates_teil = abschnitt(self.text, "1. Gates zuerst")
        for code in ("**Exit 0:**", "**Exit 1:**", "**Exit 2:**"):
            self.assertIn(code, gates_teil)
        exit0 = gates_teil.split("**Exit 0:**", 1)[1].split("**Exit 1:**", 1)[0]
        self.assertIn("„keine Gate-Befunde“", exit0)
        exit1 = gates_teil.split("**Exit 1:**", 1)[1].split("**Exit 2:**", 1)[0]
        self.assertIn("**unverändert**", exit1)
        self.assertIn("behandle es wie Exit 2.", " ".join(exit1.split()))
        exit2 = gates_teil.split("**Exit 2:**", 1)[1]
        self.assertIn("Anhalten", exit2)
        self.assertIn("Keine eigene Durchsicht", exit2)
        self.assertIn("Lies stdout und stderr getrennt", " ".join(gates_teil.split()))

    def test_fuenf_pruefpunkte(self):
        durchsicht = abschnitt(self.text, "2. Eigene Durchsicht")
        for nr, punkt in enumerate(PRUEFPUNKTE, 1):
            self.assertIn(f"\n{nr}. {punkt}\n", durchsicht)
        for datei in ("`documents/bausteine/`", "`documents/glossar.md`", "`documents/vorhaben.yaml`"):
            self.assertIn(datei, durchsicht)

    def test_antwort_gate_vor_fundtabelle(self):
        antwort = abschnitt(self.text, "3. Antwort")
        self.assertIn(SPALTEN + "\n", antwort)
        self.assertIn("`datei:zeile`", antwort)
        self.assertIn("„keine eigenen Funde“", antwort)
        gate = antwort.index("**Gate-Befunde**")
        eigen = antwort.index("**Eigene Funde**")
        self.assertLess(gate, eigen)
        self.assertLess(eigen, antwort.index(SPALTEN))

    def test_auswahl_je_offenem_fund(self):
        antwort = abschnitt(self.text, "3. Antwort")
        auswahl = antwort.index("**Auswahl je offenem Fund**")
        self.assertLess(antwort.index(SPALTEN), auswahl)
        flach = " ".join(antwort[auswahl:].split())
        for teil in ("nach der Tabelle, für jeden Fund, bei dem offen ist, welche Seite gilt",
                     "Die Optionen sind die beiden Fundstellen", "„noch offen“",
                     "Die Antwort fließt nur in den Korrekturvorschlag für den Skill `create` ein.",
                     "Du selbst setzt nichts davon um."):
            self.assertIn(teil, flach)

    def test_auswahl_ohne_schreibanweisung(self):
        # Dieselbe Prüfhilfe wie für den ganzen Text, hier gezielt über die neuen Stellen.
        antwort = abschnitt(self.text, "3. Antwort")
        neu = abschnitt(self.text, "Auswahlfragen") + antwort[antwort.index("**Auswahl je"):]
        self.assertEqual(schreibanweisungen(neu, DOCUMENTS + ("ausgabe",)), [])

    def test_korrektur_ueber_create(self):
        korrektur = abschnitt(self.text, "4. Korrektur")
        self.assertIn("`create`", korrektur)
        self.assertIn("Du korrigierst nichts selbst.", korrektur)

    def test_keine_verlaufsspur(self):
        for phrase in gates.load_spuren(gates.DEFAULT_SPUREN):
            self.assertNotIn(phrase, self.folded)

    def test_kein_interner_begriff(self):
        for term in gates.load_spuren(BEGRIFFE):
            self.assertNotIn(term, self.folded)

    def test_keine_markierungen(self):
        for marke in ("[gemessen]", "[annahme]", "[offen]"):
            self.assertNotIn(marke, self.folded)

    def test_keine_schreibanweisung(self):
        # Dieselbe Regel wie für `export` (tests/skilltext.py), hier auch für `ausgabe`: der
        # Skill schreibt keine Datei, auch keine Ausgabe.
        self.assertEqual(schreibanweisungen(self.text), [])
        self.assertEqual(schreibanweisungen(self.text, DOCUMENTS + ("ausgabe",)), [])


if __name__ == "__main__":
    unittest.main()
