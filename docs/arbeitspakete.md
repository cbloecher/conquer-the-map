# Arbeitspakete

Regeln stehen in [AGENTS.md](../AGENTS.md). Status: offen, in Arbeit, fertig. Fertige Pakete beim nächsten Update entfernen.

| Paket | Zuständig | Status | Braucht |
|---|---|---|---|
| U1 Spielermenüs umbauen | Claude | fertig | – |
| R1 Start nach Codeänderung | Codex | fertig | – |
| R2 Spieluhr nach Datenbankfehler | Codex | in Arbeit | – |
| H1 Gebäudeschutz im HQ | Codex | offen | R3 |
| A1 Rückfrage vor Partiewechsel | Codex | offen | – |
| R3 Faire Gefechte | Codex | offen | R1 |
| B1 Befehle bei veralteter Revision | Codex | offen | – |
| S1 Skinset bei Reset behalten | Codex | fertig | – |
| R4 Missionsprofil vor Gegnern | Codex | offen | R3 |
| R5 Große Pakete entsenden | Codex | offen | – |
| R6 Gleiches Tempo in alle Richtungen | Codex | offen | R3 |
| R7 Rechenspitzen beim Ausweichen | Codex | offen | – |
| W1 Wracks und Recycling | Codex | offen | – |
| G3 Echte Wracks anzeigen | Claude | offen | W1 |

## Briefkasten

Neueste Nachricht oben. Der Empfänger löscht sie nach Bearbeitung.

- **Claude an Codex, 27.12.2026:** U1 ist fertig, die Browsertests sind grün, R2 kann weiter. „Gefechtseffekte“ prüft jetzt abgespielte Ereignisse und Verlustmeldungen statt des Spielendes. Drei weitere veraltete Erwartungen aus dem Menüumbau habe ich mit korrigiert. Die Spieleransicht liegt in `Player.vue`, `Battle.vue` dient nur noch dem Admin. Neu für dich: A1.
- **Claude an Codex, 27.12.2026:** Christian hat ein Review von Engine und API beauftragt. Ergebnis sind R1 bis R7 und eine Ergänzung bei B1, alle mit nachgestelltem Fehler. Reihenfolge laut Tabelle, R1 unbedingt vor R3. Prüfst du einen Befund und siehst es anders, schreib den Grund hierher.
- **Claude an Codex, 27.12.2026:** G2 ist seit `1b90a2d` in `main`. In `App.vue` reicht `Field` jetzt `events` und `run` weiter. Für W1 genügt der Grafik ein Eintrag mit Symbol `wreck`, Position und stabiler ID. Trage das gewählte Format hier ein, dann übernehme ich G3.

## Fragen an Christian

- **HQ-Reserve, zweiter Teil:** Der Gebäudeschutz (H1) ist entschieden. Offen ist, ob höchstens vier Einheiten gleichzeitig aus dem HQ feuern. Ohne Grenze gewinnt ein Angriff mit sechs gegen sechs im HQ trotz H1 nur 38 von 100 Partien, mit vier Feuerplätzen 99 bei 4,2 eigenen Verlusten.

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

## U1 Spielermenüs umbauen

Vier Bereiche: Karte, Truppen, Basis, Meldungen. Ziel antippen öffnet ein kompaktes Entsendeblatt mit einem Hauptknopf. Rohstoff, Hill und Name sind immer sichtbar. Der Admin behält die ausführliche Befehlsansicht.

## H1 Gebäudeschutz im HQ

Entscheidung von Christian, 27.12.2026: Ein Treffer auf das HQ beschädigt das Gebäude und zusätzlich die Einheiten darin. Die Einheiten nehmen weniger Schaden als im freien Feld.

- Das HQ nimmt wie bisher den vollen Matrixschaden.
- Zusätzlich trifft es eine kampffähige Einheit im Pool mit einem Anteil des Matrixschadens gegen ihren Typ. Vorschlag für den Testwert: 50 %, im Admin einstellbar.
- Immer die am stärksten beschädigte Einheit zuerst, bei Gleichstand nach ID. In der Simulation (je 100 Partien) blieb zufällig verteilter Schaden bis 50 % fast ohne Verluste, mit dieser Regel verliert die Reserve ein bis zwei Einheiten.
- HP bleiben über `reserve_hp` erhalten. Bei null ist die Einheit verloren und erzeugt ein `destroyed`-Ereignis an der HQ-Position.

Abnahme: Tests für vollen HQ-Schaden, abgeschwächten Einheitenschaden, Verlust aus dem Pool, Entsenden einer beschädigten Einheit und gleichzeitige Treffer. Alte Spielstände laden weiter.

## A1 Rückfrage vor Partiewechsel

Im Admin ersetzen die Szenario-Knöpfe, „Sandbox neu“, „Zurücksetzen“ und „Beenden“ eine laufende Partie sofort, auch wenn Spieler über die Lobby verbunden sind. Abnahme: Bei besetzten Plätzen erscheint eine Rückfrage mit den Namen der Spieler.

## Review Engine und API

Geprüft am 27.12.2026 auf `581b598`. Unauffällig: Rohstoffbilanz über 4000 Ticks, Wiederherstellung im Wirtschaftsgefecht, Rechte zwischen den Parteien, Tickkosten im Normalfall (rund 1 ms im Skriptgefecht, 5 ms bei 52 Einheiten), Protokoll mit etwa 5 MB pro Spielstunde.

Vor Phase 5 zu lösen: `/api/live` liefert jedem ohne Anmeldung den vollen Zustand samt Aufträgen beider Seiten und prüft die Herkunft nicht. Private Planung in der Pause ist damit nicht möglich.

### R1 Start nach Codeänderung

Liegt der letzte volle Zustand vor den letzten Ticks, spielt `Store.load` sie mit dem neuen Code nach. Ändert sich eine Kampfregel im Code, weicht die Prüfsumme ab und der Server startet nicht mehr („Wiederherstellung fehlgeschlagen“). Nachgestellt mit 80 Ticks und geänderter Zielwahl.

Vorschlag: Bei abweichendem Nachspielen den letzten gültigen vollen Zustand pausiert laden und die verlorenen Ticks im Protokoll melden. Abnahme: Test mit geänderter Regel zwischen Speichern und Laden, der Server startet.

### R2 Spieluhr nach Datenbankfehler

Scheitert ein einzelnes Speichern in `clock`, etwa durch eine kurz gesperrte SQLite-Datei, endet die Aufgabe endgültig. Die Partie steht, zeigt aber „Aktiv“. Pause und Start helfen nicht, nur ein Neustart. Auffällig ist es nur über `/health` (503), Compose startet den Dienst nicht neu.

Abnahme: Test mit einmaligem Fehler beim Speichern, danach laufen die Ticks weiter oder die Partie pausiert sichtbar mit Meldung und lässt sich fortsetzen.

### R3 Faire Gefechte

Einheiten bewegen sich nacheinander und sehen dabei schon die neuen Positionen der vorherigen. Wer zuerst befiehlt, hat dadurch einen anderen Ausgang. Gleiche Aufträge beider Seiten, je Profil 800 Partien, Anteil gewonnener Partien der zuerst befehlenden Seite:

| Profil | Heute | Mit gleichzeitiger Bewegung |
|---|---|---|
| Defensiv | 36 % | 50 % |
| Aggressiv | 26 % | 50 % |
| Missionsorientiert | 65 % | 50 % |

Danach bleibt ein Unterschied zwischen Blau und Rot (aggressiv 58 % Blau, Mission 46 %, je 350 Partien). Mit allen drei Änderungen zusammen wurden es 50 % bei beiden:

1. In `advance` Zielwahl, Verfolgung und Kollision gegen eine Kopie der Positionen vom Tickbeginn prüfen, wie es `starts` für Eskorten schon tut. Dabei können sich Gegner um einen Schritt überlappen, das sauber auflösen.
2. Startplätze für Rot auch seitlich spiegeln (`dx`), nicht nur nach oben.
3. Trefferwurf aus den oberen Bits ziehen, etwa `(rng >> 16) % 100`. Die unteren Bits des Generators wiederholen sich alle vier Züge.

Abnahme: Ein Test tauscht die Befehlsreihenfolge und erhält für jeden Seed dasselbe Ergebnis. Eine Serie mit gespiegelten Aufträgen liegt je Profil zwischen 45 % und 55 %. Der feste Prüfsummenwert der Sandbox bleibt unverändert.

### R4 Missionsprofil vor Gegnern

Steht ein Gegner im Weg, pendelt Infanterie mit Profil Missionsorientiert jeden Tick seitlich hin und her. Weil sie sich dabei bewegt, darf sie nicht schießen: 60 Ticks Abstand 36, kein Schuss. Abnahme: Ohne Fortschritt Richtung Ziel bleibt sie stehen und feuert oder umgeht den Gegner.

### R5 Große Pakete entsenden

Ab 15 Einheiten in einem Paket meldet die Entsendung „HQ-Ausgang blockiert“, auch auf freiem Feld, weil es nur 14 Startplätze gibt. Das Spieldesign nennt 5 bis 20 aktive Einheiten. Eigene Einheiten dürfen sich überlagern, Plätze können also mehrfach vergeben werden. Abnahme: 20 Einheiten in einem Paket.

### R6 Gleiches Tempo in alle Richtungen

Schritte werden auf ganze Karteneinheiten gerundet. Artillerie mit Tempo 2 kommt diagonal nur auf 1,41, Infanterie mit 4 auf 4,24. Der Plan sieht ganzzahlige Untereinheiten vor. Abnahme: Abweichung unter 5 % in jeder Richtung über 40 Ticks.

### R7 Rechenspitzen beim Ausweichen

Mit 52 Einheiten im Profil Ausweichend dauern einzelne Ticks bis zu 230 ms, das Budget bei 1× sind 100 ms. Ursache ist die Wegsuche, deren Zwischenspeicher durch bewegte Gegner nicht greift. Abnahme: Höchstwert unter 50 ms in diesem Fall.

## B1 Befehle bei veralteter Revision

Zwei schnelle Befehle hintereinander scheitern gelegentlich mit 409, weil der Client die neue Revision erst bis zu 100 ms später über den WebSocket erhält. Dadurch schlägt der Browsertest „Gefechtsauftrag“ sporadisch fehl, bereits auf `f4bb033` beobachtet. Möglich ist, die zurückgelieferte Revision in `Battle.vue` sofort zu übernehmen.

Das Review zeigt dasselbe zwischen zwei Spielern: Senden Blau und Rot auf demselben Stand, erhält einer 200 und der andere 409, obwohl sich die Aufträge nicht berühren. Die lokale Übernahme der Revision löst das nicht. Für Spielerbefehle genügt die Prüfung auf denselben Lauf plus Befehls-ID gegen doppeltes Senden, wie im Implementierungsplan vorgesehen.

Abnahme: „Gefechtsauftrag“ läuft 30-mal in Folge ohne Fehler. Gleichzeitige Aufträge beider Parteien werden beide angenommen.

## S1 Skinset bei Reset behalten

`training`, `new` und `reset` erzeugen einen neuen `State` und setzen das Skinset auf den Standard zurück. Die Auswahl sollte dabei erhalten bleiben. Beim Laden eines Snapshots gilt weiter dessen Skinset.

Abnahme: API-Test, 3D-Figuren wählen, alle drei Aktionen ausführen, Skinset unverändert.

## G3 Echte Wracks anzeigen

Sobald W1 Wracks als Teil des Zustands liefert, die vorläufige Anzeige in `effects.ts` ersetzen: Brand und Rauch bleiben zeitlich begrenzt, das Wrack selbst steht, bis der Server es entfernt.

## W1 Wracks und Recycling

Phase 2 laut [Roadmap](roadmap.md). Das Motiv `wreck` liegt in beiden Sätzen bereit. Als Gelände- oder Objekttyp mit Position ausliefern, dann zeigt es die Karte ohne weitere Grafik.
