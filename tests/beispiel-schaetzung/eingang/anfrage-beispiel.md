# Anfrage zur Aufwandsschätzung (Beispiel, erfunden)

Diese Unterlage ist ausgedacht. Sie steht für das, was im Modus `--estimate` als Eingangsunterlage
vorliegt: eine Anfrage mit einer groben Beschreibung, noch ohne Spezifikation.

Die Beispielwerk GmbH bekommt Reklamationen per Mail in das Reklamationspostfach. Heute liest die
Sachbearbeitung jede Mail, ordnet sie von Hand einer von vier Arten zu (Lieferung, Beschädigung,
Rechnung, Sonstiges) und legt sie in MusterTicket an. Für eine Antwort schreibt sie den Text selbst.

Gewünscht ist:

- die Mails aus dem Reklamationspostfach abholen,
- jede Mail mit einem Sprachmodell einer der vier Arten zuordnen,
- einen Antwortentwurf vorschlagen, den die Sachbearbeitung freigibt oder ändert,
- das Ticket in MusterTicket anlegen, erst nach der Freigabe.

Ohne Freigabe durch einen Menschen geht keine Antwort hinaus. Für MusterTicket gibt es eine
dokumentierte Schnittstelle. Das Postfach liest das neue System mit einer eigenen Lesekennung.

Die Beispielwerk GmbH möchte zuerst wissen, mit welchem Aufwand zu rechnen ist.
