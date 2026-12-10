"""Selbsttests für die Leckprüfung: `werkzeug/leckpruefung.py` (allgemeine Regeln),
`werkzeug/pruefen.sh` (lokaler Einstieg) und `werkzeug/hook-einrichten.sh` (pre-push-Hook).

Vertrag: documents/decisions/0021-leckpruefung.md. Jede Regel läuft gegen einen echten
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

    def repo_mit_werkzeug(self):
        repo = neues_repo(self.tmp, {"a.md": "sauber\n"})
        shutil.copytree(WERKZEUG, os.path.join(repo, "werkzeug"),
                        ignore=shutil.ignore_patterns("__pycache__"))
        git(repo, "add", "-A")
        git(repo, "commit", "-q", "-m", "Beispiel: Werkzeug")
        return repo

    def leck_einpflanzen(self, repo):
        with open(os.path.join(repo, "b.md"), "w") as f:
            f.write(f"Kontakt: {FREMDE_ADRESSE}\n")
        git(repo, "add", "b.md")
        git(repo, "commit", "-q", "-m", "Beispiel: Leck")

    def pruefen(self, repo):
        return subprocess.run(["bash", os.path.join(repo, "werkzeug", "pruefen.sh")],
                              capture_output=True, text=True)

    def hook_pfad(self, repo):
        return os.path.join(repo, ".git", "hooks", "pre-push")

    def einrichten(self, repo):
        return subprocess.run(["bash", os.path.join(repo, "werkzeug", "hook-einrichten.sh")],
                              capture_output=True, text=True)

    def hook_laufen(self, repo):
        return subprocess.run([self.hook_pfad(repo), "origin", "beispiel-url"], cwd=repo,
                              input="refs/heads/dev abc refs/heads/dev 000\n",
                              capture_output=True, text=True)

    def test_pruefen_sauber(self):
        proc = self.pruefen(self.repo_mit_werkzeug())
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        self.assertEqual(proc.stdout, "")

    def test_pruefen_blockiert_bei_leck(self):
        repo = self.repo_mit_werkzeug()
        self.leck_einpflanzen(repo)
        proc = self.pruefen(repo)
        self.assertEqual(proc.returncode, 1)
        self.assertEqual(proc.stdout, "b.md:1: leck: email\n")

    def test_pruefen_dieses_repo_ist_sauber(self):
        proc = subprocess.run(["bash", PRUEFEN], capture_output=True, text=True)
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)

    def test_hook_laesst_sauberen_push_durch(self):
        repo = self.repo_mit_werkzeug()
        proc = self.einrichten(repo)
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertTrue(os.stat(self.hook_pfad(repo)).st_mode & stat.S_IXUSR)
        lauf = self.hook_laufen(repo)
        self.assertEqual(lauf.returncode, 0, lauf.stdout + lauf.stderr)

    def test_hook_blockiert_bei_leck(self):
        repo = self.repo_mit_werkzeug()
        self.assertEqual(self.einrichten(repo).returncode, 0)
        self.leck_einpflanzen(repo)
        lauf = self.hook_laufen(repo)
        self.assertEqual(lauf.returncode, 1)
        self.assertIn("b.md:1: leck: email", lauf.stdout)

    def test_hook_ruft_nur_dieses_repo(self):
        repo = self.repo_mit_werkzeug()
        self.assertEqual(self.einrichten(repo).returncode, 0)
        with open(self.hook_pfad(repo)) as f:
            inhalt = f.read()
        self.assertIn('"$repo/werkzeug/leckpruefung.py"', inhalt)
        self.assertNotIn("HOME", inhalt)
        self.assertNotIn("~", inhalt)

    def test_eigener_hook_wird_ersetzt(self):
        repo = self.repo_mit_werkzeug()
        self.assertEqual(self.einrichten(repo).returncode, 0)
        proc = self.einrichten(repo)
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertEqual(self.hook_laufen(repo).returncode, 0)

    def test_fremder_hook_bleibt_stehen(self):
        repo = self.repo_mit_werkzeug()
        hook = self.hook_pfad(repo)
        os.makedirs(os.path.dirname(hook), exist_ok=True)
        with open(hook, "w") as f:
            f.write("#!/bin/sh\necho eigener Beispiel-Hook\n")
        proc = self.einrichten(repo)
        self.assertEqual(proc.returncode, 2)
        with open(hook) as f:
            self.assertEqual(f.read(), "#!/bin/sh\necho eigener Beispiel-Hook\n")


if __name__ == "__main__":
    unittest.main()
