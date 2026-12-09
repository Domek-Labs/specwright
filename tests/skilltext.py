"""Gemeinsame Prüfhilfen für Skilltexte (`skills/*/SKILL.md`), genutzt von `test_export.py` und
`test_check.py`.

Kein Testmodul (der Name beginnt nicht mit `test`): `unittest discover` lädt es nicht selbst.
`SchreibregelTest` läuft deshalb genau einmal — über den Import in `test_export.py`.
"""
import re
import unittest

# Regel „keine Anweisung, eine Datei unter documents/ zu schreiben oder zu ändern“, festgelegt hier:
# Kein Satz des Skilltexts nennt `documents` und zugleich ein Wort, das mit einem dieser Stämme
# beginnt — auch nicht verneint; ein Verbot steht ohne den Pfad. Ein Satz endet an `.`, `!`, `?`
# oder `;` vor Leerraum, an einer Leerzeile und vor einem Listenpunkt; Zeilenumbrüche im Satz zählen
# nicht. Groß-/Kleinschreibung egal. „unverändert“ trifft nicht: es beginnt nicht mit einem Stamm.
# Dieselbe Regel gilt für weitere Ordnernamen, wenn ein Skill sie mitgibt (`ordner`) — `check`
# etwa auch für `ausgabe`.
SCHREIBSTAEMME = (
    "schreib", "geschrieb", "änder", "geänder", "veränder", "anleg", "angeleg", "bearbeit",
    "überschreib", "lösch", "ersetz", "korrigier", "kopier", "speicher", "verschieb", "ergänz",
    "umbenenn", "erstell", "befüll", "füll", "eintrag", "trag", "setz", "nachbesser",
    "entfern", "anpass", "passe", "füg", "hinzufüg", "streich", "aktualisier", "herausnehm", "nimm",
    "tausch", "austausch", "erweiter", "überarbeit", "pfleg", "anfass",
    "anzupass", "anzuleg", "einzutrag", "hinzuzufüg", "herauszunehm", "zu entfern",
    "write", "edit", "save", "add", "remove", "delete", "modif", "updat",
)
_STAMM = re.compile(r"(?<!\w)(?:" + "|".join(SCHREIBSTAEMME) + r")", re.IGNORECASE)
DOCUMENTS = ("documents",)


def _ordner(namen):
    return re.compile(r"(?<!\w)(?:" + "|".join(map(re.escape, namen)) + r")(?!\w)", re.IGNORECASE)


def saetze(text):
    result = []
    for absatz in re.split(r"\n[ \t]*\n", text):
        for punkt in re.split(r"\n[ \t]*(?:[-*]|\d+\.)[ \t]+", "\n" + absatz):
            flach = " ".join(punkt.split())
            result += [s for s in re.split(r"(?<=[.!?;])\s+", flach) if s]
    return result


def schreibanweisungen(text, ordner=DOCUMENTS):
    """Die Sätze, die einen der `ordner` (Standard: `documents`) zusammen mit einem Schreibstamm
    nennen."""
    pfad = _ordner(ordner)
    return [s for s in saetze(text) if pfad.search(s) and _STAMM.search(s)]


def abschnitt(text, kopf):
    """Text des Abschnitts `## <kopf>` bis zum nächsten `## `."""
    teil = text.split(f"\n## {kopf}\n", 1)[1]
    return teil.split("\n## ", 1)[0]


class SchreibregelTest(unittest.TestCase):
    """Die Regel selbst: sie trifft eine Schreibanweisung und lässt Lesen und Verbote ohne Pfad
    durch."""

    def test_trifft_schreibanweisung(self):
        for satz in ("Schreibe die Befunde nach `documents/notiz.md`.",
                     "Dann ergänzt du in documents/zusammenstellungen/x.yaml den Baustein.",
                     "Die Datei unter `documents/`\n  wird angelegt;",
                     "- Ändere nichts unter `documents/`.",
                     "Kopiere sie nach documents.",
                     "Bei Exit 1 entferne den Baustein aus `documents/zusammenstellungen/<name>.yaml`.",
                     "Passe documents/zusammenstellungen/x.yaml an.",
                     "Füge in documents/glossar.md den Namen hinzu.",
                     "Nimm 21-aufwand-kalkulation aus documents/zusammenstellungen/endkunde.yaml heraus.",
                     "Streiche die Zeile in documents/bausteine/21-aufwand-kalkulation.md.",
                     "Aktualisiere documents/vorhaben.yaml.",
                     "Die Zeile ist aus documents/zusammenstellungen/x.yaml herauszunehmen.",
                     "Lösche documents/ausgabe.md.",
                     "Benenne documents/x.yaml um, umbenennen genügt.",
                     "Verschiebe den Baustein nach documents/alt/.",
                     "Ersetze in documents/glossar.md die Zeile."):
            self.assertEqual(schreibanweisungen(satz), [" ".join(satz.lstrip("- ").split())],
                             satz)

    def test_laesst_lesen_und_verbot_ohne_pfad_durch(self):
        text = ("Lies `documents/vorhaben.yaml`. Du änderst keinen Baustein.\n\n"
                "- Gib die Befundzeile unverändert wieder; sie nennt documents/bausteine.\n"
                "- Schreibe nichts.\n")
        self.assertEqual(schreibanweisungen(text), [])

    def test_weitere_ordner_nur_wenn_mitgegeben(self):
        satz = "Speichere die Fundtabelle unter `ausgabe/funde.md`."
        self.assertEqual(schreibanweisungen(satz), [])
        self.assertEqual(schreibanweisungen(satz, ("documents", "ausgabe")), [satz])
        self.assertEqual(schreibanweisungen("Lies `ausgabe/`.", ("documents", "ausgabe")), [])
        self.assertEqual(schreibanweisungen("Speichere sie in documents.", ("documents", "ausgabe")),
                         ["Speichere sie in documents."])
