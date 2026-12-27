# Conquer the Map (CTM)

Kompetitives Browser-Strategiespiel für zwei bis vier Spieler: autonome Einheitenströme statt klassischem RTS-Mikromanagement, King of the Hill als vorgelagertes strategisches Ziel und Kill the King mit HQ-Rückeroberungsmöglichkeit. Produktion, Recycling, Versorgung und Gebietskontrolle bilden einen zusammenhängenden Kreislauf.

Smartphone-Spieloberfläche (Hochformat); separate Desktop-Administration für Entwicklung, Regelwerk und Balancing. Kurze Echtzeitpartien und asynchrone Spiele über längere Zeiträume. Modern Military mit eigenen einfachen Symbolen als MVP-Content-Pack.

## Dokumentation

- [Spieldesign – vollständige konsolidierte Entscheidungen](docs/spieldesign.md)
- [Technisches Konzept, Datenmodell, Admin und Live-Änderungen](docs/technik-und-admin.md)
- [MVP-Phasen, Ausbau und Codex-Planungsauftrag](docs/roadmap.md)

Stand 27.12.2026: **Konzept / vor Implementierung**. Die Dokumentation ist die Grundlage für den nächsten Codex-Plan-Mode-Schritt. Keine lauffähige App, kein Docker-Compose und keine installierbaren Abhängigkeiten vorhanden. Beispielwerte sind nicht ausbalanciert.

## Lokal mit Git / CLI einrichten

Voraussetzung Git; für den Push ein autorisierter GitHub-Zugang, z.B. SSH oder GitHub CLI mit normaler Authentisierung.

Nach Veröffentlichung im Repository:

    git clone https://github.com/cbloecher/conquer-the-map.git
    cd conquer-the-map
    git status
    git log --oneline -5

Alternativ kann ein zuvor heruntergeladenes Git-Bundle lokal geklont werden (nur für den Fall, dass GitHub noch nicht initialisiert ist; Pfad ggf. anpassen):

    git clone -b main /pfad/zum/conquer-the-map.bundle conquer-the-map
    cd conquer-the-map
    git status
    git log --oneline -5
    git remote set-url origin https://github.com/cbloecher/conquer-the-map.git
    git push -u origin main

Nicht mit Force-Push arbeiten; falls der Remote zwischenzeitlich initialisiert wurde, die Historie zuerst abrufen und prüfen. Für HTTPS-Push normal authentisieren (z.B. GitHub CLI: gh auth login, gh auth setup-git). Keine Zugangsdaten in URL oder Repository speichern.

Im Projektverzeichnis anschließend Codex im Plan Mode starten und die drei Dokumente als Grundlage für den Implementierungsplan verwenden. Vorgesehener Stack: FastAPI/Python, eigenständige Simulation, WebSockets, Vue/TypeScript/PixiJS, Vuetify-Admin, PostgreSQL, Docker Compose. Konkrete Einrichtung von Backend/Frontend/DB erst mit Implementierungsplan.

