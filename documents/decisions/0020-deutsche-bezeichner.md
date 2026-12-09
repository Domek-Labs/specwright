# 0020 — Deutsche Bezeichner im Code

Die Fachsprache des Plugins ist deutsch: Bausteine, Sichten, Zusammenstellungen, Leitfragen. Der
Code benennt seine Funktionen und Konstanten mit denselben Begriffen (`inhaltsbloecke`, `auszug`,
`fertiger_text`, `FELD_BLOECKE`, deutsche Testnamen). Eine Regel, die englische Bezeichner verlangt,
während der Code durchgehend deutsche verwendet, widerspricht der Praxis: Eine automatische
Sprachprüfung meldet dann bei jeder Änderung Dutzende Funde, die als „bestehende Praxis“ abgewiesen
werden müssen, und die Regel verliert ihr Gewicht. Regel und Praxis müssen übereinstimmen.

## Entscheidung

1. **Bezeichner im Code deutsch.** Die Zeile „Sprache“ im Abschnitt Code Conventions von
   `AGENTS.md` legt fest: Bezeichner im Code dürfen deutsch sein und folgen den Fachbegriffen des
   Plugins (Baustein, Sicht, Zusammenstellung, Leitfrage …); innerhalb einer Datei einheitlich.
   Standardbibliothek und Python-Schlüsselwörter bleiben englisch. Kommentare, Docstrings und Doku
   sind deutsch.
2. **Keine Sprachprüfung der Bezeichner.** Im Frontmatter von `AGENTS.md` steht
   `work-issue.code_language: none`. `scripts/code-language` aus stagecrew überspringt die Prüfung
   dann mit „skipped — code_language: none“ (Exit 3).
3. **Keine Umbenennung.** Bestehende Bezeichner werden nicht übersetzt, weder ins Englische noch
   umgekehrt; die Regel gilt für neuen und geänderten Code.

## Alternativen

- **Englische Bezeichner verlangen und den Code umbenennen.** Verworfen: Ein großer Umbau ohne
  Nutzen für das Verhalten, und die Bezeichner verlören ihren Bezug zu den Fachbegriffen in Skills,
  Vorlagen und Doku.
- **Die Regel „englisch“ stehen lassen und Funde einzeln abweisen.** Verworfen: Regel und Praxis
  widersprächen sich weiter, jede Prüfung meldete Dutzende Funde, und echte Verstöße gingen in der
  Menge unter.

## Folgen

- Die Funde der Sprachprüfung entfallen; der Critic muss sie nicht abweisen.
- Eine Mischung innerhalb einer Datei fängt kein Skript ab, sondern der Critic.
- Die englischen Befehlsnamen der Skills bleiben unberührt ([0011](0011-gespraech-und-befehle.md)).
