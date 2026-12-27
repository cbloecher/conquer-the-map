# Roadmap – Conquer the Map

Stand: 27.12.2026. MVP umfasst mehrere spielbare Zwischenstufen. Die Phasen sind kein Auftrag zur gleichzeitigen Vollimplementierung. In jeder Stufe Admin und mobile Spieleransicht mitentwickeln; jeweils lauffähiger Stand mit Tests, dokumentierten Grenzen und reproduzierbaren Szenarien. Konfigurierbare Beispielwerte sind keine endgültige Balance.

## MVP

| Phase | Ergebnis / Schwerpunkt | Abnahmekriterien |
|---|---|---|
| 0 – Sandbox | Datengetriebene Typen, Kartenmodell, tickbasierte Engine, Spielzustand, frühe Administration und mobile Kartenansicht, Testgegner | Admin kann Typen und Objekte erzeugen, ändern und inspizieren, Zeit pausieren/schalten, Snapshots/Seed verwenden; Karte sichtbar und Testlauf ohne Client möglich |
| 1 – Kampf und Aufträge | Bewegung, Wegpunkte, freie Passage durch eigene mobile Einheiten und harte Feindkollision, Einsatzprofile, ein Ziel pro Angriff, Simultanschaden, HQ-/Hill-Grundlogik, Entsendung aus vorgegebenem Pool | 2 Testparteien entsenden autonome Einheiten; unterschiedliche Typen/Matrixwerte/Schusslinien wirken; Blockade, Umleiten, Split und globale Befehle funktionieren |
| 2 – Wirtschaft | Produktion, individueller abstrakter Pool, Prioritäten/Reserve, automatische Produktion, endliche Rohstoffquellen, Sammeln/Recycling | Produktionsbeginn belastet Bestand; vorzeitige/unzureichende Aufträge nachvollziehbar; Sammler und Wracks/Fracht bilanziert; einmalige/Rate-/Auftrags-/Präsenzsollstärke und Budget funktionieren |
| 3 – Logistik | HP/Munition/Treibstoff (Treibstoffverbrauch default aus), Rückzug, Rotation, mobile Versorger, lokale Bestände als Modell, bedarfsgerechte Entsendung, HQ-Sonderzustände | Aufträge werden nach normaler Versorgung fortgesetzt; Rückzug verteidigt sich; HQ-Ausfall zerstört alten Pool und löscht Aufträge; Rückeroberung reaktiviert HQ, Befreier gehen in Pool und benötigen neue Aufträge |
| 4 – Gebietskontrolle/Anlagen | Generischer POI, ein Hill, Gebietskontrolle, diskrete Slots, Werker/Mehrfachbau, Geschützturm, Versorgungsstation und physischer Nachschub | Hill nur mobile Kämpfer; umkämpft kein Neubau/Punkte; Bestand und Eigentum separat; Baufortschritt / Zerstörungswracks; Versorger erfüllen lokalen Sollbestand ohne Teleportation; beide Siegwege und alternative HQ-Kriterien |
| 5 – Multiplayer | 2/3/4 Spieler, feste symmetrische Karten, Lobby/Einladungslink, Gast-/optionale Kontoidentität, Reconnect, Spielzeit/Abstimmungen, Ereignisse, Hochformat-UI | Spieler können in Echtzeit und bei Abwesenheit mit unterschiedlichen Geschwindigkeiten agieren; Pausenplanungen fremden Spielern nicht sichtbar, simultane Anwendung bei Fortsetzung; Aufgabe/Unentschieden/Zeitlimit, Beobachtung nach Ausscheiden |
| 6 – Balancing | Admin-Live-Regelwerk, vergleichbare Szenarien, Statistik und Tests | Reproduzierbare Testpartien, Regelwerksversionen/Validierung/Import/Export, proportionale HP- und Kapazitätsänderungen, laufende Kostenbasis, Snapshot-Restore, erweiterte Adminauswertung, einfache Spielerstatistik; konkrete Balance erst nach Test |

Phasenabhängigkeiten feinplanen; etwa Persistenz, Rechte und Parameterverwaltung nicht erst in Phase 6 nachrüsten. Entwicklung im Plan Mode beginnen und Abnahmeszenarien in fachliche Arbeitspakete umsetzen.

### Mindestmaß für einen echten MVP

Nicht nur ein visueller Prototyp: zwei bis vier menschliche Spieler, laufende autoritative Simulation, alle vereinbarten Auftrags-/Wirtschafts-/Logistikkerne, konfigurierbare Hill-/HQ-Siegregeln, einfache Symbole, ein Modern-Military-Pack, funktionierender Desktop-Admin und Smartphone-Steuerung. Manuelle und automatische Produktion, direkte Umverteilung/Teilung, lokale Versorgungslogistik, globale Befehle und HQ-Rückeroberung gehören explizit zum MVP. Klein starten, aber diese vereinbarten Ziele nicht stillschweigend streichen.

## Späterer Ausbau (nicht MVP)

| Bereich | Option / Vorbereitung jetzt |
|---|---|
| Spielzeit | Aktive Zeitfenster, z.B. täglich 8–22 Uhr; WEGO optional auf demselben Tick-/Simulationszeitmodell |
| Welt | Weitere geschlossene Content-Packs (Medieval, Fantasy, Tiere, Alien Invasion); asymmetrische Fraktionen innerhalb eines Packs |
| Strategie | Vorab begrenztes Einheitenportfolio, Spezialisierungen, Upgrades/Erfahrung |
| Modi | Teams 2 gegen 2, Kooperation/Versorgung von Verbündeten; Teamzugehörigkeit bereits modellieren |
| Karten | Karteneditor, prozedurale Karten, komplexere Geländegängigkeit/Höhen, mehrere POI-Typen und mehrere strategische Positionen |
| Routen | Risikobewertete/sichere Routen |
| Aufträge | Auftragsketten / bedingte Weiterleitung, etwa überschüssige Hill-Einheiten zum HQ |
| Verbände | Persistente Verbände, Sollzusammensetzung, gemeinsame Geschwindigkeit/Formation, Ersatz und Unterstützung |
| Kampf | Flächenschaden, Deckung, Waffen-/Rüstungssystem, Hinterhalt, beschädigungsabhängige Leistung |
| Fog of War | Optionaler Modus, Sichtweite und serverseitige Projektion vorsehen |
| Infrastruktur | Mehrere Außenposten, Depots, spezialisierte Reparatur/Produktion, Barrikaden/Mauern, intakte Übernahme gegnerischer Anlagen |
| Spielende | Sudden Death (z.B. zentrale neue Ressourcen, steigende Hill-Punkte); Balance offen |
| Kommunikation | Web-Push, individuelle Benachrichtigungsschwellen, Zusammenfassung wiederkehrender Ereignisse, Gefechtsberichte |
| Plattform/UX | Querformat, PWA; kein mobiles Admin-Ziel |
| Multiplayer | Öffentliche Lobby, Matchmaking, Ranking, Turniere, Zuschauer, strategische KI statt reiner Skriptpartei |
| Analyse | Vollständiger Replay-Viewer; Ereignis-/Snapshotgrundlage im MVP |
| Content | Detailliertere Symbole/Grafiken/Animationen, je Pack thematisch eigenständig |

**Capture the Flag gestrichen**, nicht als implizites späteres Feature einplanen.

## Codex Plan Mode: Arbeitsauftrag

Lies README, Spieldesign, Technik/Admin und diese Roadmap vollständig. Prüfe Repository-Zustand. Erstelle zunächst einen umsetzbaren, nach Phasen gegliederten Plan mit Komponenten, Datenmodell, Schnittstellen, Teststrategie, Admin/Laptop-UX und Spieler/Handy-UX, sowie Initialisierung, Start- und Testbefehlen. Keine voreilige Implementierung im Plan Mode. Trenne verbindliche Designentscheidungen von noch offenen Balancing-/Detailfragen. Beschreibe sinnvolle Testparameter ausdrücklich als Vorschlag, nicht als beschlossenes Regelwerk. Vermeide Abhängigkeiten, die für 2–4 Spieler nicht erforderlich sind. Keine vorhandenen Spiele/Assets kopieren. Bestätige insbesondere die Abnahmekriterien für die Kernfunktionen und dass Capture the Flag entfernt ist.

