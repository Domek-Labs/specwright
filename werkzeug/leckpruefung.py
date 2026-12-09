#!/usr/bin/env python3
"""Leckprüfung: allgemeine, eingebaute Regeln gegen Lecks im Baum — Schlüsselformen, Tailnet-Hosts,
Adressen aus dem CGNAT-Bereich (100.64/10), absolute Heimatpfade und E-Mail-Adressen.

Vertrag: documents/decisions/0021-leckpruefung-und-naehe.md.

Die Regeln nennen nichts Privates und stehen deshalb im öffentlichen Baum; sie laufen überall, auch
in der CI. Kunden-, Personen-, Organisations- und private Begriffe prüft dieses Skript nicht — dafür
gibt es genau eine Liste, die private Liste des values-Gates (`client_terms.py`), lokal und vor dem
Push über `werkzeug/pruefen.sh` und den Hook aus `werkzeug/hook-einrichten.sh`. specwright führt
keine eigene Liste, liest keine aus einer Umgebungsvariablen und kennt keine Option dafür.

Aufruf:
    python3 werkzeug/leckpruefung.py [--repo <pfad>] [--verlauf <basis>]

Geprüft werden Inhalt **und** Pfad jeder Datei aus `git ls-files`. Eine Datei mit NUL-Byte gilt als
binär, wird übersprungen und auf stderr genannt. Mit `--verlauf <basis>` kommen die Commits aus
`<basis>..HEAD` dazu: ihre Nachricht mit allen Regeln, Autor- und Committer-Adresse mit der
E-Mail-Regel.

Ausgabe je Befund eine Zeile auf stdout, ohne den gefundenen Text:
    <datei>:<zeile>: leck: <regel>          (Zeile 0 = der Pfad selbst)
    <commit>:<zeile>: leck: <regel>         (Zeile der Commit-Nachricht)
    <commit>:autor: leck: email             (bzw. `committer`)

Ausnahmen, fest im Skript: der erfundene Beispielpfad `/home/beispiel/`; Adressen unter
`users.noreply.github.com`; Adressen unter erfundenen Domänen — der Name vor der Endung ist genau
`example` oder `beispiel` (etwa `example.com`, `beispiel.at`, auch mit Unterdomäne), oder die Endung
ist eine reservierte (`.example`, `.test`, `.invalid`, `.localhost`).

Exit 0 sauber, 1 mindestens ein Befund, 2 Aufruffehler (kein Git-Repo, unbekannte Basis). Nur
Standardbibliothek.
"""
import argparse
import re
import subprocess
import sys

# Die Muster sind so geschrieben, dass der Quelltext dieses Skripts sich selbst nicht trifft.
REGELN = [
    ("github-token", re.compile(r"\bgh[pousr]_[A-Za-z0-9]{30,}")),
    ("github-pat", re.compile(r"\bgithub_pat_[A-Za-z0-9_]{20,}")),
    ("anthropic-schluessel", re.compile(r"\bsk-ant-[A-Za-z0-9_-]{20,}")),
    ("aws-schluessel", re.compile(r"\bAKIA[0-9A-Z]{16}\b")),
    ("privater-schluessel", re.compile(r"-----BEGIN [A-Z ]*PRIVATE" r" KEY-----")),
    ("tailnet-host", re.compile(r"\b[a-z0-9-]+(?:\.[a-z0-9-]+)*\.ts\.net\b", re.I)),
    ("tailnet-adresse",
     re.compile(r"(?<![\d.])100\.(?:6[4-9]|[7-9]\d|1[01]\d|12[0-7])\.\d{1,3}\.\d{1,3}(?![\d.]*\d)")),
    ("geheimnis-pfad", re.compile(r"~/\.config/secrets\b")),
]
HEIMATPFAD = re.compile(r"/(home|Users)/([A-Za-z0-9._-]+)/")
ERLAUBTER_HEIMATNAME = "beispiel"
EMAIL = re.compile(r"\b[A-Za-z0-9._%+-]+@([A-Za-z0-9-]+(?:\.[A-Za-z0-9-]+)*\.[A-Za-z]{2,})\b")
RESERVIERTE_ENDUNGEN = {"example", "test", "invalid", "localhost"}
ERFUNDENE_NAMEN = {"example", "beispiel"}
NOREPLY = "users.noreply.github.com"


class Aufruffehler(Exception):
    """Exit 2: kein Git-Repo, unbekannte Basis."""


def adresse_erlaubt(domaene):
    """True, wenn eine E-Mail-Domäne die noreply-Domäne von GitHub oder eine erfundene ist."""
    domaene = domaene.lower().rstrip(".")
    if domaene == NOREPLY or domaene.endswith("." + NOREPLY):
        return True
    teile = domaene.split(".")
    if teile[-1] in RESERVIERTE_ENDUNGEN:
        return True
    return len(teile) >= 2 and teile[-2] in ERFUNDENE_NAMEN


def regeln_fuer(text):
    """Namen der Regeln, die `text` (eine Zeile) verletzt — ohne Doppelte, in fester Reihenfolge."""
    treffer = [name for name, muster in REGELN if muster.search(text)]
    if any(m.group(2) != ERLAUBTER_HEIMATNAME for m in HEIMATPFAD.finditer(text)):
        treffer.append("heimatpfad")
    if any(not adresse_erlaubt(m.group(1)) for m in EMAIL.finditer(text)):
        treffer.append("email")
    return treffer


def git(repo, *argumente):
    proc = subprocess.run(["git", "-C", repo, *argumente], capture_output=True)
    if proc.returncode != 0:
        meldung = proc.stderr.decode("utf-8", "replace").strip().splitlines()
        raise Aufruffehler(f"git {argumente[0]}: {meldung[0] if meldung else 'fehlgeschlagen'}")
    return proc.stdout


def pruefe_baum(repo):
    """(befunde, uebersprungen) über alle Dateien aus `git ls-files`."""
    befunde, uebersprungen = [], []
    for roh in git(repo, "ls-files", "-z").split(b"\0"):
        if not roh:
            continue
        pfad = roh.decode("utf-8", "replace")
        befunde.extend(f"{pfad}:0: leck: {regel}" for regel in regeln_fuer(pfad))
        try:
            with open(f"{repo}/{pfad}", "rb") as f:
                inhalt = f.read()
        except OSError:
            continue  # gelöscht, aber noch nicht aus dem Index entfernt
        if b"\0" in inhalt:
            uebersprungen.append(pfad)
            continue
        for nummer, zeile in enumerate(inhalt.decode("utf-8", "replace").splitlines(), 1):
            befunde.extend(f"{pfad}:{nummer}: leck: {regel}" for regel in regeln_fuer(zeile))
    return befunde, uebersprungen


def pruefe_verlauf(repo, basis):
    """Befunde über Nachricht, Autor- und Committer-Adresse der Commits in `<basis>..HEAD`."""
    git(repo, "rev-parse", "--verify", "--quiet", f"{basis}^{{commit}}")
    roh = git(repo, "log", "-z", "--format=%H%x01%ae%x01%ce%x01%B", f"{basis}..HEAD")
    befunde = []
    for eintrag in roh.decode("utf-8", "replace").split("\0"):
        if not eintrag.strip():
            continue
        sha, autor, committer, nachricht = eintrag.lstrip("\n").split("\x01", 3)
        kurz = sha[:12]
        for rolle, adresse in (("autor", autor), ("committer", committer)):
            domaene = adresse.rpartition("@")[2]
            if not adresse_erlaubt(domaene):
                befunde.append(f"{kurz}:{rolle}: leck: email")
        for nummer, zeile in enumerate(nachricht.splitlines(), 1):
            befunde.extend(f"{kurz}:{nummer}: leck: {regel}" for regel in regeln_fuer(zeile))
    return befunde


def run(argv):
    parser = argparse.ArgumentParser(prog="leckpruefung.py", description=__doc__.split("\n")[0])
    parser.add_argument("--repo", default=".", help="Git-Repo (Standard: aktueller Ordner)")
    parser.add_argument("--verlauf", metavar="BASIS", help="auch die Commits in BASIS..HEAD prüfen")
    try:
        args = parser.parse_args(argv)
    except SystemExit as e:
        return 0 if e.code == 0 else 2
    try:
        repo = git(args.repo, "rev-parse", "--show-toplevel").decode("utf-8").strip()
        befunde, uebersprungen = pruefe_baum(repo)
        if args.verlauf:
            befunde.extend(pruefe_verlauf(repo, args.verlauf))
    except Aufruffehler as e:
        print(f"leckpruefung.py: {e}", file=sys.stderr)
        return 2
    for pfad in uebersprungen:
        print(f"leckpruefung.py: übersprungen (binär): {pfad}", file=sys.stderr)
    for befund in befunde:
        print(befund)
    return 1 if befunde else 0


if __name__ == "__main__":
    sys.exit(run(sys.argv[1:]))
