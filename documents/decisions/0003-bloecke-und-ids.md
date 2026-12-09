# 0003 — Blöcke, Buchstaben der Leitfragen-IDs und Schalter

Die Leitfragen in Abschnitt 3 von [`documents/konzept.md`](../konzept.md) stehen in vier Blöcken.
Name, Buchstabe der IDs und Schalter eines Blocks sind ein Vertrag: Sie stehen in den Köpfen der
Bausteine (`leitfragen:`), in den Kommentaren der Vorlage, in der Ausgabe von
`scripts/leitfragen.py`, in den Skills und in den Testbeispielen. Die Namen sind eigene Wörter des
Plugins und an keinen fremden Rahmen gebunden.

## Entscheidung

1. **Vier Blöcke, vier Buchstaben, vier Schalter.**

   | Block | IDs | Schalter | fragt nach |
   |---|---|---|---|
   | K — Konstellation | `K1`–`K5` | `--konstellation` | wer beteiligt ist, was vorliegt, welche Systeme und Daten |
   | W — Warum | `W1`–`W10` | `--warum` | Problem, Folgen, Umfang, Nutzen, Beteiligte, Daten, Rahmen |
   | G — Gestaltung | `G1`–`G12` | `--gestaltung` | Werte, Anforderungen, Ablauf, Fehlerfälle, Regeln |
   | U — Umsetzung | `U1`–`U14` | `--umsetzung` | Bauen und Kaufen, Ausrollen, Termine, Kosten, Einführung |

   Zusammen sind es 41 Leitfragen. Der Block folgt aus dem Buchstaben der ID.
   `scripts/leitfragen.py` gibt ihn in der zweiten Spalte als `K`, `Warum`, `Gestaltung` oder
   `Umsetzung` aus.

2. **Die Nummer bleibt die Nummer.** Eine ID ist der Buchstabe des Blocks und die Nummer der Frage
   im Block. Eine Frage behält ihre Nummer; ändert sich der Name eines Blocks, ändert sich nur der
   Buchstabe. Jede Notiz, die eine Frage über ihre ID nennt, findet sie damit unter demselben Block
   und derselben Nummer wieder, und jede Stelle, die IDs nennt, lässt sich je Nummer mechanisch
   prüfen.

3. **Keine weiteren Schalter.** `leitfragen.py` und der Skill review kennen genau die vier Schalter
   aus Punkt 1. Jedes andere Argument endet mit Exit 2 („unbekanntes Argument“). Es gibt keine
   Aliasse.

4. **Kürzel bleiben Kürzel.** Das Gate `zahl` nimmt Kürzel aus Großbuchstaben und Ziffern aus
   ([0004](0004-gates-aufruf-und-ausnahmen.md), Punkt 4); die IDs `W3`, `G12`, `U14` fallen
   darunter wie jedes andere Kürzel. `A6` bleibt dort ein Beispiel für ein Kürzel, nicht für eine
   Leitfrage.

## Alternativen

- **Buchstaben der IDs unabhängig vom Namen des Blocks.** Verworfen: Ein Block `Warum` mit IDs
  `A…` liest sich wie ein Fehler, und der Buchstabe verriete einen Namen, den es nicht gibt.
- **Bei einer Änderung der Blöcke neu nummerieren statt nur den Buchstaben zu tauschen.**
  Verworfen: Wortlaut und Reihenfolge der Fragen sind eine eigene Arbeit; eine Umbenennung bleibt
  eine reine Abbildung je Nummer, damit jede Stelle mechanisch prüfbar bleibt.
- **Weitere Schalternamen als Aliasse.** Verworfen: Das Repository hat keine Nutzer, deren Aufrufe
  zu schützen wären, und ein Alias hielte einen zweiten Namen im Code am Leben.

## Folgen

- `scripts/leitfragen.py` kennt die Buchstaben `K`, `W`, `G`, `U` und die vier Schalter; es
  verweist hierher, ebenso `skills/review/SKILL.md`.
- Katalog und Zuordnungstabelle in `konzept.md`, alle Köpfe und Kommentare unter
  `vorlage/bausteine/`, die Skills, `README.md`, die Entscheidungen und alle Testbeispiele nennen
  dieselben IDs und Blöcke.
- `tests/test_leitfragen.py` und `tests/test_review.py` prüfen die vier Schalter und die Ablehnung
  jedes anderen; `tests/test_vorlage.py` prüft, dass jede ID in einem `leitfragen:`-Kopf im Katalog
  steht; `tests/test_gates_teil1.py` prüft, dass `zahl` die IDs und die Kürzel-Beispiele
  durchlässt.
