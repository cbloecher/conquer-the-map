# Conquer the Map (CTM)

Kompetitives Browser-Strategiespiel für zwei bis vier Spieler in Entwicklung. Ziel sind autonome Einheitenströme, ein zentraler Hill und angreifbare Hauptquartiere mit Rückeroberung.

## Phase 0 lokal starten

Die Sandbox enthält eine Zweierkarte mit zwei geskripteten Patrouillen. Der Server startet pausiert. Es gibt noch keinen Kampf, keine Spielerbefehle und keine Lobby. Nur lokal zur Entwicklung einsetzen.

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

[Spielerkarte](http://127.0.0.1:5173/) und [Admin](http://127.0.0.1:5173/admin/) parallel öffnen. Im Admin anmelden, Start wählen und die Bewegung nach jeweils zehn Ticks prüfen. Die Karte reagiert auf Antippen, Ziehen und Zoom. Ohne gesetztes Token ist der Admin gesperrt.

- **Speichern** erzeugt einen manuellen Snapshot. **Laden** pausiert den wiederhergestellten Zustand. **Neu** lädt das Standardszenario mit gewähltem Seed. **Zurücksetzen** verwendet den ursprünglichen Seed und Startzustand, auch nach Änderungen im Editor.
- **Szenario** im pausierten Zustand bearbeiten. Zum Beispiel mit **+ Typ** die Vorlage rifle als guard kopieren, unter objects den kind von scout_blue zu guard ändern und übernehmen. Bereits referenzierte Typen lassen sich nicht ersatzlos entfernen. Aktuell müssen je Seite ein HQ und insgesamt ein Hill bestehen bleiben.
- Ein Serverprozess verwaltet eine gemeinsame Entwicklungspartie. SQLite speichert lokal in backend/sandbox.sqlite. Die Journal-Tabelle wird beim Start angelegt. Alle 300 Ticks und bei Adminaktionen entsteht ein vollständiger Zustand. Dazwischen werden Tick und Prüfsumme protokolliert. Das Journal wächst ohne automatische Bereinigung.

### Alternative mit Docker Compose und PostgreSQL 17

.env.example als .env kopieren und beide Werte mit unterschiedlichen zufälligen Hex-Zeichenfolgen füllen. Danach im Projektstamm starten.

```bash
docker compose up --build -d --wait
docker compose down
```

Den zweiten Befehl erst zum Beenden ausführen. Daten bleiben im Volume. Die URLs entsprechen dem lokalen Betrieb.

### Tests

```bash
cd backend
uv run python -m app.cli simulate --scenario p0 --seed 42 --ticks 600
uv run pytest -q
cd ../web
npm ci
npm run build
npx playwright install chromium --only-shell
npm run test:e2e
```

Der Browsercheck startet eigene lokale Server auf 8012 und 5182 und benötigt die virtuelle Umgebung unter backend/.venv. Die Integrationstests verwenden SQLite. Der aktuelle Stand nutzt Vue mit SVG-Karte und JSON-Editor. PixiJS, Vuetify-Formulare, differenzierte Adminrollen, mehrere parallele Partien und eine eigene Regelversionsverwaltung sind offen. Die oben beschriebenen Befehle gelten für den aktuellen Stand. Der Implementierungsplan beschreibt das Ziel.

## Dokumentation

- [Artwork-Auftrag für Claude Code](docs/artwork-briefing.md)
- [Spieldesign](docs/spieldesign.md)
- [Technik und Administration](docs/technik-und-admin.md)
- [Roadmap](docs/roadmap.md)
- [Implementierungsplan und Abnahmeszenarien](docs/implementierungsplan.md)
