"""Selbsttests der Vorlage: Bausteinköpfe, Zuordnung, Sichten, Zusammenstellungen, Glossar.

Das Kopfformat ist die feste YAML-Teilmenge aus documents/decisions/0002-vorlage-kopf-und-zuordnung.md.
Jede Prüfung ist eine Funktion, die Befunde liefert; sie wird gegen die echte Vorlage (keine Befunde)
und gegen erfundene, fehlerhafte Beispieldaten (Befund erwartet) ausgeführt.
"""
import json
import os
import re
import subprocess
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "scripts"))

from leitfragen import abschnitt, katalog  # noqa: E402  (die eine Lesefunktion für den Katalog)

BAUSTEINE_DIR = os.path.join(ROOT, "vorlage", "bausteine")
ZUSAMMEN_DIR = os.path.join(ROOT, "vorlage", "zusammenstellungen")
KONZEPT = os.path.join(ROOT, "documents", "konzept.md")
GLOSSAR = os.path.join(ROOT, "vorlage", "glossar.md")
PLUGIN = os.path.join(ROOT, ".claude-plugin", "plugin.json")

KOPF_FELDER = ["baustein", "sichten", "leitfragen", "stand"]
SICHTEN = ["intern", "auftraggeber", "endkunde"]
GLOSSAR_KOPF = "| Begriff | verbindliche Schreibweise | falsche Schreibweisen | Bedeutung |"

_KEY = re.compile(r"^([a-z_]+): (.*)$")
_ATOM = re.compile(r"^[^\[\]\"',#:{}]+$")
_SCALAR = re.compile(r"^[^\[\]\"'#{}]+$")


# --- Parser für die YAML-Teilmenge -------------------------------------------------------------

def parse_subset(lines):
    """Liest `schluessel: wert` und `schluessel: [a, b]`; alles andere ist ein ValueError."""
    result = {}
    for nr, line in enumerate(lines, 1):
        if not line.strip() or line.startswith("#"):
            continue
        m = _KEY.match(line)
        if not m:
            raise ValueError(f"Zeile {nr}: kein `schluessel: wert`: {line!r}")
        key, raw = m.group(1), m.group(2).strip()
        if key in result:
            raise ValueError(f"Zeile {nr}: Schlüssel doppelt: {key}")
        if raw.startswith("["):
            if not raw.endswith("]"):
                raise ValueError(f"Zeile {nr}: Liste nicht auf einer Zeile geschlossen")
            inner = raw[1:-1].strip()
            items = [i.strip() for i in inner.split(",")] if inner else []
            for item in items:
                if not _ATOM.match(item):
                    raise ValueError(f"Zeile {nr}: unzulässiger Listenwert {item!r}")
            result[key] = items
        else:
            if not _SCALAR.match(raw):
                raise ValueError(f"Zeile {nr}: unzulässiger Wert {raw!r}")
            result[key] = raw
    return result


def read_kopf(text):
    """Gibt den Kopf eines Bausteins zurück (zwischen den ersten beiden `---`-Zeilen)."""
    lines = text.split("\n")
    if not lines or lines[0] != "---":
        raise ValueError("Datei beginnt nicht mit `---`")
    try:
        end = lines.index("---", 1)
    except ValueError:
        raise ValueError("Kopf nicht mit `---` geschlossen")
    return parse_subset(lines[1:end])


# --- Leser für konzept.md ----------------------------------------------------------------------

# Abschnitt und Katalog liest `scripts/leitfragen.py` — dieselbe Funktion wie im Skill `review`
# (Entscheidung 0013), damit der Katalog an genau einer Stelle gelesen wird.
section = abschnitt


def leitfragen_ids(konzept):
    return [frage_id for frage_id, _, _ in katalog(konzept)]


def zuordnung(konzept):
    """Tabelle Baustein → Leitfragen aus Abschnitt 4."""
    rows = {}
    in_table = False
    for line in section(konzept, 4).split("\n"):
        if line.strip() == "| Baustein | Leitfragen |":
            in_table = True
            continue
        if in_table:
            if not line.startswith("|"):
                break
            cells = [c.strip() for c in line.strip("|").split("|")]
            if set(cells[0]) <= set("-"):
                continue
            rows[cells[0]] = [i.strip() for i in cells[1].split(",") if i.strip()]
    return rows


def einseiter_tabelle(text):
    """Tabelle Feld → Bausteine des Einseiters aus Abschnitt 5, als [(feld, [bausteine])]."""
    rows = []
    in_table = False
    for line in text.split("\n"):
        if line.strip() == "| Feld | Bausteine |":
            in_table = True
            continue
        if in_table:
            if not line.startswith("|"):
                break
            cells = [c.strip() for c in line.strip("|").split("|")]
            if set(cells[0]) <= set("-"):
                continue
            rows.append((cells[0], [b.strip() for b in cells[1].split(",")]))
    return rows


def endkunde_liste(konzept):
    m = re.search(r"sicht: endkunde\s*\nbausteine: \[(.*?)\]", section(konzept, 4), re.S)
    if not m:
        raise ValueError("Beispiel endkunde.yaml in Abschnitt 4 fehlt")
    return [b.strip() for b in m.group(1).split(",")]


def sichten_tabelle(text):
    """Sichtentabelle aus Abschnitt 5: Nummer → erlaubte Sichten. Bereiche wie 01–07 werden aufgelöst,
    nur ● zählt als erlaubt (also auch „— (vorläufig, siehe 8)“ nicht)."""
    table = {}
    header = None
    for line in text.split("\n"):
        if not line.startswith("|"):
            header = None
            continue
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if cells[0] == "Baustein":
            header = cells[1:]
            continue
        if header is None or set("".join(cells)) <= set("-: "):
            continue
        m = re.match(r"^(\d{2})(?:\s*[–-]\s*(\d{2}))?\b", cells[0])
        if not m:
            continue
        start = int(m.group(1))
        end = int(m.group(2) or start)
        allowed = [h for h, c in zip(header, cells[1:]) if c == "●"]
        for n in range(start, end + 1):
            table[n] = allowed
    return table


# --- Prüfungen (liefern Befunde) ---------------------------------------------------------------

def check_kopf_felder(name, kopf):
    findings = []
    if list(kopf) != KOPF_FELDER:
        findings.append(f"{name}: Felder {list(kopf)} statt {KOPF_FELDER}")
    if kopf.get("baustein") != name:
        findings.append(f"{name}: baustein = {kopf.get('baustein')!r}")
    for feld in ("sichten", "leitfragen"):
        if not isinstance(kopf.get(feld), list) or not kopf.get(feld):
            findings.append(f"{name}: {feld} ist keine nicht-leere Liste")
    if not isinstance(kopf.get("stand"), str):
        findings.append(f"{name}: stand fehlt")
    return findings


def check_sichten(koepfe, tabelle):
    findings = []
    for name, kopf in koepfe.items():
        soll = tabelle.get(int(name[:2]))
        if soll is None:
            findings.append(f"{name}: keine Zeile in der Sichtentabelle")
        elif kopf["sichten"] != soll:
            findings.append(f"{name}: sichten {kopf['sichten']} statt {soll}")
    return findings


def check_zuordnung(koepfe, tabelle):
    findings = []
    if set(koepfe) != set(tabelle):
        findings.append(f"Bausteine ohne Tabellenzeile oder umgekehrt: {sorted(set(koepfe) ^ set(tabelle))}")
    for name, kopf in koepfe.items():
        if name in tabelle and kopf["leitfragen"] != tabelle[name]:
            findings.append(f"{name}: leitfragen {kopf['leitfragen']} statt {tabelle[name]}")
    return findings


def check_abdeckung(ids, koepfe):
    benutzt = {i for kopf in koepfe.values() for i in kopf["leitfragen"]}
    return [f"Leitfrage {i} in keinem Baustein" for i in ids if i not in benutzt] + \
           [f"unbekannte Leitfrage {i}" for i in sorted(benutzt - set(ids))]


def check_kommentar(name, text, kopf):
    m = re.search(r"<!--(.*?)-->", text, re.S)
    if not m:
        return [f"{name}: kein Leitfragen-Kommentar"]
    return [f"{name}: Leitfrage {i} fehlt im Kommentar" for i in kopf["leitfragen"]
            if not re.search(rf"^{i}: \S", m.group(1), re.M)]


def check_zusammenstellung(zusammenstellung, koepfe):
    """Kein Baustein in einer Zusammenstellung, dessen Kopf die Zielsicht nicht erlaubt."""
    sicht = zusammenstellung["sicht"]
    findings = []
    for name in zusammenstellung["bausteine"]:
        if name not in koepfe:
            findings.append(f"{sicht}: unbekannter Baustein {name}")
        elif sicht not in koepfe[name]["sichten"]:
            findings.append(f"{sicht}: {name} erlaubt nur {koepfe[name]['sichten']}")
    return findings


def check_glossar(text):
    lines = text.split("\n")
    if GLOSSAR_KOPF not in lines:
        return ["Glossar: Kopfzeile fehlt oder weicht ab"]
    rows = lines[lines.index(GLOSSAR_KOPF) + 2:]
    data = [r for r in rows if r.startswith("|")]
    if not any("Beispiel" in r for r in data):
        return ["Glossar: kein als Beispiel gekennzeichneter Eintrag"]
    return []


# --- Laden der echten Vorlage ------------------------------------------------------------------

def _read(path):
    with open(path, encoding="utf-8") as f:
        return f.read()


def load_bausteine():
    texts = {}
    for fn in sorted(os.listdir(BAUSTEINE_DIR)):
        if fn.endswith(".md"):
            texts[fn[:-3]] = _read(os.path.join(BAUSTEINE_DIR, fn))
    return texts


def load_zusammenstellung(sicht):
    return parse_subset(_read(os.path.join(ZUSAMMEN_DIR, sicht + ".yaml")).split("\n"))


class EchteVorlage(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.konzept = _read(KONZEPT)
        cls.texts = load_bausteine()
        cls.koepfe = {name: read_kopf(t) for name, t in cls.texts.items()}

    def test_plugin_json(self):
        data = json.loads(_read(PLUGIN))
        self.assertEqual(data["name"], "specwright")
        self.assertEqual(data["version"], "0.1.0")
        self.assertTrue(data["description"])

    def test_genau_30_bausteine_mit_kopf(self):
        self.assertEqual(len(self.texts), 30)
        self.assertEqual(sorted(self.texts)[0], "01-zweck")
        self.assertEqual(sorted(self.texts)[-1], "30-einordnung-kurz")
        for name, kopf in self.koepfe.items():
            self.assertEqual(check_kopf_felder(name, kopf), [])

    def test_leitfragen_im_kommentar(self):
        for name, text in self.texts.items():
            self.assertEqual(check_kommentar(name, text, self.koepfe[name]), [])

    def test_leitfragen_wie_zuordnungstabelle(self):
        tabelle = zuordnung(self.konzept)
        self.assertEqual(len(tabelle), 30)
        self.assertEqual(check_zuordnung(self.koepfe, tabelle), [])

    def test_sichten_wie_tabelle_abschnitt_5(self):
        tabelle = sichten_tabelle(section(self.konzept, 5))
        self.assertEqual(sorted(tabelle), list(range(1, 31)))
        self.assertEqual(check_sichten(self.koepfe, tabelle), [])

    def test_wertekette_vorlaeufig_ohne_endkunde(self):
        self.assertEqual(self.koepfe["24-wertekette"]["sichten"], ["intern", "auftraggeber"])
        self.assertIn("| 24 Wertekette | ● | ● | — (vorläufig, siehe 8) |", section(self.konzept, 5))

    def test_jede_leitfrage_abgedeckt(self):
        ids = leitfragen_ids(self.konzept)
        self.assertEqual(len(ids), 41)
        self.assertEqual(check_abdeckung(ids, self.koepfe), [])
        self.assertIn("\n41 Leitfragen. ", section(self.konzept, 3))

    def test_jede_id_in_einem_kopf_steht_im_katalog(self):
        # Entscheidung 0003: Jede ID in einem `leitfragen:`-Kopf — Vorlage und alle Testbeispiele —
        # gibt `scripts/leitfragen.py` aus; eine ID mit einem früheren Buchstaben fiele hier auf.
        proc = subprocess.run([sys.executable, os.path.join(ROOT, "scripts", "leitfragen.py")],
                              capture_output=True, text=True, timeout=60)
        self.assertEqual(proc.returncode, 0, proc.stderr)
        katalog_ids = {z.split("\t", 1)[0] for z in proc.stdout.splitlines()}
        self.assertEqual(len(katalog_ids), 41)
        gefunden = 0
        for ordner in (BAUSTEINE_DIR, os.path.join(ROOT, "tests")):
            for wurzel, _, dateien in os.walk(ordner):
                for datei in sorted(dateien):
                    if not datei.endswith(".md"):
                        continue
                    pfad = os.path.join(wurzel, datei)
                    with open(pfad, encoding="utf-8") as fh:
                        for kopf in re.findall(r"(?m)^leitfragen: \[(.*)\]$", fh.read()):
                            for frage_id in filter(None, (i.strip() for i in kopf.split(","))):
                                gefunden += 1
                                with self.subTest(datei=os.path.relpath(pfad, ROOT), id=frage_id):
                                    self.assertIn(frage_id, katalog_ids)
        self.assertGreater(gefunden, 100)

    def test_u9_in_katalog_zuordnung_kopf_und_kommentar(self):
        # Leitfrage U9 (Entscheidung 0006) gehört zu 14 und 17, und nur dorthin.
        self.assertIn("U9", leitfragen_ids(self.konzept))
        tabelle = zuordnung(self.konzept)
        self.assertEqual(sorted(n for n, ids in tabelle.items() if "U9" in ids),
                         ["14-betrieb-uebergabe", "17-komponenten"])
        for name in ("14-betrieb-uebergabe", "17-komponenten"):
            with self.subTest(baustein=name):
                self.assertIn("U9", self.koepfe[name]["leitfragen"])
                self.assertRegex(self.texts[name], r"(?m)^U9: \S")
        self.assertRegex(self.texts["14-betrieb-uebergabe"], r"(?m)^G8: .*Prüffälle aus U9")

    def test_u9_fehlt_in_einem_kopf_wird_rot(self):
        tabelle = zuordnung(self.konzept)
        for name in ("14-betrieb-uebergabe", "17-komponenten"):
            with self.subTest(baustein=name):
                koepfe = {n: dict(k) for n, k in self.koepfe.items()}
                koepfe[name]["leitfragen"] = [i for i in koepfe[name]["leitfragen"] if i != "U9"]
                self.assertEqual(check_zuordnung(koepfe, tabelle),
                                 [f"{name}: leitfragen {koepfe[name]['leitfragen']} statt {tabelle[name]}"])

    # Leitfragen U10 und U11 (Entscheidung 0007): U10 gehört zu 09 und 21, U11 zu 09 und 14.
    TERMINFRAGEN = {"U10": ["09-zulieferungen", "21-aufwand-kalkulation"],
                    "U11": ["09-zulieferungen", "14-betrieb-uebergabe"]}

    def test_u10_u11_in_katalog_zuordnung_kopf_und_kommentar(self):
        # Danach folgen U12 bis U14.
        self.assertEqual(leitfragen_ids(self.konzept)[-6:-3], ["U9", "U10", "U11"])
        tabelle = zuordnung(self.konzept)
        for frage, soll in self.TERMINFRAGEN.items():
            with self.subTest(frage=frage):
                self.assertEqual(sorted(n for n, ids in tabelle.items() if frage in ids), soll)
                self.assertEqual(sorted(n for n, k in self.koepfe.items() if frage in k["leitfragen"]),
                                 soll)
                for name in soll:
                    self.assertRegex(self.texts[name], rf"(?m)^{frage}: \S", name)

    def test_u10_fehlt_in_einem_kopf_wird_rot(self):
        tabelle = zuordnung(self.konzept)
        for frage, bausteine in self.TERMINFRAGEN.items():
            for name in bausteine:
                with self.subTest(frage=frage, baustein=name):
                    koepfe = {n: dict(k) for n, k in self.koepfe.items()}
                    koepfe[name]["leitfragen"] = [i for i in koepfe[name]["leitfragen"] if i != frage]
                    self.assertEqual(check_zuordnung(koepfe, tabelle),
                                     [f"{name}: leitfragen {koepfe[name]['leitfragen']} statt {tabelle[name]}"])

    def test_u10_fehlt_im_kommentar_wird_rot(self):
        for frage, bausteine in self.TERMINFRAGEN.items():
            for name in bausteine:
                with self.subTest(frage=frage, baustein=name):
                    ohne = re.sub(rf"(?m)^{frage}: .*\n", "", self.texts[name])
                    self.assertNotEqual(ohne, self.texts[name])
                    self.assertEqual(check_kommentar(name, ohne, self.koepfe[name]),
                                     [f"{name}: Leitfrage {frage} fehlt im Kommentar"])

    # Werte im System (Entscheidung 0008): G9 und G10 gehören zu 24, G11 mit G2 zu 26, G12 zu 27.
    WERTEFRAGEN = {"G2": ["04-anforderungen", "06-abnahme", "26-werte-im-system"],
                   "G9": ["24-wertekette"], "G10": ["24-wertekette"],
                   "G11": ["26-werte-im-system"], "G12": ["27-prompt-spezifikation"]}
    # Die festen Tabellen aus 0008, Kopfzeile wörtlich.
    TABELLEN = {
        "24-wertekette": ["| Wert | Rang | Begründung |", "| Kennzahl | Zielwert | Messweg |"],
        "26-werte-im-system": ["| EVR | Wert | Anforderung | Bedrohung | Gegenmaßnahme | "
                               "gehalten durch | Schaden | Kennzahl | Zielwert | Messweg |"],
        "27-prompt-spezifikation": ["| Wert | Haltung | Prüffrage |"],
    }

    def test_g9_bis_g12_in_katalog_zuordnung_kopf_und_kommentar(self):
        ids = leitfragen_ids(self.konzept)
        self.assertEqual([i for i in ids if i.startswith("G")], [f"G{n}" for n in range(1, 13)])
        tabelle = zuordnung(self.konzept)
        for frage, soll in self.WERTEFRAGEN.items():
            with self.subTest(frage=frage):
                self.assertEqual(sorted(n for n, i in tabelle.items() if frage in i), soll)
                self.assertEqual(sorted(n for n, k in self.koepfe.items() if frage in k["leitfragen"]),
                                 soll)
                for name in soll:
                    self.assertRegex(self.texts[name], rf"(?m)^{frage}: \S", name)
        # G2 wandert von 24 nach 26: weder im Kopf noch im Kommentar von 24.
        self.assertEqual(self.koepfe["24-wertekette"]["leitfragen"], ["G1", "G9", "G10", "U5"])
        self.assertNotRegex(self.texts["24-wertekette"], r"(?m)^G2: ")

    def test_g11_fehlt_in_einem_kopf_wird_rot(self):
        tabelle = zuordnung(self.konzept)
        for frage, name in (("G11", "26-werte-im-system"), ("G12", "27-prompt-spezifikation"),
                            ("G9", "24-wertekette")):
            with self.subTest(frage=frage):
                koepfe = {n: dict(k) for n, k in self.koepfe.items()}
                koepfe[name]["leitfragen"] = [i for i in koepfe[name]["leitfragen"] if i != frage]
                self.assertEqual(check_zuordnung(koepfe, tabelle),
                                 [f"{name}: leitfragen {koepfe[name]['leitfragen']} statt {tabelle[name]}"])
        # G2 noch in 24, wie vor 0008: rot.
        koepfe = {n: dict(k) for n, k in self.koepfe.items()}
        koepfe["24-wertekette"]["leitfragen"] = ["G1", "G2", "G9", "G10", "U5"]
        self.assertTrue(check_zuordnung(koepfe, tabelle))

    def test_werte_im_system_und_prompt_spezifikation_sichten(self):
        self.assertEqual(self.koepfe["26-werte-im-system"]["sichten"], ["intern", "auftraggeber"])
        self.assertEqual(self.koepfe["27-prompt-spezifikation"]["sichten"], ["intern"])
        abschnitt_5 = section(self.konzept, 5)
        self.assertIn("| 26 **Werte im System** — Anforderungen je Wert, wodurch sie gehalten werden "
                      "| ● | ● | — (vorläufig, siehe 8) |", abschnitt_5)
        self.assertIn("| 27 Prompt-Spezifikation | ● | — | — |", abschnitt_5)

    def test_feste_tabellen_wie_entscheidung_0008(self):
        for name, koepfe in self.TABELLEN.items():
            lines = self.texts[name].rstrip("\n").split("\n")
            for kopfzeile in koepfe:
                with self.subTest(baustein=name, kopfzeile=kopfzeile):
                    self.assertEqual(lines.count(kopfzeile), 1)
                    i = lines.index(kopfzeile)
                    spalten = kopfzeile.count("|") - 1
                    self.assertEqual(lines[i + 1], "|" + "---|" * spalten)
                    # keine Datenzeile; darüber die Kommentarzeile mit der Entscheidung
                    self.assertFalse(lines[i + 2:i + 3] and lines[i + 2].startswith("|"))
                    self.assertRegex(lines[i - 1], r"^<!-- Feste Spalten.*Entscheidung.*-->$")
        # Die Wertetabelle steht in 24 vor der Kennzahltabelle; die Anforderungen je Wert nicht
        # mehr dort.
        text = self.texts["24-wertekette"]
        self.assertLess(text.index(self.TABELLEN["24-wertekette"][0]),
                        text.index(self.TABELLEN["24-wertekette"][1]))
        self.assertNotIn("| EVR |", text)

    def test_zusammenstellungen(self):
        endkunde = load_zusammenstellung("endkunde")
        auftraggeber = load_zusammenstellung("auftraggeber")
        intern = load_zusammenstellung("intern")
        self.assertEqual(endkunde["sicht"], "endkunde")
        self.assertEqual(endkunde["bausteine"], endkunde_liste(self.konzept))
        tabelle = sichten_tabelle(section(self.konzept, 5))
        soll = sorted(n for n in self.koepfe if "auftraggeber" in tabelle[int(n[:2])])
        self.assertEqual(auftraggeber["sicht"], "auftraggeber")
        self.assertEqual(auftraggeber["bausteine"], soll)
        self.assertEqual(intern["sicht"], "intern")
        self.assertEqual(intern["bausteine"], sorted(self.koepfe))
        for z in (endkunde, auftraggeber, intern):
            self.assertEqual(check_zusammenstellung(z, self.koepfe), [])

    def test_glossar(self):
        self.assertEqual(check_glossar(_read(GLOSSAR)), [])

    # Einseiter (Entscheidung 0014): W9 zu 02, U12 zu 11 und 28, U13 zu 14 und 21, U14 zu 28.
    EINSEITER_FRAGEN = {"W9": ["02-nutzer"], "U12": ["11-beteiligte", "28-einfuehrung-akzeptanz"],
                     "U13": ["14-betrieb-uebergabe", "21-aufwand-kalkulation"],
                     "U14": ["28-einfuehrung-akzeptanz"]}

    def test_w9_u12_u13_u14_in_katalog_zuordnung_kopf_und_kommentar(self):
        ids = leitfragen_ids(self.konzept)
        self.assertEqual(ids[ids.index("W8") + 1], "W9")
        self.assertEqual(ids[-3:], ["U12", "U13", "U14"])
        tabelle = zuordnung(self.konzept)
        for frage, soll in self.EINSEITER_FRAGEN.items():
            with self.subTest(frage=frage):
                self.assertEqual(sorted(n for n, i in tabelle.items() if frage in i), soll)
                self.assertEqual(sorted(n for n, k in self.koepfe.items() if frage in k["leitfragen"]),
                                 soll)
                for name in soll:
                    self.assertRegex(self.texts[name], rf"(?m)^{frage}: \S", name)

    def test_w9_fehlt_in_einem_kopf_wird_rot(self):
        tabelle = zuordnung(self.konzept)
        for frage, bausteine in self.EINSEITER_FRAGEN.items():
            for name in bausteine:
                with self.subTest(frage=frage, baustein=name):
                    koepfe = {n: dict(k) for n, k in self.koepfe.items()}
                    koepfe[name]["leitfragen"] = [i for i in koepfe[name]["leitfragen"] if i != frage]
                    self.assertEqual(check_zuordnung(koepfe, tabelle),
                                     [f"{name}: leitfragen {koepfe[name]['leitfragen']} statt {tabelle[name]}"])
                    ohne = re.sub(rf"(?m)^{frage}: .*\n", "", self.texts[name])
                    self.assertEqual(check_kommentar(name, ohne, self.koepfe[name]),
                                     [f"{name}: Leitfrage {frage} fehlt im Kommentar"])

    def test_einfuehrung_akzeptanz_kopf_sichten_und_zusammenstellungen(self):
        kopf = self.koepfe["28-einfuehrung-akzeptanz"]
        self.assertEqual(kopf["sichten"], ["intern", "auftraggeber"])
        self.assertEqual(kopf["leitfragen"], ["U12", "U14"])
        self.assertEqual(kopf["stand"], "vorlage")
        self.assertIn("| 28 **Einführung und Akzeptanz** — wer annehmen muss, Kompetenzen, Widerstände "
                      "| ● | ● | — |", section(self.konzept, 5))
        self.assertIn("28-einfuehrung-akzeptanz", load_zusammenstellung("intern")["bausteine"])
        self.assertIn("28-einfuehrung-akzeptanz", load_zusammenstellung("auftraggeber")["bausteine"])
        self.assertNotIn("28-einfuehrung-akzeptanz", load_zusammenstellung("endkunde")["bausteine"])

    def test_glossar_einseiter(self):
        zeilen = _read(GLOSSAR).split("\n")
        self.assertEqual(len([z for z in zeilen if z.startswith("| Einseiter | Einseiter |")]),
                         1)
        # Die Fachbegriffe stehen vor dem erfundenen Beispieleintrag, der beim Start ersetzt wird.
        tabelle = [z for z in zeilen if z.startswith("| ")][1:]
        self.assertIn("Beispiel, erfunden", tabelle[-1])

    def test_einseiter_wie_tabelle_im_konzept(self):
        einseiter = load_zusammenstellung("einseiter")
        tabelle = einseiter_tabelle(section(self.konzept, 5))
        # Elf Felder, das letzte Einordnung EU AI Act.
        self.assertEqual(len(tabelle), 11)
        self.assertEqual(einseiter["titel"], "Vorhaben auf einer Seite")
        self.assertEqual(einseiter["sicht"], "auftraggeber")
        self.assertEqual(einseiter["format"], "einseiter")
        self.assertEqual(einseiter["felder"], [feld for feld, _ in tabelle])
        schluessel = [f"feld_{b}" for b in "abcdefghijk"]
        self.assertEqual(sorted(k for k in einseiter if k.startswith("feld_")), schluessel)
        for key, (feld, bausteine) in zip(schluessel, tabelle):
            with self.subTest(feld=feld):
                self.assertEqual(einseiter[key], bausteine)
        vereinigung = sorted({b for _, bausteine in tabelle for b in bausteine})
        self.assertEqual(einseiter["bausteine"], vereinigung)
        self.assertEqual(check_zusammenstellung(einseiter, self.koepfe), [])

    def test_einseiter_ohne_interne_bausteine(self):
        # Gegenprobe: ein Feld mit einem nur internen Baustein fiele bei der Prüfung der
        # Zusammenstellung auf.
        einseiter = load_zusammenstellung("einseiter")
        for name in ("19-risiken-intern", "21-aufwand-kalkulation", "23-offene-punkte-intern",
                     "25-einschaetzung-beteiligte", "27-prompt-spezifikation"):
            with self.subTest(baustein=name):
                self.assertNotIn(name, einseiter["bausteine"])
                falsch = dict(einseiter, bausteine=einseiter["bausteine"] + [name])
                self.assertEqual(check_zusammenstellung(falsch, self.koepfe),
                                 [f"auftraggeber: {name} erlaubt nur {self.koepfe[name]['sichten']}"])

    # Einordnung nach EU AI Act (Entscheidung 0015): W10 zu 29 und 30, und nur dorthin.
    def test_w10_in_katalog_zuordnung_kopf_und_kommentar(self):
        ids = leitfragen_ids(self.konzept)
        self.assertEqual(ids[ids.index("W9") + 1], "W10")
        self.assertEqual(len([i for i in ids if i.startswith("W")]), 10)
        soll = ["29-einordnung-ai-act", "30-einordnung-kurz"]
        self.assertEqual(sorted(n for n, i in zuordnung(self.konzept).items() if "W10" in i), soll)
        self.assertEqual(sorted(n for n, k in self.koepfe.items() if "W10" in k["leitfragen"]), soll)
        for name in soll:
            self.assertRegex(self.texts[name], r"(?m)^W10: \S", name)
            ohne = re.sub(r"(?m)^W10: .*\n", "", self.texts[name])
            self.assertEqual(check_kommentar(name, ohne, self.koepfe[name]),
                             [f"{name}: Leitfrage W10 fehlt im Kommentar"])

    def test_einordnung_sichten_und_zusammenstellungen(self):
        # 29 nicht für den Endkunden, 30 für alle; 29 in intern und auftraggeber, 30 in allen dreien.
        self.assertEqual(self.koepfe["29-einordnung-ai-act"]["sichten"], ["intern", "auftraggeber"])
        self.assertEqual(self.koepfe["30-einordnung-kurz"]["sichten"], SICHTEN)
        for sicht in SICHTEN:
            bausteine = load_zusammenstellung(sicht)["bausteine"]
            with self.subTest(sicht=sicht):
                self.assertIn("30-einordnung-kurz", bausteine)
                self.assertEqual("29-einordnung-ai-act" in bausteine, sicht != "endkunde")

    def test_vollstaendig_ohne_bausteine_liste(self):
        z = load_zusammenstellung("vollstaendig")
        self.assertEqual((z["sicht"], z["format"], z["bausteine"]), ("intern", "vollstaendig", []))
        self.assertNotIn("felder", z)

    def test_glossar_fachbegriffe_aus_0008(self):
        zeilen = _read(GLOSSAR).split("\n")
        for begriff in ("EVR", "gehalten durch", "Prompt-Spezifikation"):
            with self.subTest(begriff=begriff):
                self.assertEqual(len([z for z in zeilen if z.startswith(f"| {begriff} | {begriff} |")]),
                                 1)


# --- Gegenproben mit erfundenen Beispieldaten --------------------------------------------------

BEISPIEL_KOPF = "---\nbaustein: 99-beispiel\nsichten: [intern]\nleitfragen: [W1]\nstand: vorlage\n---\n"


class Gegenproben(unittest.TestCase):
    def test_parser_liest_teilmenge(self):
        self.assertEqual(parse_subset(["# Kommentar", "", "titel: Beispiel Titel", "liste: [a, b]"]),
                         {"titel": "Beispiel Titel", "liste": ["a", "b"]})

    def test_parser_weist_fremdes_yaml_ab(self):
        for bad in (["liste: [a,", "  b]"], ["  eingerueckt: x"], ["titel: \"Beispiel\""],
                    ["titel: Beispiel # Kommentar"], ["a: x", "a: y"], ["kein schluessel"],
                    ["liste: [a, [b]]"]):
            with self.assertRaises(ValueError, msg=bad):
                parse_subset(bad)

    def test_kopf_ohne_feld_wird_gemeldet(self):
        kopf = read_kopf(BEISPIEL_KOPF.replace("stand: vorlage\n", ""))
        self.assertTrue(check_kopf_felder("99-beispiel", kopf))
        self.assertEqual(check_kopf_felder("99-beispiel", read_kopf(BEISPIEL_KOPF)), [])

    def test_datei_ohne_kopf_wird_abgewiesen(self):
        with self.assertRaises(ValueError):
            read_kopf("# Beispiel ohne Kopf\n")

    def test_sichtentabelle_bereiche_und_vorlaeufig(self):
        beispiel = ("| Baustein | intern | auftraggeber | endkunde |\n|---|:---:|:---:|:---:|\n"
                    "| 01–03 Beispiel | ● | ● | ● |\n"
                    "| 04 Beispiel | ● | ● | — (vorläufig, siehe 8) |\n"
                    "| 05 Beispiel | ● | — | — |\n")
        self.assertEqual(sichten_tabelle(beispiel), {
            1: SICHTEN, 2: SICHTEN, 3: SICHTEN,
            4: ["intern", "auftraggeber"], 5: ["intern"]})

    def test_falsche_sicht_wird_gemeldet(self):
        koepfe = {"24-beispiel": {"sichten": SICHTEN}}
        self.assertTrue(check_sichten(koepfe, {24: ["intern", "auftraggeber"]}))
        self.assertEqual(check_sichten(koepfe, {24: SICHTEN}), [])

    def test_abweichende_zuordnung_wird_gemeldet(self):
        koepfe = {"01-beispiel": {"leitfragen": ["W1", "W2"]}}
        self.assertTrue(check_zuordnung(koepfe, {"01-beispiel": ["W1"]}))
        self.assertTrue(check_zuordnung(koepfe, {"02-beispiel": ["W1", "W2"]}))
        self.assertEqual(check_zuordnung(koepfe, {"01-beispiel": ["W1", "W2"]}), [])

    def test_fehlende_leitfrage_wird_gemeldet(self):
        koepfe = {"01-beispiel": {"leitfragen": ["W1"]}}
        self.assertEqual(check_abdeckung(["W1", "W2"], koepfe), ["Leitfrage W2 in keinem Baustein"])
        self.assertEqual(check_abdeckung(["W1"], koepfe), [])

    def test_fehlende_frage_im_kommentar_wird_gemeldet(self):
        kopf = read_kopf(BEISPIEL_KOPF)
        self.assertTrue(check_kommentar("99-beispiel", BEISPIEL_KOPF + "<!--\nW2: Beispiel?\n-->\n", kopf))
        self.assertTrue(check_kommentar("99-beispiel", BEISPIEL_KOPF, kopf))
        self.assertEqual(check_kommentar("99-beispiel", BEISPIEL_KOPF + "<!--\nW1: Beispiel?\n-->\n", kopf), [])

    def test_interner_baustein_in_endkunde_wird_gemeldet(self):
        koepfe = {"18-beispiel": {"sichten": SICHTEN}, "19-beispiel-intern": {"sichten": ["intern"]}}
        schlecht = {"sicht": "endkunde", "bausteine": ["18-beispiel", "19-beispiel-intern"]}
        gut = {"sicht": "endkunde", "bausteine": ["18-beispiel"]}
        self.assertEqual(check_zusammenstellung(schlecht, koepfe),
                         ["endkunde: 19-beispiel-intern erlaubt nur ['intern']"])
        self.assertEqual(check_zusammenstellung(gut, koepfe), [])

    def test_glossar_ohne_kopf_oder_beispiel_wird_gemeldet(self):
        ohne_beispiel = GLOSSAR_KOPF + "\n|---|---|---|---|\n| Testwort | Testwort | — | erfunden |\n"
        mit_beispiel = GLOSSAR_KOPF + "\n|---|---|---|---|\n| X | X | x | Beispiel, erfunden |\n"
        self.assertTrue(check_glossar("| Begriff | Schreibweise |\n|---|---|\n"))
        self.assertTrue(check_glossar(ohne_beispiel))
        self.assertEqual(check_glossar(mit_beispiel), [])


if __name__ == "__main__":
    unittest.main()
