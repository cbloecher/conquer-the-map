# Conquer the Map – Implementierungsplan

Stand 27.12.2026 · Grundlage 7d695c0 · Plan vor Implementierung

Der geprüfte Branch main war synchron mit origin/main und sauber. Er enthält README und drei Konzeptdateien. Es gibt noch keinen ausführbaren Code. [Spieldesign](spieldesign.md), [Technik und Admin](technik-und-admin.md) und [Roadmap](roadmap.md) bleiben maßgeblich. Dieser Plan bestätigt deren MVP und Abnahmekriterien. Architektur, Werkzeuge, Abläufe bei offenen Grenzfällen und Zahlen sind Umsetzungsvorschläge.

**Ziel** ist eine serverseitig laufende Partie für zwei bis vier Menschen, jeder gegen jeden, mit autonomen Aufträgen, vollständigem Wirtschaftskreislauf, lokalem Nachschub, optionalem Hill-Sieg und direktem HQ-Angriff mit Rückeroberung. Ein geschlossenes Modern-Military-Paket enthält eine gemeinsame Fraktion und eigene einfache Symbole. Capture the Flag entfällt vollständig, auch für den Ausbau. Keine entsprechenden Datenfelder, Symbole, Aufträge oder Statistiken.

## 1. Lieferfolge und Abnahme

Jede Phase setzt die Abnahme der vorherigen voraus. Pro Phase werden Migrationen, Beispieldaten, ein versioniertes Szenario mit Seed und Befehlsfolge, automatisierte Prüfungen, beide Oberflächen und eine kurze Anleitung samt bekannten Grenzen zusammen geliefert. Jedes Szenario muss ohne Browser laufen und im Admin aus demselben Startzustand wiederholbar sein. Ein scheiternder Test liefert Seed, Tick, Versions-IDs und erste abweichende Zustandswerte.

### 0 · Sandbox

1. Repository-Struktur aus Abschnitt 2, Compose, Migrationen und Rollen aufsetzen. Typen, Karten und Regelversionen validieren. Eine symmetrische Zweierkarte mit HQs, Hill, Quellen und Hindernissen einlesen.
2. Zuerst einen festen Tick ohne Netzwerk ausführen. Dann Skriptpartei, Journal, Snapshot, Wiederherstellung und erst danach API und Kartenprojektion anschließen. Die Skriptpartei spielt ab Phase 1 Aufträge und ab Phase 2 Produktionsfolgen über denselben Befehlspfad wie Menschen ein.
3. Am Laptop Pack, Fraktion, Typ und Gebäude anlegen, kopieren, bearbeiten, bei fehlenden Referenzen löschen. Partie erstellen, starten, pausieren, einzeln takten, beschleunigen, zurücksetzen und beenden. Im Entwicklungsmodus Objekte erzeugen, ändern, inspizieren und entfernen. Auf dem Handy Karte verschieben, zoomen und Zustände lesen.

**Abnahme P0** · Zwei Läufe mit identischem Seed und Eingaben ergeben denselben Endzustand wie ein Lauf mit Prozessneustart zwischen zwei Snapshots. Ein neuer Typ erscheint ohne Codeänderung auf der Karte. Ungültige Referenzen und Gastzugriffe auf Adminfunktionen scheitern ohne Zustandsänderung. Der Server tickt bei geschlossenem Browser weiter. Noch kein Gefecht.

### 1 · Kampf und Aufträge aus Startbeständen

1. Freie 2D-Koordinaten, nach Typgröße erweiterte Hindernisse, A* auf internem Raster mit Wegglättung, getrennte Bewegungs- und Feuerlinien implementieren. Eigene mobile Einheiten ungehindert passieren, Gegner und Gelände hart sperren, auch bei schnellen Bewegungen. Aggressive Einheiten kämpfen sich frei, defensive halten die Route, missionsorientierte priorisieren das Ziel, ausweichende suchen Umwege.
2. Individuelle Poolobjekte einmalig als gemischtes Paket entsenden. Angriff, Halten, Patrouille, Eskorte und Rückruf mit Wegpunkten umsetzen. Keine dauerhafte Formation. Aufträge pausieren, ändern, direkt umleiten, teilen, zurückrufen und beenden. Globale Übersteuerung für HQ-Rückzug, Hill-Sammlung, Entsendestopp, HQ-Verteidigung und Fortsetzung getrennt speichern.
3. Grundzustände von HQ und Hill, Zielwahl, Matrix und Kampfprotokoll ergänzen. Admin zeigt Route, Blockadegrund und Schussentscheidung. Handy erlaubt Auftrag vom Ziel oder vom Pool aus und zeigt zugeordnete Kräfte.

**Abnahme P1** · Zwei Skriptparteien entsenden unterschiedliche Typen. Engstelle, Umweg, Stillstand und erneute Freigabe prüfen. Über einen Fluss kann direkt geschossen werden, hinter einem Felsen nur indirekt. Mindestreichweite, Bewegungsschuss, Feuertakt, Trefferwurf und Streuung wirken. Pro Angriff genau ein Ziel, standardmäßig höchster Matrixschaden, dann geringste Entfernung, dann stabile ID. Zwei tödliche Treffer im selben Tick zerstören beide Gegner. Split und Umleitung erhalten IDs, Zustand und Gesamtzahl ohne HQ-Umweg. Auftragspause stoppt nur Nachsendungen. Globale Befehle lassen sich aufheben.

### 2 · Produktion und Wirtschaft

1. Einen universellen Rohstoff mit Buchungsgründen einführen. Endliche Quellen, autonome Sammler im Auftragsgebiet, begrenzte Ladung, Ablieferung und erneute Fahrt umsetzen. Wracks für alle bis zur Erschöpfung zugänglich machen. Optionale Grundeinkommen separat buchen.
2. Manuelle und automatische Produktion gemeinsam nach Priorität und FIFO bedienen. Ein HQ-Platz als Standard, parallele Plätze und Poolgrenze konfigurierbar. Pro Stück erst beim Start abbuchen und Kosten sowie Dauer einfrieren. Nicht finanzierbare Posten mit Wartegrund überspringen. Reserve für Versorgung und Notfälle schützen.
3. Einmalbedarf, Rate mit Restanteil je Simulationszeit, Auftragssoll und Präsenzsoll getrennt berechnen. Zugeordnete Kräfte und bereits geplante Ersatzproduktion vor neuer Anforderung abgleichen. Budget auch bei Rotation durchsetzen. Admin zeigt Buchungen und Warteschlangen, Handy zeigt Pool, Produktion, Priorität, Automatik und Fehlmengen.

**Abnahme P2** · Ein teurer wartender Auftrag blockiert einen bezahlbaren nicht. Wiederholte Bedarfsermittlung erzeugt keine doppelten Bestellungen. Manuelle Produktion bleibt unabhängig möglich. Teste alle vier Modi bei konkurrierenden Aufträgen und optionaler Grenze. Zwei Sammler können die letzte Quelle zusammen höchstens einmal leeren. Ein zerstörter Transporter hinterlässt Recycling aus realem Kaufpreis plus vollständige Restfracht. Bilanz nach jedem Tick prüfen.

### 3 · Versorgung, Rotation und HQ

1. HP, Munition und Treibstoff individuell fortschreiben. Treibstoffverbrauch standardmäßig aus, bei aktiviertem Verbrauch verhindert ein leerer Tank Bewegung. Rückzugsschwellen und Profile für Weiterkämpfen, Versorgung mit Rückkehr, Rotation und Hilfe vor Ort einführen. HQ und mobile Versorger verbrauchen Zeit und eigene Mittel. Lokalen Sollbestand zunächst mit Testlager prüfen.
2. Notfallverteidigung mobilisiert auch beschädigte oder unterversorgte Poolkämpfer. Ausfall bei null HP lässt das HQ stehen, vernichtet den Restpool, sperrt Zentralbestand und stoppt HQ-Dienste. Produktionsplanung, Aufträge und Übersteuerungen löschen. Verbliebene mobile Einheiten kehren zur Befreiung zurück.
3. Admin visualisiert Zustandswechsel, Schwellen, Lieferzusagen und Fracht. Handy trennt unterwegs, präsent, in Versorgung und Rückmarsch. HQ-Ausfall und notwendige Neuplanung nach Befreiung deutlich anzeigen.

**Abnahme P3** · Auftragssoll zählt Versorgungsfälle mit, Präsenzsoll ersetzt sie budgetgerecht. Rückzug ohne Verfolgung erlaubt typgerechtes Verteidigungsfeuer. Nach Versorgung läuft der Hauptauftrag weiter. Rückruf heilt niemals kostenlos. Bei HQ-Ausfall gibt es kein HQ-Wrack und keine alte Reserve. Nur eigene mobile Kämpfer befreien das HQ. Danach stimmen Reaktivierungs-HP und erhaltener Bestand, Befreier sind im Pool, keine alten Aufträge starten. Bei ausgeschaltetem HQ und einzigem überlebenden Sammler greift die Standardniederlage erst nach dessen Verlust.

### 4 · Hill, Anlagen und Spielende

1. Generisches Kontrollgebiet mit genau einem zentralen Hill ausstatten. Ohne mobile Kämpfer unbesetzt, bei einer Partei Eroberungszeit messen, bei mehreren umkämpft. Optionale Punkte und Einkommen an Kontrolle koppeln. Direkte HQ-Wege offen halten.
2. Diskrete Slots atomar belegen. Bei Baubeginn vor Ort einmal bezahlen. Werkerleistung bis zum konfigurierten Maximum addieren. Geschützturm und Versorgungsstation samt angreifbarer Baustelle umsetzen. Station aus dem lokalen Lager bedienen. Lieferbedarf um Bestand und noch gültige Zusagen reduzieren.
3. Standardniederlage und alternative Kriterien für sofortigen HQ-Ausfall, Besetzungsdauer und Rückeroberungsfrist implementieren. Punktegrenze und Zeitwertung zuschaltbar machen. Admin zeigt Kontrolltimer, Bauleistung, Lieferkette und Sieggrund. Handy bietet Slot-Aktionen, Nachschubsoll und Fortschritt.

**Abnahme P4** · Unterstützer und Türme zählen nicht zur Kontrolle. Bei Streit stoppen Punkte, Neubau und Baufortschritt. Nach Werkerwechsel bleibt Fortschritt erhalten. Feindliche Kontrolle ändert weder Anlageneigentum noch Betriebsfähigkeit. Zerstörung gibt den Slot frei und erzeugt ein Wrack aus bezahlter Basis plus Restbestand. Abgefangener Nachschub erreicht die Station nie, Ersatz wird angefordert. Siege über Hill und HQ, jede HQ-Variante, Gleichstand und Zeitlimit einzeln und kombiniert testen.

### 5 · Menschliche Mehrspielerpartien

1. Feste Karten für zwei gegenüberliegende, drei Y-förmige und vier paarweise gegenüberliegende Starts prüfen. Je Start Weglängen zu Mitte, nahen und zentralen Quellen vergleichen und alternative Angriffswege nachweisen.
2. Private Lobby mit Code oder Link, Teilnehmerzahl, Karte, Pack, Regeln, Tempo, Namen, Farbe, Fraktion und Bereitschaft anbinden. Gemeinsamer Start erst bei vollständiger Bereitschaft. Gäste wiedererkennen und optional mit Konto verknüpfen.
3. Einstimmige Pause, Fortsetzung, Tempowechsel und Remis, individuelle Aufgabe, Ausscheiden und Beobachtung ergänzen. Admin prüft Teilnehmer und Zeitverlauf. Handy zeigt Abstimmungen, private Planung, Ereignisse und Rückkehrübersicht.

**Abnahme P5** · Je 2, 3 und 4 unabhängige Browser spielen mit unterschiedlichen Zeitfaktoren. Browser schließen, serverseitig weiterlaufen lassen, wieder öffnen und denselben Platz samt verpassten Ereignissen erhalten. Fehlende Stimme verhindert Annahme. Während Pause fremde Pläne auch über REST, WebSocket, Ereignisse und Reconnect nicht erkennbar. Beim Fortsetzen werden alle gültigen Änderungen am selben Tick wirksam. Ausgeschiedene dürfen nur beobachten. Zeitlimit, Aufgabe und gemeinsames Remis liefern nachvollziehbare Ergebnisse.

### 6 · Regelwechsel und Balancing

1. Versionsvergleich, JSON-Rundlauf, Migrationsvorschau, bestätigte Übernahme und Rückkehr zur vorherigen Version vervollständigen. Vergleichsläufe mit identischen Eingaben und vertauschten Startplätzen ausführen.
2. Admin wertet Produktion, Verluste, Schaden, Kosten, Verbrauch, Sammlung, Recycling, Kontrollzeit, Stärke, Durchsatz und Blockaden nach Typ, Partei und Zeit aus. Handy zeigt eine kompakte Ergebnisübersicht.

**Abnahme P6** · Import mit fehlender Matrixreferenz scheitert vollständig. Gültige Änderungen erfüllen Abschnitt 4. Regelrollback behält zwischenzeitliche Verluste, Snapshot-Restore stellt den alten Zustand wieder her. Statistik stimmt mit Journal und Buchungen überein. Alle Szenarien P0–P5 laufen erneut. Erst danach Balance anhand der Vergleichsläufe festlegen.

## 2. Komponenten und Ausführungsmodell

Vorgeschlagene Versionslinien für den ersten Kompatibilitätstest, noch nicht installiert oder verifiziert. In P0 konkrete Patchstände nach gemeinsamem Build in uv.lock und package-lock.json fixieren und Container-Images per Digest festhalten.

| Pfad | Verantwortung und Zielversionen |
|---|---|
| backend/engine | Python 3.13, reine Zustandsübergänge ohne HTTP, SQL oder Systemuhr. Module clock, geometry, routing, collision, orders, combat, economy, production, supply, construction, control, victory |
| backend/app | FastAPI 0.116, Pydantic 2.11, Uvicorn 0.35, WebSockets 15. Authentisierung, Projektion, Lobby, Scheduler, Szenario-CLI |
| backend/storage | PostgreSQL 17, SQLAlchemy 2.0, Psycopg 3.2, Alembic 1.16 |
| web/src/player und web/src/admin | Zwei Einstiegspunkte mit Vue 3.5 und TypeScript 5.8, PixiJS 8 für die Karte, Vuetify 3.8 im Admin. Gemeinsame DTOs, Kartenrenderer und Socket-Client |
| web und tests | Node 22.14, npm 10, Vite 6.3, Vue-Plugin 5.2, pytest 8.4, HTTPX 0.28, Playwright Test 1.53 |
| compose.yaml und scenarios/ | Docker Compose 2.32, Dienste db, api und web, deklarative Szenarien und erwartete Ergebnisse |

Ein API-Prozess mit einem Worker verwaltet pro Partie genau eine serielle Eingabewarteschlange und einen isolierten Zustand. Eine PostgreSQL-Sitzungssperre pro laufender Partie verhindert Doppelbetrieb. Bei Sperrverlust Verarbeitung stoppen. CPU-Zeit, Tickrückstand, Speicher, Journalgröße und Nachrichtenvolumen messen. Zunächst keine zusätzlichen Broker oder verteilten Dienste.

**Zeitmodell.** Monotone Echtzeit mal Geschwindigkeitsfaktor füllt ein Zeitkonto. Nur ganze feste Simulationsschritte verbrauchen, Rest behalten. Bei Rückstand in begrenzten Blöcken nachholen, keine Schritte überspringen. Pausen frieren das Konto ein. Abstimmungen nutzen reale Fristen. Clientbilder separat takten und zwischen Serverpositionen interpolieren. Vorschlag für Serverausfallzeiten ist ein Stillstand bis zur Wiederherstellung, während gewöhnlicher Spielerabwesenheit läuft die Partie weiter.

**Vorgeschlagene Tickreihenfolge**

1. Vollständigen Eingabesatz schließen, bestätigte Regelwechsel anwenden, Befehle gegen denselben Ausgangszustand prüfen. Konflikte um exklusive Ressourcen gesammelt entscheiden.
2. Aufträge, Notfälle, Bedarf und Entsendungen bestimmen. Wege planen, Bewegungsabsichten sammeln und Kollisionen gemeinsam auflösen.
3. Aus dem gemeinsamen Zustand nach Bewegung Angriffe sammeln, Munition verbuchen, Schaden summieren, dann Zerstörungen, HQ-Ausfälle und Wracks gemeinsam auflösen.
4. Überlebende für Kontrolle auswerten. Sammlung, Transport, Versorgung, Bau und Produktion nach Priorität buchen. Neue Produktion frühestens im Folgetick entsenden.
5. Punkte und alle Siegkandidaten gemeinsam bestimmen, Ereignisse und Prüfsumme bilden, persistieren, dann freigegebene Projektionen senden.

Ganzzahlige Untereinheiten für Zeit, Position und Bestände, Restakkumulatoren für Raten. Stabile Sortierung nach Objekt-ID, versionierter Zufallsgenerator mit gespeichertem Zustand, keine Reihenfolge aus Datenbankabfragen oder Systemzeit ableiten. IDs im Simulationskern aus gespeichertem Zähler vergeben.

## 3. Datenmodell, Transaktionen und Recovery

| Speicherung | Schlüssel und Beziehungen |
|---|---|
| content_pack_version, map_version, ruleset_version | UUID, logische Stamm-ID, Revision, Schemaversion, Status, validiertes JSONB, Prüfsumme. Pack mit Fraktionen, Typen, Fähigkeiten und Symbolen. Karte mit Geometrie, Starts, POI, Kontrollflächen, Slots und Quellen. Regelversion referenziert genau eine Packversion und enthält Matrix, Profile und Parameter |
| identity, session, admin_role | Gast oder Konto, widerrufbare Sitzung mit Ablauf und Token-Hash, separat vergebene Adminrechte |
| game, participant, team | Partie mit Versionsreferenzen, Startparametern, Seed, Status, Entwicklungskennzeichen und aktuellem Lauf. Eindeutige Plätze und Identitäten je Partie, optionale Team-ID, Farbe, Bereitschaft, Ausscheiden und zuletzt gelesenes Ereignis |
| run, command, event, snapshot | Lauf mit Vorgängersnapshot, Engine-Version und letztem bestätigten Tick. Fortlaufende Sequenz je Lauf, Eingabetick, Akteur, Befehls-ID, Ergebnis. Ereignisse mit Sichtbereich. Snapshots mit Tick, Journalposition, Regelversion, Zustand und Prüfsumme |
| vote, vote_response, pending_command | Echtzeitfrist, Stimmberechtigte, eine Stimme je Teilnehmer und Abstimmung. Private Pläne nach Lauf, Eigentümer und Sequenz isoliert |
| admin_audit, statistics | Akteur, Eingriff, Tick, alte und neue Version, Auswirkungen. Aus Ereignissen neu aufbaubare Zähler pro Lauf, Zeitabschnitt, Typ und Partei |

**Im Snapshot** hat jeder Teilnehmer genau ein HQ, Zentralbestand, Produktionsplätze, Pool und Aufträge. Eine Einheit hat stabile ID, Typ, Besitzer, tatsächliche Kosten, HP, Munition, Treibstoff, Fracht, Tätigkeit, entweder Position oder Poolplatz sowie höchstens einen Hauptauftrag plus Unterbrechung. Zuordnungslisten daraus ableiten. Auftrag speichert Ziel, Route, Paket, Modus, Rate, Soll, Budget, Priorität, Profile und Status. Produktionsposten speichern Ursache, FIFO-Nummer, Start, Kostenbasis und Restzeit. Ein Slot enthält höchstens eine Baustelle oder Anlage mit Eigentümer, HP, Investition und Fortschritt. Quellen, Wracks, Transporter und Stationen führen getrennte Bestände. Timer, Lieferzusagen, Restbeträge, ID-Zähler und RNG gehören zur Wiederherstellung.

**Transaktionsgrenzen**

- Veröffentlichen validiert alle Referenzen, Fähigkeiten, Matrixpaare, Grenzen, Kartenplätze und Packzugehörigkeit gemeinsam. Veröffentlichte Versionen unveränderlich halten, Änderungen klonen, referenzierte Versionen gegen Löschung schützen. Lobbybeitritt und Start sperren die Partiezeile und prüfen freie Plätze bzw. Bereitschaft erneut.
- Eingänge dauerhaft und eindeutig nach Lauf, Akteur und Befehls-ID speichern. Identische Wiederholung liefert bisherigen Status, abweichender Inhalt unter derselben ID wird abgewiesen. Tickabschluss schreibt Ergebnisse, Ereignisse, Versionswechsel, Audit und Fortschritt in einer Transaktion. Erst nach Commit veröffentlichen. Bei Fehler Arbeitszustand verwerfen und ab letztem Commit fortfahren. Keine SQL-Zugriffe pro Schuss oder Bewegung.
- Vorschlag für P0 ist ein Snapshot alle 300 aktiven Ticks sowie an Pause, Versionswechsel und Spielende. Bei 10 Hz begrenzt das die reguläre Nachberechnung auf etwa 30 Simulationssekunden. Bei langsamen Partien zusätzlich nach 60 realen Sekunden mit Änderungen sichern. Intervall nach gemessener Wiederanlaufzeit anpassen.
- Beim Start letzten gültigen Snapshot laden, danach protokollierte Eingaben einschließlich Adminaktionen mit ursprünglicher Engine und Regelhistorie bis zum bestätigten Tick abspielen. Keine externen Effekte doppelt senden. Bei Prüfsummenabweichung Lauf sperren und Diagnose ausgeben. Noch offene Eingaben genau einmal einplanen. Bewusster Restore erzeugt einen neuen Lauf mit eigener Sequenz und unveränderter Historie des alten Laufs.

## 4. Schnittstellen und Rechte

Vorschlag für REST unter /api/v1. Pydantic-Schemas liefern OpenAPI und versionierte Nachrichtentypen. Fehler enthalten maschinenlesbaren Grund, Feldpfad und bei Konflikten aktuelle Revision.

| Zugriff | Vertrag |
|---|---|
| POST /sessions/guest, GET /me, POST /me/link | Gast anlegen oder wiedererkennen, Mitgliedschaften laden, nach Kontonachweis Identität verknüpfen |
| POST /games, POST /games/{id}/join, PATCH /games/{id}/seat | Konfiguration wählen, Platz belegen, Name, Farbe und Bereitschaft setzen |
| GET /games/{id}/state und /games/{id}/events?after=… | Autorisierte Vollprojektion und sichtbare Ereignisse seit persönlichem Cursor |
| WS /games/{id}/live | Anmeldung über Sitzung, resume mit Lauf und letzter sichtbarer Sequenz, snapshot oder delta, command, ack, rejected, event und vote |
| /admin/packs, /admin/maps, /admin/rulesets | GET und POST für Listen und Entwürfe, PATCH mit Revision, DELETE nur unreferenziert. Aktionen validate, clone, diff, import, export, publish |
| /admin/games/{id} | GET inspector und statistics, POST für lifecycle, snapshot, restore, intervention und rules/preview sowie rules/apply |

Ein Befehl trägt schemaVersion, runId, commandId, clientSeq, kind und payload. Beispiel für den Inhalt eines Auftrags aus P1:

```json
{"schemaVersion":1,"runId":"run-1","commandId":"c-17","clientSeq":17,
 "kind":"order.create","payload":{"mission":"hold","target":{"poiId":"hill"},
 "package":[{"typeId":"infantry","count":2}],"mode":"once","priority":"normal"}}
```

Der Server leitet den Akteur aus der Sitzung ab, prüft Mitgliedschaft, Status, Eigentum, Fähigkeiten, Ziel, Budget und Verfügbarkeit. ack unterscheidet Empfang, private Vormerkung und tatsächliche Anwendung mit Tick. Weitere Befehlsgruppen umfassen Auftragsänderung, Produktion, globale Befehle, Abstimmung und Aufgabe. Bei Sequenzlücken neue Vollprojektion anfordern. Langsame Clients erhalten ein aktuelles Zustandsbild statt unbegrenzt aufgestauter Deltas.

**Zugriff.** Persistente zufällige Gastkennung per HttpOnly-Cookie, Secure unter HTTPS, SameSite, Origin-Prüfung für WebSockets und CSRF-Schutz für Änderungen. Link enthält nur Lobbykennung, keine Sitzungsgeheimnisse. Gastwiederaufnahme auf demselben Browserprofil testen. Admin separat authentisieren. Leser inspizieren, Redakteure pflegen Entwürfe, Entwickler dürfen nur in markierten Entwicklungspartien eingreifen, Rollen übernehmen und Abstimmungen übersteuern. Alle Eingriffe validieren und protokollieren.

**Pause.** Private Befehle nur dem Eigentümer bestätigen, keine öffentlichen Zähler, Reservierungen, Ereignisse oder Sequenzlücken erzeugen. Fortsetzung sperrt den Pausensatz, prüft gültige Pläne gegen denselben Zustand und übergibt sie als gemeinsamen Stapel an den ersten aktiven Tick. Eigene Reihenfolge bleibt erhalten. Ungültige Angaben privat zurückmelden. Pause und noch offene Pläne über Neustart erhalten.

**Live-Regeln.** Vorschau gegen aktive Revision prüfen, dann vollständige Version atomar an einer Tickgrenze wechseln. Matrix ab diesem Tick, neue Produktionswerte nur für neue Starts, Recycling nach aktueller Quote auf tatsächlich bezahlte Kosten. Siegänderung gesondert bestätigen und neu auswerten. Strukturell inkompatible Änderungen nur per Migration oder neuer Partie.

Vorschlag für Kapazitäten: alten Füllstand mit neuem Maximum multiplizieren, durch altes Maximum teilen, kaufmännisch auf kleinste Untereinheit runden und begrenzen. 60/100 HP werden 120/200. Lebende Objekte behalten mindestens einen HP-Unterpunkt, ausgeschaltete HQs bleiben bei null. Bei altem Maximum null leer beginnen, neues Maximum null deaktiviert den Speicher. Deaktivierter Treibstoffverbrauch lässt Füllstand bestehen und ignoriert Schwellen. Proportionale Änderungen realer Fracht als Debugkorrektur bilanzieren. Unvereinbare Lieferzusagen neu berechnen. Regelrollback ist ein weiterer Wechsel, nur Restore setzt die Partie zurück.

## 5. Bedienabläufe

**Handy im Hochformat.** Oben stehen Rohstoffbestand, HQ-Warnung, Spieltempo und Abstimmung. Die Karte bleibt beim Öffnen eines unteren Bedienfelds sichtbar. Symbole in Spielerfarbe mit unterscheidbaren Formen, Statusbalken bei Auswahl und größere Touchflächen als die eigentlichen Symbole verwenden. Tippen inspiziert, Ziehen verschiebt, Zwei-Finger-Geste zoomt. Einheiteninspektion gibt keine direkte Einzelsteuerung frei.

- Ziel antippen → verfügbare Mission → Paket → Modus und Soll → geprüfte Zusammenfassung → senden. In Gegenrichtung Pool oder Produktion → Typen und Mengen → gültige Ziele auf Karte → Mission → dieselbe Zusammenfassung. Wegpunkte, Budget, Verhalten und Versorgung unter weiteren Optionen.
- Auftragskarte zeigt Ist/Soll, unterwegs, Versorgung, Budget, Pause und konkreten Wartegrund. Aktionen für Ändern, Teilen, Umleiten, Pausieren, Rückruf und Ende. Globale Befehle über eigene Leiste mit sichtbarer Übersteuerung und Fortsetzen.
- Ereignisse nach Dringlichkeit anzeigen. Antippen zentriert die Karte. Nach Rückkehr HQ-Wechsel, Hill, Blockaden, erschöpfte Quellen und Verluste seit letztem Besuch zusammenfassen. Offlinezustand und private Pausenplanung klar kennzeichnen.

**Laptop.** Links zwischen Regelwerk, Partien und Analyse wechseln, mittig Matrix, Karte oder Verlauf, rechts Eigenschaften und Validierungsfehler. Editor aus Parameterschema mit Einheiten, Wertebereichen und Referenzauswahl aufbauen. Sämtliche Spielvariablen einschließlich Startbedingungen zugänglich machen. Inspector verknüpft Objekt, Auftrag, Queue, Bestand und Ereignisse. Entwicklungsmodus dauerhaft farblich markieren. Eingriffe einschließlich temporärer Hindernisse vor Übernahme mit Auswirkungen anzeigen. Kein vollständiger Karteneditor.

## 6. Offene Entscheidungen und Testvorschläge

Die folgenden Annahmen dienen ausschließlich reproduzierbaren Testfällen. Vor der jeweiligen Phase fachlich prüfen und im Szenario explizit setzen.

| Bis | Offene Frage | Vorschlag für den ersten Test |
|---|---|---|
| P0 | Zeit und Kartenmaß | Seed 42, 100 ms je Tick, 5 Clientupdates/s, Faktoren 0,1 / 1 / 4. Bei 1 Wegeinheit/s freie Strecke HQ–Hill 30, HQ–HQ auf Zweierkarte 60 |
| P1 | Auswahl und Blockade | Split je Typ nach aufsteigender ID. Nach 1 Simulationssekunde ohne Fortschritt neu planen, bei fehlendem Weg warten. Bei gleichzeitiger Engstelle wechselnder Vorrang nach Tick und ID |
| P1 | Globale Befehle | Hill und Verteidigung mobilisieren Kämpfer, Helfer behalten ihre Arbeit. HQ-Rückzug betrifft alle, Entsendestopp alle neuen Abgänge. HQ-Notfall hat Vorrang |
| P2 | Gleichrang und Bedarf | Gleichrangige Aufträge nach Erstellsequenz, dann ID. Fehlende Pakete vollständig abwarten. Bei aktivierter Automatik nur ungedeckte Stückzahl nachfordern. Testkämpfer kostet 10, dauert 5 s, Recycling 50 %, Startbestand 100, Reserve 20 |
| P3 | Einsatzbereitschaft und Rotation | Für regulären Start volle HP und aktivierte Verbrauchsvorräte. Rückkehr bei höchstens 30 % HP oder 15 % Munition. Präsenz 5 bei Budget 8. Reparatur 5 HP/s für 1 Rohstoff/s, Munition 2/s für 1 Rohstoff/s |
| P3 | HQ-Ausfall | Bei Gegner im HQ-Gebiet Notfall auslösen. Begonnene Produktion ohne Erstattung als Verlust buchen, Baustellen bleiben bezahlt und ruhen ohne Werker. Reaktivierung mit 40 % HP. Nur Helfer übrig bedeutet weiter im Spiel, ohne eigene Befreiungsmöglichkeit. Alternative Frist separat testen |
| P4 | Kontrolle, Bau und Lager | Mittelpunkt auf Rand zählt mit. 5 s ununterbrochene Alleinpräsenz, bei Streit Timer zurücksetzen. Zwei Werker maximal, je 1 Arbeit/s bei 10 Arbeit. Baustellenwrack nach gezahlten Kosten. Lager 50, Fracht 10, Liefersoll 30 |
| P4 | Siegpräzedenz | Pro Partie ein HQ-Kriterium wählen. Bestätigtes Remis vor Tickbeginn, dann gleichzeitige Eliminierungen inklusive Aufgabe, null verbleibende Spieler ergeben Remis, ein verbleibender gewinnt. Sonst Hill-Grenze, danach Zeitlimit. Bei mehreren Punktesiegern höchsten Stand werten, bei Gleichheit Remis. Zeitwertung zunächst nur nach Hill-Kontrollzeit, Gleichstand ergibt Remis |
| P5 | Sicht und Abstimmungen | Volle Karte mit gegnerischen Beständen, Wirtschaft und Produktion. Aufträge, Raten und Absichten privat halten. Frist 60 reale Sekunden, fehlende Stimme verhindert Zustimmung. Bei geänderter Stimmberechtigung Abstimmung neu starten |

## 7. Einrichtung und Testbetrieb ab P0

Die Befehle definieren die zu liefernde Bedienung. Im aktuellen Dokumentationsstand sind sie noch nicht ausführbar. P0 legt zuerst pyproject.toml, package.json, Dockerfiles, Compose, .env.example, Migration und Szenario an. Lokale Entwicklungszugänge über die Initialisierung erzeugen, .env von Git ausschließen. Web leitet API und WebSockets an api weiter. Nur lokale Ports veröffentlichen.

Einmalig bei Erstellung der Lockfiles mit uv 0.8 und npm 10 im Projektstamm:

```bash
uv lock --project backend
npm --prefix web install --package-lock-only
```

Frischer Checkout nach P0 mit Docker und Compose:

```bash
cp -n .env.example .env
docker compose config --quiet
docker compose build
docker compose up -d --wait db
docker compose run --rm api alembic upgrade head
docker compose run --rm api python -m app.cli init-dev --scenario p0
docker compose up -d --wait
curl --fail http://localhost:8000/health
```

Build verwendet uv sync --frozen und npm ci. init-dev legt fehlende Testdaten idempotent an und fragt das lokale Adminpasswort verdeckt ab. Spieler unter http://localhost:5173/ und Admin unter http://localhost:5173/admin/ öffnen. Regulärer Neustart mit docker compose up -d --wait, Beenden mit docker compose down ohne Löschen der Datenbank.

Prüfungen im Projektstamm mit laufenden Diensten und Node auf dem Testrechner:

```bash
docker compose run --rm api python -m app.cli simulate --scenario p0 --seed 42 --ticks 600
docker compose run --rm api pytest -q tests/engine
docker compose run --rm api pytest -q tests/integration
npm --prefix web ci
npm --prefix web run build
(cd web && npx playwright install chromium webkit)
npm --prefix web run test:e2e
git diff --check
```

- **Engine** prüft Szenarioergebnisse und Invarianten nach jedem Tick. Keine doppelte Zuordnung, negative Bestände oder mehrfach belegte Slots. Geldfluss über Anfangsbestand einschließlich Quellen, Einkommen, Recyclinggutschriften und Debugdifferenzen abzüglich Ausgaben und Verlusten mit Summe aus Quellen, Lagern, Fracht und Wracks abgleichen. Transfers müssen sich aufheben.
- **Integration** verwendet eine isolierte Testdatenbank. Migration von leerem Schema, konkurrierende Beitritte, doppelte Eingaben, Absturz vor und nach Commit, Rollenwechsel, private Projektionen und Versionswechsel testen. Gleiche Eingabeticks bei verschiedenen Geschwindigkeiten müssen denselben fachlichen Zustand ergeben.
- **Playwright** prüft Chromium und WebKit mit Touch bei 360 × 800 und 390 × 844 sowie Admin bei 1366 × 768. Separate Browserkontexte pro Spieler. Netzwerkantworten und Socket-Nachrichten während Pause vergleichen. Vor MVP-Abnahme zusätzlich auf realem Android- und iOS-Gerät Gesten, Hintergrundwechsel und Wiederverbindung prüfen.
- **Dauerlauf** mit vier Parteien und zunächst 5–20 aktiven Einheiten je Partei als Messbereich. Ticklaufzeiten, Rückstand, Speicherwachstum und Recovery-Dauer dokumentieren. Keine feste Einheitenobergrenze daraus ableiten.

## 8. Erster Umsetzungsschritt und Grenze

Mit P0.1 beginnen. Der erste prüfbare Durchstich lädt eine validierte Karte und zwei Parteien, läuft 600 Ticks ohne Browser und liefert nach Restore bei Tick 300 denselben Endzustand. Danach denselben Lauf im Inspector und auf dem Handy öffnen. P1 beginnt erst nach vollständiger P0-Abnahme.

Teamregeln, weitere Packs, freie Kartenbearbeitung, Nebel des Krieges, WEGO, Zeitfenster, öffentliche Spielersuche, strategische KI, Push, PWA und Replay-Viewer bleiben gemäß Roadmap außerhalb des MVP.
