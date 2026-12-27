# Arbeitspakete

Regeln stehen in [AGENTS.md](../AGENTS.md). Status: offen, in Arbeit, fertig. Fertige Pakete beim nächsten Update entfernen.

| Paket | Zuständig | Status | Braucht |
|---|---|---|---|
| E1 Gefechtsereignisse | Codex | fertig | – |
| G1 Bewegung und Animation | Claude | fertig | – |
| G2 Gefechtseffekte | Claude | offen | E1, G1 |
| B1 Befehle bei veralteter Revision | Codex | offen | – |
| W1 Wracks und Recycling | Codex | offen | – |

E1 und G1 können gleichzeitig laufen, sie berühren verschiedene Dateien.

## E1 Gefechtsereignisse

Vorschlag für strukturierte Ereignisse, damit die Grafik nicht den Text in `battle.log` auswerten muss. Neues Feld `battle.events`:

```json
{"id": 118, "tick": 412, "type": "shot", "source": "blue_4", "target": "red_2", "from": [300, 512], "to": [325, 260], "damage": 40}
{"id": 119, "tick": 412, "type": "destroyed", "target": "red_2", "kind": "armor", "side": "red", "at": [325, 260]}
```

- `id` steigt innerhalb eines Laufs fortlaufend. Der Client setzt seinen Abspielcursor zurück, wenn sich `battle.event_generation` ändert. Das geschieht bei Neustart, Reset oder Snapshot-Restore. Fehlschüsse haben `damage` 0.
- Koordinaten gehören ins Ereignis, weil zerstörte Einheiten im selben Tick aus `objects` verschwinden.
- Ereignisse der letzten 20 Ticks behalten. Der Client sieht bei 4× nicht jeden Tick einzeln.
- Bestehende Snapshots und Prüfsummen bleiben gültig. Das Textprotokoll bleibt für die Anzeige erhalten.

Abnahme: Test mit Treffer, Fehlschuss, gleichzeitiger Zerstörung und Wiederholung mit gleichem Seed.

## G1 Bewegung und Animation

Gleitende Bewegung zwischen den Serverständen, Laufbilder für Soldaten, umlaufende Ketten, getrennt drehender Panzerturm, Staub und Fahrspuren. Nur im Skinset 3D-Figuren. Schalter für reduzierte Effekte, `prefers-reduced-motion` beachten.

Umgesetzt in `web/src/motion.ts` und `Markers.vue`. Der Schalter ✦ auf der Karte gilt pro Gerät. Bis E1 vorliegt, zielt der Panzerturm auf den nächsten Gegner im Umkreis von 130 Karteneinheiten. Das ist nur Darstellung und kann vom Ziel des Servers abweichen. G2 ersetzt es durch das Ziel aus dem Ereignis.

## G2 Gefechtseffekte

Mündungsfeuer, Geschosse, Einschläge, Explosion und Rauch aus den Ereignissen von E1.

## B1 Befehle bei veralteter Revision

Zwei schnelle Befehle hintereinander scheitern gelegentlich mit 409, weil der Client die neue Revision erst bis zu 100 ms später über den WebSocket erhält. Dadurch schlägt der Browsertest „Gefechtsauftrag“ sporadisch fehl, bereits auf `f4bb033` beobachtet. Möglich ist, die zurückgelieferte Revision in `Battle.vue` sofort zu übernehmen.

Abnahme: „Gefechtsauftrag“ läuft 30-mal in Folge ohne Fehler.

## W1 Wracks und Recycling

Phase 2 laut [Roadmap](roadmap.md). Das Motiv `wreck` liegt in beiden Sätzen bereit. Als Gelände- oder Objekttyp mit Position ausliefern, dann zeigt es die Karte ohne weitere Grafik.
