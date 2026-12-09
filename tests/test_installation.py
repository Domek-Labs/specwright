"""Selbsttests der Installation: Marktplatz-Manifest und Abschnitt „Installation“ der README.

Das Repository ist zugleich ein Marktplatz (`.claude-plugin/marketplace.json`) mit genau einem
Plugin; der Aufruf lautet `specwright@specwright`. Jede Prüfung ist eine Funktion, die Befunde
liefert; sie läuft gegen die echten Dateien (keine Befunde) und gegen erfundene, fehlerhafte
Beispiele (Befund erwartet). Pfade in den Beispielen sind erfunden.
"""
import glob
import json
import os
import re
import tempfile
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MARKTPLATZ = os.path.join(ROOT, ".claude-plugin", "marketplace.json")
PLUGIN = os.path.join(ROOT, ".claude-plugin", "plugin.json")
README = os.path.join(ROOT, "README.md")

MARKTPLATZ_NAME = "specwright"
AUFRUF = "specwright@" + MARKTPLATZ_NAME
GITHUB_REPO = "Domek-Labs/specwright"

_JSON_BLOCK = re.compile(r"^```json\n(.*?)^```[ \t]*$", re.M | re.S)
_CLI_ZEILE = re.compile(r"claude plugin (?:install|marketplace add) [^`\n]*")


def lies(pfad):
    with open(pfad, encoding="utf-8") as fh:
        return fh.read()


def plugin_name():
    return json.loads(lies(PLUGIN))["name"]


# --- Marktplatz --------------------------------------------------------------------------------

def befunde_marktplatz(text, name):
    """Befunde zu marketplace.json: gültiges JSON, Marktplatz `specwright`, genau ein Plugin, und
    dessen Name ist `name` (der Name aus plugin.json)."""
    try:
        daten = json.loads(text)
    except json.JSONDecodeError as fehler:
        return [f"kein gültiges JSON: {fehler}"]
    if not isinstance(daten, dict):
        return ["kein JSON-Objekt"]
    befunde = []
    if daten.get("name") != MARKTPLATZ_NAME:
        befunde.append(f"Marktplatzname {daten.get('name')!r}, erwartet {MARKTPLATZ_NAME!r}")
    plugins = daten.get("plugins")
    if not isinstance(plugins, list) or len(plugins) != 1 or not isinstance(plugins[0], dict):
        befunde.append("nicht genau ein Plugin-Eintrag")
    elif plugins[0].get("name") != name:
        befunde.append(f"Pluginname {plugins[0].get('name')!r}, plugin.json sagt {name!r}")
    return befunde


def quellordner(eintrag, wurzel):
    """Ordner, auf den die Quelle eines Plugin-Eintrags zeigt — relativ zur Marktplatz-Wurzel, dem
    Ordner, der `.claude-plugin/` enthält. None, wenn die Quelle kein relativer Pfad `./…` ist."""
    quelle = eintrag.get("source")
    if not isinstance(quelle, str) or not quelle.startswith("./"):
        return None
    return os.path.normpath(os.path.join(wurzel, quelle))


def befunde_quelle(ordner):
    """Befunde zum Quellordner: er enthält `.claude-plugin/plugin.json` und `skills/*/SKILL.md`."""
    if ordner is None:
        return ["Quelle ist kein relativer Pfad `./…`"]
    befunde = []
    if not os.path.isfile(os.path.join(ordner, ".claude-plugin", "plugin.json")):
        befunde.append(f"{ordner}: keine .claude-plugin/plugin.json")
    if not glob.glob(os.path.join(ordner, "skills", "*", "SKILL.md")):
        befunde.append(f"{ordner}: keine skills/*/SKILL.md")
    return befunde


# --- README ------------------------------------------------------------------------------------

def abschnitt(text, kopf):
    """Text des Abschnitts `## <kopf>` bis zur nächsten Überschrift zweiter Ebene."""
    teile = text.split(f"\n## {kopf}\n", 1)
    if len(teile) != 2:
        raise AssertionError(f"Abschnitt '## {kopf}' fehlt")
    return re.split(r"\n## ", teile[1], maxsplit=1)[0]


def absatz(text, anfang):
    """Der Absatz (bis zur nächsten Leerzeile), der mit `anfang` beginnt, auf eine Zeile gebracht."""
    for teil in re.split(r"\n[ \t]*\n", text):
        if teil.lstrip().startswith(anfang):
            return " ".join(teil.split())
    raise AssertionError(f"kein Absatz beginnt mit {anfang!r}")


def json_bloecke(text):
    """Inhalte aller Codeblöcke mit ```json in `text`."""
    return [m.group(1) for m in _JSON_BLOCK.finditer(text)]


def befunde_block(block):
    """Befunde zu einem JSON-Block für `.claude/settings.json`: parsbar, `enabledPlugins` schaltet
    `specwright@specwright` ein, `extraKnownMarketplaces` führt genau den Marktplatz `specwright`."""
    try:
        daten = json.loads(block)
    except json.JSONDecodeError as fehler:
        return [f"kein gültiges JSON: {fehler}"]
    if not isinstance(daten, dict):
        return ["kein JSON-Objekt"]
    befunde = []
    aktiv = daten.get("enabledPlugins")
    if not isinstance(aktiv, dict) or aktiv.get(AUFRUF) is not True:
        befunde.append(f"enabledPlugins schaltet {AUFRUF} nicht ein")
    marktplaetze = daten.get("extraKnownMarketplaces")
    if not isinstance(marktplaetze, dict) or list(marktplaetze) != [MARKTPLATZ_NAME]:
        befunde.append(f"extraKnownMarketplaces führt nicht genau {MARKTPLATZ_NAME!r}")
    return befunde


def quelle_im_block(block):
    """Das `source`-Objekt des Marktplatzes `specwright` in einem gültigen Block, sonst {}."""
    try:
        eintrag = json.loads(block)["extraKnownMarketplaces"][MARKTPLATZ_NAME]["source"]
    except (json.JSONDecodeError, KeyError, TypeError):
        return {}
    return eintrag if isinstance(eintrag, dict) else {}


def befunde_cli(text):
    """Jede Zeile `claude plugin install …` oder `claude plugin marketplace add …` trägt
    `--scope project` — ohne die Angabe landet sie in den Einstellungen des Nutzers, also global."""
    return [f"ohne --scope project: {zeile.strip()}" for zeile in _CLI_ZEILE.findall(text)
            if "--scope project" not in zeile]


# --- die Regeln selbst, an erfundenen Beispielen -----------------------------------------------

GUTER_BLOCK = """{
  "extraKnownMarketplaces": {
    "specwright": {"source": {"source": "directory", "path": "/home/beispiel/specwright"}}
  },
  "enabledPlugins": {"specwright@specwright": true}
}
"""

GUTER_MARKTPLATZ = """{
  "name": "specwright",
  "owner": {"name": "Beispiel"},
  "plugins": [{"name": "specwright", "source": "./"}]
}
"""


class RegelTest(unittest.TestCase):
    """Jede Prüfung blockiert einen echten Verstoß und lässt einen sauberen Text durch."""

    def test_marktplatz_sauber(self):
        self.assertEqual(befunde_marktplatz(GUTER_MARKTPLATZ, "specwright"), [])

    def test_marktplatz_verstoesse(self):
        for text in (GUTER_MARKTPLATZ.replace('"name": "specwright", "source"',
                                              '"name": "specwrite", "source"'),
                     GUTER_MARKTPLATZ.replace('"name": "specwright",\n', '"name": "anders",\n'),
                     GUTER_MARKTPLATZ.replace('"./"}]', '"./"},]'),
                     GUTER_MARKTPLATZ.replace("}]", '}, {"name": "zweites", "source": "./b"}]'),
                     '{"name": "specwright", "plugins": []}',
                     "[]"):
            self.assertTrue(befunde_marktplatz(text, "specwright"), text)

    def test_quelle_sauber_und_verstoesse(self):
        with tempfile.TemporaryDirectory() as tmp:
            os.makedirs(os.path.join(tmp, ".claude-plugin"))
            self.assertEqual(len(befunde_quelle(tmp)), 2)
            with open(os.path.join(tmp, ".claude-plugin", "plugin.json"), "w") as fh:
                fh.write("{}")
            self.assertEqual(len(befunde_quelle(tmp)), 1)
            os.makedirs(os.path.join(tmp, "skills", "beispiel"))
            with open(os.path.join(tmp, "skills", "beispiel", "SKILL.md"), "w") as fh:
                fh.write("---\nname: beispiel\n---\n")
            self.assertEqual(befunde_quelle(tmp), [])
            self.assertEqual(quellordner({"source": "./"}, tmp), os.path.normpath(tmp))
            self.assertEqual(befunde_quelle(quellordner({"source": "./fehlt"}, tmp)),
                             [f"{os.path.join(tmp, 'fehlt')}: keine .claude-plugin/plugin.json",
                              f"{os.path.join(tmp, 'fehlt')}: keine skills/*/SKILL.md"])
        self.assertIsNone(quellordner({"source": {"source": "github", "repo": "a/b"}}, ROOT))
        self.assertTrue(befunde_quelle(None))

    def test_block_sauber(self):
        self.assertEqual(befunde_block(GUTER_BLOCK), [])
        self.assertEqual(quelle_im_block(GUTER_BLOCK)["source"], "directory")

    def test_block_verstoesse(self):
        for block in (GUTER_BLOCK.replace('"/home/beispiel/specwright"}}', '"/home/beispiel"}},'),
                      GUTER_BLOCK.replace("true", "false"),
                      GUTER_BLOCK.replace('"specwright@specwright"', '"specwright@anders"'),
                      GUTER_BLOCK.replace('"specwright": {"source"', '"anders": {"source"'),
                      '{"enabledPlugins": {"specwright@specwright": true}}',
                      "[]"):
            self.assertTrue(befunde_block(block), block)

    def test_absatz(self):
        text = "Vorher.\n\n**Kopf:** erste\nzweite Zeile.\n  \nDanach.\n"
        self.assertEqual(absatz(text, "**Kopf:**"), "**Kopf:** erste zweite Zeile.")
        with self.assertRaises(AssertionError):
            absatz(text, "**Fehlt:**")

    def test_json_bloecke_findet_nur_json(self):
        text = "```json\n{\"a\": 1}\n```\n\n```\nclaude plugin list\n```\n```json\n[]\n```\n"
        self.assertEqual(json_bloecke(text), ['{"a": 1}\n', "[]\n"])

    def test_cli_sauber_und_verstoesse(self):
        self.assertEqual(befunde_cli("claude plugin install specwright@specwright --scope project\n"
                                     "claude plugin uninstall specwright@specwright\n"), [])
        self.assertEqual(befunde_cli("claude plugin marketplace add Domek-Labs/specwright\n"
                                     "claude plugin install specwright@specwright --scope user\n"),
                         ["ohne --scope project: claude plugin marketplace add Domek-Labs/specwright",
                          "ohne --scope project: claude plugin install specwright@specwright "
                          "--scope user"])


# --- die echten Dateien ------------------------------------------------------------------------

class MarktplatzTest(unittest.TestCase):
    def test_marktplatz_passt_zu_plugin_json(self):
        self.assertEqual(befunde_marktplatz(lies(MARKTPLATZ), plugin_name()), [])

    def test_quelle_ist_dieses_plugin(self):
        eintrag = json.loads(lies(MARKTPLATZ))["plugins"][0]
        ordner = quellordner(eintrag, ROOT)
        self.assertEqual(befunde_quelle(ordner), [])
        self.assertEqual(ordner, os.path.normpath(ROOT))


class ReadmeInstallationTest(unittest.TestCase):
    def setUp(self):
        self.text = abschnitt(lies(README), "Installation")

    def test_jeder_json_block_gueltig_und_mit_aufruf(self):
        bloecke = json_bloecke(self.text)
        self.assertGreaterEqual(len(bloecke), 2)
        funde = [f"Block {nr}: {b}" for nr, block in enumerate(bloecke, 1)
                 for b in befunde_block(block)]
        self.assertEqual(funde, [], "\n".join(funde))

    def test_beide_quellen(self):
        quellen = [quelle_im_block(block) for block in json_bloecke(self.text)]
        self.assertIn({"source": "github", "repo": GITHUB_REPO}, quellen)
        self.assertIn("directory", [q.get("source") for q in quellen])

    def test_cli_nur_projektgebunden(self):
        self.assertTrue(re.search(r"claude plugin marketplace add \S+ --scope project", self.text))
        self.assertIn(f"claude plugin install {AUFRUF} --scope project", self.text)
        self.assertEqual(befunde_cli(self.text), [])

    def test_befehle_und_cache_hinweis(self):
        einzeilig = " ".join(self.text.split())
        for befehl in ("/specwright:create", "/specwright:export", "/specwright:check"):
            self.assertIn(f"`{befehl}`", einzeilig)
        self.assertIn("neu starten", einzeilig)
        self.assertIn("Plugin-Cache", einzeilig)

    def test_update_weg_github(self):
        # Gemessen: Bei gleicher `version` meldet `claude plugin update` „already at the
        # latest version“ und behält den alten Stand; erst Deinstallieren und Installieren holt ihn.
        cache = absatz(self.text, "**Plugin-Cache:**")
        for befehl in ("claude plugin marketplace update specwright",
                       f"claude plugin uninstall {AUFRUF} --scope project",
                       f"claude plugin install {AUFRUF} --scope project"):
            self.assertIn(f"`{befehl}`", cache)
        if "claude plugin update" in cache:
            self.assertIn("`version`", cache)
            self.assertIn("already at the latest version", cache)


if __name__ == "__main__":
    unittest.main()
