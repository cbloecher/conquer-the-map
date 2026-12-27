# Zusammenarbeit

An diesem Repository arbeiten zwei Entwickler-Agenten, Codex und Claude. Christian entscheidet über Ziele, Reihenfolge und Konflikte. Diese Regeln gelten für beide.

## Ablauf

1. Vor jeder Arbeit `git fetch` ausführen, von `origin/main` ausgehen und [Arbeitspakete](docs/arbeitspakete.md) lesen.
2. Ein Paket übernehmen und auf eigenem Branch arbeiten: `codex/<paket>` oder `claude/<paket>`. Pakete klein halten, damit sie bald in `main` landen.
3. Vor dem Push erneut `git fetch` und auf `origin/main` rebasen. Dann Build, Backend-Tests und Browsertests ausführen. Befehle stehen in der [README](README.md).
4. Nur mit grünen Tests und als Fast-Forward nach `main`. Kein Force-Push auf `main`. Danach den Paketstatus aktualisieren.
5. Bei überschneidender Arbeit gewinnt der Stand in `main`. Die spätere Seite passt sich an und baut keine zweite Lösung daneben.

## Zuständigkeiten

| Bereich | Zuständig |
|---|---|
| `backend/`, `scenarios/`, Regeln, API, Persistenz | Codex |
| `web/src/App.vue`, `Battle.vue`, `Editor.vue`, `Rules.vue`, `Weapons.vue` | Codex |
| `web/src/Markers.vue`, `web/src/art.ts`, `web/src/motion.ts`, `web/src/effects.ts`, Effekte und Animation | Claude |
| `web/public/art/`, `tools/skin-3d/` | Claude |
| `web/src/Map.vue`, `web/sandbox.spec.ts`, README, Fachdokumente | Gemeinsam, nur kleine Änderungen |

Änderungen im Bereich des anderen sind erlaubt, wenn ein Paket sie braucht. Dann klein halten und im Commit nennen. Größere Wünsche als eigenes Paket eintragen.

## Schnittstellen

- Der Server ist allein für Regeln und Ergebnisse zuständig. Grafik liest den Zustand und verändert ihn nicht.
- `Map.vue` übergibt an `Markers.vue` eine Liste aus `key`, `x`, `y`, `symbol`, `color`, `view`, `size` und bei Gelände `radius`. Dazu kommen `lively` (Bewegung an) und `pace` (Abstand der Serverstände in ms), `events` und `run` aus `battle.events` und `battle.event_generation` sowie `health` je Einheit.
- Symbolschlüssel stehen in den Manifesten unter `web/public/art/`. Ein neuer Schlüssel braucht ein Motiv in jedem Skinset.
- Ein neues Skinset steht an drei Stellen: `State.skin` in `world.py`, `Command.skin` in `main.py` und die Auswahl in `App.vue`.
- Gespeicherte Stände müssen gültig bleiben. Neue Felder in `State.digest()` berücksichtigen.
