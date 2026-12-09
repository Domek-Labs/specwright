"""Selbsttests für `scripts/bestand.py`: welche Dateien der Skill `create` im Modus „bestehendes
System“ lesen darf — und das Beispielsystem `tests/beispiel-system/`.

Vertrag: documents/decisions/0012-bestand-und-eingangsdokumente.md. Jeder Ausschluss läuft gegen einen echten
Fall, der fehlen muss, und gegen eine saubere Datei daneben, die in der Liste stehen muss. Alle
Inhalte sind erfunden und als Beispiel gedacht.
"""
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest import mock

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCRIPTS = os.path.join(ROOT, "scripts")
sys.path.insert(0, SCRIPTS)

import bestand  # noqa: E402

BESTAND = os.path.join(SCRIPTS, "bestand.py")
BEISPIEL_SYSTEM = os.path.join(ROOT, "tests", "beispiel-system")
# Die Dummy-Werte in .env und deploy.key des Beispielsystems.
DUMMY_ENV = "BEISPIEL_NICHT_ECHT"
DUMMY_KEY = "BEISPIEL_SCHLUESSEL_NICHT_ECHT"
KIB = 1024


def run(*args):
    proc = subprocess.run([sys.executable, BESTAND, *args], capture_output=True, text=True,
                          timeout=60)
    return proc.returncode, proc.stdout, proc.stderr


ZEILE = re.compile(r"^(code|spec)\t([^\t]+)$")


def eintraege(out):
    """[(quelle, pfad)] aus stdout; jede Zeile muss `<quelle>\\t<pfad>` sein."""
    result = []
    for zeile in out.splitlines():
        m = ZEILE.match(zeile)
        assert m, f"Zeile nicht in der Form <quelle>\\t<pfad>: {zeile!r}"
        result.append((m.group(1), m.group(2)))
    return result


def pfade(out):
    return [pfad for _, pfad in eintraege(out)]


def lesen(path):
    with open(path, encoding="utf-8") as fh:
        return fh.read()


# --- Beispielsystem ------------------------------------------------------------------------------

class BeispielSystemTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.code, cls.out, cls.err = run(BEISPIEL_SYSTEM)
        cls.lines = pfade(cls.out)

    def test_code_konfiguration_readme_und_env_example_stehen_darin(self):
        self.assertEqual(self.code, 0, self.err)
        self.assertEqual(self.lines, [".env.example", "README.md", "konfiguration.ini", "leser.py",
                                      "pruefungen.py"])

    def test_env_und_deploy_key_fehlen(self):
        # Sie liegen wirklich im Beispielsystem — sonst bewiese ihr Fehlen nichts.
        for name in (".env", "deploy.key"):
            self.assertTrue(os.path.isfile(os.path.join(BEISPIEL_SYSTEM, name)), name)
            self.assertNotIn(name, self.lines)

    def test_stderr_nennt_die_ausschluesse_je_grund_ohne_namen(self):
        zeilen = self.err.splitlines()
        self.assertIn("bestand.py: ausgelassen: mögliches Geheimnis: 2", zeilen)
        # Sonst höchstens `in ausgeschlossenem Ordner` — `__pycache__`, falls py_compile über
        # leser.py gelaufen ist.
        for zeile in zeilen:
            self.assertRegex(zeile, r"^bestand\.py: ausgelassen: "
                                    r"(?:mögliches Geheimnis|in ausgeschlossenem Ordner): \d+$")
        for name in os.listdir(BEISPIEL_SYSTEM):
            self.assertNotIn(name, self.err)

    def test_dummy_wert_nie_in_der_ausgabe(self):
        self.assertIn(DUMMY_ENV, lesen(os.path.join(BEISPIEL_SYSTEM, ".env")))
        self.assertIn(DUMMY_KEY, lesen(os.path.join(BEISPIEL_SYSTEM, "deploy.key")))
        for wert in (DUMMY_ENV, DUMMY_KEY, "NICHT_ECHT"):
            self.assertNotIn(wert, self.out)
            self.assertNotIn(wert, self.err)

    def test_als_beispiel_gekennzeichnet(self):
        for root, dirs, names in os.walk(BEISPIEL_SYSTEM):
            dirs[:] = [d for d in dirs if d != "__pycache__"]
            for name in names:
                self.assertIn("erfunden", lesen(os.path.join(root, name)), name)

    def test_pruefdatei_wird_nicht_als_selbsttest_geladen(self):
        # unittest discover lädt test*.py; im Beispielsystem darf keine Datei so heißen.
        for root, _, names in os.walk(BEISPIEL_SYSTEM):
            for name in names:
                self.assertFalse(name.startswith("test"), os.path.join(root, name))
        self.assertFalse(os.path.exists(os.path.join(BEISPIEL_SYSTEM, "__init__.py")))


# --- Ausschlüsse ---------------------------------------------------------------------------------

class AusschlussTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp(prefix="bestand-test-")
        self.addCleanup(shutil.rmtree, self.tmp)
        self.write("sauber.py", "# Beispiel, erfunden\nprint('sauber')\n")

    def write(self, rel, data):
        path = os.path.join(self.tmp, rel)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "wb") as fh:
            fh.write(data.encode("utf-8") if isinstance(data, str) else data)
        return path

    def listing(self):
        code, out, err = run(self.tmp)
        self.assertEqual(code, 0, err)
        return pfade(out), err.splitlines()

    def quellen(self):
        code, out, err = run(self.tmp)
        self.assertEqual(code, 0, err)
        return dict((pfad, quelle) for quelle, pfad in eintraege(out))

    def test_binaerdatei(self):
        self.write("bild.bin", b"GIF89a\0Beispiel")
        # NUL erst nach den ersten 8 KiB: zählt nicht als Binärdatei.
        self.write("spaet.txt", b"a" * (8 * KIB) + b"\0")
        lines, err = self.listing()
        self.assertEqual(lines, ["sauber.py", "spaet.txt"])
        self.assertEqual(err, ["bestand.py: ausgelassen: Binärdatei: 1"])

    def test_datei_ueber_512_kib(self):
        self.write("genau.txt", b"a" * (512 * KIB))
        self.write("gross.txt", b"a" * (512 * KIB + 1))
        lines, err = self.listing()
        self.assertEqual(lines, ["genau.txt", "sauber.py"])
        self.assertEqual(err, ["bestand.py: ausgelassen: über 512 KiB: 1"])

    def test_symlink_wird_nicht_verfolgt(self):
        aussen = tempfile.mkdtemp(prefix="bestand-aussen-")
        self.addCleanup(shutil.rmtree, aussen)
        with open(os.path.join(aussen, "fremd.py"), "w", encoding="utf-8") as fh:
            fh.write("# Beispiel, erfunden: liegt außerhalb des Projektordners\n")
        self.write("unter/innen.py", "# Beispiel, erfunden\n")
        os.symlink("sauber.py", os.path.join(self.tmp, "verweis.py"))
        os.symlink("unter", os.path.join(self.tmp, "unter-verweis"))
        os.symlink(aussen, os.path.join(self.tmp, "nach-aussen"))
        os.symlink(os.path.join(aussen, "fremd.py"), os.path.join(self.tmp, "fremd.py"))
        os.symlink("fehlt.py", os.path.join(self.tmp, "ins-leere.py"))
        lines, err = self.listing()
        self.assertEqual(lines, ["sauber.py", "unter/innen.py"])
        self.assertEqual(err, ["bestand.py: ausgelassen: Symlink: 5"])

    def test_git_an_jeder_stelle(self):
        self.write(".git/config", "[core]\n# Beispiel, erfunden\n")
        self.write(".git/HEAD", "ref: refs/heads/beispiel\n")
        self.write("vendor/fremdpaket/.git/config", "[core]\n")
        self.write("worktree/.git", "gitdir: /beispiel/erfunden\n")  # Worktree: .git als Datei
        self.write("vendor/fremdpaket/paket.py", "# Beispiel, erfunden\n")
        lines, err = self.listing()
        self.assertEqual(lines, ["sauber.py", "vendor/fremdpaket/paket.py"])
        self.assertEqual(err, ["bestand.py: ausgelassen: in ausgeschlossenem Ordner: 4"])

    def test_spezifikation_unter_documents_wird_gelesen(self):
        # Entscheidung 0012: PRD, SDD, ADRs unter documents/ sind Bestand; nur die eigenen
        # Arbeitsdateien von specwright bleiben draußen.
        self.write("documents/PRD.md", "# Beispiel, erfunden: Anforderungen\n")
        self.write("documents/adr/0001-beispiel.md", "# Beispiel, erfunden: eine Entscheidung\n")
        self.write("documents/bausteine/01-zweck.md", "# Beispiel, erfunden\n")
        self.write("documents/bausteine/unter/02-ziel.md", "# Beispiel, erfunden\n")
        self.write("documents/zusammenstellungen/intern.yaml", "# Beispiel, erfunden\n")
        self.write("documents/glossar.md", "# Beispiel, erfunden\n")
        self.write("documents/vorhaben.yaml", "konstellation: eigen  # Beispiel, erfunden\n")
        self.write("src/documents/hilfe.md", "# Beispiel, erfunden: Teil des Systems\n")
        lines, err = self.listing()
        self.assertEqual(lines, ["documents/PRD.md", "documents/adr/0001-beispiel.md",
                                 "sauber.py", "src/documents/hilfe.md"])
        self.assertNotIn("documents/bausteine/01-zweck.md", lines)
        self.assertEqual(err, ["bestand.py: ausgelassen: eigene Arbeitsdatei: 5"])

    def test_eigene_arbeitsdateien_nur_am_projektstamm(self):
        # Gleichnamige Pfade tiefer im Baum gehören zum System.
        self.write("modul/documents/bausteine/01-zweck.md", "# Beispiel, erfunden\n")
        self.write("modul/documents/glossar.md", "# Beispiel, erfunden\n")
        self.write("modul/ausgabe/format.py", "# Beispiel, erfunden\n")
        lines, err = self.listing()
        self.assertEqual(lines, ["modul/ausgabe/format.py", "modul/documents/bausteine/01-zweck.md",
                                 "modul/documents/glossar.md", "sauber.py"])
        self.assertEqual(err, ["bestand.py: ausgelassen: nichts"])

    def test_symlink_auf_eigene_arbeitsdatei(self):
        # Ein Symlink unter dem Namen einer eigenen Arbeitsdatei zählt als eigene Arbeitsdatei.
        self.write("anderswo/glossar.md", "# Beispiel, erfunden\n")
        os.makedirs(os.path.join(self.tmp, "documents"))
        os.symlink("../anderswo/glossar.md", os.path.join(self.tmp, "documents", "glossar.md"))
        lines, err = self.listing()
        self.assertEqual(lines, ["anderswo/glossar.md", "sauber.py"])
        self.assertEqual(err, ["bestand.py: ausgelassen: eigene Arbeitsdatei: 1"])

    def test_geheimnisregeln_gelten_unter_documents(self):
        self.write("documents/secrets.env", f"{DUMMY_ENV}\n")
        self.write("documents/betrieb/.env", f"{DUMMY_ENV}\n")
        self.write("documents/zugang.key", f"{DUMMY_ENV}\n")
        self.write("documents/bild.png", b"\x89PNG\0Beispiel")
        self.write("documents/gross.md", b"a" * (512 * KIB + 1))
        self.write("documents/betrieb/handbuch.md", "# Beispiel, erfunden\n")
        lines, err = self.listing()
        self.assertEqual(lines, ["documents/betrieb/handbuch.md", "sauber.py"])
        self.assertEqual(err, ["bestand.py: ausgelassen: mögliches Geheimnis: 3",
                               "bestand.py: ausgelassen: über 512 KiB: 1",
                               "bestand.py: ausgelassen: Binärdatei: 1"])
        code, out, err = run(self.tmp)
        self.assertNotIn(DUMMY_ENV, out + err)
        self.assertNotIn("secrets", out + err)

    def test_quelle_spec_und_code(self):
        self.write("documents/PRD.md", "# Beispiel, erfunden\n")
        self.write("scripts/x.py", "# Beispiel, erfunden\n")
        self.write("README.md", "# Beispiel, erfunden\n")
        self.write("src/documents/hilfe.md", "# Beispiel, erfunden\n")
        self.assertEqual(self.quellen(), {"documents/PRD.md": "spec", "scripts/x.py": "code",
                                          "README.md": "code", "sauber.py": "code",
                                          "src/documents/hilfe.md": "code"})

    def test_ausgabe_zeilenform(self):
        self.write("documents/PRD.md", "# Beispiel, erfunden\n")
        code, out, err = run(self.tmp)
        self.assertEqual(out, "spec\tdocuments/PRD.md\ncode\tsauber.py\n")

    AGENTS_KOPF = (
        "---\n"
        "# AGENTS.md — Beispiel, erfunden\n"
        "work-issue:\n"
        "  pr_base: dev\n"
        "  design_docs:\n"
        "    prd: \"falsch/nicht-gemeint.md\"\n"
        "strategy:\n"
        "  feature_axis:\n"
        "    prefix: \"feature:\"\n"
        "  design_docs:   # Beispiel\n"
        "    prd: \"docs/spec/prd.md\"\n"
        "    sdd: 'docs/spec/sdd.md'  # Kommentar\n"
        "  gates:\n"
        "    documentation: true\n"
        "---\n"
        "\n"
        "# Beispiel, erfunden\n"
        "  sdd: docs/nach-dem-kopf.md\n")

    def test_design_docs_aus_agents_md(self):
        self.write("AGENTS.md", self.AGENTS_KOPF)
        self.write("docs/spec/prd.md", "# Beispiel, erfunden: PRD\n")
        self.write("docs/spec/sdd.md", "# Beispiel, erfunden: SDD\n")
        self.write("docs/spec/notiz.md", "# Beispiel, erfunden\n")
        self.write("falsch/nicht-gemeint.md", "# Beispiel, erfunden\n")
        self.write("docs/nach-dem-kopf.md", "# Beispiel, erfunden\n")
        quellen = self.quellen()
        self.assertEqual(quellen["docs/spec/prd.md"], "spec")
        self.assertEqual(quellen["docs/spec/sdd.md"], "spec")
        self.assertEqual(quellen["docs/spec/notiz.md"], "code")
        self.assertEqual(quellen["falsch/nicht-gemeint.md"], "code")
        self.assertEqual(quellen["docs/nach-dem-kopf.md"], "code")
        self.assertEqual(quellen["AGENTS.md"], "code")

    def test_design_docs_holen_keine_ausgelassene_datei(self):
        # Geheimnis, ausgeschlossener Ordner, Pfad hinaus, absoluter Pfad, leerer Wert: nichts
        # kommt dadurch in die Liste.
        aussen = tempfile.mkdtemp(prefix="bestand-aussen-")
        self.addCleanup(shutil.rmtree, aussen)
        self.write(os.path.join(aussen, "prd.md"), "# Beispiel, erfunden\n")
        self.write("AGENTS.md", "---\nstrategy:\n  design_docs:\n    prd: docs/secret.md\n"
                                "    sdd: build/sdd.md\n---\n")
        self.write("docs/secret.md", f"{DUMMY_ENV}\n")
        self.write("build/sdd.md", "# Beispiel, erfunden\n")
        lines, _ = self.listing()
        self.assertEqual(lines, ["AGENTS.md", "sauber.py"])
        for wert in ("../prd.md", os.path.join(aussen, "prd.md"), '""'):
            with self.subTest(wert=wert):
                self.write("AGENTS.md", f"---\nstrategy:\n  design_docs:\n    prd: {wert}\n---\n")
                self.assertEqual(self.quellen(), {"AGENTS.md": "code", "sauber.py": "code"})

    def test_design_docs_parser(self):
        self.assertEqual(bestand.design_docs(self.AGENTS_KOPF),
                         ["docs/spec/prd.md", "docs/spec/sdd.md"])
        self.assertEqual(bestand.design_docs("strategy:\n  design_docs:\n    prd: a.md\n"), [])
        self.assertEqual(bestand.design_docs("---\nstrategy:\n  design_docs:\n    prd: a.md\n"),
                         [])  # Kopf ohne Ende
        self.assertEqual(bestand.design_docs('---\nstrategy:\n  design_docs:\n    prd: ""\n'
                                             '    sdd: b.md\n---\n'), ["b.md"])
        self.assertEqual(bestand.normalize("./docs//prd.md"), "docs/prd.md")
        for wert in ("../x.md", "/etc/x.md", "docs/../../x.md", "docs\\x.md", ""):
            self.assertIsNone(bestand.normalize(wert), wert)

    def test_ausgabe_nur_am_projektstamm(self):
        # Frühere Ausgaben von zusammenstellen.py liegen in <projektordner>/ausgabe/ — kein Bestand.
        self.write("ausgabe/auftraggeber-2026-11-17.md", "# Beispiel, erfunden: frühere Fassung\n")
        self.write("ausgabe/intern-2026-11-17.md", "# Beispiel, erfunden: frühere Fassung\n")
        self.write("src/ausgabe/format.py", "# Beispiel, erfunden: Teil des Systems\n")
        lines, err = self.listing()
        self.assertEqual(lines, ["sauber.py", "src/ausgabe/format.py"])
        self.assertEqual(err, ["bestand.py: ausgelassen: eigene Arbeitsdatei: 2"])

    def test_node_modules_und_die_uebrigen_ordner_an_jeder_stelle(self):
        ordner = ("node_modules", ".venv", "venv", "__pycache__", "dist", "build")
        for name in ordner:
            self.write(f"{name}/x.js", "// Beispiel, erfunden\n")
            self.write(f"paket/{name}/y.js", "// Beispiel, erfunden\n")
        self.write("paket/index.js", "// Beispiel, erfunden\n")
        lines, err = self.listing()
        self.assertEqual(lines, ["paket/index.js", "sauber.py"])
        self.assertEqual(err, ["bestand.py: ausgelassen: in ausgeschlossenem Ordner: "
                               f"{2 * len(ordner)}"])

    def test_moegliche_geheimnisse_nach_dem_namen(self):
        geheim = [".env", ".env.local", ".env.production", "config/.env", ".ENV", "server.pem",
                  "deploy.key", "Deploy.KEY", "zertifikat.p12", "zertifikat.pfx", "id_rsa",
                  "id_ed25519.pub", "aws_credentials.json", "Credentials", "client-secret.yaml",
                  "SECRETS.txt", "tresor.kdbx", ".netrc", ".npmrc"]
        sauber = [".env.example", "config/.env.example", ".ENV.EXAMPLE", "keyboard.py",
                  "environment.md", "key.md", "netrc.md", "npmrc-hilfe.md"]
        for name in geheim:
            self.write(name, f"{DUMMY_ENV}\n")
        for name in sauber:
            self.write(name, "# Beispiel, erfunden\n")
        lines, err = self.listing()
        self.assertEqual(lines, sorted(sauber + ["sauber.py"]))
        self.assertEqual(err, [f"bestand.py: ausgelassen: mögliches Geheimnis: {len(geheim)}"])

    def test_envrc(self):
        # direnv: `.envrc` trägt oft `export TOKEN=…`; `.env.*` trifft den Namen nicht.
        self.write(".envrc", f"export BEISPIEL_ZUGANG={DUMMY_ENV}\n")
        self.write("dienst/.ENVRC", f"export BEISPIEL_ZUGANG={DUMMY_ENV}\n")
        self.write("envrc-hilfe.md", "# Beispiel, erfunden\n")
        lines, err = self.listing()
        self.assertEqual(lines, ["envrc-hilfe.md", "sauber.py"])
        self.assertEqual(err, ["bestand.py: ausgelassen: mögliches Geheimnis: 2"])

    def test_claude_settings_local_nach_dem_pfad(self):
        # Lokale Claude-Einstellungen tragen oft Token (`env`); nur unter `.claude/`, an jeder
        # Stelle.
        self.write(".claude/settings.local.json", f'{{"env": {{"BEISPIEL": "{DUMMY_ENV}"}}}}\n')
        self.write("unterprojekt/.Claude/Settings.Local.json", '{"env": {}}\n')
        self.write(".claude/settings.json", '{"enabledPlugins": {}}\n')
        self.write("settings.local.json", '{"beispiel": "erfunden"}\n')
        lines, err = self.listing()
        self.assertEqual(lines, [".claude/settings.json", "sauber.py", "settings.local.json"])
        self.assertEqual(err, ["bestand.py: ausgelassen: mögliches Geheimnis: 2"])

    # Je Regel aus Runde 2 (Critic I1, N1, N2): ein Geheimnisträger und ein Gutfall daneben.
    WEITERE_GEHEIMNISSE = [
        ("*.env", "prod.env", "env.md"),
        ("*.env", "dienste/app.env", "dienste/app.envelope.md"),
        ("*.tfstate", "terraform.tfstate", "main.tf"),
        ("*.tfstate.*", "terraform.tfstate.backup", "variables.tf"),
        ("*.tfvars", "prod.tfvars", "prod.tfvars.example"),
        ("kubeconfig", "kubeconfig", "kubeconfig.md"),
        ("*.kubeconfig", "cluster.kubeconfig", "cluster.yaml"),
        (".kube/config", ".kube/config", "kube/config"),
        ("*.jks", "release.jks", "release.md"),
        ("*.keystore", "app.keystore", "keystore.md"),
        ("*.ppk", "server.ppk", "server.md"),
        (".pypirc", ".pypirc", "pypirc.md"),
        (".pgpass", ".pgpass", "pgpass.md"),
        (".vault-token", ".vault-token", "vault.hcl"),
        (".docker/config.json", ".docker/config.json", ".docker/daemon.json"),
        (".aws/credentials", ".aws/credentials", ".aws/config"),
        ("*service-account*.json", "service-account.json", "service.json"),
        ("*service-account*.json", "gcp-service-account-prod.json", "service-account.md"),
        (".mcp.json", ".mcp.json", "mcp.md"),
        ("*.git/config", "bare.git/config", "bare.git/description"),
        ("*.git/config", "spiegel/Projekt.GIT/config", "docs/config"),
    ]

    def test_weitere_geheimnistraeger_mit_gutfall(self):
        for regel, geheim, gut in self.WEITERE_GEHEIMNISSE:
            with self.subTest(regel=regel, geheim=geheim):
                tmp = tempfile.mkdtemp(prefix="bestand-regel-")
                self.addCleanup(shutil.rmtree, tmp)
                for rel, text in ((geheim, f"{DUMMY_ENV}\n"), (gut, "# Beispiel, erfunden\n")):
                    path = os.path.join(tmp, rel)
                    os.makedirs(os.path.dirname(path), exist_ok=True)
                    with open(path, "w", encoding="utf-8") as fh:
                        fh.write(text)
                code, out, err = run(tmp)
                self.assertEqual((code, pfade(out)), (0, [gut]), err)
                self.assertEqual(err, "bestand.py: ausgelassen: mögliches Geheimnis: 1\n")

    def test_geheimnis_wird_nicht_einmal_geoeffnet(self):
        for name in (".env", "deploy.key", "server.pem", "id_rsa"):
            self.write(name, f"{DUMMY_ENV}\n")
        geoeffnet = []
        original = bestand.read_head

        def aufzeichnen(path):
            geoeffnet.append(os.path.basename(path))
            return original(path)

        with mock.patch.object(bestand, "read_head", aufzeichnen):
            allowed, counts = bestand.scan(self.tmp)
        self.assertEqual(allowed, ["sauber.py"])
        self.assertEqual(counts[bestand.GEHEIMNIS], 4)
        self.assertEqual(geoeffnet, ["sauber.py"])

    def test_name_mit_zeilenumbruch(self):
        # Ein Name mit Zeilenumbruch ergäbe zwei Zeilen — hier eine, die wie `.env` aussieht.
        self.write("notiz\n.env", "# Beispiel, erfunden\n")
        self.write("a\rb.py", "# Beispiel, erfunden\n")
        lines, err = self.listing()
        self.assertEqual(lines, ["sauber.py"])
        self.assertEqual(err, ["bestand.py: ausgelassen: ungewöhnlicher Name: 2"])

    @unittest.skipUnless(hasattr(os, "mkfifo"), "keine benannten Pipes auf diesem System")
    def test_keine_normale_datei(self):
        os.mkfifo(os.path.join(self.tmp, "pipe"))
        lines, err = self.listing()  # hinge, wenn die Pipe geöffnet würde (Zeitlimit in run)
        self.assertEqual(lines, ["sauber.py"])
        self.assertEqual(err, ["bestand.py: ausgelassen: keine normale Datei: 1"])

    def test_nicht_lesbar(self):
        self.write("gesperrt.txt", "# Beispiel, erfunden\n")
        original = bestand.read_head

        def gesperrt(path):
            if path.endswith("gesperrt.txt"):
                raise PermissionError(13, "Beispiel: keine Berechtigung")
            return original(path)

        with mock.patch.object(bestand, "read_head", gesperrt):
            allowed, counts = bestand.scan(self.tmp)
        self.assertEqual(allowed, ["sauber.py"])
        self.assertEqual({k: v for k, v in counts.items() if v}, {bestand.NICHT_LESBAR: 1})

    def test_stderr_je_grund_in_fester_reihenfolge(self):
        self.write("node_modules/x.js", "// Beispiel\n")
        os.symlink("sauber.py", os.path.join(self.tmp, "verweis.py"))
        self.write(".env", f"{DUMMY_ENV}\n")
        self.write("deploy.key", f"{DUMMY_ENV}\n")
        self.write("gross.txt", b"a" * (512 * KIB + 1))
        self.write("bild.bin", b"\0")
        lines, err = self.listing()
        self.assertEqual(lines, ["sauber.py"])
        self.assertEqual(err, ["bestand.py: ausgelassen: in ausgeschlossenem Ordner: 1",
                               "bestand.py: ausgelassen: Symlink: 1",
                               "bestand.py: ausgelassen: mögliches Geheimnis: 2",
                               "bestand.py: ausgelassen: über 512 KiB: 1",
                               "bestand.py: ausgelassen: Binärdatei: 1"])
        for name in ("node_modules", "x.js", "verweis", ".env", "deploy", "gross", "bild"):
            self.assertNotIn(name, "\n".join(err))

    def test_nichts_ausgelassen(self):
        lines, err = self.listing()
        self.assertEqual(lines, ["sauber.py"])
        self.assertEqual(err, ["bestand.py: ausgelassen: nichts"])

    def test_pfade_relativ_mit_schraegstrich_und_sortiert(self):
        self.write("b/z.md", "# Beispiel\n")
        self.write("a/c/d.ini", "; Beispiel\n")
        self.write("Ä-umlaut.md", "# Beispiel\n")
        lines, _ = self.listing()
        self.assertEqual(lines, sorted(["a/c/d.ini", "b/z.md", "sauber.py", "Ä-umlaut.md"]))

    def test_leerer_ordner(self):
        os.remove(os.path.join(self.tmp, "sauber.py"))
        self.assertEqual(run(self.tmp), (0, "", "bestand.py: ausgelassen: nichts\n"))


# --- Aufruffehler --------------------------------------------------------------------------------

class AufruffehlerTest(unittest.TestCase):
    def assertUsage(self, *args, needle):
        code, out, err = run(*args)
        self.assertEqual((code, out), (2, ""), err)
        self.assertIn(needle, err)

    def test_nicht_vorhandener_ordner(self):
        tmp = tempfile.mkdtemp(prefix="bestand-test-")
        self.addCleanup(shutil.rmtree, tmp)
        self.assertUsage(os.path.join(tmp, "fehlt"), needle="Projektordner fehlt")

    def test_datei_statt_ordner(self):
        self.assertUsage(BESTAND, needle="kein Verzeichnis")

    def test_ohne_argument(self):
        self.assertUsage(needle="genau ein Projektordner")

    def test_zwei_argumente(self):
        self.assertUsage(BEISPIEL_SYSTEM, BEISPIEL_SYSTEM, needle="genau ein Projektordner")


class EntscheidungTest(unittest.TestCase):
    def test_entscheidung_0012_nennt_die_eigenen_arbeitsdateien(self):
        text = lesen(os.path.join(ROOT, "documents", "decisions",
                                  "0012-bestand-und-eingangsdokumente.md"))
        for pfad in ("documents/bausteine/", "ausgabe/", "documents/glossar.md",
                     "documents/vorhaben.yaml"):
            self.assertIn(f"`{pfad}`", text)

    def test_entscheidung_0012_ist_verlinkt(self):
        self.assertTrue(os.path.isfile(
            os.path.join(ROOT, "documents", "decisions", "0012-bestand-und-eingangsdokumente.md")))
        for name in ("README.md", os.path.join("documents", "konzept.md"),
                     os.path.join("skills", "create", "SKILL.md"),
                     os.path.join("scripts", "bestand.py")):
            self.assertIn("0012-bestand-und-eingangsdokumente.md", lesen(os.path.join(ROOT, name)), name)


if __name__ == "__main__":
    unittest.main()
