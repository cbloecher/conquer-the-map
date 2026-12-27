# Technisches Konzept und Administration

Stand: 27.12.2026. Abgestimmte fachliche Randbedingungen und empfohlener Stack; die konkrete Modul-/API-/Datenbankarchitektur wird im Codex Plan Mode geplant. Keine Implementierung in diesem Dokumentationsstand.

## 1. Vorgesehener Stack

| Komponente | Empfehlung |
|---|---|
| Backend/API | Python, FastAPI, Pydantic |
| Autoritative Simulation | Eigenständiges Python-Modul, unabhängig von HTTP/UI ausführbar |
| Kommunikation | REST für Konfiguration/Lobby, WebSockets für Livezustand und Befehle |
| Spieler-UI | Vue 3, TypeScript, PixiJS zur 2D-Kartendarstellung |
| Admin-UI | Vue 3 / Vuetify, Desktop-Browser |
| Datenhaltung | PostgreSQL, validierte versionierte JSON-Konfigurationen |
| Entwicklungstests | pytest, Playwright |
| Deployment | Docker Compose, optional Traefik für Reverse Proxy/TLS |
| Client | Browser (Smartphone primär), PWA später |

PixiJS dient der Darstellung, keine clientseitige Physik-/Spielautorität. Server berechnet sämtliche verbindlichen Ergebnisse. Auf Microservices, Redis, RabbitMQ, Kubernetes wird zunächst verzichtet; Bedarf erst anhand Messungen beurteilen. Versionen der Bibliotheken im Implementierungsplan festlegen.

## 2. Architekturprinzipien

- Engine hält laufende Spielzustände im Speicher, arbeitet tickbasiert auf Basis einer Simulationszeit. Keine DB-Abfrage pro Bewegung/Schuss. API vermittelt Befehle und autorisierte Zustandsprojektionen. Client interpoliert nur für flüssige Darstellung.
- Partien voneinander isolieren. Spielbefehle serverseitig validieren (Eigentum, Fähigkeiten, erlaubter Zustand, Ressourcen, Ziel). Eindeutige Befehls-ID/Sequenz für idempotente Wiederholung bei Reconnect; deterministische Verarbeitung und stabile Tie-Breaker. Spieler dürfen keine Adminbefehle ausführen.
- Simulationszeit, reale Zeit, Tickintervall und Updatefrequenz für Clients getrennt halten. Änderung der Geschwindigkeit darf Balance pro Simulationszeit nicht ändern. Simultane Schadensauflösung pro Tick.
- Snapshot, Ereignisse/Befehle, Regelwerksversion, RNG-Zustand/Seed und Simulationszeit so speichern, dass Recovery und reproduzierbare Testläufe möglich werden. Gespeicherte IDs und Referenzen bleiben stabil. Genaues Persistenz-/Replaymodell und Snapshotintervall begründet planen; vollständiger Replay-Viewer später.
- Spiel fortsetzen nach Reconnect, abgestufte Sichtbarkeitsprojektion auch für zukünftigen Fog of War. Pausenbefehle privat puffern; niemals über Gegnersicht oder gemeinsame Ereignisse leaken, gleichzeitig bei Wiederaufnahme wirksam.
- Lokale Gastidentität sicher rekonnektieren, Konten später/optional verknüpfen; keine Geheimnisse in URLs/Logs, Adminauthentisierung und -rollen unabhängig vom Gastzugang.
- Konfigurations- und Laufzeitdaten klar trennen; aktive Regelwerksversion im normalen Spiel unveränderlich. Entwicklermodus ausdrücklich aktiviert, sichtbar und berechtigungsgebunden.
- Geometrie, Wegfindung, Kollision, Kampf, Ökonomie, Produktion, Versorgung, Bau, POI, Sieglogik, Auftragssystem und Zeitmodell fachlich entkoppeln. Nicht jede Typbezeichnung als Sonderfall hardcoden.

## 3. Fachliches Datenmodell (konzeptionell)

Die folgenden Objekte sind Modellierungsanforderungen, kein vorgegebenes DB-Schema.

| Objekt | Inhalt / Beziehung |
|---|---|
| ContentPack, Fraktion | Abgestimmte Spielwelt, zulässige Typen/Fähigkeiten/Symbole |
| UnitType, BuildingType | Typ-ID, Eigenschaften, Fähigkeiten, Kosten, Lebenspunkte, ggf. Transport/Bau/Versorgung, Darstellungsdaten |
| RuleSet, RuleSetVersion | Versionierte Parameter, DamageMatrix, Verhaltensprofile, Regeln/Siegbedingungen, Validierungsstand |
| Map, StartSlot, Geometry | Kartenfläche, Spawn-/HQ-Positionen, Bewegungs- und Beschusshindernisse |
| POI, ControlArea, BuildSlot | Funktionen, Grenzen, Kontrolle, Besitzer/Belegung der zugehörigen Anlagen |
| Game, Participant, Team | Content-Pack, Regelwerk, Karte, Spielparameter, Status, Zeit, Spieler, Farbe/Fraktion, künftige Teamzuordnung |
| PlayerIdentity / Session | Gast/Benutzer, Berechtigung und Wiederaufnahme |
| HQ, Building, Construction | Eigentümer, physische Position/Slot, HP, Zustand, Baufortschritt, tatsächlich investierte Rohstoffe |
| Unit, Pool | Individuelles Objekt, Auftragsreferenz, Typ, Besitzer, Zustand, Position/Pool, HP/Munition/Treibstoff/Fracht, reale Produktionskosten |
| Order | Ziel/Route, Einsatzauftrag, Entsendungsmodus, Sollwert/Rate, Typ/Paket, Einheitenbudget, Priorität, Verhalten/Versorgung, Status |
| ProductionOrder, ProductionItem | Manuell/automatisch, Ursache/Entsendungsauftrag, Typ, Kostenbasis, Priorität/FIFO, Startzeit, Restdauer |
| Inventory, ResourceSource, Wreck | Zentrale/lokale Bestände, endliche Quellen, Ladung und Recyclingwerte |
| Vote, PendingCommand | Stimmberechtigung, Art, Timeout, während Pause privat vorbereitete Änderung |
| Event, Command, Snapshot, Statistics | Ereignisse, akzeptierte Änderungsbefehle, Zustand, Auswertung und Recovery |

Kardinalitäten: Eine Partie -> 2–4 Teilnehmer; Teilnehmer -> ein HQ, mehrere Aufträge, mehrere individuelle Einheiten, Ressourcen-/Produktionszustand. Ein Auftrag -> null bis viele zugeordnete Einheiten; eine Einheit hat höchstens einen regulären Hauptauftrag plus ggf. temporäre Unterbrechung. Kein Verlust von Ressourcen/Einheiten durch reine Umzuordnung. Eine Anlage -> ein diskreter Bauplatz, der Platz darf nicht gleichzeitig mehrfach belegt sein. Ein lokaler Bestand gehört genau zu seiner Quelle/Station/Fracht. Referenzen auf historische Regelwerks-/Typversionen müssen beim Löschen und Editieren geschützt bleiben.

## 4. Administration (Laptop/Desktop)

Nicht für Smartphone optimieren. Eigenständige browserbasierte, mehrspaltige Oberfläche mit hoher Informationsdichte. Ab Entwicklungsphase 0 mitentwickeln.

### Rule / Content Editor
- Content-Packs, Fraktionen, Typen und Gebäude erstellen, kopieren, ändern, löschen soweit referenzielle Integrität gegeben ist; Fähigkeiten kombinieren, Symbol wählen, vollständige Parameter editieren.
- Schadensmatrix (Angreifer vs. Ziel), Kosten/Produktion, Kapazitäten, Entsendungsregeln, Versorgung/Verbrauch, Bewegung/Kollision, Karten-/POI-Parameter soweit vorgesehen, Bauleistung, Recycling, Wirtschaft, Zeit und Siegbedingungen.
- Alle fachlichen Spielvariablen zugänglich, inklusive Startbedingungen. Keine feste Hardcode-Liste, die neue Typen ohne Programmänderung verhindert.
- Regelwerksversionen klonen, vergleichen, JSON-Import/-Export, Werte- und Referenzvalidierung, eindeutige Version/Status; Content-Pack/Regelwerk/Partie getrennt.
- Vorgaben und Testwerte explizit dokumentieren.

### Game Manager
- Partien erstellen, Startbedingungen wählen, starten, pausieren, beschleunigen, zurücksetzen, beenden.
- Snapshot speichern, wiederherstellen, aus identischer Ausgangslage mit gleichem Seed neu starten.
- Normaler Modus: Regelwerk fix; Entwicklung: Live-Änderungen und neutrale Beobachtung, kontrollierte Manipulation.
- Testpartei laden/zuweisen, reproduzierbare vorbereitete Produktions-/Entsendungsaufträge ausführen.

### Game Inspector
- Live-Karte, Spieler, HQ-Zustände, POIs, Hindernisse, Bauplätze, Einheiten und Fracht, Ressourcenquellen, Wracks, Auftragssystem/Queues, Bestände/Reservierungen.
- Einzelne Einheiten und Zustände inspektieren (Admin, nicht reguläres Mikromanagement).
- Entwicklermodus: Einheit erzeugen/entfernen, Position/Inhalte relevanter Objekte manipulieren, Bestände verändern, Parameter testen, Spielerrolle zum Test übernehmen. Kartenereignisse/temporäre Hindernisse als Debugmöglichkeiten, kein vollständiger Karteneditor im MVP.
- Zustandsmanipulationen validieren und protokollieren.

### Debug & Analytics
- Ereignis-/Kampfprotokoll, Ressourcenströme und Recycling, Durchsatz, Wege/Blockaden, Zustandswechsel, Auftragszuordnungen, Ergebnis und zeitlicher Verlauf.
- Spielstatistik für Spieler kompakt; Admin detailliert nach Typ, Teilnehmer und Zeit. Produzierte/verlorene Einheiten, Schaden, Kosten/Verbrauch, gesammelte/recycelte Rohstoffe, Hill-Kontrollzeit, Streitkräftestärke. Keine Flaggenstatistik.
- Snapshots, Seed, Regelwerksvergleich, automatisierte Testläufe. Replay-Viewer später.

## 5. Live-Änderung der Regeln während Entwicklung

Neue Parameter vor Übernahme gesammelt validieren, dann atomar auf definierter Tickgrenze anwenden, dokumentieren und bei Bedarf auf vorherige Regelwerksversion zurückschalten. Nicht jede Algorithmus-/Datenmodelländerung muss im laufenden Betrieb möglich sein.

| Änderung | Übernahme |
|---|---|
| Max HP, Munition, Treibstoff, andere kapazitätsbezogene Zustände | Proportional zum alten Maximum anpassen, relativen Füllstand beibehalten, zulässige Grenzen einhalten |
| Schadensmatrix und sonstige direkt wirksame Eigenschaften | Nächster Tick |
| Produktionskosten/-dauer | Für neu begonnene Produktion |
| Bereits begonnene Produktion | Ursprüngliche Kosten und Dauer beibehalten, sofern keine ausdrücklich mitgeloggte Debugmanipulation |
| Recycling | Tatsächlich bezahlte ursprüngliche Kosten als Basis, aktuelle vereinbarte Recyclingregel |
| Siegbedingungen | Explizite Bestätigung, neu auswerten |
| Referenzierte Typen löschen, Fähigkeiten/Schema strukturell ändern | Validieren, wenn nötig nur für neue Partien oder Migration/Neustart; nicht stillschweigend beschädigen |

Beispiel: 60 von 100 HP -> 120 von 200 HP. Die gleiche proportionale Regel gilt für Munition, Treibstoff und andere kapazitätsbezogene Werte. Nullkapazitäten, Rundung und deaktivierte Verbrauchsarten im Plan präzisieren.

Rollback eines Regelwerks macht Spielereignisse zwischen den Versionen nicht rückgängig; vollständiger Snapshot-Restore nötig. Regelwerkswechsel und Admininterventionen mit Zeitpunkt, alter/neuer Version und Auswirkung protokollieren. Admin kann unabhängig von Abstimmungsmechanik pausieren/fortsetzen, ausschließlich im Entwicklermodus.

## 6. Teststrategie und Akzeptanz

Engine ohne UI ausführen und reproduzierbare Szenarien mit Seed/Start-Snapshot automatisiert testen. Testgegner fährt definierte Produktions- und Auftragsfolgen, keine adaptive KI. Tests insbesondere:
- Zwei-/Drei-/Vier-Spieler-Karten, Gleichzeitigkeit und Timing; bei gleichem Seed und gleicher Befehlssequenz gleiche Ergebnisse.
- Typen/Matrix hinzufügen und ändern, laufende Parametermigration, Rollback vs. Restore, Kapazitätsproportionen.
- Aufträge einmalig/Rate/Sollstärken/Sollbestand, Konkurrenz, Prioritäten, Budget, Split/Umleiten/Rückruf und automatische Produktion. Rotation ohne Doppelzuweisung.
- Pools, Notfall-HQ-Verteidigung und HQ-Verlust/Rückeroberung mit Auftragsreset und erhaltener Rohstoffbasis.
- Kollision und blockierte Wege, Wegpunkte, direkte/indirekte Waffen, Bewegungsschuss und simultane Zerstörung.
- Ressourcenbilanz, endliche Quellen, Recycling/Fracht, Bauunterbrechung und gemeinsamer Bau, lokale Versorgungsbestände und Unterbrechung des Nachschubs.
- Hill-Kontrolle nur durch mobile Kampfeinheiten, Bau-/Punktefreigabe, gegnerische Anlagen, Sieg-/Zeitlimit/Unentschieden.
- Auth/Rollen, ungültige Befehle, Gast-Reconnect, Pause-/Speed-Votes, keine Leaks gegnerischer Planungen.
- Mobile Hochformat-UI auf realen Displaygrößen und Desktop-Admin, Touch-Ziel-/Einheitenauftrag, Kartenzoom, Ereignisnavigation.

Konkrete Tests/Komponenten/DB-Transaktionen und Entwicklungstools legt Codex nach Repository-Inspektion im Plan Mode fest.

