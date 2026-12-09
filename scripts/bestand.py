#!/usr/bin/env python3
"""Bestand: die Dateien eines Projektordners, die die Skills `create` (Modus „bestehendes System“)
und `review` lesen dürfen — sonst keine.

Vertrag: documents/decisions/0012-bestand-und-eingangsdokumente.md (Ausschlussliste, ihre Grenze,
Ausgabe, Spezifikation unter `documents/`, Quelle je Datei; Vorschläge unter
`documents/vorschlaege` sind eigene Arbeitsdateien).

Aufruf:
    python3 scripts/bestand.py <projektordner>

Gibt auf stdout je erlaubter Datei eine Zeile `<quelle>\t<pfad>` aus: `<quelle>` ist `spec` oder
`code`, dann ein Tabulator, dann der Pfad relativ zum Projektordner (`/` als Trenner, sortiert nach
dem Pfad). Ein Pfad enthält nie einen Tabulator (Steuerzeichen, siehe unten). `spec` sind die
Dateien unter `documents/` am Projektstamm und die Dateien, auf die `strategy.design_docs.prd` und
`strategy.design_docs.sdd` im Kopf der `AGENTS.md` am Projektstamm zeigen — wenn die Liste sie
ohnehin enthält; alles andere ist `code` (Code, Konfiguration, README). Ausgelassen werden:

- die eigenen Arbeitsdateien von specwright am Projektstamm: die Ordner `documents/bausteine`,
  `documents/zusammenstellungen`, `documents/vorschlaege` und `ausgabe`, die Dateien
  `documents/glossar.md` und `documents/vorhaben.yaml` — sie sind die Antworten selbst, ihre
  Vorschläge und ihre früheren Ausgaben, kein Beleg dafür; alles andere unter `documents/` wird
  gelesen;
- die Ordner `.git` (an jeder Stelle, auch als Datei wie in einem Worktree), `node_modules`,
  `.venv`, `venv`, `__pycache__`, `dist` und `build` an jeder Stelle;
- Symlinks, ob auf Datei oder Ordner — sie werden nie verfolgt;
- alles, was keine normale Datei ist (etwa eine benannte Pipe);
- Pfade mit Steuerzeichen oder ohne gültiges UTF-8 — sie passten nicht in eine Zeile;
- mögliche Geheimnisse nach dem Namen, Groß-/Kleinschreibung egal: `.env`, `.env.*` außer
  `.env.example`, `*.env`, `.envrc`, `*.pem`, `*.key`, `*.p12`, `*.pfx`, `*.jks`, `*.keystore`,
  `*.ppk`, `id_*`, `*credentials*`, `*secret*`, `*service-account*.json`, `*.kdbx`, `.netrc`,
  `.npmrc`, `.pypirc`, `.pgpass`, `.vault-token`, `.mcp.json`, `*.tfstate`, `*.tfstate.*`,
  `*.tfvars`, `kubeconfig`, `*.kubeconfig`; dazu nach dem Pfadende, an jeder Stelle:
  `.claude/settings.local.json`, `.kube/config`, `.docker/config.json`, `.aws/credentials` und
  `config` direkt in einem Ordner `*.git` (nacktes Repository) — eine solche Datei wird nicht
  einmal geöffnet;
- Dateien über 512 KiB;
- Binärdateien, erkannt an einem NUL-Byte in den ersten 8 KiB;
- Dateien und Ordner, die sich nicht öffnen lassen.

Die Regeln für Geheimnisse, Größe und Binärdateien gelten unter `documents/` und für die
`design_docs` genauso; ein `design_docs`-Pfad, der ausgelassen ist, fehlt, außerhalb des
Projektordners liegt oder `..` enthält, holt nichts in die Liste.

Auf stderr je Grund mit mindestens einer ausgelassenen Datei eine Zeile
`bestand.py: ausgelassen: <grund>: <zahl>`, ohne Namen; ist nichts ausgelassen,
`bestand.py: ausgelassen: nichts`. Exit 0 mit der Liste (auch einer leeren), 2 bei Aufruffehler
(kein oder mehr als ein Argument, Projektordner fehlt, ist kein Verzeichnis oder lässt sich nicht
öffnen) mit Meldung auf stderr und leerem stdout.

Nur Standardbibliothek.
"""
import fnmatch
import os
import stat
import sys

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, SCRIPT_DIR)

from gates import UsageError  # noqa: E402  (liegt neben diesem Skript)

USAGE = "Aufruf: python3 scripts/bestand.py <projektordner>"

# Ordner, die nie gelesen werden (Entscheidung 0012, Punkt 4).
EXCLUDED_ANYWHERE = (".git", "node_modules", ".venv", "venv", "__pycache__", "dist", "build")
EXCLUDED_AT_ROOT = ()
# Eigene Arbeitsordner und -dateien von specwright, Pfad relativ zum Projektstamm (Entscheidung
# 0012): Bausteine, Zusammenstellungen, Glossar, vorhaben.yaml und frühere Ausgaben; dazu die
# Vorschläge aus dem Modus „aus Eingangsdokumenten vorbefüllen“ (Entscheidung 0012) — sonst läse
# der Modus Bestand einen unbestätigten Vorschlag als Spezifikation (`spec`).
OWN_PATHS = ("documents/bausteine", "documents/zusammenstellungen", "documents/vorschlaege",
             "documents/glossar.md", "documents/vorhaben.yaml", "ausgabe")
# Quelle je Datei (Entscheidung 0012): Spezifikation oder Code/Konfiguration.
SPEC = "spec"
CODE = "code"
SPEC_DIR = "documents/"
DESIGN_DOC_KEYS = ("prd", "sdd")
# Mögliche Geheimnisse nach dem Dateinamen, verglichen casefold.
SECRET_PATTERNS = (".env", ".env.*", "*.env", ".envrc", "*.pem", "*.key", "*.p12", "*.pfx",
                   "*.jks", "*.keystore", "*.ppk", "id_*", "*credentials*", "*secret*",
                   "*service-account*.json", "*.kdbx", ".netrc", ".npmrc", ".pypirc", ".pgpass",
                   ".vault-token", ".mcp.json", "*.tfstate", "*.tfstate.*", "*.tfvars",
                   "kubeconfig", "*.kubeconfig")
SECRET_EXCEPTIONS = (".env.example",)
# Mögliche Geheimnisse nach dem Pfadende: so viele letzte Pfadteile, wie das Muster hat, an jeder
# Stelle, verglichen casefold. `*.git/config` ist die Konfiguration eines nackten Repositorys.
SECRET_PATHS = (".claude/settings.local.json", ".kube/config", ".docker/config.json",
                ".aws/credentials", "*.git/config")
MAX_SIZE = 512 * 1024
HEAD_SIZE = 8 * 1024

# Gründe in der Reihenfolge der Ausgabe auf stderr.
ORDNER = "in ausgeschlossenem Ordner"
EIGENE = "eigene Arbeitsdatei"
SYMLINK = "Symlink"
KEINE_DATEI = "keine normale Datei"
NAME = "ungewöhnlicher Name"
GEHEIMNIS = "mögliches Geheimnis"
GROESSE = "über 512 KiB"
BINAER = "Binärdatei"
NICHT_LESBAR = "nicht lesbar"
REASONS = (ORDNER, EIGENE, SYMLINK, KEINE_DATEI, NAME, GEHEIMNIS, GROESSE, BINAER, NICHT_LESBAR)


def is_secret(rel):
    """True, wenn Name oder Pfadende (`/` als Trenner) auf ein mögliches Geheimnis deutet."""
    folded = rel.casefold()
    parts = folded.split("/")
    for pattern in SECRET_PATHS:
        depth = pattern.count("/") + 1
        if len(parts) >= depth and fnmatch.fnmatchcase("/".join(parts[-depth:]), pattern):
            return True
    name = parts[-1]
    if name in SECRET_EXCEPTIONS:
        return False
    return any(fnmatch.fnmatchcase(name, pattern) for pattern in SECRET_PATTERNS)


def is_excluded_dir(name, at_root):
    return name in EXCLUDED_ANYWHERE or (at_root and name in EXCLUDED_AT_ROOT)


def printable(rel):
    """True, wenn der Pfad als eine Zeile UTF-8 ausgegeben werden kann."""
    if any(ord(ch) < 0x20 or ord(ch) == 0x7f for ch in rel):
        return False
    try:
        rel.encode("utf-8")
    except UnicodeEncodeError:  # Name ohne gültiges UTF-8 (surrogateescape)
        return False
    return True


def read_head(path):
    """Die ersten HEAD_SIZE Bytes einer normalen Datei, ohne einem Symlink zu folgen."""
    flags = os.O_RDONLY | getattr(os, "O_NOFOLLOW", 0) | getattr(os, "O_NONBLOCK", 0)
    fd = os.open(path, flags)
    try:
        if not stat.S_ISREG(os.fstat(fd).st_mode):
            raise OSError("keine normale Datei")
        return os.read(fd, HEAD_SIZE)
    finally:
        os.close(fd)


def count_files(path):
    """Zahl der Einträge unter einem ausgelassenen Ordner, die keine Ordner sind (ohne Symlinks zu
    folgen); was sich nicht öffnen lässt, zählt nicht."""
    total = 0
    try:
        entries = list(os.scandir(path))
    except OSError:
        return 0
    for entry in entries:
        try:
            if entry.is_dir(follow_symlinks=False):
                total += count_files(entry.path)
            else:
                total += 1
        except OSError:
            total += 1
    return total


def file_reason(path, rel, st):
    """Grund, aus dem eine Datei (kein Ordner) ausgelassen wird, oder None."""
    if stat.S_ISLNK(st.st_mode):
        return SYMLINK
    if not stat.S_ISREG(st.st_mode):
        return KEINE_DATEI
    if not printable(rel):
        return NAME
    # Vor jedem Öffnen: ein mögliches Geheimnis wird nicht gelesen, auch nicht sein Anfang.
    if is_secret(rel):
        return GEHEIMNIS
    if st.st_size > MAX_SIZE:
        return GROESSE
    try:
        head = read_head(path)
    except OSError:
        return NICHT_LESBAR
    if b"\0" in head:
        return BINAER
    return None


def scan(root):
    """Liefert (erlaubte Pfade sortiert, {grund: zahl})."""
    allowed = []
    counts = dict.fromkeys(REASONS, 0)
    pending = [""]
    while pending:
        rel_dir = pending.pop()
        try:
            entries = list(os.scandir(os.path.join(root, rel_dir) if rel_dir else root))
        except OSError:
            if not rel_dir:
                raise UsageError(f"Projektordner nicht lesbar: {root}")
            counts[NICHT_LESBAR] += 1
            continue
        for entry in entries:
            rel = f"{rel_dir}/{entry.name}" if rel_dir else entry.name
            try:
                st = entry.stat(follow_symlinks=False)
            except OSError:
                counts[NICHT_LESBAR] += 1
                continue
            if rel in OWN_PATHS:  # Ordner oder Datei, auch ein Symlink dieses Namens
                counts[EIGENE] += count_files(entry.path) if stat.S_ISDIR(st.st_mode) else 1
                continue
            if stat.S_ISDIR(st.st_mode):
                if is_excluded_dir(entry.name, not rel_dir):
                    counts[ORDNER] += count_files(entry.path)
                else:
                    pending.append(rel)
                continue
            if entry.name == ".git":  # Worktree oder Submodul: `.git` als Datei
                counts[ORDNER] += 1
                continue
            reason = file_reason(entry.path, rel, st)
            if reason is None:
                allowed.append(rel)
            else:
                counts[reason] += 1
    return sorted(allowed), counts


def read_text(path):
    """Inhalt einer normalen Datei als Text, ohne einem Symlink zu folgen; höchstens MAX_SIZE."""
    flags = os.O_RDONLY | getattr(os, "O_NOFOLLOW", 0) | getattr(os, "O_NONBLOCK", 0)
    fd = os.open(path, flags)
    try:
        if not stat.S_ISREG(os.fstat(fd).st_mode):
            raise OSError("keine normale Datei")
        data = os.read(fd, MAX_SIZE + 1)
    finally:
        os.close(fd)
    return data.decode("utf-8", errors="replace")


def _scalar(value):
    """Ein YAML-Skalar aus einer Zeile: ohne Kommentar, ohne umschließende Anführungszeichen."""
    value = value.strip()
    if value.startswith("#"):
        return ""
    if value[:1] in ("'", '"'):
        end = value.find(value[0], 1)
        return value[1:end] if end > 0 else ""
    return value.split(" #", 1)[0].strip()


def design_docs(text):
    """Die Pfade unter `strategy.design_docs.prd` / `.sdd` im YAML-Kopf einer AGENTS.md.

    Gelesen wird nur der Kopf zwischen der ersten Zeile `---` und der nächsten, in Blockform
    (Einrückung); leere Werte entfallen. Nur Standardbibliothek — kein YAML-Parser.
    """
    lines = text.splitlines()
    if not lines or lines[0].strip() != "---":
        return []
    head = []
    for line in lines[1:]:
        if line.strip() == "---":
            break
        head.append(line)
    else:
        return []
    found = []
    strategy = docs = None  # Einrückung des jeweiligen Schlüssels, solange sein Block läuft
    for line in head:
        stripped = line.strip()
        if not stripped or stripped.startswith("#"):
            continue
        indent = len(line) - len(line.lstrip(" "))
        key, sep, rest = stripped.partition(":")
        if docs is not None and indent <= docs:
            docs = None
        if strategy is not None and indent <= strategy:
            strategy = None
        if not sep:
            continue
        if strategy is None:
            if key == "strategy" and not _scalar(rest):
                strategy = indent
        elif docs is None:
            if key == "design_docs" and not _scalar(rest):
                docs = indent
        elif key in DESIGN_DOC_KEYS:
            value = _scalar(rest)
            if value:
                found.append(value)
    return found


def normalize(path):
    """Ein Pfad aus design_docs als Listenpfad (`/`, relativ) — oder None, wenn er hinausführt."""
    if not path or path.startswith(("/", "\\")) or "\\" in path:
        return None
    parts = [p for p in path.split("/") if p not in ("", ".")]
    if not parts or ".." in parts:
        return None
    return "/".join(parts)


def sources(root, allowed):
    """{pfad: SPEC | CODE} für die erlaubten Pfade."""
    spec = set()
    if "AGENTS.md" in allowed:
        try:
            text = read_text(os.path.join(root, "AGENTS.md"))
        except OSError:
            text = ""
        for path in design_docs(text):
            rel = normalize(path)
            if rel is not None:
                spec.add(rel)
    return {rel: SPEC if rel.startswith(SPEC_DIR) or rel in spec else CODE for rel in allowed}


def run(argv):
    if len(argv) != 1:
        raise UsageError("genau ein Projektordner erwartet")
    root = argv[0]
    if not os.path.exists(root):
        raise UsageError(f"Projektordner fehlt: {root}")
    if not os.path.isdir(root):
        raise UsageError(f"Projektordner ist kein Verzeichnis: {root}")
    return scan(root)


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    try:
        allowed, counts = run(argv)
    except UsageError as exc:
        print(f"bestand.py: {exc}", file=sys.stderr)
        print(USAGE, file=sys.stderr)
        return 2
    source = sources(argv[0], allowed)
    out = "".join(f"{source[rel]}\t{rel}\n" for rel in allowed)
    sys.stdout.buffer.write(out.encode("utf-8"))
    sys.stdout.flush()
    lines = [f"bestand.py: ausgelassen: {reason}: {n}" for reason, n in counts.items() if n]
    print("\n".join(lines or ["bestand.py: ausgelassen: nichts"]), file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main())
