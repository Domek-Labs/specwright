"""Selbsttests für die Namen der Skills und die Auswahlfragen in allen Skilltexten.

Vertrag: documents/decisions/0011-gespraech-und-befehle.md, für `review` dazu
0013-review-gegen-leitfragen.md, für `classify` 0015-einordnung-ai-act.md. Die Skills heißen `create`,
`export`, `check`, `review` und `classify`; die README nennt
jeden Befehl. Kein Verweis auf einen alten Namen bleibt stehen. Alle Inhalte sind erfunden und als Beispiel gedacht.
"""
import os
import re
import subprocess
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SKILLS = os.path.join(ROOT, "skills")
NEU = ("create", "export", "check", "review", "classify")

# Die alten Namen, zusammengesetzt, damit diese Datei sich selbst nicht trifft (sie ist zusätzlich
# ausgenommen). Als Verweis gilt: Pfad `skills/<alt>`, der Name in Backticks, fett oder als
# `name: <alt>` im Kopf eines Skills.
_ALT_ASCII = ("erarbei" + "ten", "ausge" + "ben", "prue" + "fen")
_ALT_MIT_UMLAUT = ("erarbei" + "ten", "ausge" + "ben", "prü" + "fen")
_ALT_BACKTICK = _ALT_MIT_UMLAUT + ("prue" + "fen",)


def _oder(namen):
    return "(?:" + "|".join(map(re.escape, namen)) + ")"


VERWEIS = re.compile(
    r"skills/" + _oder(_ALT_ASCII) + r"(?!\w)"
    + r"|`" + _oder(_ALT_BACKTICK) + r"`"
    + r"|\*\*" + _oder(_ALT_MIT_UMLAUT) + r"\*\*"
    + r"|name: " + _oder(_ALT_ASCII) + r"(?!\w)"
)
AUSGENOMMEN = re.compile(r"^tests/test_skillnamen\.py$")


def verweise(text):
    """[(zeile, treffer)] aller Verweise auf einen alten Skill-Namen in `text`."""
    return [(nr, m.group(0)) for nr, zeile in enumerate(text.split("\n"), 1)
            for m in VERWEIS.finditer(zeile)]


def dateien():
    proc = subprocess.run(["git", "ls-files", "-z"], cwd=ROOT, capture_output=True, text=True)
    if proc.returncode != 0:
        raise AssertionError("git ls-files gescheitert: " + proc.stderr)
    return [p for p in proc.stdout.split("\0") if p and not AUSGENOMMEN.match(p)]


def skilltext(name):
    with open(os.path.join(SKILLS, name, "SKILL.md"), encoding="utf-8") as fh:
        return fh.read()


def abschnitt(text, kopf):
    teil = text.split(f"\n## {kopf}\n", 1)[1]
    return teil.split("\n## ", 1)[0]


class VerweisRegelTest(unittest.TestCase):
    """Die Regel selbst: sie trifft jede Form eines alten Verweises und lässt anderes durch."""

    def test_trifft_alte_verweise(self):
        for zeile in ("Siehe `skills/" + _ALT_ASCII[0] + "/SKILL.md`.",
                      "Der Skill `" + _ALT_ASCII[1] + "` gibt aus.",
                      "Der Skill `" + _ALT_MIT_UMLAUT[2] + "` prüft.",
                      "Der Skill `" + _ALT_ASCII[2] + "` prüft.",
                      "Die Skills **" + _ALT_MIT_UMLAUT[0] + "** und **" + _ALT_MIT_UMLAUT[2] + "**.",
                      "name: " + _ALT_ASCII[1]):
            self.assertTrue(verweise(zeile), zeile)

    def test_laesst_anderes_durch(self):
        for zeile in ("Entscheidung `documents/decisions/0006-" + _ALT_ASCII[0] + ".md`.",
                      "Die Gates prüfen jeden Baustein; ausgeben ist Sache von `export`.",
                      "Der Skill `create` und **check**; `skills/export/SKILL.md`.",
                      "name: create"):
            self.assertEqual(verweise(zeile), [], zeile)

    def test_ausnahmen(self):
        self.assertTrue(AUSGENOMMEN.match("tests/test_skillnamen.py"))
        self.assertFalse(AUSGENOMMEN.match("documents/decisions/0001-bausteine-statt-sichten.md"))
        self.assertFalse(AUSGENOMMEN.match("documents/konzept.md"))
        self.assertFalse(AUSGENOMMEN.match("tests/test_skillnamen.py.bak"))


class SkillNamenTest(unittest.TestCase):
    def test_neue_skills_mit_namen(self):
        for name in NEU:
            kopf = skilltext(name).split("\n---\n", 1)[0]
            self.assertTrue(kopf.startswith("---\n"), name)
            self.assertIn(f"\nname: {name}\n", kopf + "\n", name)

    def test_alte_ordner_gibt_es_nicht(self):
        for alt in _ALT_ASCII:
            self.assertFalse(os.path.exists(os.path.join(SKILLS, alt)), alt)
        self.assertEqual(sorted(os.listdir(SKILLS)), sorted(NEU))

    def test_readme_nennt_jeden_befehl(self):
        with open(os.path.join(ROOT, "README.md"), encoding="utf-8") as fh:
            readme = fh.read()
        for name in NEU:
            self.assertIn(f"`/specwright:{name}`", readme, name)

    def test_kein_verweis_auf_alte_namen(self):
        liste = dateien()
        self.assertIn("README.md", liste)
        funde = []
        for rel in liste:
            with open(os.path.join(ROOT, rel), encoding="utf-8", errors="replace") as fh:
                funde += [f"{rel}:{nr}: {treffer}" for nr, treffer in verweise(fh.read())]
        self.assertEqual(len(funde), 0, "\n".join(funde))


class AuswahlRegelTest(unittest.TestCase):
    """Jeder Skilltext nennt das Auswahl-Werkzeug und den Rückfall auf eine nummerierte Liste."""

    def test_werkzeug_und_text_rueckfall(self):
        for name in NEU:
            regel = " ".join(abschnitt(skilltext(name), "Auswahlfragen").split())
            self.assertIn("`AskUserQuestion`", regel, name)
            self.assertIn("Hast du es nicht, stellst du dieselbe Frage als nummerierte Liste im Text",
                          regel, name)
            self.assertIn("frei antworten (Freitext)", regel, name)


if __name__ == "__main__":
    unittest.main()
