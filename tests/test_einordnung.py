"""Selbsttests für die Einordnung nach EU AI Act: `scripts/einordnung.py`, der Rechtsstand
`vorlage/recht/ai-act.yaml` und der Skilltext `skills/classify/SKILL.md`.

Vertrag: documents/decisions/0015-einordnung-ai-act.md. Je Pfad der Ableitung eine Tabelle mit der
erwarteten Klasse und dem Exit-Code; je Aufruffehler ein Fall mit Exit 2. Das Gate `einordnung`
prüfen tests/test_gates_teil3.py und tests/test_zusammenstellen.py. Alle Antworten, Begründungen und
Fundstellen sind erfunden und als Beispiel gedacht; der Prüffall „Kontaktassistent“ folgt nur dem
Muster eines Assistenten, der Ansprachen vorbereitet und Bilder erzeugt, ohne etwas zu senden.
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

import einordnung  # noqa: E402
from skilltext import saetze  # noqa: E402
from zusammenstellen import numbered, parse_subset  # noqa: E402

SCRIPT = os.path.join(SCRIPTS, "einordnung.py")
RECHT = os.path.join(ROOT, "vorlage", "recht", "ai-act.yaml")
SKILL = os.path.join(ROOT, "skills", "classify", "SKILL.md")
# Dateien, in denen kein Datum und keine Bereichskennung aus dem Rechtsstand stehen darf.
OHNE_RECHTSSTAND = [os.path.join(SCRIPTS, "einordnung.py"), os.path.join(SCRIPTS, "gates.py"), SKILL]

KOPF = ("---\nbaustein: 29-einordnung-ai-act\nsichten: [intern, auftraggeber]\nleitfragen: [W10]\n"
        "stand: 2026-11-18\n---\n\n# Einordnung, Beispiel\n\n")
TABELLE = "| Schritt | Antwort | Begründung | Fundstelle |\n|---|---|---|---|\n"
# Ein System mit minimalem Risiko; jeder Fall überschreibt nur, was er braucht.
MINIMAL = {"rolle": "betreiber", "verboten": "nein", "hochrisiko": "nein", "ausnahme": "nein",
           "transparenz": "nein", "gpai": "nein"}


def lesen(path):
    with open(path, encoding="utf-8") as fh:
        return fh.read()


def recht():
    return einordnung.lade_recht(RECHT)


def bereich():
    """Ein Bereich aus dem echten Rechtsstand — der Test kennt keinen eigenen."""
    return next(iter(recht().bereiche))


def fall():
    return recht().faelle[0]


def produkt():
    """Der Weg über ein Produkt nach Anhang I, aus dem echten Rechtsstand."""
    return next(iter(recht().produkte))


def kennungen(werte):
    return [f.split(" ")[1] for f in werte.get("frist", [])]


def tabelle(begruendung=None, **antworten):
    werte = dict(MINIMAL, **antworten)
    begruendung = begruendung or {}
    return TABELLE + "".join(
        f"| {name} | {werte[name]} | {begruendung.get(name, 'Beispiel, erfunden')} | 01-zweck |\n"
        for name in werte)


class EinordnungTestCase(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp(prefix="einordnung-test-")
        self.addCleanup(shutil.rmtree, self.tmp)

    def schreibe(self, text, name="29-einordnung-ai-act.md"):
        path = os.path.join(self.tmp, name)
        with open(path, "w", encoding="utf-8") as fh:
            fh.write(text)
        return path

    def run_script(self, *args):
        proc = subprocess.run([sys.executable, SCRIPT, *args], capture_output=True, text=True)
        return proc.returncode, proc.stdout, proc.stderr

    def einordnen(self, text, *extra):
        """(Exit, {schlüssel: [werte]}, stderr) für eine Tabelle."""
        code, out, err = self.run_script(*extra, self.schreibe(KOPF + text))
        werte = {}
        for line in out.splitlines():
            key, _, value = line.partition(": ")
            werte.setdefault(key, []).append(value)
        return code, werte, err

    def assertKlasse(self, text, klasse, code_soll, schritt=None):
        code, werte, err = self.einordnen(text)
        self.assertEqual((code, err), (code_soll, ""), werte)
        self.assertEqual(werte["klasse"], [klasse])
        if schritt:
            self.assertEqual(werte["schritt"], [schritt])
        return werte

    def assertAufruffehler(self, text, needle, *extra):
        code, out, err = self.run_script(*extra, self.schreibe(KOPF + text))
        self.assertEqual((code, out), (2, ""), err)
        self.assertIn(needle, err)
        self.assertTrue(all(z.startswith(("einordnung.py:", "Aufruf:")) for z in err.splitlines()), err)


# --- Ableitung, je Pfad ---------------------------------------------------------------------------

class AbleitungTest(EinordnungTestCase):
    def test_verboten(self):
        werte = self.assertKlasse(tabelle(verboten="ja"), "verboten (Art. 5)", 0, "verboten")
        self.assertEqual(werte["pflichten"], ["—"])
        self.assertTrue(werte["frist"])
        self.assertTrue(all(f.split(" ")[1].startswith("verboten") for f in werte["frist"]), werte)

    def test_hochrisiko_ueber_anhang_iii_mit_bereich_und_pflichten(self):
        werte = self.assertKlasse(tabelle(hochrisiko=f"ja: {bereich()}"),
                                  f"Hochrisiko (Anhang III, {bereich()})", 0, "hochrisiko")
        self.assertEqual(werte["pflichten"], [", ".join(recht().pflichten)])
        # Nur die Frist für Anhang III, nicht die für Produkte nach Anhang I.
        self.assertEqual(kennungen(werte), ["hochrisiko-anhang-iii"])

    def test_hochrisiko_ueber_anhang_i(self):
        werte = self.assertKlasse(tabelle(hochrisiko=f"ja: {produkt()}"), "Hochrisiko (Anhang I)", 0,
                                  "hochrisiko")
        self.assertEqual(werte["pflichten"], [", ".join(recht().pflichten)])
        self.assertEqual(kennungen(werte), ["hochrisiko-anhang-i"])
        frist = next(tag for tag, kennung in recht().fristen if kennung == "hochrisiko-anhang-i")
        self.assertEqual(werte["frist"], [f"{frist} hochrisiko-anhang-i"])
        # Die Ausnahme gilt nur für Anhang III: offen ändert nichts, ja ist ein Aufruffehler.
        self.assertKlasse(tabelle(hochrisiko=f"ja: {produkt()}", ausnahme="offen"), "Hochrisiko (Anhang I)", 0)
        werte = self.assertKlasse(tabelle(hochrisiko=f"ja: {produkt()}, {bereich()}", ausnahme="offen"),
                                  f"Hochrisiko (Anhang I; Anhang III, {bereich()})", 0)
        self.assertEqual(sorted(kennungen(werte)), ["hochrisiko-anhang-i", "hochrisiko-anhang-iii"])

    def test_uebergangsfrist_nur_fuer_ihren_fall(self):
        # Die Frist `transparenz-synthetische-inhalte-bestand` gilt nur für den Fall synthetische-inhalte.
        nur = self.assertKlasse(tabelle(transparenz="ja: interaktion"), "Transparenzpflichten (Art. 50)", 0)
        self.assertEqual(kennungen(nur), ["transparenz"])
        mit = self.assertKlasse(tabelle(transparenz="ja: interaktion, synthetische-inhalte"),
                                "Transparenzpflichten (Art. 50)", 0)
        self.assertEqual(kennungen(mit), ["transparenz", "transparenz-synthetische-inhalte-bestand"])
        # Ein Bezug ohne Bereich, Fall oder Liste gilt für den ganzen Schritt.
        self.assertEqual(kennungen(self.assertKlasse(tabelle(verboten="ja"), "verboten (Art. 5)", 0)),
                         ["verboten", "verboten-ergaenzt"])

    def test_ausnahme_ohne_profiling_fachlich_pruefen(self):
        werte = self.assertKlasse(tabelle(hochrisiko=f"ja: {bereich()}", ausnahme="ja"),
                                  "fachlich prüfen lassen", 3, "ausnahme")
        self.assertIn("keine Klasse", werte["grund"][0])

    def test_ausnahme_mit_profiling_widerspruch(self):
        for wo in ("Begründung", "Fundstelle"):
            with self.subTest(wo=wo):
                text = tabelle(hochrisiko=f"ja: {bereich()}", ausnahme="ja")
                alt = "| ausnahme | ja | Beispiel, erfunden | 01-zweck |"
                neu = ("| ausnahme | ja | Bewertet Bewerbende, PROFILING, erfunden | 01-zweck |"
                       if wo == "Begründung" else "| ausnahme | ja | Beispiel, erfunden | Profiling in 05-ablauf |")
                self.assertKlasse(text.replace(alt, neu), "Widerspruch", 1, "ausnahme")

    def test_nur_art_50(self):
        werte = self.assertKlasse(tabelle(transparenz=f"ja: {fall()}"), "Transparenzpflichten (Art. 50)", 0,
                                  "transparenz")
        self.assertEqual(werte["pflichten"], [fall()])
        self.assertEqual(werte["transparenz"], [fall()])

    def test_minimal(self):
        werte = self.assertKlasse(tabelle(), "minimales Risiko", 0, "transparenz")
        self.assertEqual(werte["pflichten"], ["—"])
        self.assertNotIn("frist", werte)
        self.assertNotIn("hinweis", werte)
        self.assertEqual(werte["rechtsstand"], [f"{recht().stand:%d.%m.%Y}"])

    def test_massgebliche_antwort_offen(self):
        for schritt, antworten in (("verboten", {"verboten": "offen"}),
                                   ("hochrisiko", {"hochrisiko": "offen"}),
                                   ("ausnahme", {"hochrisiko": f"ja: {bereich()}", "ausnahme": "offen"}),
                                   ("transparenz", {"transparenz": "offen"})):
            with self.subTest(schritt=schritt):
                werte = self.assertKlasse(tabelle(**antworten), "fachlich prüfen lassen", 3, schritt)
                self.assertEqual(werte["grund"], [f"{schritt} offen"])

    def test_offen_nach_dem_entscheidenden_schritt_zaehlt_nicht(self):
        # Gegenprobe: Ein offener Schritt hinter dem entscheidenden ändert die Klasse nicht.
        self.assertKlasse(tabelle(verboten="ja", hochrisiko="offen", transparenz="offen"),
                          "verboten (Art. 5)", 0)
        self.assertKlasse(tabelle(hochrisiko=f"ja: {bereich()}", transparenz="offen"),
                          f"Hochrisiko (Anhang III, {bereich()})", 0)
        # ausnahme zählt nur bei hochrisiko ja; rolle zählt nie.
        self.assertKlasse(tabelle(ausnahme="offen", rolle="offen"), "minimales Risiko", 0)

    def test_offen_bei_verboten_exit_3(self):
        self.assertKlasse(tabelle(verboten="offen", hochrisiko=f"ja: {bereich()}"),
                          "fachlich prüfen lassen", 3, "verboten")

    def test_gpai_ja_als_hinweis_neben_der_klasse(self):
        ohne = self.assertKlasse(tabelle(transparenz=f"ja: {fall()}"), "Transparenzpflichten (Art. 50)", 0)
        mit = self.assertKlasse(tabelle(transparenz=f"ja: {fall()}", gpai="ja"),
                                "Transparenzpflichten (Art. 50)", 0)
        self.assertNotIn("hinweis", ohne)
        self.assertEqual(mit["hinweis"], ["gpai ja"])
        self.assertTrue(any(f.split(" ")[1].startswith("gpai") for f in mit["frist"]), mit)

    def test_gpai_offen_laesst_die_klasse_und_gibt_hinweis_offen(self):
        for antworten, klasse in (({}, "minimales Risiko"),
                                  ({"hochrisiko": f"ja: {bereich()}"}, f"Hochrisiko (Anhang III, {bereich()})")):
            with self.subTest(klasse=klasse):
                werte = self.assertKlasse(tabelle(gpai="offen", **antworten), klasse, 0)
                self.assertEqual(werte["hinweis"], ["gpai offen"])

    def test_hervorhebung_und_schreibweise_der_antwort(self):
        self.assertKlasse(tabelle(verboten="**JA**"), "verboten (Art. 5)", 0)
        # Hervorhebung nur um `ja:` und ein geschütztes Leerzeichen davor.
        self.assertKlasse(tabelle(hochrisiko=f"**JA:**\u00a0{bereich()}"),
                          f"Hochrisiko (Anhang III, {bereich()})", 0)
        self.assertKlasse(tabelle(rolle="Anbieter, Betreiber", hochrisiko=f"ja:{bereich()}"),
                          f"Hochrisiko (Anhang III, {bereich()})", 0)

    def test_kontaktassistent_ist_transparenz_nicht_hochrisiko(self):
        # Erfundener Prüffall: Ein Assistent bereitet Ansprachen an Geschäftskontakte vor, gesendet
        # wird nichts ohne den Menschen; zu Beiträgen erzeugt er Bilder mit einem eingekauften Modell.
        begruendung = {
            "rolle": "Baut den Assistenten selbst und setzt ihn für das eigene Geschäft ein, erfunden",
            "verboten": "Keine Beeinflussung unterhalb der Wahrnehmung, keine Bewertung sozialen Verhaltens",
            "hochrisiko": "Ansprachen an Geschäftskontakte sind keine Personalauswahl und kein anderer "
                          "Bereich nach Anhang III; gesendet wird nichts ohne den Menschen",
            "ausnahme": "Entfällt, kein Bereich nach Anhang III",
            "transparenz": "Erzeugt Bilder zu Beiträgen, die veröffentlicht werden",
            "gpai": "Nutzt ein eingekauftes Modell, bietet keins an"}
        text = tabelle(begruendung, rolle="anbieter, betreiber", transparenz="ja: synthetische-inhalte")
        werte = self.assertKlasse(text, "Transparenzpflichten (Art. 50)", 0, "transparenz")
        self.assertNotIn("Hochrisiko", werte["klasse"][0])
        self.assertEqual(werte["transparenz"], ["synthetische-inhalte"])


# --- Aufruffehler ---------------------------------------------------------------------------------

class AufruffehlerTest(EinordnungTestCase):
    def test_unbekannter_schritt(self):
        self.assertAufruffehler(tabelle().replace("| gpai |", "| modell |"), "unbekannter Schritt: modell")

    def test_doppelter_schritt(self):
        self.assertAufruffehler(tabelle().replace("| gpai |", "| rolle |"), "Schritt doppelt: rolle")

    def test_fehlende_tabelle(self):
        self.assertAufruffehler("Kein Beispiel mit Tabelle.\n", "keine Tabelle mit den Spalten Schritt und Antwort")
        self.assertAufruffehler("| Wert | Rang |\n|---|---|\n| Beispiel | 1 |\n",
                                "keine Tabelle mit den Spalten Schritt und Antwort")

    def test_fehlende_rechtsstand_datei(self):
        fehlt = os.path.join(self.tmp, "fehlt.yaml")
        self.assertAufruffehler(tabelle(), "Rechtsstand nicht lesbar", "--recht", fehlt)
        code, out, err = self.run_script("--recht", fehlt, "--auswahl")
        self.assertEqual((code, out), (2, ""))

    def test_bereich_nicht_im_rechtsstand(self):
        self.assertAufruffehler(tabelle(hochrisiko="ja: beispielbereich"),
                                "Bereich nicht im Rechtsstand: beispielbereich")
        self.assertAufruffehler(tabelle(transparenz="ja: beispielfall"), "Fall nicht im Rechtsstand: beispielfall")

    def test_hochrisiko_ja_ohne_bereich(self):
        for antwort in ("ja", "ja:"):
            with self.subTest(antwort=antwort):
                self.assertAufruffehler(tabelle(hochrisiko=antwort), "hochrisiko: ja ohne Bereich")
        self.assertAufruffehler(tabelle(transparenz="ja"), "transparenz: ja ohne Fall")

    def test_hochrisiko_nein_mit_ausnahme_ja(self):
        self.assertAufruffehler(tabelle(ausnahme="ja"), "ausnahme ja bei hochrisiko nein")

    def test_ausnahme_ja_bei_anhang_i(self):
        self.assertAufruffehler(tabelle(hochrisiko=f"ja: {produkt()}", ausnahme="ja"),
                                "die Ausnahme gilt nur für Bereiche nach Anhang III")

    def test_antwort_fehlt_oder_ungueltig(self):
        self.assertAufruffehler(tabelle(verboten="—"), "Antwort fehlt: verboten")
        self.assertAufruffehler(tabelle(verboten="vielleicht"), "ungültige Antwort bei verboten")
        self.assertAufruffehler(tabelle(rolle="nutzer"), "ungültige Antwort bei rolle")
        self.assertAufruffehler(tabelle(gpai=f"ja: {bereich()}"), "ungültige Antwort bei gpai")
        self.assertAufruffehler(tabelle().replace("| gpai | nein | Beispiel, erfunden | 01-zweck |\n", ""),
                                "Schritt fehlt: gpai")

    def test_kaputter_rechtsstand(self):
        text = lesen(RECHT)
        for fall_name, kaputt, needle in (
                ("stand kein Datum", re.sub(r"(?m)^stand: .*$", "stand: bald", text), "`stand` ist kein Datum"),
                ("Schlüssel fehlt", re.sub(r"(?m)^fristen: .*\n", "", text), "Schlüssel `fristen` fehlt"),
                ("Frist ohne Datum", text.replace("fristen: [", "fristen: [irgendwann hochrisiko, "),
                 "Frist nicht"),
                ("Namen fehlen", re.sub(r"(?m)^(anhang_iii_namen: \[[^,]*), ", r"\1 ", text),
                 "`anhang_iii_namen` hat nicht so viele Einträge"),
                ("kein Teilformat", text + "  eingerueckt: x\n", "Rechtsstand nicht lesbar")):
            with self.subTest(fall=fall_name):
                self.assertNotEqual(kaputt, text)
                pfad = self.schreibe(kaputt, "kaputt.yaml")
                self.assertAufruffehler(tabelle(), needle, "--recht", pfad)

    def test_falsche_argumente(self):
        for args in ((), ("--auswahl", "x.md"), ("--recht",), ("--unbekannt", "x.md"), ("a.md", "b.md")):
            with self.subTest(args=args):
                code, out, _ = self.run_script(*args)
                self.assertEqual((code, out), (2, ""))


# --- Rechtsstand ----------------------------------------------------------------------------------

class RechtsstandTest(EinordnungTestCase):
    def test_echte_datei_laeuft_durch_parse_subset(self):
        felder = parse_subset(numbered(lesen(RECHT)), RECHT)
        self.assertEqual(sorted(felder), sorted(einordnung.SCHLUESSEL))
        stand = recht()
        self.assertEqual(len(stand.bereiche), len(felder["anhang_iii"][0]))
        self.assertTrue(stand.faelle and stand.pflichten and stand.fristen)
        self.assertIn("2024/1689", stand.quelle)
        self.assertIn("2026/1744", stand.quelle)

    def test_auswahl(self):
        code, out, err = self.run_script("--auswahl")
        self.assertEqual((code, err), (0, ""))
        zeilen = [z.split("\t") for z in out.splitlines()]
        self.assertEqual(zeilen[0], ["rechtsstand", f"{recht().stand:%d.%m.%Y}"])
        self.assertEqual([z[1:] for z in zeilen if z[0] == "bereich"],
                         [list(b) for b in list(recht().bereiche.items()) + list(recht().produkte.items())])
        self.assertEqual([z[1] for z in zeilen if z[0] == "fall"], recht().faelle)

    def test_bereiche_decken_den_ganzen_punkt(self):
        # Anhang III Nr. 1 umfasst auch Kategorisierung und Emotionserkennung, Nr. 5 auch
        # Kreditwürdigkeit, Lebens- und Krankenversicherung und Notrufe: Wer Emotionen erkennt, findet
        # den Bereich unter denen, die der Skill anbietet.
        _, out, _ = self.run_script("--auswahl")
        namen = {z.split("\t")[1]: z.split("\t")[2] for z in out.splitlines() if z.startswith("bereich\t")}
        emotion = [k for k, name in namen.items() if "Emotionserkennung" in name]
        self.assertEqual(len(emotion), 1, namen)
        self.assertIn(emotion[0], recht().bereiche)
        self.assertIn("Kategorisierung", namen[emotion[0]])
        notruf = [name for name in namen.values() if "Notrufe" in name]
        self.assertEqual(len(notruf), 1, namen)
        for wort in ("Kreditwürdigkeit", "Krankenversicherung", "Öffentliche Leistungen"):
            self.assertIn(wort, notruf[0])
        self.assertKlasse(tabelle(hochrisiko=f"ja: {emotion[0]}"), f"Hochrisiko (Anhang III, {emotion[0]})", 0)

    def daten_und_kennungen(self):
        """Muster für jedes Datum (JJJJ-MM-TT und TT.MM.JJJJ) und jede Bereichskennung aus dem
        Rechtsstand (Anhang III und Anhang I), je als ganzes Wort."""
        stand = recht()
        tage = [f"{stand.stand:%Y-%m-%d}"] + [tag for tag, _ in stand.fristen]
        muster = []
        for tag in tage:
            jahr, monat, tag_ = tag.split("-")
            muster += [re.escape(tag), re.escape(f"{tag_}.{monat}.{jahr}")]
        muster += [r"(?<![\w-])" + re.escape(k) + r"(?![\w-])"
                   for k in list(stand.bereiche) + list(stand.produkte)]
        return [re.compile(m, re.IGNORECASE) for m in muster]

    def test_kein_datum_und_kein_bereich_im_code_und_skill(self):
        muster = self.daten_und_kennungen()
        self.assertGreater(len(muster), 10)
        for pfad in OHNE_RECHTSSTAND:
            text = lesen(pfad)
            with self.subTest(datei=os.path.relpath(pfad, ROOT)):
                self.assertEqual([m.pattern for m in muster if m.search(text)], [])

    def test_suche_trifft_ein_eingeschmuggeltes_datum_und_einen_bereich(self):
        # Gegenprobe: dieselbe Suche findet, was nicht dort stehen darf.
        muster = self.daten_und_kennungen()
        tag = recht().fristen[0][0]
        for text in (f"FRIST = '{tag}'", f"# gilt ab {tag[8:]}.{tag[5:7]}.{tag[:4]}",
                     f"BEREICH = '{bereich()}'"):
            with self.subTest(text=text):
                self.assertTrue(any(m.search(text) for m in muster), text)

    def test_geaenderte_frist_wirkt_ohne_codeaenderung(self):
        text = lesen(RECHT)
        alt = next(tag for tag, kennung in recht().fristen if kennung == "hochrisiko-anhang-iii")
        neu_text = text.replace(f"{alt} hochrisiko-anhang-iii", "2099-01-31 hochrisiko-anhang-iii")
        self.assertNotEqual(neu_text, text)
        kopie = self.schreibe(neu_text, "ai-act.yaml")
        tabelle_hr = tabelle(hochrisiko=f"ja: {bereich()}")
        _, vorher, _ = self.einordnen(tabelle_hr)
        code, nachher, err = self.einordnen(tabelle_hr, "--recht", kopie)
        self.assertEqual((code, err), (0, ""))
        self.assertEqual(vorher["frist"], [f"{alt} hochrisiko-anhang-iii"])
        self.assertEqual(nachher["frist"], ["2099-01-31 hochrisiko-anhang-iii"])
        # Ebenso Stand und ein neuer Bereich.
        neu_text = re.sub(r"(?m)^stand: .*$", "stand: 2099-02-01", neu_text)
        neu_text = neu_text.replace("anhang_iii: [", "anhang_iii: [beispielbereich, ")
        neu_text = neu_text.replace("anhang_iii_namen: [", "anhang_iii_namen: [Ein Beispielbereich, ")
        kopie = self.schreibe(neu_text, "ai-act.yaml")
        code, werte, err = self.einordnen(tabelle(hochrisiko="ja: beispielbereich"), "--recht", kopie)
        self.assertEqual((code, err), (0, ""))
        self.assertEqual(werte["klasse"], ["Hochrisiko (Anhang III, beispielbereich)"])
        self.assertEqual(werte["rechtsstand"], ["01.02.2099"])


# --- Skilltext ------------------------------------------------------------------------------------

# Regel für den Skilltext: kein Satz nennt `verboten` oder `hochrisiko` zusammen mit „→“ oder
# „ergibt“ — das wäre eine Ableitungsregel, und die steht nur in scripts/einordnung.py.
_SCHRITT = re.compile(r"(?i)verboten|hochrisiko")
_FOLGE = re.compile(r"(?i)→|ergibt")


def ableitungsregeln(text):
    return [satz for satz in saetze(text) if _SCHRITT.search(satz) and _FOLGE.search(satz)]


class SkillTextTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.text = lesen(SKILL)
        cls.flach = " ".join(cls.text.split())

    def test_kopf(self):
        kopf = self.text.split("\n---\n", 1)[0]
        self.assertIn("\nname: classify\n", kopf + "\n")
        self.assertRegex(kopf, r"\ndescription: \S")

    def test_ruft_einordnung_py_auf(self):
        self.assertIn("python3 <plugin>/scripts/einordnung.py --auswahl\n", self.text)
        self.assertIn("python3 <plugin>/scripts/einordnung.py documents/bausteine/29-einordnung-ai-act.md\n",
                      self.text)

    def test_keine_ableitungsregel(self):
        self.assertEqual(ableitungsregeln(self.text), [])

    def test_regel_trifft_eine_ableitung(self):
        for satz in ("Ist verboten ja, ergibt das die Klasse verboten.", "- hochrisiko ja → Hochrisiko",
                     "Bei `hochrisiko` ja mit Ausnahme ergibt sich: prüfen lassen."):
            self.assertEqual(ableitungsregeln(satz), [" ".join(satz.lstrip("- ").split())], satz)
        self.assertEqual(ableitungsregeln("Frag nach verbotenen Praktiken. Das Skript ergibt die Klasse."), [])

    def test_sechs_schritte_in_fester_reihenfolge(self):
        teil = self.text.split("\n## 3. Die sechs Schritte\n", 1)[1].split("\n## ", 1)[0]
        stellen = [teil.index(f"**{schritt}**") for schritt in einordnung.SCHRITTE]
        self.assertEqual(stellen, sorted(stellen))

    def test_passt_so_vor_dem_schreiben_und_ergebnis_nie_aendern(self):
        self.assertIn("Nur „Passt so“ gilt als ausdrückliches Ja", self.flach)
        self.assertIn("Ohne dieses Ja wird nichts geschrieben", self.flach)
        self.assertLess(self.text.index("„Passt so“ oder „Ändern“"),
                        self.text.index("Erst nach „Passt so“ schreibst du"))
        self.assertIn("Die Klasse selbst änderst du nie.", self.flach)
        self.assertIn("„in Baustein übernehmen“ oder „offen lassen“", self.flach)

    def test_bestand_und_belege(self):
        self.assertIn("python3 <plugin>/scripts/bestand.py .\n", self.text)
        self.assertIn("python3 <plugin>/scripts/belege.py . - <<'VORSCHLAG'\n", self.text)

    def test_erste_einschaetzung_keine_rechtsberatung(self):
        self.assertIn("erste Einschätzung", self.flach)
        self.assertIn("keine Rechtsberatung", self.flach)


if __name__ == "__main__":
    unittest.main()
