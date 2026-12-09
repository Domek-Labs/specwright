"""Selbsttests der Hooks (hooks/hooks.json, scripts/hook_nach_schreiben.py, scripts/hook_vor_schreiben.py).

Vertrag: documents/decisions/0010-hooks-und-intern.md. Die Hooks laufen hier wie unter Claude Code:
als eigener Prozess, das Hook-JSON auf stdin, in einem Projekt unter einem Temp-Ordner. Jeder Hook
wird gegen einen echten Verstoß (Exit 2, Meldung auf stderr) und gegen ein sauberes bzw. anderes Ziel
(Exit 0 ohne Ausgabe) geprüft. Alle Inhalte sind erfunden und als Beispiel gedacht.
"""
import json
import os
import shlex
import shutil
import subprocess
import sys
import tempfile
import unicodedata
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
HOOKS_JSON = os.path.join(ROOT, "hooks", "hooks.json")
PLUGIN_JSON = os.path.join(ROOT, ".claude-plugin", "plugin.json")
NACH = os.path.join(ROOT, "scripts", "hook_nach_schreiben.py")
VOR = os.path.join(ROOT, "scripts", "hook_vor_schreiben.py")
MATCHER = "Write|Edit|MultiEdit"
WERKZEUGE = ("Write", "Edit", "MultiEdit")

GLOSSAR = (
    "# Glossar (Beispiel, erfunden)\n\n"
    "| Begriff | verbindliche Schreibweise | falsche Schreibweisen | Bedeutung |\n"
    "|---|---|---|---|\n"
    "| Beispielsystem | MusterCRM | Muster-CRM | Beispiel, erfunden |\n"
)
ZAHL = "Es dauert 12 Tage als Beispiel."
# Ein Projektordner mit Umlaut, einmal zusammengesetzt (NFC, wie Claude Pfade meist schreibt) und
# einmal zerlegt (NFD, wie der Finder unter macOS Ordner meist anlegt).
UMLAUT_NFC = unicodedata.normalize("NFC", "Vorhaben-Größe")
UMLAUT_NFD = unicodedata.normalize("NFD", "Vorhaben-Größe")
# Rumpfzeile im Baustein unten: Kopf 1–6, Leerzeile 7, Überschrift 8, Leerzeile 9, Rumpf 10.
RUMPF_ZEILE = 10


def baustein(kennung, rumpf):
    return (f"---\nbaustein: {kennung}\nsichten: [intern, auftraggeber, endkunde]\nleitfragen: [W1]\n"
            f"stand: vorlage\n---\n\n# Beispiel, erfunden\n\n{rumpf}\n")


def event(file_path, cwd, tool="Write", hook="PostToolUse"):
    """Hook-JSON in der Form, die Claude Code auf stdin gibt (Werte erfunden)."""
    data = {"session_id": "beispiel-sitzung", "transcript_path": "/beispiel/protokoll.jsonl",
            "cwd": cwd, "permission_mode": "default", "hook_event_name": hook, "tool_name": tool,
            "tool_input": {"file_path": file_path, "content": "Beispiel, erfunden"}}
    if hook == "PostToolUse":
        data["tool_response"] = {"filePath": file_path, "success": True}
    return json.dumps(data)


def run_hook(argv, stdin, project=None, cwd=None):
    """(Exit, stdout, stderr). `project` setzt CLAUDE_PROJECT_DIR; ohne ihn ist die Variable entfernt
    — auch wenn die Tests selbst unter Claude Code laufen."""
    env = dict(os.environ)
    env.pop("CLAUDE_PROJECT_DIR", None)
    if project is not None:
        env["CLAUDE_PROJECT_DIR"] = project
    proc = subprocess.run(argv, input=stdin, capture_output=True, text=True, env=env,
                          cwd=cwd or ROOT)
    return proc.returncode, proc.stdout, proc.stderr


class ProjektTestCase(unittest.TestCase):
    def setUp(self):
        self.tmp = os.path.realpath(tempfile.mkdtemp(prefix="hooks-test-"))
        self.addCleanup(shutil.rmtree, self.tmp)
        self.project = os.path.join(self.tmp, "vorhaben")
        self.docs = os.path.join(self.project, "documents")
        self.bausteine = os.path.join(self.docs, "bausteine")
        self.ausgabe = os.path.join(self.project, "ausgabe")
        os.makedirs(self.bausteine)
        self.write(os.path.join(self.docs, "glossar.md"), GLOSSAR)

    def write(self, path, text):
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", encoding="utf-8") as fh:
            fh.write(text)
        return path


# --- hooks/hooks.json ----------------------------------------------------------------------------

class HooksJsonTest(unittest.TestCase):
    ERWARTET = {"PreToolUse": "hook_vor_schreiben.py", "PostToolUse": "hook_nach_schreiben.py"}

    def setUp(self):
        with open(HOOKS_JSON, encoding="utf-8") as fh:
            self.hooks = json.load(fh)["hooks"]

    def command(self, ereignis):
        eintraege = self.hooks[ereignis]
        self.assertEqual(len(eintraege), 1, ereignis)
        self.assertEqual(eintraege[0]["matcher"], MATCHER, ereignis)
        befehle = eintraege[0]["hooks"]
        self.assertEqual(len(befehle), 1, ereignis)
        self.assertEqual(befehle[0]["type"], "command", ereignis)
        return befehle[0]["command"]

    def test_beide_ereignisse_mit_matcher_und_vorhandenem_skript(self):
        self.assertEqual(set(self.hooks), set(self.ERWARTET))
        for ereignis, skript in self.ERWARTET.items():
            argv = shlex.split(self.command(ereignis))
            self.assertEqual(argv, ["python3", f"${{CLAUDE_PLUGIN_ROOT}}/scripts/{skript}"], ereignis)
            pfad = argv[1].replace("${CLAUDE_PLUGIN_ROOT}", ROOT)
            self.assertTrue(os.path.isfile(pfad), pfad)

    def test_plugin_json_verweist_nicht_auf_hooks(self):
        # hooks/hooks.json lädt von selbst; ältere Fassungen von Claude Code melden einen Verweis
        # im Manifest als doppelt.
        with open(PLUGIN_JSON, encoding="utf-8") as fh:
            self.assertNotIn("hooks", json.load(fh))

    def test_befehl_laeuft_ueber_die_shell(self):
        # So, wie Claude Code den Befehl ausführt: über die Shell, mit gesetztem CLAUDE_PLUGIN_ROOT.
        tmp = os.path.realpath(tempfile.mkdtemp(prefix="hooks-test-"))
        self.addCleanup(shutil.rmtree, tmp)
        ziel = os.path.join(tmp, "ausgabe", "endkunde-2026-11-17.md")
        env_root = dict(os.environ, CLAUDE_PLUGIN_ROOT=ROOT)
        env_root.pop("CLAUDE_PROJECT_DIR", None)
        proc = subprocess.run(["sh", "-c", self.command("PreToolUse")],
                              input=event(ziel, tmp, hook="PreToolUse"), capture_output=True,
                              text=True, env=env_root)
        self.assertEqual((proc.returncode, proc.stdout), (2, ""), proc.stderr)
        self.assertIn("/specwright:export", proc.stderr)


# --- Hook nach dem Schreiben ---------------------------------------------------------------------

class NachSchreibenTest(ProjektTestCase):
    def hook(self, file_path, tool="Write", project="default", cwd=None):
        project = self.project if project == "default" else project
        return run_hook([sys.executable, NACH], event(file_path, cwd or self.project, tool),
                        project=project)

    def test_verstoss_exit_2_befund_auf_stderr(self):
        path = self.write(os.path.join(self.bausteine, "02-nutzer.md"), baustein("02-nutzer", ZAHL))
        for tool in WERKZEUGE:
            self.assertEqual(self.hook(path, tool),
                             (2, "", f"{path}:{RUMPF_ZEILE}: zahl: {ZAHL}\n"), tool)

    def test_alle_gates_laufen(self):
        path = self.write(os.path.join(self.bausteine, "06-abnahme.md"),
                          baustein("06-abnahme", "| Kennzahl | Messweg |\n|---|---|\n"
                                                 "| Beispielquote | — |\n\n"
                                                 "Wir nutzen Muster-CRM als Beispiel."))
        code, out, err = self.hook(path)
        self.assertEqual((code, out), (2, ""), err)
        self.assertIn(f"{path}:{RUMPF_ZEILE + 2}: messweg: Messweg fehlt: ", err)
        self.assertIn(f"{path}:{RUMPF_ZEILE + 4}: glossar: Muster-CRM → MusterCRM", err)

    def test_sauberer_baustein_exit_0(self):
        path = self.write(os.path.join(self.bausteine, "02-nutzer.md"),
                          baustein("02-nutzer", "Ein sauberer Satz als Beispiel."))
        for tool in WERKZEUGE:
            self.assertEqual(self.hook(path, tool), (0, "", ""), tool)

    def test_andere_datei_exit_0_ohne_ausgabe(self):
        andere = os.path.join(self.tmp, "anderes-vorhaben")
        for path in (os.path.join(self.docs, "notiz.md"),
                     os.path.join(self.bausteine, "notiz.txt"),
                     os.path.join(self.project, "bausteine", "02-nutzer.md"),
                     os.path.join(self.project, "README.md"),
                     # Unter documents/bausteine/, aber eines anderen Projekts.
                     os.path.join(andere, "documents", "bausteine", "02-nutzer.md")):
            self.write(path, baustein("02-nutzer", ZAHL))
            self.assertEqual(self.hook(path), (0, "", ""), path)

    def test_kaputtes_json_exit_0(self):
        for stdin in ("", "{kaputt", "[]", '"Beispiel"', "{}", '{"tool_input": "x"}',
                      '{"tool_input": {}}', '{"tool_input": {"file_path": ""}}',
                      '{"tool_input": {"file_path": 7}}'):
            self.assertEqual(run_hook([sys.executable, NACH], stdin, project=self.project),
                             (0, "", ""), stdin)

    def test_fehlendes_glossar_entfaellt_exit_0(self):
        # Ohne Glossar entfällt das Gate glossar wie bei `gates.py alle` (0005).
        os.remove(os.path.join(self.docs, "glossar.md"))
        path = self.write(os.path.join(self.bausteine, "02-nutzer.md"),
                          baustein("02-nutzer", "Ein sauberer Satz als Beispiel."))
        self.assertEqual(self.hook(path), (0, "", ""))

    def test_fehlendes_glossar_verdeckt_keinen_befund(self):
        os.remove(os.path.join(self.docs, "glossar.md"))
        path = self.write(os.path.join(self.bausteine, "02-nutzer.md"), baustein("02-nutzer", ZAHL))
        self.assertEqual(self.hook(path), (2, "", f"{path}:{RUMPF_ZEILE}: zahl: {ZAHL}\n"))

    def test_relativer_pfad_und_projekt_aus_cwd(self):
        path = self.write(os.path.join(self.bausteine, "02-nutzer.md"), baustein("02-nutzer", ZAHL))
        # Ohne CLAUDE_PROJECT_DIR; der Prozess selbst läuft im Repository, nicht im Projekt.
        self.assertEqual(self.hook("documents/bausteine/02-nutzer.md", project=None),
                         (2, "", f"{path}:{RUMPF_ZEILE}: zahl: {ZAHL}\n"))

    def test_claude_project_dir_geht_vor_cwd(self):
        path = self.write(os.path.join(self.bausteine, "02-nutzer.md"), baustein("02-nutzer", ZAHL))
        # cwd ist ein Unterordner; das Projekt kommt aus der Variablen.
        self.assertEqual(self.hook(path, cwd=self.docs)[0], 2)
        self.assertEqual(self.hook(path, cwd=self.docs, project=None), (0, "", ""))
        self.assertEqual(self.hook(path, project=self.tmp), (0, "", ""))

    def test_schreibweise_von_ordner_und_endung_zaehlt_nicht(self):
        # Unter macOS ist `Documents/Bausteine/x.MD` derselbe Baustein wie
        # `documents/bausteine/x.md`; hier (Linux) eigene Ordner, mit Glossar daneben.
        gross = os.path.join(self.project, "Documents")
        self.write(os.path.join(gross, "glossar.md"), GLOSSAR)
        for path, rel in ((os.path.join(gross, "Bausteine", "02-nutzer.MD"), None),
                          (os.path.join(gross, "Bausteine", "03-ziele.md"),
                           "Documents/Bausteine/03-ziele.md"),
                          (os.path.join(self.bausteine, "04-anforderungen.MD"), None)):
            self.write(path, baustein("02-nutzer", ZAHL))
            erwartet = (2, "", f"{path}:{RUMPF_ZEILE}: zahl: {ZAHL}\n")
            self.assertEqual(self.hook(path), erwartet, path)
            if rel:
                self.assertEqual(self.hook(rel), erwartet, rel)

    def test_unicode_normalform_zaehlt_nicht(self):
        # Projektpfad und Dateipfad in verschiedener Normalform: unter macOS derselbe Ordner. Hier
        # (Linux) liegt die Datei unter der einen Form, das Projekt kommt in der anderen.
        self.assertNotEqual(UMLAUT_NFC, UMLAUT_NFD)
        paare = ((UMLAUT_NFD, UMLAUT_NFC), (UMLAUT_NFC, UMLAUT_NFD))
        for fall, (liegt, projekt) in enumerate(paare):
            basis = os.path.join(self.tmp, f"fall-{fall}")
            ordner = os.path.join(basis, liegt)
            self.write(os.path.join(ordner, "documents", "glossar.md"), GLOSSAR)
            path = self.write(os.path.join(ordner, "documents", "bausteine", "02-nutzer.md"),
                              baustein("02-nutzer", ZAHL))
            andere = os.path.join(basis, projekt)
            self.assertFalse(os.path.exists(andere))
            self.assertEqual(self.hook(path, project=andere, cwd=andere),
                             (2, "", f"{path}:{RUMPF_ZEILE}: zahl: {ZAHL}\n"), ascii(liegt))

    def test_ueber_symlink_nach_realpath(self):
        path = self.write(os.path.join(self.bausteine, "02-nutzer.md"), baustein("02-nutzer", ZAHL))
        link = os.path.join(self.project, "abkuerzung")
        os.symlink(self.bausteine, link)
        self.assertEqual(self.hook(os.path.join(link, "02-nutzer.md")),
                         (2, "", f"{path}:{RUMPF_ZEILE}: zahl: {ZAHL}\n"))


# --- Hook vor dem Schreiben ----------------------------------------------------------------------

class VorSchreibenTest(ProjektTestCase):
    def hook(self, file_path, tool="Write"):
        return run_hook([sys.executable, VOR], event(file_path, self.project, tool, "PreToolUse"),
                        project=self.project)

    def assertAbgelehnt(self, file_path, tool="Write"):
        code, out, err = self.hook(file_path, tool)
        self.assertEqual((code, out), (2, ""), f"{file_path}: {err}")
        self.assertIn("/specwright:export", err)
        self.assertIn("ausgabe/", err)
        return err

    def test_ausgabe_relativ_auch_ohne_ordner(self):
        self.assertFalse(os.path.exists(self.ausgabe))
        for tool in WERKZEUGE:
            err = self.assertAbgelehnt("ausgabe/test.md", tool)
            self.assertIn(os.path.join(self.ausgabe, "test.md"), err)
        self.assertFalse(os.path.exists(self.ausgabe))

    def test_ausgabe_absolut(self):
        os.makedirs(self.ausgabe)
        self.assertAbgelehnt(os.path.join(self.ausgabe, "endkunde-2026-11-17.md"))
        self.assertAbgelehnt(os.path.join(self.ausgabe, "unter", "tiefer.md"))
        self.assertAbgelehnt(self.ausgabe)

    def test_ausgabe_ueber_symlink(self):
        os.makedirs(self.ausgabe)
        link = os.path.join(self.project, "harmlos")
        os.symlink(self.ausgabe, link)
        self.assertAbgelehnt(os.path.join(link, "endkunde-2026-11-17.md"))
        self.assertAbgelehnt("harmlos/endkunde-2026-11-17.md")

    def test_ausgabe_in_anderer_unicode_normalform(self):
        # Projekt in NFD (Finder), Ziel in NFC (Claude) — und umgekehrt: unter macOS derselbe
        # Ordner.
        paare = ((UMLAUT_NFD, UMLAUT_NFC), (UMLAUT_NFC, UMLAUT_NFD))
        for fall, (projekt, ziel) in enumerate(paare):
            basis = os.path.join(self.tmp, f"fall-{fall}")
            ordner = os.path.join(basis, projekt)
            os.makedirs(os.path.join(ordner, "ausgabe"))
            self.assertFalse(os.path.exists(os.path.join(basis, ziel)))
            target = os.path.join(basis, ziel, "ausgabe", "x.md")
            code, out, err = run_hook([sys.executable, VOR],
                                      event(target, ordner, "Write", "PreToolUse"), project=ordner)
            self.assertEqual((code, out), (2, ""), ascii(projekt))
            self.assertIn("/specwright:export", err)
            # Gegenfall: anderes Ziel im selben Projekt in der anderen Form geht durch.
            anderes = os.path.join(basis, ziel, "documents", "bausteine", "01-zweck.md")
            self.assertEqual(run_hook([sys.executable, VOR],
                                      event(anderes, ordner, "Write", "PreToolUse"), project=ordner),
                             (0, "", ""), ascii(projekt))

    def test_ausgabe_selbst_als_symlink(self):
        # `ausgabe/` zeigt auf einen Ordner außerhalb des Projekts (etwa ein Laufwerk): Das Ziel
        # liegt nach `realpath` dort und wird trotzdem abgelehnt, auf beiden Wegen.
        laufwerk = os.path.join(self.tmp, "laufwerk")
        os.makedirs(laufwerk)
        os.symlink(laufwerk, self.ausgabe)
        self.assertAbgelehnt("ausgabe/endkunde-2026-11-17.md")
        self.assertAbgelehnt(os.path.join(self.ausgabe, "endkunde-2026-11-17.md"))
        self.assertAbgelehnt(os.path.join(laufwerk, "endkunde-2026-11-17.md"))

    def test_ausgabe_in_anderer_schreibweise(self):
        # Unter macOS ist `Ausgabe/` derselbe Ordner wie `ausgabe/`; `realpath` gleicht die
        # Schreibweise nicht an. Auf Linux sperrt das auch einen eigenen Ordner `AUSGABE/` (harmlos).
        for name in ("Ausgabe", "AUSGABE"):
            for tool in WERKZEUGE:
                self.assertAbgelehnt(f"{name}/x.md", tool)
                self.assertAbgelehnt(os.path.join(self.project, name, "auftraggeber-2026-11-18.md"),
                                     tool)
        # Auch der Projektordner selbst in anderer Schreibweise.
        self.assertAbgelehnt(os.path.join(self.tmp, "VORHABEN", "ausgabe", "x.md"))
        for path in ("ausgabe-alt/x.md", "Ausgabe-alt/x.md", "documents/Ausgabe/x.md",
                     os.path.join(self.tmp, "Ausgabe", "x.md")):
            self.assertEqual(self.hook(path), (0, "", ""), path)

    def test_anderes_ziel_exit_0(self):
        os.makedirs(self.ausgabe)
        for path in (os.path.join(self.bausteine, "01-zweck.md"),
                     "documents/bausteine/01-zweck.md",
                     os.path.join(self.project, "ausgabe-alt", "x.md"),
                     os.path.join(self.docs, "ausgabe", "x.md"),
                     os.path.join(self.project, "README.md"),
                     os.path.join(self.tmp, "ausgabe", "x.md")):
            for tool in WERKZEUGE:
                self.assertEqual(self.hook(path, tool), (0, "", ""), f"{tool} {path}")

    def test_kaputtes_json_exit_0(self):
        for stdin in ("", "{kaputt", "[]", "{}", '{"tool_input": {"file_path": ""}}'):
            self.assertEqual(run_hook([sys.executable, VOR], stdin, project=self.project),
                             (0, "", ""), stdin)


if __name__ == "__main__":
    unittest.main()
