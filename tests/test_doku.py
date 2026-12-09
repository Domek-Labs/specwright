"""Selbsttests für die Dokumentation des Repositorys.

Vertrag: documents/decisions/README.md und documents/decisions/0022-geltender-stand.md. Jeder
Markdown-Verweis auf eine Entscheidung zeigt auf eine vorhandene Datei, und die Entscheidungen sind
ab 0001 lückenlos nummeriert. Die README hat die Abschnitte aus README_ABSCHNITTE in dieser
Reihenfolge. Weitere Prüfungen der Doku kommen als eigene Klassen dazu. Die Daten der Regeltests
sind erfunden.
"""
import os
import re
import subprocess
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DECISIONS = os.path.join(ROOT, "documents", "decisions")

# Ein Markdown-Verweis `[text](ziel)`; das Ziel ohne Anker und ohne Titel.
LINK = re.compile(r"\[[^\]]*\]\(\s*<?([^)\s>#]+)(?:#[^)\s>]*)?>?(?:\s+\"[^\"]*\")?\s*\)")
# Ein Ziel, das auf eine Entscheidung zeigt: `…decisions/0001-name.md` oder, innerhalb des Ordners,
# `0001-name.md`.
ENTSCHEIDUNG = re.compile(r"(?:^|/)(\d{4}-[^/]+\.md)$")
DATEINAME = re.compile(r"^(\d{4})-[a-z0-9-]+\.md$")
# Ein Pfad auf eine Entscheidung in beliebigem Text (Docstring, Kommentar, YAML).
PFAD = re.compile(r"documents/decisions/(\d{4}-[a-z0-9-]+\.md)")
# Die Abschnitte zweiter Ebene der README, in dieser Reihenfolge und keine weiteren.
README_ABSCHNITTE = ["Was es ist", "Warum", "Installation", "Erster Durchlauf", "Aufbau", "Grenzen",
                     "Unterstützung", "Mitwirken", "Lizenz"]


def dateien(*muster):
    """Alle Dateien, die Git verfolgt (auf Wunsch nur nach `muster`), relativ zu ROOT."""
    proc = subprocess.run(["git", "ls-files", "-z", "--", *muster], cwd=ROOT,
                          capture_output=True, text=True)
    if proc.returncode != 0:
        raise AssertionError("git ls-files gescheitert: " + proc.stderr)
    return [p for p in proc.stdout.split("\0") if p]


def verweise(text):
    """[(zeile, ziel)] aller Markdown-Verweise in `text`; Verweise in Codeblöcken zählen nicht."""
    treffer, im_code = [], False
    for nr, zeile in enumerate(text.split("\n"), 1):
        if zeile.lstrip().startswith("```"):
            im_code = not im_code
            continue
        if im_code:
            continue
        treffer.extend((nr, m.group(1)) for m in LINK.finditer(zeile))
    return treffer


def entscheidungs_verweise(rel, text):
    """[(zeile, ziel, aufgelöster Pfad)] der Verweise in `text` (Datei `rel`), die auf eine
    Entscheidung unter documents/decisions/ zeigen."""
    basis = os.path.dirname(os.path.join(ROOT, rel))
    ergebnis = []
    for nr, ziel in verweise(text):
        if "://" in ziel or not ENTSCHEIDUNG.search(ziel):
            continue
        pfad = os.path.normpath(os.path.join(basis, ziel))
        if os.path.dirname(pfad) == DECISIONS or "decisions/" in ziel:
            ergebnis.append((nr, ziel, pfad))
    return ergebnis


def abschnitte(text):
    """Die Überschriften zweiter Ebene (`## …`) in `text`, in ihrer Reihenfolge; Zeilen in
    Codeblöcken zählen nicht."""
    ergebnis, im_code = [], False
    for zeile in text.split("\n"):
        if zeile.lstrip().startswith("```"):
            im_code = not im_code
            continue
        if not im_code and zeile.startswith("## "):
            ergebnis.append(zeile[3:].strip())
    return ergebnis


def nummern_luecken(namen):
    """Die Nummern 1..n, die unter den Dateinamen `namen` fehlen oder doppelt sind, als Text."""
    nummern = sorted(int(DATEINAME.match(n).group(1)) for n in namen if DATEINAME.match(n))
    fehler = [f"doppelt: {x:04d}" for x in sorted({x for x in nummern if nummern.count(x) > 1})]
    fehler += [f"fehlt: {x:04d}" for x in range(1, (max(nummern) if nummern else 0) + 1)
               if x not in nummern]
    return fehler


class RegelTest(unittest.TestCase):
    """Die Hilfen selbst, an erfundenen Texten."""

    def test_verweis_wird_gefunden_auch_mit_anker(self):
        text = "Siehe [0001](0001-beispiel.md#entscheidung) und [x](../konzept.md)."
        self.assertEqual(verweise(text), [(1, "0001-beispiel.md"), (1, "../konzept.md")])

    def test_verweis_im_codeblock_zaehlt_nicht(self):
        self.assertEqual(verweise("```\n[0001](0001-beispiel.md)\n```\n"), [])

    def test_nur_entscheidungen(self):
        text = ("[a](documents/decisions/0099-gibt-es-nicht.md) [b](README.md) "
                "[c](https://example.org/decisions/0001-x.md)")
        self.assertEqual([z for _, z, _ in entscheidungs_verweise("README.md", text)],
                         ["documents/decisions/0099-gibt-es-nicht.md"])

    def test_luecke_und_doppelte_nummer(self):
        self.assertEqual(nummern_luecken(["0001-a.md", "0003-c.md"]), ["fehlt: 0002"])
        self.assertEqual(nummern_luecken(["0001-a.md", "0001-b.md", "0002-c.md"]),
                         ["doppelt: 0001"])
        self.assertEqual(nummern_luecken(["0001-a.md", "0002-b.md", "README.md"]), [])

    def test_abschnitte_in_reihenfolge(self):
        text = "# Titel\n\n## Eins\n\n```\n## kein Abschnitt\n```\n\n### Unter\n\n## Zwei\n"
        self.assertEqual(abschnitte(text), ["Eins", "Zwei"])

    def test_abschnitte_falsche_reihenfolge_faellt_auf(self):
        # Ein erfundener README-Text mit vertauschten und fehlenden Abschnitten.
        text = "".join(f"## {k}\n\n" for k in reversed(README_ABSCHNITTE))
        self.assertNotEqual(abschnitte(text), README_ABSCHNITTE)
        text = "".join(f"## {k}\n\n" for k in README_ABSCHNITTE[:-1])
        self.assertNotEqual(abschnitte(text), README_ABSCHNITTE)


class ReadmeTest(unittest.TestCase):
    def test_abschnitte_der_readme(self):
        with open(os.path.join(ROOT, "README.md"), encoding="utf-8") as fh:
            self.assertEqual(abschnitte(fh.read()), README_ABSCHNITTE)


class EntscheidungsVerweisTest(unittest.TestCase):
    def test_jeder_verweis_auf_eine_entscheidung_zeigt_auf_eine_datei(self):
        kaputt = []
        for rel in dateien("*.md"):
            with open(os.path.join(ROOT, rel), encoding="utf-8") as fh:
                text = fh.read()
            for nr, ziel, pfad in entscheidungs_verweise(rel, text):
                if not os.path.isfile(pfad):
                    kaputt.append(f"{rel}:{nr}: {ziel}")
        self.assertEqual(kaputt, [])

    def test_jeder_pfad_auf_eine_entscheidung_zeigt_auf_eine_datei(self):
        kaputt = []
        for rel in dateien():
            try:
                with open(os.path.join(ROOT, rel), encoding="utf-8") as fh:
                    text = fh.read()
            except (UnicodeDecodeError, IsADirectoryError):
                continue
            for nr, zeile in enumerate(text.split("\n"), 1):
                for m in PFAD.finditer(zeile):
                    if not os.path.isfile(os.path.join(DECISIONS, m.group(1))):
                        kaputt.append(f"{rel}:{nr}: {m.group(0)}")
        # Die Regeltests unten nennen absichtlich eine Datei, die es nicht gibt.
        kaputt = [k for k in kaputt if not k.startswith("tests/test_doku.py:")]
        self.assertEqual(kaputt, [])

    def test_nummer_im_linktext_passt_zum_ziel(self):
        # `[0009](0012-….md)` zeigt auf eine Datei, nennt aber eine andere Nummer.
        falsch = []
        muster = re.compile(r"\[(\d{4})\]\(([^)]*?)(\d{4})-[a-z0-9-]+\.md\)")
        for rel in dateien("*.md"):
            with open(os.path.join(ROOT, rel), encoding="utf-8") as fh:
                for nr, zeile in enumerate(fh, 1):
                    for m in muster.finditer(zeile):
                        if m.group(1) != m.group(3):
                            falsch.append(f"{rel}:{nr}: {m.group(0)}")
        self.assertEqual(falsch, [])

    def test_es_gibt_verweise(self):
        # Sonst prüfte der Test oben nichts: Konzept und AGENTS.md verweisen auf Entscheidungen.
        for rel in ("documents/konzept.md", "AGENTS.md"):
            with open(os.path.join(ROOT, rel), encoding="utf-8") as fh:
                self.assertTrue(entscheidungs_verweise(rel, fh.read()), rel)


class EntscheidungsOrdnerTest(unittest.TestCase):
    def setUp(self):
        self.namen = sorted(os.listdir(DECISIONS))

    def test_readme_liegt_daneben(self):
        self.assertIn("README.md", self.namen)

    def test_nur_readme_und_nummerierte_dateien(self):
        self.assertEqual([n for n in self.namen if n != "README.md" and not DATEINAME.match(n)], [])

    def test_lueckenlos_ab_0001(self):
        self.assertIn("0001", [n[:4] for n in self.namen])
        self.assertEqual(nummern_luecken(self.namen), [])

    def test_titel_traegt_die_nummer(self):
        for name in self.namen:
            m = DATEINAME.match(name)
            if not m:
                continue
            with open(os.path.join(DECISIONS, name), encoding="utf-8") as fh:
                erste = fh.readline()
            self.assertTrue(erste.startswith(f"# {m.group(1)} — "), name)


if __name__ == "__main__":
    unittest.main()
