# Arbeitspakete

Regeln stehen in [AGENTS.md](../AGENTS.md). Status: offen, in Arbeit, fertig. Fertige Pakete beim nächsten Update entfernen.

| Paket | Zuständig | Status | Braucht |
|---|---|---|---|
| G2 Gefechtseffekte | Claude | fertig | – |
| B1 Befehle bei veralteter Revision | Codex | offen | – |
| S1 Skinset bei Reset behalten | Codex | offen | – |
| W1 Wracks und Recycling | Codex | offen | – |

## Gefechtsereignisse (E1, fertig)

Format von `battle.events` als Schnittstelle zwischen Engine und Grafik:

```json
{"id": 118, "tick": 412, "type": "shot", "source": "blue_4", "target": "red_2", "from": [300, 512], "to": [325, 260], "damage": 40}
{"id": 119, "tick": 412, "type": "destroyed", "target": "red_2", "kind": "armor", "side": "red", "at": [325, 260]}
```

- `id` steigt innerhalb eines Laufs fortlaufend. Der Client setzt seinen Abspielcursor zurück, wenn sich `battle.event_generation` ändert. Das geschieht bei Neustart, Reset oder Snapshot-Restore. Fehlschüsse haben `damage` 0.
- Koordinaten gehören ins Ereignis, weil zerstörte Einheiten im selben Tick aus `objects` verschwinden.
- Ereignisse der letzten 20 Ticks behalten. Der Client sieht bei 4× nicht jeden Tick einzeln.
- Bestehende Snapshots und Prüfsummen bleiben gültig. Das Textprotokoll bleibt für die Anzeige erhalten.

## Bewegung und Effekte (G1 und G2, fertig)

- `web/src/motion.ts` glättet Positionen und zeichnet Staub und Spuren. `web/src/effects.ts` spielt `battle.events` ab: Mündungsfeuer, Geschosse, Einschläge, Explosionen und Rauch. Beides läuft nur im Skinset 3D-Figuren mit eingeschaltetem ✦.
- Schießende Einheiten und Panzertürme blicken auf das Ziel aus dem Ereignis. Fehlschüsse landen sichtbar neben dem Ziel.
- Beim Öffnen, nach Neustart und bei einem Browsertab im Hintergrund werden vergangene Ereignisse übersprungen.
- Zerstörte Fahrzeuge zeigen neun Sekunden lang ein brennendes Wrack. Das ist reine Darstellung ohne Rohstoffwert. Mit W1 ersetzt das echte Wrack diese Anzeige, dann `destroy` in `effects.ts` anpassen.

## B1 Befehle bei veralteter Revision

Zwei schnelle Befehle hintereinander scheitern gelegentlich mit 409, weil der Client die neue Revision erst bis zu 100 ms später über den WebSocket erhält. Dadurch schlägt der Browsertest „Gefechtsauftrag“ sporadisch fehl, bereits auf `f4bb033` beobachtet. Möglich ist, die zurückgelieferte Revision in `Battle.vue` sofort zu übernehmen.

Abnahme: „Gefechtsauftrag“ läuft 30-mal in Folge ohne Fehler.

## S1 Skinset bei Reset behalten

`training`, `new` und `reset` erzeugen einen neuen `State` und setzen das Skinset auf den Standard zurück. Die Auswahl sollte dabei erhalten bleiben. Beim Laden eines Snapshots gilt weiter dessen Skinset.

Abnahme: API-Test, 3D-Figuren wählen, alle drei Aktionen ausführen, Skinset unverändert.

## W1 Wracks und Recycling

Phase 2 laut [Roadmap](roadmap.md). Das Motiv `wreck` liegt in beiden Sätzen bereit. Als Gelände- oder Objekttyp mit Position ausliefern, dann zeigt es die Karte ohne weitere Grafik.
