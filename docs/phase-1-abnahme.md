# Phase 1 · Abnahmestand

Die erste Zweierkarte ist als Trainingsgefecht spielbar. Die vollständige Abnahme aus dem [Implementierungsplan](implementierungsplan.md) steht noch aus. Start und Bedienung stehen in der [README](../README.md).

## Prüfbare Funktionen

| Bereich | Szenario | Erwartung |
|---|---|---|
| Wiederholung | Skriptgefecht mit Seed 42, manuellem Snapshot und Neustart | Durchlauf und Wiederherstellung liefern denselben Endzustand |
| Bewegung | Eigener Panzer in einer Engstelle | Die Infanterie läuft auf derselben Bahn mit demselben Tempo wie ohne den Panzer. Eigene mobile Einheiten dürfen sich überlagern |
| Blockade | Durchgehende Felswand, anschließend Öffnung in der Mitte | Die Einheit wartet und setzt ohne neuen Auftrag den Marsch fort |
| HQ-Ausgang | Alle Plätze von eigenen oder gegnerischen Kräften besetzt | Eigene Kräfte lassen weitere Einheiten passieren. Gegner sperren die Plätze |
| Auftrag | Paket aus Infanterie und Panzern aufteilen | IDs, HP und Gesamtzahl bleiben erhalten. Unmögliche Pakete werden vollständig abgelehnt |
| Routen | Patrouille per Touch einzeichnen, Rückzug auslösen und aufheben | Der Fortschritt je Einheit bleibt beim Wechsel und im Snapshot erhalten |
| Eskorte | Eigene mobile Einheit begleiten, dann zurückrufen oder zerstören | Die Eskorte folgt und wechselt bei Zielverlust auf Rückruf. Selbstbezüge, Kreise und fremde Ziele sind gesperrt |
| Kampf | Direkte und indirekte Waffen, Bewegungsschuss, Mindestreichweite, Streuung und Zielgleichstand | Matrix, Entfernung und stabile ID bestimmen jeweils ein Ziel. Treffer werden gemeinsam aufgelöst |
| Spielende | Zwei HQs im gleichen Tick ausschalten | Das Trainingsgefecht endet unentschieden |
| Administration | Matrix im pausierten Gefecht ändern und Snapshot wiederherstellen | Nur Entwickler dürfen vollständige gültige Werte übernehmen. Ungültige Änderungen lassen den aktiven Stand unverändert |

Die automatisierten Szenarien liegen in [Engine-Tests](../backend/tests/engine/test_battle.py), [API-Tests](../backend/tests/integration/test_api.py) und [Chromium-Tests](../web/sandbox.spec.ts).

## Verbleibende Punkte

- Das Flussgefecht trennt Bewegungs- und Schussblockade. Der Kollisionsradius ist pro Einheitentyp einstellbar.
- Hill und HQ öffnen das Auftragsformular vom Kartenziel aus.
- Die Routenvorschau zeigt den nächsten berechneten Abschnitt und bei Stillstand den Blockadegrund. Das Kampfprotokoll zeigt Angreifer, Ziel, Tick und Schaden. Die Vorschau zeigt auch das gewählte Ziel mit Matrixschaden und Abstand oder den Grund für einen ausbleibenden Schuss.
- Eine Entsendung erfolgt einmalig. Die Pause einzelner Nachsendungen wird mit wiederkehrenden Aufträgen in Phase 2 relevant. Der globale Entsendestopp gilt bereits.
- Das HQ-Ausfallkriterium ist eine Trainingsregel. Rückeroberung, Versorgung und vollständige Hill-Regeln sind spätere Phasen.
