"""Selbsttests der Gates, Teil 3: evr-vollstaendig, gehalten-durch, rangfolge-vollstaendig, messweg in
Baustein 26, die Spalte Rang im Gate zahl und einordnung in den Bausteinen 29 und 30
(scripts/gates.py).

Vertrag: documents/decisions/0008-werte-im-system.md (auch der geplante Halter mit Vorgang), für
einordnung
documents/decisions/0015-einordnung-ai-act.md; Tabellenerkennung und Leer-Regel aus 0005,
Aufruf und Ausblendung wie 0004. Jedes Gate wird gegen einen echten Verstoß (Exit 1 mit Befundzeile an
der richtigen Zeile) und gegen einen sauberen Text (Exit 0) geprüft. Alle Werte, Anforderungen und
Kennzahlen sind erfunden und als Beispiel gedacht.
"""
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from test_gates_teil2 import GLOSSAR, ROOT, VORLAGE, GateTestCase, kopf, run_gate  # noqa: E402

W24 = "24-wertekette"
W26 = "26-werte-im-system"

EVR_SPALTEN = ("EVR", "Wert", "Anforderung", "Bedrohung", "Gegenmaßnahme", "gehalten durch",
               "Schaden", "Kennzahl", "Zielwert", "Messweg")
EVR_KOPF = "| " + " | ".join(EVR_SPALTEN) + " |\n" + "|---" * len(EVR_SPALTEN) + "|\n"
WERT_KOPF = "| Wert | Rang | Begründung |\n|---|---|---|\n"

# Eine vollständige EVR, Beispiel, erfunden. Jede Spalte lässt sich einzeln überschreiben.
EVR_GUT = {"EVR": "E1", "Wert": "Beispiel: Richtigkeit", "Anforderung": "Beispiel: Abgleich vor jedem Vorschlag",
           "Bedrohung": "Beispiel: vertauschter Datensatz", "Gegenmaßnahme": "Beispiel: Abgleich im Code",
           "gehalten durch": "code", "Schaden": "ja", "Kennzahl": "Beispiel: vertauschte Datensätze",
           "Zielwert": "keine", "Messweg": "Beispiel: Stichprobe, monatlich"}


def evr_zeile(**werte):
    zellen = dict(EVR_GUT)
    zellen.update({k.replace("_", " "): v for k, v in werte.items()})
    return "| " + " | ".join(zellen[s] for s in EVR_SPALTEN) + " |\n"


def wert_zeile(wert, rang, begruendung="Beispiel, erfunden"):
    return f"| {wert} | {rang} | {begruendung} |\n"


# kopf() hat sechs Zeilen; die Kopfzeile einer Tabelle direkt darunter ist Zeile 7, die erste
# Datenzeile Zeile 9.
ERSTE_ZEILE = 9


# --- evr-vollstaendig ----------------------------------------------------------------------------

class TestEvrVollstaendig(GateTestCase):
    def test_ohne_gegenmassnahme_blockiert_an_der_zeile(self):
        text = kopf(W26) + "\n# Werte im System\n\n" + EVR_KOPF + evr_zeile() + evr_zeile(
            EVR="E2", Gegenmaßnahme="")
        out = self.assertBlocked("evr-vollstaendig", text, 13)
        self.assertEqual(out.splitlines(), [
            f"{self.tmp}/bausteine/99-beispiel.md:13: evr-vollstaendig: Gegenmaßnahme fehlt: "
            + evr_zeile(EVR="E2", Gegenmaßnahme="").strip()])

    def test_jede_pflichtspalte_leer_blockiert(self):
        for spalte in ("Bedrohung", "Gegenmaßnahme", "Kennzahl", "Schaden"):
            for leer in ("", "—", "offen", "[offen]"):
                with self.subTest(spalte=spalte, leer=leer):
                    text = kopf(W26) + EVR_KOPF + evr_zeile(**{spalte: leer})
                    out = self.assertBlocked("evr-vollstaendig", text, ERSTE_ZEILE)
                    self.assertIn(f": evr-vollstaendig: {spalte} fehlt: ", out)
                    self.assertEqual(len(out.splitlines()), 1, out)

    def test_schaden_vielleicht_blockiert(self):
        for schaden in ("vielleicht", "jein", "ja?", "ja [Annahme]", "nein, außer im Notfall"):
            with self.subTest(schaden=schaden):
                text = kopf(W26) + EVR_KOPF + evr_zeile(Schaden=schaden)
                out = self.assertBlocked("evr-vollstaendig", text, ERSTE_ZEILE)
                self.assertIn(": evr-vollstaendig: Schaden weder ja noch nein: ", out)

    def test_schaden_ja_oder_nein_in_jeder_schreibweise_geht_durch(self):
        for schaden in ("ja", "nein", "Ja", "NEIN", "**ja**", "`nein`"):
            with self.subTest(schaden=schaden):
                self.assertPasses("evr-vollstaendig", kopf(W26) + EVR_KOPF + evr_zeile(Schaden=schaden))

    def test_vollstaendige_zeile_geht_durch(self):
        text = kopf(W26) + "\n# Werte im System\n\n" + EVR_KOPF + evr_zeile() + evr_zeile(
            EVR="E2", gehalten_durch="prompt", Schaden="nein")
        self.assertPasses("evr-vollstaendig", text)

    def test_fehlende_spalte_blockiert_an_der_kopfzeile(self):
        text = kopf(W26) + "| EVR | Wert | Gegenmaßnahme | Kennzahl | Schaden | Messweg |\n" \
            "|---|---|---|---|---|---|\n| E1 | Beispiel | Beispiel | Beispiel | ja | Beispiel |\n"
        out = self.assertBlocked("evr-vollstaendig", text, 7)
        self.assertEqual(len(out.splitlines()), 1, out)
        self.assertIn(":7: evr-vollstaendig: Spalte Bedrohung fehlt: | EVR | Wert |", out)

    def test_messweg_prueft_es_nicht(self):
        # Den Messweg prüft das Gate messweg; dieselbe Zelle gibt keinen zweiten Befund.
        self.assertPasses("evr-vollstaendig", kopf(W26) + EVR_KOPF + evr_zeile(Messweg=""))

    def test_zeile_ohne_evr_kein_befund(self):
        # Seit Runde 2 nur noch ganz leere Zeilen: jede Zelle leer, `—` oder nur Auszeichnung. Eine
        # Zeile mit Inhalt, aber ohne Kennung, blockiert (test_anforderung_ohne_kennung_blockiert).
        leer = "| " + " | ".join([""] * 10) + " |\n"
        strich = "| " + " | ".join(["—"] * 10) + " |\n"
        auszeichnung = "| " + " | ".join(["**", "&nbsp;", "", "—"] + [""] * 6) + " |\n"
        text = kopf(W26) + EVR_KOPF + leer + strich + auszeichnung
        for gate in ("evr-vollstaendig", "gehalten-durch", "messweg"):
            with self.subTest(gate=gate):
                self.assertPasses(gate, text)

    def test_anforderung_ohne_kennung_blockiert(self):
        # Critic-Befund I1: Anforderung ausgefüllt, Kennung leer oder `—`, keine Gegenmaßnahme,
        # nur prompt bei Schaden ja — jedes Gate meldet seinen Teil an der Zeile.
        for evr in ("", "—", "offen", "**"):
            with self.subTest(evr=evr):
                text = kopf(W26) + EVR_KOPF + evr_zeile(EVR=evr, Gegenmaßnahme="",
                                                        gehalten_durch="prompt", Schaden="ja")
                out = self.assertBlocked("evr-vollstaendig", text, ERSTE_ZEILE)
                self.assertEqual([z.split(": ")[2] for z in out.splitlines()],
                                 ["EVR fehlt", "Gegenmaßnahme fehlt"])
                self.assertIn("nur prompt bei Schaden",
                              self.assertBlocked("gehalten-durch", text, ERSTE_ZEILE))
        # Sonst vollständig: nur die Kennung fehlt.
        out = self.assertBlocked("evr-vollstaendig", kopf(W26) + EVR_KOPF + evr_zeile(EVR=""),
                                 ERSTE_ZEILE)
        self.assertEqual([z.split(": ")[2] for z in out.splitlines()], ["EVR fehlt"])

    def test_ausdruecklich_leer_gilt_als_fehlend(self):
        # Runde 2, N1: nur für evr-vollstaendig; `keine` als Gegenmaßnahme ist die Lücke selbst.
        for spalte in ("Bedrohung", "Gegenmaßnahme", "Kennzahl", "Schaden"):
            for leer in ("keine", "Keine", "KEINE.", "tbd", "TBD", "n/a", "N/A", "?", "??", "**",
                         "&nbsp;", "<br>", "` `"):
                with self.subTest(spalte=spalte, leer=leer):
                    out = self.assertBlocked("evr-vollstaendig",
                                             kopf(W26) + EVR_KOPF + evr_zeile(**{spalte: leer}),
                                             ERSTE_ZEILE)
                    self.assertEqual([z.split(": ")[2] for z in out.splitlines()], [f"{spalte} fehlt"])

    def test_inhalt_mit_keine_geht_durch(self):
        text = kopf(W26) + EVR_KOPF + evr_zeile(Gegenmaßnahme="Beispiel: keine Übernahme ohne Prüfung",
                                                Bedrohung="Beispiel: n/a-Werte im Export",
                                                Kennzahl="Beispiel: Fälle ohne Antwort?")
        self.assertPasses("evr-vollstaendig", text)

    def test_ausdruecklich_leer_nur_in_evr_vollstaendig(self):
        # Die Leer-Regel aus 0005 bleibt für die übrigen Gates, wie sie ist.
        self.assertPasses("messweg", kopf(W26) + EVR_KOPF + evr_zeile(Messweg="tbd"))
        self.assertBlocked("messweg", kopf(W26) + EVR_KOPF + evr_zeile(Messweg="—"), ERSTE_ZEILE)

    def test_nur_in_26(self):
        schlecht = EVR_KOPF + evr_zeile(Gegenmaßnahme="", Schaden="vielleicht")
        self.assertBlocked("evr-vollstaendig", kopf(W26) + schlecht, ERSTE_ZEILE)
        self.assertPasses("evr-vollstaendig", kopf(W24) + schlecht, name=f"bausteine/{W26}.md")
        self.assertPasses("evr-vollstaendig", kopf("04-anforderungen") + schlecht)
        self.assertPasses("evr-vollstaendig", schlecht, name=f"bausteine/{W26}.md")


# --- gehalten-durch ------------------------------------------------------------------------------

class TestGehaltenDurch(GateTestCase):
    def test_nur_prompt_bei_schaden_ja_blockiert(self):
        text = kopf(W26) + EVR_KOPF + evr_zeile(gehalten_durch="prompt", Schaden="ja")
        out = self.assertBlocked("gehalten-durch", text, ERSTE_ZEILE)
        self.assertEqual(len(out.splitlines()), 1, out)
        self.assertIn(": gehalten-durch: nur prompt bei Schaden (Grundsatz: Regel mit Schaden ist "
                      "Code): | E1 |", out)

    def test_eintrag_regel_blockiert(self):
        for halter, unbekannt in (("regel", ["regel"]), ("code, regel", ["regel"]),
                                  ("magie, prompt", ["magie"]), ("Oberflache", ["Oberflache"]),
                                  ("code; gate", ["code; gate"])):
            with self.subTest(halter=halter):
                text = kopf(W26) + EVR_KOPF + evr_zeile(gehalten_durch=halter, Schaden="nein")
                out = self.assertBlocked("gehalten-durch", text, ERSTE_ZEILE)
                self.assertEqual([z.split(": ")[2].split(" (")[0] for z in out.splitlines()],
                                 [f"unbekannter Wert {u}" for u in unbekannt])
                self.assertIn("(erlaubt: code, gate, prompt, oberflaeche, mensch, betrieb)", out)

    def test_leere_zelle_blockiert(self):
        for leer in ("", "—", "offen", ",", " , "):
            with self.subTest(leer=leer):
                text = kopf(W26) + EVR_KOPF + evr_zeile(gehalten_durch=leer)
                out = self.assertBlocked("gehalten-durch", text, ERSTE_ZEILE)
                self.assertEqual(len(out.splitlines()), 1, out)
                self.assertIn(": gehalten-durch: gehalten durch fehlt: ", out)

    def test_nur_prompt_bei_schaden_nein_geht_durch(self):
        self.assertPasses("gehalten-durch",
                          kopf(W26) + EVR_KOPF + evr_zeile(gehalten_durch="prompt", Schaden="nein"))

    def test_code_und_prompt_bei_schaden_ja_geht_durch(self):
        self.assertPasses("gehalten-durch",
                          kopf(W26) + EVR_KOPF + evr_zeile(gehalten_durch="code, prompt", Schaden="ja"))

    def test_jeder_wert_der_liste_geht_durch(self):
        for halter in ("code", "gate", "oberflaeche", "mensch", "betrieb",
                       "code, gate, prompt, oberflaeche, mensch, betrieb", "Code", " gate ",
                       "`mensch`", "**betrieb**", "Prompt, Gate"):
            with self.subTest(halter=halter):
                self.assertPasses("gehalten-durch",
                                  kopf(W26) + EVR_KOPF + evr_zeile(gehalten_durch=halter, Schaden="ja"))

    def test_prompt_doppelt_ist_weiter_nur_prompt(self):
        for halter in ("prompt, prompt", "Prompt", "`prompt`"):
            with self.subTest(halter=halter):
                text = kopf(W26) + EVR_KOPF + evr_zeile(gehalten_durch=halter, Schaden="**Ja**")
                self.assertIn("nur prompt bei Schaden",
                              self.assertBlocked("gehalten-durch", text, ERSTE_ZEILE))

    def test_fehlende_spalte_blockiert_an_der_kopfzeile(self):
        text = kopf(W26) + "| EVR | Wert | Schaden |\n|---|---|---|\n| E1 | Beispiel | ja |\n"
        out = self.assertBlocked("gehalten-durch", text, 7)
        self.assertEqual(len(out.splitlines()), 1, out)
        self.assertIn(":7: gehalten-durch: Spalte gehalten durch fehlt: ", out)

    def test_anforderung_ohne_kennung_wird_geprueft(self):
        # Critic-Befund I1: auch ohne Kennung prüft gehalten-durch jede Zeile mit Inhalt.
        for halter, erwartet in (("", "gehalten durch fehlt"), ("regel", "unbekannter Wert regel"),
                                 ("gate [offen: Beispiel]", "gehalten durch offen")):
            with self.subTest(halter=halter):
                text = kopf(W26) + EVR_KOPF + evr_zeile(EVR="—", gehalten_durch=halter, Schaden="nein")
                out = self.assertBlocked("gehalten-durch", text, ERSTE_ZEILE)
                self.assertEqual([z.split(": ")[2].split(" (")[0] for z in out.splitlines()], [erwartet])
        self.assertPasses("gehalten-durch",
                          kopf(W26) + EVR_KOPF + evr_zeile(EVR="", gehalten_durch="code, prompt"))

    def test_schaden_ungueltig_meldet_evr_vollstaendig_nicht_gehalten_durch(self):
        # Nur bei Schaden ja blockiert prompt allein; ein ungültiger oder leerer Schaden ist der
        # Befund von evr-vollstaendig, nicht ein zweiter hier.
        for schaden in ("vielleicht", ""):
            with self.subTest(schaden=schaden):
                text = kopf(W26) + EVR_KOPF + evr_zeile(gehalten_durch="prompt", Schaden=schaden)
                self.assertPasses("gehalten-durch", text)
                self.assertBlocked("evr-vollstaendig", text, ERSTE_ZEILE)

    def test_nur_in_26(self):
        schlecht = EVR_KOPF + evr_zeile(gehalten_durch="prompt", Schaden="ja") + evr_zeile(
            EVR="E2", gehalten_durch="regel")
        self.assertBlocked("gehalten-durch", kopf(W26) + schlecht, ERSTE_ZEILE)
        self.assertPasses("gehalten-durch", kopf(W24) + schlecht, name=f"bausteine/{W26}.md")
        self.assertPasses("gehalten-durch", schlecht, name=f"bausteine/{W26}.md")


# --- gehalten-durch: Schreibweisen aus der Praxis (Runde 1b) ------------------------------------

class TestGehaltenDurchSchreibweisen(GateTestCase):
    """Normierung vor dem Abgleich mit der festen Liste: Groß-/Kleinschreibung, Trenner `,` `+` `/`
    `und`, Erläuterung in Klammern, `oberfläche` und `hook` als Aliase, Vermerk `[offen: …]`."""

    def text(self, halter, schaden="ja"):
        return kopf(W26) + EVR_KOPF + evr_zeile(gehalten_durch=halter, Schaden=schaden)

    def befunde(self, halter, schaden="ja"):
        out = self.assertBlocked("gehalten-durch", self.text(halter, schaden), ERSTE_ZEILE)
        return [z.split(": ")[2].split(" (")[0] for z in out.splitlines()]

    def test_gross_klein_egal(self):
        for halter in ("CODE", "Gate", "MeNsCh", "BETRIEB"):
            with self.subTest(halter=halter):
                self.assertPasses("gehalten-durch", self.text(halter))
        self.assertEqual(self.befunde("PROMPT"), ["nur prompt bei Schaden"])
        self.assertEqual(self.befunde("CODEX"), ["unbekannter Wert CODEX"])

    def test_trenner_komma_plus_schraegstrich_und(self):
        for halter in ("code, gate", "code + mensch", "code/gate", "Oberflaeche und Mensch",
                       "CODE+GATE", "code / mensch und betrieb"):
            with self.subTest(halter=halter):
                self.assertPasses("gehalten-durch", self.text(halter))
        for halter, erwartet in (("code; gate", ["unbekannter Wert code; gate"]),
                                 ("code & gate", ["unbekannter Wert code & gate"]),
                                 ("code sowie gate", ["unbekannter Wert code sowie gate"]),
                                 ("prompt + prompt", ["nur prompt bei Schaden"]),
                                 ("Prompt und prompt", ["nur prompt bei Schaden"])):
            with self.subTest(halter=halter):
                self.assertEqual(self.befunde(halter), erwartet)

    def test_und_nur_als_ganzes_wort(self):
        # `Grund` enthält „und“, ist aber kein Trenner.
        self.assertEqual(self.befunde("Grundcode"), ["unbekannter Wert Grundcode"])

    def test_erlaeuterung_in_klammern(self):
        for halter in ("Code (Filter in app.py)", "CODE (Beispielmodul) + GATE (Beispielliste)",
                       "code (Liste, Datei/Ordner und mehr)", "Mensch (Beispielrolle) und Oberfläche"):
            with self.subTest(halter=halter):
                self.assertPasses("gehalten-durch", self.text(halter))
        self.assertEqual(self.befunde("Prompt (Systemprompt, Abschnitt Ton)"),
                         ["nur prompt bei Schaden"])
        self.assertEqual(self.befunde("Regel (im Code)"), ["unbekannter Wert Regel"])
        self.assertPasses("gehalten-durch", self.text("Prompt (Systemprompt)", schaden="nein"))

    def test_oberflaeche_mit_umlaut(self):
        for halter in ("oberfläche", "OBERFLÄCHE + BETRIEB", "Oberfläche"):
            with self.subTest(halter=halter):
                self.assertPasses("gehalten-durch", self.text(halter))
        self.assertEqual(self.befunde("Oberflache"), ["unbekannter Wert Oberflache"])

    def test_hook_zaehlt_als_gate(self):
        for halter in ("hook", "BETRIEB/HOOK", "Hook (vor dem Schreiben)", "prompt + hook"):
            with self.subTest(halter=halter):
                self.assertPasses("gehalten-durch", self.text(halter))
        self.assertEqual(self.befunde("hooks"), ["unbekannter Wert hooks"])

    def test_vermerk_offen_ist_eigener_befund(self):
        for halter, erwartet in (("gate [offen: Beispielliste fehlt]", ["gehalten durch offen"]),
                                 ("[offen: noch zu klären]", ["gehalten durch offen"]),
                                 ("code [offen]", ["gehalten durch offen"]),
                                 ("Gate (Liste) [Offen: Quelle]", ["gehalten durch offen"]),
                                 ("prompt [offen: Gate geplant]",
                                  ["gehalten durch offen", "nur prompt bei Schaden"]),
                                 ("magie [offen: x]", ["gehalten durch offen", "unbekannter Wert magie"])):
            with self.subTest(halter=halter):
                self.assertEqual(sorted(self.befunde(halter)), sorted(erwartet))
        # Andere Klammern als der Vermerk offen bleiben Teil des Eintrags.
        self.assertEqual(self.befunde("code [Annahme]"), ["unbekannter Wert code [Annahme]"])

    def test_normierte_werte_ohne_befund(self):
        self.assertPasses("gehalten-durch",
                          self.text("CODE (Beispielmodul) + GATE, Oberfläche und Mensch / Betrieb"))


# --- gehalten-durch: geplanter Halter mit Vorgang (0008) ----------------------------------------

class TestGeplanterHalterMitVorgang(GateTestCase):
    """Ein Vermerk `[offen: …]` mit Vorgang (`#<zahl>` oder Issue-URL) ist eine dokumentierte Lücke:
    kein `gehalten durch offen`; ein geplantes `code` oder `gate` mit Vorgang hebt `nur prompt bei
    Schaden` auf. Vorgangsnummern und Inhalte sind erfunden, Beispiel."""

    def text(self, halter, schaden="ja"):
        return kopf(W26) + EVR_KOPF + evr_zeile(gehalten_durch=halter, Schaden=schaden)

    def befunde(self, halter, schaden="ja"):
        out = self.assertBlocked("gehalten-durch", self.text(halter, schaden), ERSTE_ZEILE)
        return sorted(z.split(": ")[2].split(" (")[0] for z in out.splitlines())

    def test_dokumentierte_luecke_geht_durch(self):
        for halter in ("[offen: code (Beispiel Opt-out, #124)]", "[offen: gate (#5)]",
                       "code, [offen: gate (Beispielliste, #12)]", "[Offen: Code, #124]",
                       "[offen: code (Beispiel, #124)] [offen: gate (Beispiel, #125)]"):
            with self.subTest(halter=halter):
                self.assertPasses("gehalten-durch", self.text(halter))

    def test_prompt_und_geplanter_code_mit_vorgang_bei_schaden_geht_durch(self):
        for halter in ("prompt, [offen: code (Beispielsperre, #123)]", "prompt [offen: gate (#9)]",
                       "Prompt (Systemprompt) + [offen: hook (Beispiel, #2)]"):
            with self.subTest(halter=halter):
                self.assertPasses("gehalten-durch", self.text(halter))

    def test_ohne_vorgang_blockiert_weiter(self):
        self.assertEqual(self.befunde("[offen: code (Beispielsperre)]"), ["gehalten durch offen"])
        self.assertEqual(self.befunde("prompt, [offen: code (Beispielsperre)]"),
                         ["gehalten durch offen", "nur prompt bei Schaden"])
        self.assertEqual(self.befunde("[offen]"), ["gehalten durch fehlt"])
        self.assertEqual(self.befunde("offen"), ["gehalten durch fehlt"])
        # Eine Zahl ohne `#` ist kein Vorgang, ein `#` ohne Zahl auch nicht.
        self.assertEqual(self.befunde("[offen: code (Beispiel 437)]"), ["gehalten durch offen"])
        self.assertEqual(self.befunde("[offen: code (#Beispiel)]"), ["gehalten durch offen"])

    def test_geplanter_halter_ausser_code_und_gate_hebt_nur_prompt_nicht_auf(self):
        for halter in ("prompt, [offen: mensch (#5)]", "prompt, [offen: oberflaeche (Beispiel, #5)]",
                       "prompt, [offen: betrieb (#5)]", "prompt, [offen: prompt (#5)]",
                       "[offen: prompt (Beispiel, #5)]"):
            with self.subTest(halter=halter):
                self.assertEqual(self.befunde(halter), ["nur prompt bei Schaden"])
        self.assertPasses("gehalten-durch", self.text("prompt, [offen: mensch (#5)]", schaden="nein"))

    def test_mehrere_vermerke_jeder_einzeln(self):
        self.assertEqual(self.befunde("[offen: code (Beispiel A, #5)] [offen: gate (Beispiel B)]"),
                         ["gehalten durch offen"])
        self.assertEqual(self.befunde("[offen: gate (Beispiel B)], [offen: code (Beispiel A, #5)]"),
                         ["gehalten durch offen"])

    def test_vorgang_als_url(self):
        for halter in ("[offen: code (https://github.com/beispiel/repo/issues/12)]",
                       "prompt, [offen: code (https://github.com/beispiel/repo/issues/12)]",
                       "[offen: gate (Beispiel, https://gitlab.example/beispiel/repo/-/issues/7)]"):
            with self.subTest(halter=halter):
                self.assertPasses("gehalten-durch", self.text(halter))
        # Eine URL ohne Issue-Nummer ist kein Vorgang.
        self.assertEqual(self.befunde("[offen: code (https://github.com/beispiel/repo)]"),
                         ["gehalten durch offen"])

    def test_vermerk_mit_vorgang_steht_vor_der_klammer_entfernung(self):
        # Die Nummer steht in der Klammer des Vermerks; `halter_eintraege` entfernt sie, bevor er den
        # Vermerk sieht. `halter_vermerke` liest die Zelle, wie sie steht.
        sys.path.insert(0, os.path.join(ROOT, "scripts"))
        import gates
        self.assertEqual(gates.halter_vermerke("prompt, [offen: code (Beispiel, #123)]"),
                         [(True, {"code"})])
        self.assertEqual(gates.halter_vermerke("[offen: code (Beispiel A, #5)] [offen: Gate (B)]"),
                         [(True, {"code"}), (False, {"gate"})])
        self.assertEqual(gates.halter_vermerke("code"), [])

    def test_vorgang_im_vermerk_ist_fuer_zahl_keine_zahl(self):
        # Sonst blockierte `zahl` den Export, obwohl `gehalten-durch` die Lücke durchlässt.
        for halter in ("[offen: code (Beispiel, #123)]",
                       "[offen: code (https://github.com/beispiel2/repo/issues/12)]"):
            with self.subTest(halter=halter):
                self.assertPasses("zahl", self.text(halter))
        # Außerhalb des Vermerks und neben einer anderen Zahl im Vermerk bleibt die Ziffer ein Befund.
        for halter in ("code (Beispiel, #123)", "[offen: code (Beispiel 3 Tage, #123)]"):
            with self.subTest(halter=halter):
                self.assertBlocked("zahl", self.text(halter), ERSTE_ZEILE)

    def test_entscheidung_0008_nennt_die_ausnahme_in_0004(self):
        pfad = os.path.join(ROOT, "documents", "decisions",
                            "0008-werte-im-system.md")
        with open(pfad, encoding="utf-8") as fh:
            self.assertIn("0004-gates-aufruf-und-ausnahmen.md", fh.read())


# --- rangfolge-vollstaendig ----------------------------------------------------------------------

class TestRangfolge(GateTestCase):
    def werte(self, *zeilen, name=f"bausteine/{W24}.md"):
        return self.write(kopf(W24) + WERT_KOPF + "".join(zeilen), name)

    def evr(self, *zeilen, name=f"bausteine/{W26}.md"):
        return self.write(kopf(W26) + EVR_KOPF + "".join(zeilen), name)

    def test_wert_ohne_rang_blockiert(self):
        for leer in ("", "—", "offen"):
            with self.subTest(leer=leer):
                text = kopf(W24) + WERT_KOPF + wert_zeile("Beispiel: Richtigkeit", "1") + \
                    wert_zeile("Beispiel: Ruhe", leer)
                out = self.assertBlocked("rangfolge-vollstaendig", text, ERSTE_ZEILE + 1)
                self.assertEqual(len(out.splitlines()), 1, out)
                self.assertIn(": rangfolge-vollstaendig: Rang fehlt: | Beispiel: Ruhe |", out)

    def test_doppelter_rang_blockiert_an_der_spaeteren_zeile(self):
        text = kopf(W24) + WERT_KOPF + wert_zeile("Beispiel: Richtigkeit", "1") + \
            wert_zeile("Beispiel: Tempo", "2") + wert_zeile("Beispiel: Ruhe", "**1**")
        out = self.assertBlocked("rangfolge-vollstaendig", text, ERSTE_ZEILE + 2)
        self.assertEqual(out.splitlines(), [
            f"{self.tmp}/bausteine/99-beispiel.md:11: rangfolge-vollstaendig: Rang 1 doppelt, auch "
            "Zeile 9: | Beispiel: Ruhe | **1** | Beispiel, erfunden |"])

    def test_rang_keine_ganze_zahl_ab_1_blockiert(self):
        for rang in ("0", "erster", "1.5", "-1", "1 [Annahme]", "1a", "eins"):
            with self.subTest(rang=rang):
                text = kopf(W24) + WERT_KOPF + wert_zeile("Beispiel: Richtigkeit", rang)
                out = self.assertBlocked("rangfolge-vollstaendig", text, ERSTE_ZEILE)
                self.assertIn(": rangfolge-vollstaendig: Rang keine ganze Zahl ab 1: ", out)

    def test_vollstaendige_rangfolge_geht_durch(self):
        text = kopf(W24) + "\n# Wertekette\n\n" + WERT_KOPF + wert_zeile("Beispiel: Richtigkeit", "1") \
            + wert_zeile("Beispiel: Vertraulichkeit", "**2**") + wert_zeile("Beispiel: Entlastung", "3") \
            + "\n| Kennzahl | Zielwert | Messweg |\n|---|---|---|\n| Beispiel: Quote | hoch | Zählung |\n"
        self.assertPasses("rangfolge-vollstaendig", text)

    def test_fehlende_spalte_rang_blockiert_an_der_kopfzeile(self):
        text = kopf(W24) + "| Wert | Begründung |\n|---|---|\n| Beispiel: Richtigkeit | geht vor |\n"
        out = self.assertBlocked("rangfolge-vollstaendig", text, 7)
        self.assertIn(":7: rangfolge-vollstaendig: Spalte Rang fehlt: ", out)

    def test_nur_in_24(self):
        schlecht = WERT_KOPF + wert_zeile("Beispiel: A", "1") + wert_zeile("Beispiel: B", "1") + \
            wert_zeile("Beispiel: C", "")
        self.assertBlocked("rangfolge-vollstaendig", kopf(W24) + schlecht, ERSTE_ZEILE + 1)
        self.assertPasses("rangfolge-vollstaendig", kopf("27-prompt-spezifikation") + schlecht)
        self.assertPasses("rangfolge-vollstaendig", schlecht, name=f"bausteine/{W24}.md")

    # Abgleich mit 26 im selben Ordner — Befund an der Zeile in 26.

    def test_wert_aus_26_fehlt_in_24_befund_an_der_zeile_in_26(self):
        w24 = self.werte(wert_zeile("Beispiel: Richtigkeit", "1"), wert_zeile("Beispiel: Ruhe", "2"))
        w26 = self.evr(evr_zeile(), evr_zeile(EVR="E2", Wert="Beispiel: Vertraulichkeit"),
                       evr_zeile(EVR="E3", Wert="Beispiel: Ruhe"))
        befund = (f"{w26}:{ERSTE_ZEILE + 1}: rangfolge-vollstaendig: Wert nicht in der Rangfolge: "
                  + evr_zeile(EVR="E2", Wert="Beispiel: Vertraulichkeit").strip())
        for pfade in ([os.path.dirname(w24)], [w24], [w26], [w24, w26], [w26, w24]):
            with self.subTest(pfade=pfade):
                code, out, err = run_gate("rangfolge-vollstaendig", *pfade)
                self.assertEqual((code, err), (1, ""), out)
                # Gleich, welcher der beiden geprüft wird; liegen beide im Aufruf, nur einmal.
                self.assertEqual(out.splitlines(), [befund])

    def test_abgleich_vollstaendig_geht_durch(self):
        self.werte(wert_zeile("Beispiel: Richtigkeit", "1"), wert_zeile("Beispiel: Vertraulichkeit", "2"))
        self.evr(evr_zeile(), evr_zeile(EVR="E2", Wert="  **beispiel:   vertraulichkeit** "))
        self.assertEqual(run_gate("rangfolge-vollstaendig", os.path.join(self.tmp, "bausteine")),
                         (0, "", ""))

    def test_abgleich_auch_fuer_anforderung_ohne_kennung(self):
        # Critic-Befund I1: der Abgleich prüft jede Zeile mit Inhalt, auch ohne Kennung.
        self.werte(wert_zeile("Beispiel: Richtigkeit", "1"))
        w26 = self.evr(evr_zeile(), evr_zeile(EVR="", Wert="Beispiel: Fehlt"),
                       evr_zeile(EVR="—", Wert=""))
        code, out, _ = run_gate("rangfolge-vollstaendig", w26)
        self.assertEqual(code, 1)
        self.assertEqual([z.split(": ")[0] + ": " + z.split(": ")[2] for z in out.splitlines()],
                         [f"{w26}:{ERSTE_ZEILE + 1}: Wert nicht in der Rangfolge",
                          f"{w26}:{ERSTE_ZEILE + 2}: Wert fehlt"])
        # Eine ganz leere Zeile ist keine Anforderung.
        w26 = self.evr(evr_zeile(), "| " + " | ".join([""] * 10) + " |\n")
        self.assertEqual(run_gate("rangfolge-vollstaendig", w26), (0, "", ""))

    def test_26_ohne_spalte_wert_oder_mit_leerem_wert_blockiert(self):
        w24 = self.werte(wert_zeile("Beispiel: Richtigkeit", "1"))
        w26 = self.write(kopf(W26) + "| EVR | Anforderung |\n|---|---|\n| E1 | Beispiel |\n",
                         f"bausteine/{W26}.md")
        code, out, _ = run_gate("rangfolge-vollstaendig", w24)
        self.assertEqual(code, 1)
        self.assertEqual(out, f"{w26}:7: rangfolge-vollstaendig: Spalte Wert fehlt: "
                              "| EVR | Anforderung |\n")
        w26 = self.evr(evr_zeile(Wert="—"))
        code, out, _ = run_gate("rangfolge-vollstaendig", w24)
        self.assertEqual(code, 1)
        self.assertIn(f"{w26}:{ERSTE_ZEILE}: rangfolge-vollstaendig: Wert fehlt: ", out)

    def test_ohne_26_im_selben_ordner_kein_abgleich(self):
        w24 = self.werte(wert_zeile("Beispiel: Richtigkeit", "1"))
        andere = self.evr(evr_zeile(Wert="Beispiel: Fehlt"), name=f"anderer/{W26}.md")
        self.assertEqual(run_gate("rangfolge-vollstaendig", w24), (0, "", ""))
        self.assertEqual(run_gate("rangfolge-vollstaendig", andere), (0, "", ""))
        self.assertEqual(run_gate("rangfolge-vollstaendig", w24, andere), (0, "", ""))

    def test_partner_zaehlt_nach_dem_kopf(self):
        # Eine Datei 26-werte-im-system.md, deren Kopf einen anderen Baustein nennt, ist nicht 26.
        w24 = self.werte(wert_zeile("Beispiel: Richtigkeit", "1"))
        self.write(kopf("05-ablauf") + EVR_KOPF + evr_zeile(Wert="Beispiel: Fehlt"),
                   f"bausteine/{W26}.md")
        self.assertEqual(run_gate("rangfolge-vollstaendig", w24), (0, "", ""))

    def test_alle_meldet_den_abgleich_einmal(self):
        self.write(GLOSSAR, "glossar.md")
        self.werte(wert_zeile("Beispiel: Richtigkeit", "1"))
        w26 = self.evr(evr_zeile(Wert="Beispiel: Fehlt"))
        code, out, err = run_gate("alle", os.path.join(self.tmp, "bausteine"))
        self.assertEqual((code, err), (1, ""), out)
        self.assertEqual(out.splitlines(), [
            f"{w26}:{ERSTE_ZEILE}: rangfolge-vollstaendig: Wert nicht in der Rangfolge: "
            + evr_zeile(Wert="Beispiel: Fehlt").strip()])


# --- messweg in 26 -------------------------------------------------------------------------------

class TestMesswegIn26(GateTestCase):
    def test_kennzahl_ohne_messweg_blockiert_und_evr_meldet_dieselbe_zelle_nicht(self):
        text = kopf(W26) + EVR_KOPF + evr_zeile(Messweg="")
        out = self.assertBlocked("messweg", text, ERSTE_ZEILE)
        self.assertIn(": messweg: Messweg fehlt: | E1 |", out)
        self.assertPasses("evr-vollstaendig", text)
        self.write(GLOSSAR, "glossar.md")
        code, out, err = run_gate("alle", os.path.join(self.tmp, "bausteine", "99-beispiel.md"))
        self.assertEqual(err, "")
        self.assertEqual([z.split(": ")[1] for z in out.splitlines()], ["messweg"], out)

    def test_spalte_messweg_fehlt_meldet_nur_messweg(self):
        text = kopf(W26) + "| EVR | Bedrohung | Gegenmaßnahme | Kennzahl | Schaden |\n" \
            "|---|---|---|---|---|\n| E1 | Beispiel | Beispiel | Beispiel | nein |\n"
        self.assertIn(":7: messweg: Spalte Messweg fehlt: ", self.assertBlocked("messweg", text, 7))
        self.assertPasses("evr-vollstaendig", text)

    def test_mit_messweg_geht_durch(self):
        self.assertPasses("messweg", kopf(W26) + EVR_KOPF + evr_zeile())


# --- zahl: Spalte Rang ---------------------------------------------------------------------------

class TestZahlRang(GateTestCase):
    def test_ganze_zahl_in_spalte_rang_ist_ausgenommen(self):
        text = kopf(W24) + WERT_KOPF + wert_zeile("Beispiel: Richtigkeit", "1") + \
            wert_zeile("Beispiel: Ruhe", "**12**") + wert_zeile("Beispiel: Tempo", " 3 ")
        self.assertPasses("zahl", text)

    def test_zahl_in_einer_anderen_spalte_bleibt_ein_befund(self):
        text = kopf(W24) + WERT_KOPF + wert_zeile("Beispiel: Richtigkeit", "1", "in 3 Fällen")
        self.assertBlocked("zahl", text, ERSTE_ZEILE)
        self.assertPasses("zahl", text.replace("in 3 Fällen", "in 3 [Annahme] Fällen"))

    def test_rang_ohne_ganze_zahl_bleibt_ein_befund(self):
        for rang in ("1.5", "2 von 3", "1a", "-1"):
            with self.subTest(rang=rang):
                self.assertBlocked("zahl", kopf(W24) + WERT_KOPF + wert_zeile("Beispiel", rang),
                                   ERSTE_ZEILE)

    def test_dieselbe_zahl_ausserhalb_der_spalte_rang_blockiert(self):
        self.assertBlocked("zahl", kopf(W24) + "| Wert | Stufe |\n|---|---|\n| Beispiel | 1 |\n",
                           ERSTE_ZEILE)
        self.assertBlocked("zahl", kopf(W24) + "Beispiel mit Rang 1 im Fließtext.\n", 7)
        # Ohne Trennzeile ist es keine Tabelle, also auch keine Spalte Rang.
        self.assertBlocked("zahl", kopf(W24) + "| Wert | Rang |\n| Beispiel | 1 |\n", 8)

    def test_kennung_in_spalte_evr_ist_ausgenommen(self):
        for evr in ("EVR-01", "E2", "W-3", "**EVR-42**", "BW-07", "ABCD-123"):
            with self.subTest(evr=evr):
                self.assertPasses("zahl", kopf(W26) + EVR_KOPF + evr_zeile(EVR=evr))

    def test_zahl_in_einer_anderen_zelle_derselben_zeile_bleibt_ein_befund(self):
        text = kopf(W26) + EVR_KOPF + evr_zeile(EVR="EVR-01", Zielwert="höchstens 5")
        self.assertBlocked("zahl", text, ERSTE_ZEILE)
        self.assertPasses("zahl", text.replace("höchstens 5", "höchstens 5 [Annahme]"))
        # Hinter der Kennung in derselben Zelle gilt die Regel weiter.
        self.assertBlocked("zahl", kopf(W26) + EVR_KOPF + evr_zeile(EVR="EVR-01 ab 2027"), ERSTE_ZEILE)

    def test_kennung_hoechstens_vier_buchstaben_und_drei_ziffern(self):
        # Runde 2, N2: Kennung = ein bis vier Großbuchstaben, Bindestrich oder keiner, ein bis drei
        # Ziffern, danach endet das Wort.
        for evr in ("ABCD-123", "A1", "BW-007"):
            with self.subTest(evr=evr):
                self.assertPasses("zahl", kopf(W26) + EVR_KOPF + evr_zeile(EVR=evr))
        for evr in ("Umsatz-2026", "ABCDE-1", "EVR-1234", "EVR-01:", "EVR-01/2", "Bw-07"):
            with self.subTest(evr=evr):
                self.assertBlocked("zahl", kopf(W26) + EVR_KOPF + evr_zeile(EVR=evr), ERSTE_ZEILE)
        for wert in ("Budget-5000", "Umsatz-2026 Beispiel"):
            with self.subTest(wert=wert):
                self.assertBlocked("zahl", kopf(W24) + WERT_KOPF + wert_zeile(wert, "1"), ERSTE_ZEILE)

    def test_rang_nur_in_einer_tabelle_mit_spalte_wert(self):
        # Runde 2, N2: ohne Spalte Wert ist eine Spalte Rang eine gewöhnliche Spalte.
        self.assertBlocked("zahl", kopf("05-ablauf") + "| Schritt | Rang |\n|---|---|\n"
                           "| Beispiel | 5000 |\n", ERSTE_ZEILE)
        self.assertBlocked("zahl", kopf(W24) + "| Rang | Begründung |\n|---|---|\n"
                           "| 1 | Beispiel |\n", ERSTE_ZEILE)
        self.assertPasses("zahl", kopf("05-ablauf") + "| Wert | Rang |\n|---|---|\n| Beispiel | 2 |\n")

    def test_keine_kennung_bleibt_ein_befund(self):
        for evr in ("01", "E2.5", "EVR-01a", "evr-01", "1-EVR"):
            with self.subTest(evr=evr):
                self.assertBlocked("zahl", kopf(W26) + EVR_KOPF + evr_zeile(EVR=evr), ERSTE_ZEILE)

    def test_kennung_in_spalte_wert_von_24_und_27(self):
        self.assertPasses("zahl", kopf(W24) + WERT_KOPF + wert_zeile("BW-07 Beispielwert Sorgfalt", "1"))
        self.assertPasses("zahl", kopf("27-prompt-spezifikation") + "| Wert | Haltung | Prüffrage |\n"
                          "|---|---|---|\n| W-3 Beispiel | ruhig | Beispiel? |\n")
        self.assertPasses("zahl", kopf(W26) + EVR_KOPF + evr_zeile(EVR="E1", Wert="BW-07 Beispielwert Sorgfalt"))
        # Eine Zahl, die keine Kennung am Zellanfang ist, bleibt ein Befund.
        self.assertBlocked("zahl", kopf(W24) + WERT_KOPF + wert_zeile("Beispiel 2", "1"), ERSTE_ZEILE)
        self.assertBlocked("zahl", kopf(W24) + WERT_KOPF + wert_zeile("BW-07 Beispielwert 2", "1"),
                           ERSTE_ZEILE)

    def test_spalte_wert_anderswo_ohne_ausnahme(self):
        # Eine Spalte Wert ohne EVR, Rang oder Prüffrage daneben, etwa für Einstellungen.
        self.assertBlocked("zahl", kopf("17-komponenten") + "| Einstellung | Wert |\n|---|---|\n"
                           "| Beispiel | PT-100 |\n", ERSTE_ZEILE)
        # Eine Kennung außerhalb der Spalte bleibt ein Befund.
        self.assertBlocked("zahl", kopf(W26) + "Siehe EVR-01 im Beispiel.\n", 7)
        self.assertBlocked("zahl", kopf(W26) + EVR_KOPF + evr_zeile(Anforderung="Beispiel wie EVR-02"),
                           ERSTE_ZEILE)

    def test_ausnahme_haengt_an_der_spalte_nicht_am_baustein(self):
        # Auch ohne Kopf — so prüft scripts/zusammenstellen.py den fertigen Text.
        self.assertPasses("zahl", WERT_KOPF + wert_zeile("Beispiel: Richtigkeit", "1"))
        self.assertPasses("zahl", EVR_KOPF + evr_zeile(EVR="EVR-01", Wert="BW-07 Beispielwert Sorgfalt"))



# --- einordnung (0015) ---------------------------------------------------------------------------

E29 = "29-einordnung-ai-act"
E30 = "30-einordnung-kurz"
SCHRITT_KOPF = "| Schritt | Antwort | Begründung | Fundstelle |\n|---|---|---|---|\n"
# Eine stimmige Tabelle, Beispiel, erfunden: nur Transparenzpflichten. Jede Antwort lässt sich einzeln
# überschreiben.
ANTWORTEN = {"rolle": "betreiber", "verboten": "nein", "hochrisiko": "nein", "ausnahme": "nein",
             "transparenz": "ja: interaktion", "gpai": "nein"}
TRANSPARENZ = "Transparenzpflichten (Art. 50)"
HINWEIS = "\nRechtsstand 18.11.2026. Erste Einschätzung, keine Rechtsberatung.\n"


def schritte(**antworten):
    werte = dict(ANTWORTEN, **antworten)
    return "".join(f"| {name} | {werte[name]} | Beispiel, erfunden | 01-zweck |\n" for name in werte)


def einordnung(klasse=TRANSPARENZ, **antworten):
    return kopf(E29) + SCHRITT_KOPF + schritte(**antworten) + f"\nVorläufige Klasse: {klasse}\n" + HINWEIS


# kopf() hat sechs Zeilen: Kopfzeile 7, Schritte 9 bis 14, Leerzeile 15, Vorläufige Klasse 16.
KLASSE_ZEILE = 16


class TestEinordnung(GateTestCase):
    def test_klasse_passt_nicht_zur_tabelle_blockiert(self):
        out = self.assertBlocked("einordnung", einordnung(klasse="minimales Risiko"), KLASSE_ZEILE)
        self.assertEqual(out.splitlines(), [
            f"{self.tmp}/bausteine/99-beispiel.md:{KLASSE_ZEILE}: einordnung: Vorläufige Klasse passt "
            f"nicht zur Tabelle (einordnung.py: {TRANSPARENZ}): Vorläufige Klasse: minimales Risiko"])

    def test_stimmige_einordnung_geht_durch(self):
        self.assertPasses("einordnung", einordnung())
        # Hervorhebung, Leerraum, Groß-/Kleinschreibung und ein Punkt am Ende zählen nicht.
        self.assertPasses("einordnung", einordnung(klasse="**transparenzpflichten  (Art. 50).**"))
        self.assertPasses("einordnung", einordnung(klasse="fachlich prüfen lassen", transparenz="offen"))
        self.assertPasses("einordnung", einordnung(klasse="minimales Risiko", transparenz="nein"))

    def test_rolle_offen_blockiert(self):
        out = self.assertBlocked("einordnung", einordnung(rolle="offen"), 9)
        self.assertIn(":9: einordnung: rolle offen: | rolle | offen |", out)
        self.assertEqual(len(out.splitlines()), 1, out)

    def test_widerspruch_blockiert(self):
        # Ausnahme von Hochrisiko trotz Profiling: Befund an der Zeile ausnahme, gleich welche Klasse.
        text = einordnung(klasse="Widerspruch", hochrisiko="ja: beschaeftigung",
                          ausnahme="ja").replace("| ausnahme | ja | Beispiel, erfunden |",
                                                 "| ausnahme | ja | Beispiel mit Profiling, erfunden |")
        out = self.assertBlocked("einordnung", text, 12)
        self.assertIn(":12: einordnung: Widerspruch: ", out)

    def test_schritte_und_antworten_blockieren(self):
        for fall, text, zeile, grund in (
                ("unbekannt", einordnung().replace("| gpai |", "| modell |"), 14, "unbekannter Schritt: modell"),
                ("doppelt", einordnung().replace("| gpai |", "| rolle |"), 14, "Schritt doppelt: rolle"),
                ("Antwort fehlt", einordnung(verboten="—"), 10, "Antwort fehlt: verboten"),
                ("ungültig", einordnung(verboten="vielleicht"), 10, "ungültige Antwort bei verboten"),
                ("Bereich fremd", einordnung(hochrisiko="ja: beispielbereich"), 11,
                 "Bereich nicht im Rechtsstand: beispielbereich"),
                ("Klasse fehlt", einordnung().replace(f"Vorläufige Klasse: {TRANSPARENZ}\n", ""), 7,
                 "Vorläufige Klasse fehlt")):
            with self.subTest(fall=fall):
                out = self.assertBlocked("einordnung", text, zeile)
                self.assertIn(f":{zeile}: einordnung: {grund}", out)

    def test_leere_vorlage_geht_durch(self):
        leer = kopf(E29) + SCHRITT_KOPF + "".join(f"| {name} | | | |\n" for name in ANTWORTEN)
        self.assertPasses("einordnung", leer)
        self.assertEqual(run_gate("einordnung", os.path.join(VORLAGE, "bausteine")), (0, "", ""))

    def test_nur_in_29(self):
        falsch = einordnung(klasse="minimales Risiko")
        self.assertBlocked("einordnung", falsch, KLASSE_ZEILE)
        self.assertPasses("einordnung", falsch.replace(E29, "07-randbedingungen"))

    # Abgleich 30 mit 29 im selben Ordner — Befund an der Zeile in 30.

    def kurz(self, klasse=TRANSPARENZ, name=f"bausteine/{E30}.md"):
        return self.write(kopf(E30) + f"\nVorläufige Klasse: {klasse}\n" + HINWEIS, name)

    def test_30_weicht_von_29_ab(self):
        e29 = self.write(einordnung(), f"bausteine/{E29}.md")
        e30 = self.kurz(klasse="minimales Risiko")
        befund = (f"{e30}:8: einordnung: Vorläufige Klasse passt nicht zur Tabelle in {E29} "
                  f"(einordnung.py: {TRANSPARENZ}): Vorläufige Klasse: minimales Risiko")
        for pfade in ([os.path.dirname(e29)], [e29], [e30], [e29, e30], [e30, e29]):
            with self.subTest(pfade=pfade):
                code, out, err = run_gate("einordnung", *pfade)
                self.assertEqual((code, err), (1, ""), out)
                self.assertEqual(out.splitlines(), [befund])

    def test_30_gleich_29_geht_durch(self):
        self.write(einordnung(), f"bausteine/{E29}.md")
        self.kurz(klasse=f"**{TRANSPARENZ}**")
        self.assertEqual(run_gate("einordnung", os.path.join(self.tmp, "bausteine")), (0, "", ""))

    def test_30_ohne_29_blockiert_29_ohne_30_nicht(self):
        e30 = self.kurz()
        code, out, _ = run_gate("einordnung", e30)
        self.assertEqual(code, 1)
        self.assertEqual(out, f"{e30}:8: einordnung: {E30} ohne {E29} im selben Ordner: "
                              f"Vorläufige Klasse: {TRANSPARENZ}\n")
        e29 = self.write(einordnung(), f"anderer/{E29}.md")
        self.assertEqual(run_gate("einordnung", e29), (0, "", ""))
        # Ein leeres 30 (die Vorlage) neben 29 ist nicht ausgefüllt.
        self.write(kopf(E30) + "\n# Kurzfassung\n\n<!-- Beispiel, erfunden -->\n", f"anderer/{E30}.md")
        self.assertEqual(run_gate("einordnung", os.path.dirname(e29)), (0, "", ""))

    def test_30_gegen_die_ableitung_aus_29_nicht_gegen_die_zeile(self):
        # Critic-Befund B1: Tabelle in 29 sagt Hochrisiko, 29 und 30 schreiben beide „minimales Risiko“.
        # 30 allein geprüft blockiert trotzdem — und meldet auch die falsche Zeile in 29.
        self.write(einordnung(klasse="minimales Risiko", hochrisiko="ja: beschaeftigung", transparenz="nein"),
                   f"bausteine/{E29}.md")
        e30 = self.kurz(klasse="minimales Risiko")
        code, out, err = run_gate("einordnung", e30)
        self.assertEqual((code, err), (1, ""), out)
        self.assertEqual(out.splitlines(), [
            f"{e30}:8: einordnung: Vorläufige Klasse passt nicht zur Tabelle in {E29} (einordnung.py: "
            f"Hochrisiko (Anhang III, beschaeftigung)): Vorläufige Klasse: minimales Risiko",
            f"{e30}:8: einordnung: Vorläufige Klasse in {E29} passt nicht zur Tabelle (einordnung.py: "
            f"Hochrisiko (Anhang III, beschaeftigung)): Vorläufige Klasse: minimales Risiko"])
        # 30 stimmt mit der Ableitung, nur die Zeile in 29 nicht: auch das hält 30 an.
        self.kurz(klasse="Hochrisiko (Anhang III, beschaeftigung)")
        code, out, _ = run_gate("einordnung", e30)
        self.assertEqual(code, 1)
        self.assertIn(f"einordnung: Vorläufige Klasse in {E29} passt nicht zur Tabelle", out)

    def test_30_blockiert_wenn_29_nicht_ableitbar_widerspruechlich_oder_leer(self):
        widerspruch = einordnung(klasse="Widerspruch", hochrisiko="ja: beschaeftigung", ausnahme="ja") \
            .replace("| ausnahme | ja | Beispiel, erfunden |", "| ausnahme | ja | Profiling, erfunden |")
        leer = kopf(E29) + SCHRITT_KOPF + "".join(f"| {name} | | | |\n" for name in ANTWORTEN)
        for fall, text29, grund in (
                ("nicht ableitbar", einordnung(verboten="vielleicht"), f"Tabelle in {E29} lässt sich nicht ableiten"),
                ("Bereich fremd", einordnung(hochrisiko="ja: beispielbereich"), f"Tabelle in {E29} lässt sich nicht ableiten"),
                ("Widerspruch", widerspruch, f"Widerspruch in {E29}: "),
                ("leer", leer, f"{E29} ist nicht ausgefüllt")):
            with self.subTest(fall=fall):
                self.write(text29, f"bausteine/{E29}.md")
                e30 = self.kurz()
                code, out, _ = run_gate("einordnung", e30)
                self.assertEqual(code, 1, out)
                self.assertIn(f"{e30}:8: einordnung: {grund}", out)

    # Rechtsstand und „keine Rechtsberatung“ (Critic-Befund I1): das Gate verlangt beides selbst, auch
    # für Klassen, bei denen das Gate recht nicht auslöst.

    def test_29_ohne_rechtsstand_oder_hinweis_blockiert(self):
        for klasse, antworten in (("Hochrisiko (Anhang III, beschaeftigung)", {"hochrisiko": "ja: beschaeftigung"}),
                                  ("minimales Risiko", {"transparenz": "nein"}),
                                  ("fachlich prüfen lassen", {"transparenz": "offen"})):
            for fehlt, ersatz, grund in (("Hinweis", "\nRechtsstand 18.11.2026.\n", "„keine Rechtsberatung“ fehlt"),
                                         ("Rechtsstand", "\nErste Einschätzung, keine Rechtsberatung.\n",
                                          "Rechtsstand <Datum> fehlt")):
                with self.subTest(klasse=klasse, fehlt=fehlt):
                    text = einordnung(klasse=klasse, **antworten).replace(HINWEIS, ersatz)
                    out = self.assertBlocked("einordnung", text, KLASSE_ZEILE)
                    self.assertIn(f":{KLASSE_ZEILE}: einordnung: {grund}: Vorläufige Klasse: {klasse}", out)
                    # recht allein lässt diese Klassen durch — daher die eigene Regel.
                    self.assertPasses("recht", text)

    def test_30_ohne_rechtsstand_oder_hinweis_blockiert(self):
        self.write(einordnung(), f"bausteine/{E29}.md")
        for ersatz, grund in (("\nRechtsstand 18.11.2026.\n", "„keine Rechtsberatung“ fehlt"),
                              ("\nErste Einschätzung, keine Rechtsberatung.\n", "Rechtsstand <Datum> fehlt")):
            with self.subTest(grund=grund):
                e30 = self.write(kopf(E30) + "\nVorläufige Klasse: minimales Risiko\n" + ersatz,
                                 f"bausteine/{E30}.md")
                self.write(einordnung(klasse="minimales Risiko", transparenz="nein"), f"bausteine/{E29}.md")
                code, out, _ = run_gate("einordnung", e30)
                self.assertEqual(code, 1, out)
                self.assertEqual(out.splitlines(), [f"{e30}:8: einordnung: {grund}: Vorläufige Klasse: minimales Risiko"])

    def test_30_hinweis_in_den_ersten_vier_bloecken(self):
        # Der Einseiter zeigt aus 30 höchstens vier Blöcke; der Hinweis muss darunter sein.
        self.write(einordnung(), f"bausteine/{E29}.md")
        # Klasse und zwei Absätze sind drei Blöcke: Der Hinweis als vierter geht, als fünfter nicht.
        zwei = "".join(f"\nBeispielabsatz {n}, erfunden.\n" for n in "AB")
        vorn = kopf(E30) + f"\nVorläufige Klasse: {TRANSPARENZ}\n"
        e30 = self.write(vorn + zwei + "\nBeispielabsatz C, erfunden.\n" + HINWEIS, f"bausteine/{E30}.md")
        code, out, _ = run_gate("einordnung", e30)
        self.assertEqual(code, 1, out)
        self.assertIn(f"{e30}:8: einordnung: Rechtsstand und „keine Rechtsberatung“ nicht in den ersten 4 "
                      "Blöcken", out)
        self.write(vorn + zwei + HINWEIS, f"bausteine/{E30}.md")
        self.assertEqual(run_gate("einordnung", e30), (0, "", ""))

    def test_alle_meldet_den_abgleich_einmal(self):
        self.write(GLOSSAR, "glossar.md")
        self.write(einordnung(), f"bausteine/{E29}.md")
        e30 = self.kurz(klasse="minimales Risiko")
        code, out, err = run_gate("alle", os.path.join(self.tmp, "bausteine"))
        self.assertEqual((code, err), (1, ""), out)
        self.assertEqual([z.split(": ")[0] + ": " + z.split(": ")[1] for z in out.splitlines()],
                         [f"{e30}:8: einordnung"])


if __name__ == "__main__":
    unittest.main()
