"""Selbsttests für die Leckprüfung: `werkzeug/leckpruefung.py` (allgemeine Regeln),
`werkzeug/pruefen.sh` (lokaler Einstieg mit values-Gate) und `werkzeug/hook-einrichten.sh`.

Vertrag: documents/decisions/0021-leckpruefung-und-naehe.md. Jede Regel läuft gegen einen echten
Verstoß (Exit 1) und gegen einen sauberen Text (Exit 0). Alle Repos, Adressen und Pfade sind erfunden
und entstehen im Temp-Ordner. Was die Leckprüfung selbst finden würde — Schlüssel, Heimatpfade,
fremde Adressen, Tailnet-Hosts — wird erst zur Laufzeit zusammengesetzt und steht nie wörtlich in
dieser Datei.
"""
import os
import shutil
import stat
import subprocess
import sys
import tempfile
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
WERKZEUG = os.path.join(ROOT, "werkzeug")
LECK = os.path.join(WERKZEUG, "leckpruefung.py")
PRUEFEN = os.path.join(WERKZEUG, "pruefen.sh")
HOOK_EINRICHTEN = os.path.join(WERKZEUG, "hook-einrichten.sh")

# Zur Laufzeit zusammengesetzt, damit die Datei selbst sauber bleibt.
TOKEN = "gh" + "p_" + "Beispiel0123456789abcdefghijklmnopqrstu"[:36]
FREMDER_PFAD = "/ho" + "me/someone/x"
FREMDE_ADRESSE = "jemand" + "@" + "beispielfirma.at"
NOREPLY = "dev" + "@" + "users.noreply.github.com"
ERFUNDENE_ADRESSE = "kontakt" + "@" + "beispiel.at"
TAILNET_HOST = "rechner.beispiel-netz" + ".ts" + ".net"
TAILNET_ADRESSE = "100." + "101.7.8"

GIT_ENV = dict(os.environ, GIT_AUTHOR_NAME="Beispiel", GIT_AUTHOR_EMAIL=NOREPLY,
               GIT_COMMITTER_NAME="Beispiel", GIT_COMMITTER_EMAIL=NOREPLY,
               GIT_CONFIG_GLOBAL=os.devnull, GIT_CONFIG_SYSTEM=os.devnull)


def git(repo, *args, env=None):
    subprocess.run(["git", "-C", repo, *args], check=True, capture_output=True, env=env or GIT_ENV)


def neues_repo(basis, dateien):
    """Ein Git-Repo unter `basis` mit `dateien` ({pfad: inhalt}) im ersten Commit."""
    repo = os.path.join(basis, "repo")
    os.makedirs(repo)
    git(repo, "init", "-q", "-b", "dev")
    for pfad, inhalt in dateien.items():
        voll = os.path.join(repo, pfad)
        os.makedirs(os.path.dirname(voll), exist_ok=True)
        modus = "wb" if isinstance(inhalt, bytes) else "w"
        with open(voll, modus) as f:
            f.write(inhalt)
    git(repo, "add", "-A")
    git(repo, "commit", "-q", "-m", "Beispiel: erster Stand", "--allow-empty")
    return repo


def leck(repo, *args):
    return subprocess.run([sys.executable, LECK, "--repo", repo, *args], capture_output=True,
                          text=True)


class Leckpruefung(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, self.tmp)

    def pruefe(self, inhalt, pfad="notiz.md"):
        return leck(neues_repo(self.tmp, {pfad: inhalt}))

    def test_sauberes_repo(self):
        proc = self.pruefe("# Beispiel\n\nEin erfundener Text ohne Spuren.\n")
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        self.assertEqual(proc.stdout, "")

    def test_github_token_blockiert_ohne_den_wert(self):
        proc = self.pruefe(f"zeile eins\ntoken = {TOKEN}\n")
        self.assertEqual(proc.returncode, 1)
        self.assertEqual(proc.stdout, "notiz.md:2: leck: github-token\n")
        self.assertNotIn(TOKEN, proc.stdout + proc.stderr)

    def test_weitere_schluesselformen(self):
        faelle = {
            "github-pat": "github" + "_pat_" + "A" * 30,
            "anthropic-schluessel": "sk-" + "ant-" + "b" * 30,
            "aws-schluessel": "AK" + "IA" + "ABCDEFGHIJKLMNOP",
            "privater-schluessel": "-----BEGIN OPENSSH " + "PRIVATE KEY-----",
            "geheimnis-pfad": "~/.config/" + "secrets/github",
        }
        for regel, text in faelle.items():
            with self.subTest(regel=regel):
                basis = tempfile.mkdtemp(dir=self.tmp)
                proc = leck(neues_repo(basis, {"x.txt": text + "\n"}))
                self.assertEqual(proc.returncode, 1)
                self.assertIn(f"x.txt:1: leck: {regel}", proc.stdout)

    def test_beispielpfad_geht_durch(self):
        proc = self.pruefe("Arbeitsordner: /home/beispiel/specwright\n")
        self.assertEqual(proc.returncode, 0, proc.stdout)

    def test_fremder_heimatpfad_blockiert(self):
        proc = self.pruefe(f"Arbeitsordner: {FREMDER_PFAD}\n")
        self.assertEqual(proc.returncode, 1)
        self.assertEqual(proc.stdout, "notiz.md:1: leck: heimatpfad\n")

    def test_noreply_und_erfundene_adresse_gehen_durch(self):
        proc = self.pruefe(f"Autor: {NOREPLY}\nKontakt: {ERFUNDENE_ADRESSE}\n")
        self.assertEqual(proc.returncode, 0, proc.stdout)

    def test_fremde_adresse_blockiert(self):
        proc = self.pruefe(f"Kontakt: {FREMDE_ADRESSE}\n")
        self.assertEqual(proc.returncode, 1)
        self.assertEqual(proc.stdout, "notiz.md:1: leck: email\n")

    def test_tailnet_host_und_adresse(self):
        proc = self.pruefe(f"ssh {TAILNET_HOST}\nping {TAILNET_ADRESSE}\n")
        self.assertEqual(proc.returncode, 1)
        self.assertEqual(proc.stdout,
                         "notiz.md:1: leck: tailnet-host\nnotiz.md:2: leck: tailnet-adresse\n")

    def test_adresse_ausserhalb_des_bereichs_geht_durch(self):
        proc = self.pruefe("Version 100.200.1.1 und 100.63.0.1\n")
        self.assertEqual(proc.returncode, 0, proc.stdout)

    def test_pfad_wird_geprueft(self):
        proc = self.pruefe("sauber\n", pfad=f"notizen/{TAILNET_HOST}.md")
        self.assertEqual(proc.returncode, 1)
        self.assertEqual(proc.stdout, f"notizen/{TAILNET_HOST}.md:0: leck: tailnet-host\n")

    def test_binaerdatei_wird_uebersprungen_und_genannt(self):
        proc = self.pruefe(b"\x00\x01" + TOKEN.encode(), pfad="bild.bin")
        self.assertEqual(proc.returncode, 0)
        self.assertIn("übersprungen (binär): bild.bin", proc.stderr)

    def test_verlauf_meldet_fremde_autorenadresse(self):
        repo = neues_repo(self.tmp, {"a.md": "sauber\n"})
        fremd = dict(GIT_ENV, GIT_AUTHOR_EMAIL=FREMDE_ADRESSE)
        git(repo, "commit", "-q", "--allow-empty", "-m", "Beispiel: zweiter Stand", env=fremd)
        self.assertEqual(leck(repo).returncode, 0)
        proc = leck(repo, "--verlauf", "HEAD~1")
        self.assertEqual(proc.returncode, 1)
        self.assertRegex(proc.stdout, r"^[0-9a-f]{12}:autor: leck: email\n$")
        self.assertNotIn(FREMDE_ADRESSE, proc.stdout)

    def test_verlauf_meldet_nachricht_und_laesst_sauberes_durch(self):
        repo = neues_repo(self.tmp, {"a.md": "sauber\n"})
        git(repo, "commit", "-q", "--allow-empty", "-m", "Beispiel: sauberer Stand")
        self.assertEqual(leck(repo, "--verlauf", "HEAD~1").returncode, 0)
        git(repo, "commit", "-q", "--allow-empty", "-m", f"Beispiel\n\nPfad {FREMDER_PFAD}")
        proc = leck(repo, "--verlauf", "HEAD~2")
        self.assertEqual(proc.returncode, 1)
        self.assertRegex(proc.stdout, r"^[0-9a-f]{12}:3: leck: heimatpfad\n$")

    def test_aufruffehler(self):
        repo = neues_repo(self.tmp, {"a.md": "sauber\n"})
        self.assertEqual(leck(repo, "--verlauf", "gibt-es-nicht").returncode, 2)
        kein_repo = tempfile.mkdtemp(dir=self.tmp)
        self.assertEqual(leck(kein_repo).returncode, 2)
        self.assertEqual(leck(repo, "--unbekannt").returncode, 2)


class EinstiegUndHook(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, self.tmp)

    def test_pruefen_ohne_values_bricht_ab(self):
        env = dict(os.environ, VALUES_DIR=os.path.join(self.tmp, "gibt-es-nicht"))
        proc = subprocess.run(["bash", PRUEFEN], capture_output=True, text=True, env=env)
        self.assertNotEqual(proc.returncode, 0)
        self.assertEqual(proc.returncode, 3)
        self.assertIn("values fehlt", proc.stderr)

    def repo_mit_werkzeug(self):
        repo = neues_repo(self.tmp, {"a.md": "sauber\n"})
        shutil.copytree(WERKZEUG, os.path.join(repo, "werkzeug"))
        return repo

    def attrappe_values(self):
        """Ein erfundener values-Checkout, dessen client_terms.py seine Argumente und stdin in eine
        Datei schreibt und mit 0 endet."""
        values = os.path.join(self.tmp, "values")
        os.makedirs(os.path.join(values, "scripts"))
        protokoll = os.path.join(self.tmp, "aufruf.txt")
        with open(os.path.join(values, "scripts", "client_terms.py"), "w") as f:
            f.write("import sys\n"
                    f"with open({protokoll!r}, 'w') as f:\n"
                    "    f.write(' '.join(sys.argv[1:]) + '\\n' + sys.stdin.read())\n")
        return values, protokoll

    def hook_pfad(self, repo):
        return os.path.join(repo, ".git", "hooks", "pre-push")

    def einrichten(self, repo, values):
        env = dict(os.environ, VALUES_DIR=values)
        return subprocess.run(["bash", os.path.join(repo, "werkzeug", "hook-einrichten.sh")],
                              capture_output=True, text=True, env=env)

    def test_hook_ruft_beide_pruefungen_mit_public(self):
        repo = self.repo_mit_werkzeug()
        values, protokoll = self.attrappe_values()
        proc = self.einrichten(repo, values)
        self.assertEqual(proc.returncode, 0, proc.stderr)
        hook = self.hook_pfad(repo)
        self.assertTrue(os.stat(hook).st_mode & stat.S_IXUSR)
        eingabe = "refs/heads/dev abc refs/heads/dev 000\n"
        lauf = subprocess.run([hook, "origin", "beispiel-url"], cwd=repo, input=eingabe,
                              capture_output=True, text=True)
        self.assertEqual(lauf.returncode, 0, lauf.stdout + lauf.stderr)
        with open(protokoll) as f:
            aufruf = f.read()
        self.assertTrue(aufruf.startswith("pre-push --public --repo "), aufruf)
        self.assertIn("origin beispiel-url\n", aufruf)
        self.assertIn(eingabe, aufruf)

    def test_hook_blockiert_bei_leck_vor_values(self):
        repo = self.repo_mit_werkzeug()
        values, protokoll = self.attrappe_values()
        self.assertEqual(self.einrichten(repo, values).returncode, 0)
        with open(os.path.join(repo, "b.md"), "w") as f:
            f.write(f"Kontakt: {FREMDE_ADRESSE}\n")
        git(repo, "add", "b.md")
        git(repo, "commit", "-q", "-m", "Beispiel: Leck")
        lauf = subprocess.run([self.hook_pfad(repo), "origin", "x"], cwd=repo, input="",
                              capture_output=True, text=True)
        self.assertEqual(lauf.returncode, 1)
        self.assertIn("b.md:1: leck: email", lauf.stdout)
        self.assertFalse(os.path.exists(protokoll))

    def test_fremder_hook_bleibt_stehen(self):
        repo = self.repo_mit_werkzeug()
        values, _ = self.attrappe_values()
        hook = self.hook_pfad(repo)
        os.makedirs(os.path.dirname(hook), exist_ok=True)
        with open(hook, "w") as f:
            f.write("#!/bin/sh\necho eigener Beispiel-Hook\n")
        proc = self.einrichten(repo, values)
        self.assertEqual(proc.returncode, 2)
        with open(hook) as f:
            self.assertEqual(f.read(), "#!/bin/sh\necho eigener Beispiel-Hook\n")

    def test_hook_von_values_wird_ersetzt(self):
        repo = self.repo_mit_werkzeug()
        values, _ = self.attrappe_values()
        hook = self.hook_pfad(repo)
        os.makedirs(os.path.dirname(hook), exist_ok=True)
        with open(hook, "w") as f:
            f.write("#!/bin/sh\n# values: client-terms pre-push check\nexit 0\n")
        self.assertEqual(self.einrichten(repo, values).returncode, 0)
        with open(hook) as f:
            self.assertIn("pre-push --public", f.read())

    def test_einrichten_ohne_values_bricht_ab(self):
        repo = self.repo_mit_werkzeug()
        proc = self.einrichten(repo, os.path.join(self.tmp, "gibt-es-nicht"))
        self.assertEqual(proc.returncode, 3)
        self.assertIn("values fehlt", proc.stderr)
        self.assertFalse(os.path.exists(self.hook_pfad(repo)))


if __name__ == "__main__":
    unittest.main()
