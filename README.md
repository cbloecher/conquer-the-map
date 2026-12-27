# Conquer the Map (CTM)

Kompetitives Browser-Strategiespiel für zwei bis vier Spieler in Entwicklung. Ziel sind autonome Einheitenströme, ein zentraler Hill und angreifbare Hauptquartiere mit Rückeroberung.

## Sandbox und Gefechte lokal starten

Die Sandbox enthält eine Zweierkarte mit zwei geskripteten Patrouillen. Der Server startet pausiert. Im Admin lässt sich zum ersten Zweier-Gefecht aus Phase 1 wechseln. Es gibt noch keine Lobby. Nur lokal zur Entwicklung einsetzen.

Mit Python 3.13, uv, Node 20.19+ und npm in zwei Terminals vom Repository aus starten. Im ersten Terminal ein eigenes Admin-Token verdeckt eingeben und für die Anmeldung merken.

```bash
cd backend
uv sync --frozen
read -rsp 'Admin-Token: ' CTM_ADMIN_TOKEN
export CTM_ADMIN_TOKEN
uv run uvicorn app.main:app
```

```bash
cd web
npm ci
npm run dev -- --host 127.0.0.1
```

[Spielerkarte](http://127.0.0.1:5173/) und [Admin](http://127.0.0.1:5173/admin/) parallel öffnen. Im Admin anmelden, Start wählen und die Bewegung nach jeweils zehn Ticks prüfen. Die Karte reagiert auf Antippen, Ziehen und Zoom. Ohne gesetzte Tokens bleibt der Admin gesperrt.

- **Speichern** erzeugt einen manuellen Snapshot. **Laden** pausiert den wiederhergestellten Zustand. **Neu** lädt das Standardszenario mit gewähltem Seed. **Zurücksetzen** verwendet den ursprünglichen Seed und Startzustand, auch nach Änderungen im Editor.
- **Szenario** im pausierten Zustand bearbeiten. Im Bereich **Typen** die Vorlage rifle wählen, guard als neue ID eingeben, kopieren und ein Symbol wählen. Dann unter **Objekte** scout_blue den Typ guard zuweisen und übernehmen. **Regelversionen** steuert Schrittweite und Tickintervall der beiden Patrouillen. Der Wechsel zwischen Formular und JSON lädt den Serverstand neu. Bereits referenzierte Typen lassen sich nicht ersatzlos entfernen. Aktuell müssen je Seite ein HQ und insgesamt ein Hill bestehen bleiben.
- Ein Serverprozess verwaltet eine gemeinsame Entwicklungspartie. SQLite speichert lokal in backend/sandbox.sqlite. Die Journal-Tabelle wird beim Start angelegt. Alle 300 Ticks und bei Adminaktionen entsteht ein vollständiger Zustand. Dazwischen werden Tick und Prüfsumme protokolliert. Das Journal wächst ohne automatische Bereinigung.

### Admin-Oberfläche

Links liegen **Partie**, **Befehle**, **Snapshots** und **Diagnose**. In der Mitte bleiben die Karte und der Skinwechsel. Rechts stehen die Eigenschaften des ausgewählten Objekts sowie die Werkzeuge für Szenario, Regelversionen und Gefechtswerte.

### Phase 1 ausprobieren

Vor dem Szenariowechsel bei Bedarf einen Snapshot speichern. Der Wechsel ersetzt den aktuellen Lauf. Spielzeit, Pause, Geschwindigkeit, Einzel-Tick, Reset und Snapshots stehen auch im Gefecht zur Verfügung.

- **Skriptgefecht** wählen und **Start** drücken. Beide Seiten schicken beim ersten Tick jeweils zwei Infanterieeinheiten zum Hill und zwei Panzer gegen das gegnerische HQ. Das Kampfprotokoll zeigt die letzten 24 Angriffe inklusive Fehlschüssen. Auf dem Handy fasst **Meldungen** das Geschehen zusammen.
- **Freies Gefecht** wählen und starten. Im Admin kann die Entwicklung beide Seiten bedienen. Partei, Anzahl je Typ, Profil und Route auswählen, dann **Hill halten** oder **HQ angreifen** drücken. Jede Partei startet mit drei Infanterieeinheiten, zwei Panzern und einer Artillerie. Im freien Gefecht wartet die Gegenseite ebenfalls auf Befehle.
- Für zwei getrennte Browser optional CTM_BLUE_TOKEN und CTM_RED_TOKEN vor dem Serverstart mit unterschiedlichen eigenen Werten setzen. Für den normalen Einstieg auf der Startseite der LAN-Lobby beitreten. Die Bedienung steht unter [Spieleransicht](#spieleransicht). Alle fünf Rollen- und Parteitokens müssen bei Verwendung verschieden sein. Das ist eine lokale Testfunktion, die volle Kartensicht einschließlich der Aufträge beider Seiten zulässt.
- Im Admin unter **Auswahl** anstelle des HQ-Pools einen bestehenden Auftrag auswählen. Mit kleinerer Anzahl teilen, mit voller Anzahl umleiten oder zurückrufen. Ein Rückruf erhält die verbleibenden HP. Das Ändern von Gefechtsbefehlen ist während einer Pause gesperrt.

Die Testkarte verwendet dieselben HQs und Felsen wie die Sandbox. Die direkte Route nutzt bei Hindernissen A* auf einem internen Raster. West und Ost setzen je einen festen Wegpunkt. Eigene mobile Einheiten können sich ohne Umweg und Tempoverlust passieren, auch in Engstellen und am HQ-Ausgang. Dabei können sich die Symbole überlagern. Gegner, Felsen und feste HQs bleiben Hindernisse. Der Hill zeigt die jeweils allein anwesende Partei und ihre ununterbrochene Präsenzzeit. Bei mehreren Parteien ist er umkämpft.

Die Testwerte für Startpool, Bewegungsraten, Schussintervalle, Trefferwahrscheinlichkeiten und Schadensmatrix stehen in [p1.json](scenarios/p1.json). Infanterie und Panzer benötigen freie Schusslinie. Artillerie kann über Felsen feuern und hat eine Mindestreichweite. Treffer eines Ticks werden gemeinsam verrechnet. Die Trainingsvariante endet bei HQ-Ausfall, bei simultanem Ausfall unentschieden. Ist der Pool auf beiden Seiten erschöpft und kein Sieg mehr möglich, kann der Admin die Partie beenden.

Im freien Gefecht öffnet ein Tipp auf den Hill oder ein HQ das Auftragsformular mit vorausgewähltem Ziel. Mit **Ziel lösen** stehen wieder alle Aufträge zur Wahl.

Im Admin startet **Flussgefecht** eine Karte mit einem begehbaren Übergang. Direkte Waffen können über den Fluss schießen. **Routen prüfen** zeigt für die ausgewählte Einheit den zum angegebenen Tick berechneten nächsten Abschnitt und gegebenenfalls den Blockadegrund. Die Vorschau nennt auch Schussziel, Matrixschaden und Abstand oder den Grund für einen ausbleibenden Schuss. Für einen aktuellen Stand die Abfrage wiederholen.

### Spieleransicht

| Bereich | Inhalt |
|---|---|
| Karte | Hill oder gegnerisches HQ antippen, Einheiten mit − und + wählen, entsenden. Rohstoffquelle antippen, um einen Sammler zu schicken. Eigene Einheit antippen, um ihren Trupp ganz oder teilweise zurückzurufen, umzuleiten oder zu begleiten |
| Truppen | Laufende Aufträge mit Zustand, **Zurück** je Trupp, Bestand im HQ und **Befehl an alle** |
| Basis | Bauen mit einem Tipp, Warteschlange und Rohstoffquellen. Nur im Wirtschaftsgefecht |
| Meldungen | Verluste, Hill, Angriffe auf HQs und fertige Einheiten seit dem Öffnen der Partie |

Oben stehen immer Name, Hill und Rohstoff. Ein Tipp auf den Namen öffnet Lobby, Platzfreigabe und Bewegungseffekte. Unter **Verhalten und Weg** heißen die Profile Halten (Defensiv), Jagen (Aggressiv), Durchbrechen (Missionsorientiert) und Meiden (Ausweichend). Links und rechts herum gelten aus Sicht des Spielers. Eine **Eigene Strecke** ab zwei Punkten lässt sich als Patrouille ständig ablaufen. Der Admin verwendet weiterhin die ausführliche Befehlsansicht, auf die sich die folgenden Abschnitte beziehen.

Geräusche startet der Browser erst nach der ersten Berührung. „Ton an/aus“ steht im Partiemenü (Tipp auf den eigenen Namen). Die Dateien unter `web/public/sound/` erzeugt `python tools/sound/render.py`, ohne fremde Aufnahmen.

### Pakete, Patrouillen und globale Befehle

Für ein gemischtes Paket zum Beispiel zwei Infanterieeinheiten und einen Panzer einstellen, Artillerie auf null lassen. Das Paket erhält einen gemeinsamen Auftrag. Jede Einheit bewegt sich mit ihrem eigenen Tempo. Ist ein Typ nicht in der angeforderten Menge verfügbar, bleibt der gesamte Auftrag unverändert. Beim Teilen wählt der Server innerhalb jedes Typs die niedrigsten IDs.

Mit **Wegpunkte setzen** bis zu zwölf Stellen auf der Karte antippen, mit dem Pfeil den letzten Punkt zurücknehmen und mit **Fertig** zur Auswahl zurückkehren. Die gelbe Linie zeigt den Entwurf. Die tatsächliche Laufstrecke hängt von Hindernissen ab. Punkte direkt an Felsen, im HQ oder zu nah am Kartenrand sind gesperrt. **Patrouille** wiederholt eine Strecke mit mindestens zwei verschiedenen Punkten. Für andere Aufträge führt die Strecke einmalig zum gewählten Ziel.

| Profil | Verhalten im Testgefecht |
|---|---|
| Defensiv | Bei einem gültigen Schussziel stehen bleiben und feuern |
| Aggressiv | Zusätzlich nahe mobile Gegner auch außerhalb der Waffenreichweite verfolgen |
| Missionsorientiert | Auf der Route bleiben und auf dem Weg nur typgerechtes Bewegungsfeuer einsetzen |
| Ausweichend | Zusätzlich nach Möglichkeit gegnerische mobile Kräfte mit Abstand umgehen |

Pro Partei gilt der zuletzt gesetzte globale Befehl. **Rückzug zum HQ** führt die eingesetzten Einheiten ohne Verfolgung zurück und erlaubt nur Waffen mit Bewegungsfeuer. **HQ verteidigen** lässt die Kräfte auf dem Rückweg Gefechte aufnehmen. **Am Hill sammeln** setzt vorübergehend den Hill als Ziel. **Entsendung stoppen** verhindert neue Abgänge aus dem Pool und lässt bestehende Aufträge laufen. **Aufträge fortsetzen** hebt den globalen Befehl auf. Der bisherige Wegpunkt bleibt je Einheit erhalten. Ein dauerhafter Rückruf in den Pool ist weiterhin über die Auftragsauswahl möglich. Kampffähige Einheiten im Pool feuern automatisch vom aktiven HQ aus, auch bei Entsendestopp. Ihre verbleibende Nachladezeit gilt bei der nächsten Entsendung weiter.

### Eskorte

Im freien Gefecht zuerst eine Einheit auf die Karte entsenden. Dann ein Begleitpaket aus dem Pool oder einem Auftrag zusammenstellen, unter **Begleitziel** eine eigene mobile Einheit wählen und **Eskorte** drücken. Das Ziel bleibt bei Umleitung und Auftragsteilung durch seine ID verbunden. Selbstbezüge und Kreise sind gesperrt.

Die Eskorte folgt dem Ziel direkt, unabhängig von Route und Profil im normalen Auftragsformular. Sie schließt bei größerer Entfernung auf und verteidigt sich in Zielnähe. Globale Befehle haben Vorrang. Als vorläufige Regel wechselt die Eskorte bei Zerstörung oder Einlagerung des Ziels auf Rückruf. Der Wechsel erscheint im Kampfprotokoll.

### Gefechtswerte ändern

Als Entwickler die Partie pausieren und **Gefechtswerte** öffnen. Den Angreifer wählen und Reichweite, Mindestreichweite, Kollisionsradius, Tempo, Schussintervall, Trefferwahrscheinlichkeit, Streuung, Feuer in Bewegung, indirektes Feuer und Schaden pro Zieltyp anpassen. Mehrere Angreifer lassen sich vor der gemeinsamen Übernahme bearbeiten. **Alle Werte anwenden** prüft die komplette Matrix und gilt für beide Seiten. Bei veraltetem Stand den Entwurf mit **Neu laden** verwerfen. Ein bereits laufendes Nachladeintervall bleibt erhalten.

Die optionale Streuung wird bei einem Treffer in ganzen Prozentpunkten zwischen dem negativen und positiven Grenzwert gezogen. Der Schaden wird auf ganze Punkte gerundet. Standard ist null Prozent. Der Zufallszustand wird mit dem Snapshot gesichert. Änderungen gelten im aktuellen Lauf einschließlich seiner Snapshots. Ein Reset lädt wieder die Testwerte aus p1.json. Die separaten Regelversionen gelten weiterhin nur für die Sandbox.

Der [Abnahmestand von Phase 1](docs/phase-1-abnahme.md) hält die verbleibenden Unterschiede zum Plan fest.

### Phase 2 ausprobieren

Im Admin **Wirtschaftsgefecht** wählen und starten. Beide Seiten starten mit leerem Rohstofflager und einem Sammler zusätzlich zum bisherigen Pool. Im Bereich **Wirtschaft** eine Quelle auswählen und **Sammeln** drücken. Ein Sammler pendelt zwischen Quelle und HQ. Eine Quelle enthält im Test 120 Rohstoff und ein Sammler trägt bis zu 20 pro Fahrt.

Unter **Produktion** Typ und Stückzahl wählen. Die Warteschlange zeigt fehlenden Rohstoff, einen belegten Produktionsplatz oder die verbleibende Zeit. Kosten werden je Einheit beim Start abgebucht. Bezahlbare Einheiten können wartende, zu teure Einträge überholen. Fertige Einheiten erscheinen im HQ-Pool und lassen sich über die bestehende Auftragsmaske entsenden. Eine Infanterieeinheit kostet im Test 10 Rohstoff und braucht fünf Simulationssekunden.

Im aktuellen Teststand geht die Fracht eines zerstörten Sammlers verloren. Wracks, Recycling und automatische Produktion folgen separat.

### Kartenblick pro Partei

Zuschauer drehen die Karte über das Menü oben links. Das eigene HQ liegt unten, das gegnerische oben. Die Startseite zeigt die LAN-Lobby. Beim Beitritt öffnet der Browser `/game/<id>` und richtet die Karte nach der zugewiesenen Partei aus. Für eine reine Vorschau der roten Karte `/spectate?side=red` öffnen. Die Adminansicht behält ihre feste Ausrichtung.

### Skinset live wechseln

Im Admin unter **Skinset** zwischen **Taktische Symbole**, **3D-Figuren** und **Kontrastkarte** wechseln. Verbundene Karten übernehmen die Auswahl während des laufenden Spiels. Die Kontrastkarte nutzt dieselben Symbole mit anderen Spielerfarben, Markierungen und Kartenfarben. Die [3D-Figuren](web/public/art/modern-military-3d/README.md) laufen und fahren animiert, mit Staub, Spuren, Mündungsfeuer, Einschlägen, Explosionen und Rauch. Der Knopf **✦** auf der Karte schaltet das pro Gerät ab. Bei reduzierter Bewegung im Betriebssystem ist es zunächst aus. Snapshots speichern das ausgewählte Skinset.

### Rollen und Regelversionen

Jede Rolle hat ein eigenes Token. Nur gesetzte, eindeutige Tokens funktionieren. Vor dem lokalen Serverstart die gewünschten Variablen exportieren. Die Compose-Variante liest sie aus .env. Die Tokens gelten pro Rolle für diese lokale Sandbox. Es gibt noch keine personenbezogenen Konten.

| Variable | Berechtigung |
|---|---|
| CTM_READER_TOKEN | Protokoll und Regelversionen ansehen, Werte vergleichen |
| CTM_EDITOR_TOKEN | Zusätzlich neue Regelversionen speichern und bestehende als Vorlage verwenden |
| CTM_ADMIN_TOKEN | Zusätzlich Versionen aktivieren, Lauf und Snapshots verwalten und das Szenario bearbeiten |

1. In der Entwicklung **Regelversionen** öffnen. Bei Redaktion und Lesezugang erscheint der Vergleich direkt.
2. Unter **Neue Version** einen Namen, ein Intervall von 1–600 Ticks und eine Schrittweite von 1–30 Karteneinheiten eingeben. **Version speichern** legt einen unveränderlichen Eintrag mit eigener Nummer an. Der laufende Zustand bleibt dabei unverändert.
3. Bei Änderungen aus einem zweiten Browser **Liste aktualisieren** wählen. Version auswählen, Differenz zum aktuellen Stand prüfen und als Entwickler im pausierten Lauf aktivieren. Der nächste Tick verwendet die gewählten Werte. Direkte Regeländerungen über Szenario-JSON werden abgewiesen.
4. Zum Zurückschalten eine frühere Nummer wählen. Version 0 enthält die Standardwerte 10 und 6. Ein Regelwechsel lässt Positionen, Zufallszustand und Zeit erhalten. Das Laden eines Snapshots stellt dagegen den gesamten damaligen Zustand einschließlich der aktiven Regeln wieder her.

Versioniert sind die beiden Patrouillenparameter der Sandbox. Typen und Gebäude gehören aktuell zum Szenario. Weitere Regelbereiche folgen mit den jeweiligen Mechaniken.

### Alternative mit Docker Compose und PostgreSQL 17

.env.example als .env kopieren und DB_PASSWORD und CTM_ADMIN_TOKEN mit unterschiedlichen zufälligen Hex-Zeichenfolgen füllen. Die beiden weiteren Rollen sind optional. Danach im Projektstamm starten.

```bash
docker compose up --build -d --wait
docker compose down
```

Den zweiten Befehl erst zum Beenden ausführen. Daten bleiben im Volume. Die URLs entsprechen dem lokalen Betrieb.

### Tests

```bash
cd backend
uv run python -m app.cli simulate --scenario p0 --seed 42 --ticks 600
uv run python -m app.cli simulate --scenario p1 --seed 42 --ticks 600
uv run pytest -q
cd ../web
npm ci
npm run build
npx playwright install chromium --only-shell
npm run test:e2e
```

Der Browsercheck startet eigene lokale Server auf 8012 und 5182 und benötigt die virtuelle Umgebung unter backend/.venv. Die Integrationstests verwenden SQLite. Für den optionalen PostgreSQL-Test CTM_TEST_EMPTY_POSTGRES auf die URL einer leeren, separaten Testdatenbank setzen. Der Test legt darin das Journal an und schreibt Testdaten.

Die Karte lädt die 15 Motive aus dem [Artwork-Manifest](web/public/art/modern-military/manifest.json). PixiJS zeichnet die Symbole über der SVG-Karte. Ohne WebGL dienen CSS-Masken als Ersatz. Zehn Symbole sind für Typen wählbar. Wrack und Baustelle bleiben für spätere Mechaniken reserviert. Die [Vorschau](http://127.0.0.1:5173/art/modern-military/preview.html) zeigt den vollständigen Satz. Der Admin nutzt Vuetify-Formulare und einen optionalen JSON-Editor.

Mehrere parallele Partien und Live-Regelwechsel bei laufender Spielzeit sind offen. Die oben beschriebenen Befehle gelten für den aktuellen Stand. Der Implementierungsplan beschreibt das Ziel.

## Dokumentation

- [Zusammenarbeit und Zuständigkeiten](AGENTS.md), [Arbeitspakete](docs/arbeitspakete.md)
- [Artwork-Auftrag für Claude Code](docs/artwork-briefing.md)
- [Spieldesign](docs/spieldesign.md)
- [Technik und Administration](docs/technik-und-admin.md)
- [Roadmap](docs/roadmap.md)
- [Implementierungsplan und Abnahmeszenarien](docs/implementierungsplan.md)
- [Privater Spieltest auf einem Linux-Server](docs/spieltest-server.md)
