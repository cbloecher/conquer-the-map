# Conquer the Map – Spielspezifikation

Stand: 27.12.2026. Konsolidiert aus dem gemeinsamen Designprozess. Dies ist die fachliche Zielvorgabe für die Entwicklung, keine Beschreibung einer bereits implementierten Software. Explizit als Ausbau gekennzeichnete Funktionen sind nicht Teil des MVP. Parameterbeispiele sind Testwerte, keine ausbalancierten Standardregeln.

## 1. Spielidee

Conquer the Map (CTM) ist ein eigenständiges, browserbasiertes kompetitives Strategiespiel für 2–4 Spieler. Es verbindet autonome Einheitenströme, Gebietskontrolle, Tower-Defense-artige Verteidigung, Produktion und Logistik. Der Spieler ist Kommandeur von Aufträgen und Ressourcen, nicht Mikromanager jedes einzelnen Soldaten. Keine direkte Steuerung einzelner Einheiten per Klickfolge, kein klassischer RTS-Steuerungszwang. Der Reiz entsteht aus Zusammensetzung und Taktung von Entsendungen, Prioritäten, Routen, Rückzug, Rotation, Versorgung und strategischen Zwischenzielen.

- Smartphone-Browser im Hochformat als primäres Zielsystem, Touch-Bedienung.
- Verwaltung unabhängig davon am Laptop/Desktop im Browser.
- Kurze gemeinsame Spielsitzungen sowie lange asynchrone Partien mit vorübergehender Abwesenheit sind möglich.
- Aktive Partien laufen bei geschlossenem Spielerbrowser serverseitig weiter, sofern nicht pausiert, beendet oder später ein Spielzeitfenster inaktiv ist.
- MVP: Jeder gegen jeden. Datenmodell berücksichtigt Teamzugehörigkeit; 2 gegen 2, Kooperation zwischen Verbündeten und weitere Teamregeln später.
- Überschaubare Gefechte: zunächst etwa 5–20 gut erkennbare aktive Einheiten je Spieler als Balancing-Ziel, kein starres Limit. Optionale Kapazitätsgrenze.
- Keine Übernahme fremder Spielgrafiken, Karten oder sonstiger konkreter Assets.

## 2. Ziele und Siegbedingungen

### King of the Hill
Ein zentraler Hill ist eine strategisch wichtige Position zwischen den Hauptquartieren. Er ist Zwischenziel auf dem Weg zum Kill-the-King-Sieg, kein obligatorischer Durchgangspunkt. Direkte Angriffe gegen das HQ bleiben möglich. Der Hill ermöglicht Befestigung, vorgeschobene Versorgung und optional einen Punktesieg; zusätzliches Rohstoffeinkommen am Hill ist optional.

Gebietskontrolle basiert ausschließlich auf anwesenden mobilen Kampfeinheiten. Sammler, Werker, Versorger ohne Kampffunktion und stationäre Geschütztürme tragen nicht zur Kontrolle bei.
- Keine berechtigte Einheit: unbesetzt.
- Nur eine Partei im Gebiet: konfigurierbare Eroberungszeit, dann Kontrolle.
- Mehrere gegnerische Parteien: umkämpft; keine Siegpunkte, kein Neubau, begonnener Bau unterbrochen.
- Kontrollierte Position kann Befestigung und Versorgung ermöglichen. Die Kontrolle ändert nicht automatisch das Eigentum bestehender Anlagen.
- Optionaler Sieg über konfigurierbare Punkte durch unangefochtene Kontrolle über Simulationszeit.

### Kill the King (HQ)

Jeder Spieler besitzt genau ein festes HQ. Anders als gewöhnliche Gebäude wird dieses bei null HP ausgeschaltet, nicht physisch entfernt. Es kann durch eigene mobile Kampfeinheiten analog zur Gebietskontrolle zurückerobert werden. Kein Werker und kein vollständiger Neubau erforderlich.

Zustandswechsel:
1. HQ aktiv: Produktion, Pool, zentrale Ressourcen, Versorgung, Entsendung verfügbar.
2. HQ bedroht. Kampffähige Pool-Einheiten feuern automatisch von der HQ-Position, solange das HQ aktiv ist. Reichweite, Schusslinie und Nachladezeit gelten pro Einheit. Die Einheiten bleiben im Pool. Bei HQ-Ausfall gilt der alte Pool als verloren (die Verteidiger wurden aufgerieben); keine versteckte Reserve überlebt im HQ.
3. HQ ausgeschaltet: zentraler Rohstoffbestand bleibt erhalten und ist gesperrt; Produktion, Reparatur, Versorgung und normale Entsendung stoppen. Bisherige Aufträge einschließlich Produktions-/Entsendungsplanung werden aufgehoben. Verbliebene mobile Einheiten erhalten den Rückeroberungsauftrag Return to Base; unterstützende Einheiten tragen nicht zur formalen Gebietskontrolle bei.
4. Rückerobert: HQ wird mit konfigurierbarem HP-Zustand reaktiviert, der erhaltene zentrale Rohstoffbestand wieder verfügbar. Überlebende Befreier gehen in den Pool; ursprüngliche Aufträge NICHT automatisch fortsetzen. Spieler müssen Produktion und Entsendung neu beauftragen.
5. Standardniederlage: HQ ausgeschaltet UND keine eigenen mobilen Einheiten mehr vorhanden, nicht allein keine Kampfeinheiten. Ausgeschiedene Spieler können beobachten, nicht mehr handeln oder abstimmen. Letzter verbleibender Spieler gewinnt, soweit keine andere aktive Siegbedingung zuerst greift.

Alternative Siegbedingungen konfigurierbar für Balancing: HQ-Ausfall allein, dauerhafte gegnerische Besetzung, maximale Rückeroberungszeit. Die Kombination/Präzedenz der Siegbedingungen muss explizit festgelegt werden; Gleichstände und Fälle, in denen nur Nicht-Kampfeinheiten überleben, sind als Test-/Balancingfälle zu behandeln.

Im Trainings- und LAN-Gefecht mit sofortigem HQ-Ausfall scheidet auch eine Partei aus, die keine Einheiten im Feld oder Pool mehr hat und keine Produktion mehr finanzieren kann. Eine bereits bezahlte laufende Produktion hält sie im Spiel. Scheiden alle im selben Tick aus, endet das Gefecht unentschieden.

Optionales Zeitlimit, Punktelimit, vorzeitige Aufgabe und gemeinschaftlich beschlossenes Unentschieden. Bei Zeitlimit ist eine nachvollziehbare konfigurierbare Wertung festzulegen, etwa Hill-Kontrollzeit, Einheiten-/Gebäudewert, Rohstoffbestand. Keine fest ausbalancierte Gewichtung vereinbart. Sudden Death später.

**Capture the Flag entfällt vollständig aus der aktuellen MVP- und Ausbauplanung.** Frühere Überlegungen wurden durch Hill und HQ ersetzt; keine Flaggenregeln, -symbole oder -statistiken umsetzen.

## 3. Karten, Raum und POIs

Feste, symmetrische 2D-Karten für den MVP, jeweils eine Karte für 2, 3 und 4 Teilnehmer. Vergleichbare Distanzen zu Mitte und Ressourcen, keine privilegierte Startposition.
- 2: HQs gegenüber.
- 3: Y-förmige Anordnung, ungefähr gleichwinklig um die Mitte.
- 4: HQs paarweise gegenüberliegend um das Zentrum angeordnet.
- Zentraler Hill, endliche natürliche Rohstoffvorkommen, vergleichbar sichere basisnahe und umkämpfte zentrale Vorkommen; passierbare Flächen und Hindernisse (Flüsse, Felsen, Gebäude, Brücken/Engstellen).
- Freies zweidimensionales Spielfeld, kein sichtbares Bewegungskachelraster. Internes Raster für Wegfindung zulässig. Keine komplexen Geländemodifikatoren für den MVP.
- Mehrere mögliche Angriffs-/Nachschubwege, nicht zwangsläufig über den Hill.
- Eigene mobile Einheiten dürfen sich ungehindert passieren. Sie blockieren weder Wege noch HQ-Ausgänge und erzwingen kein Ausweichen oder Abbremsen. Feindliche Einheiten: harte Kollision; nicht durch Gegner laufen. Statische unpassierbare Objekte: harte Hindernisse. Einheitengröße als Typmerkmal.
- Bewegungs- und Beschussblockade getrennte Eigenschaften: Fluss blockiert Bewegung, nicht zwangsläufig Feuer; Gebäude/Felsen blockieren beides; Brücken ermöglichen Bewegung; Barrikaden später konfigurierbar.
- Kürzester passierbarer Weg plus optionale Wegpunkte für MVP. Blockade durch Gegner: Reaktion entsprechend Verhalten (aggressiv freikämpfen, ausweichend Alternativroute, defensiv Auftrag beachten). Ist kein gangbarer Weg bzw. keine sinnvolle Aktion möglich, warten und erneut prüfen. Sichere bzw. risikobewertete Routen später.
- Karte getrennt vom Regelwerk, enthält Startpositionen, Terrain/Objekte, Rohstoffquellen, POIs und Bauplätze; keine Flaggenpositionen mehr.

POI (Point of Interest) generisch modellieren: Position/Kontrollgebiet, Besitz/Kontrolle, mögliche Funktionen (Punkte, Befestigung, Produktion, Versorgung, Lager, Rohstoffe), diskrete Bauplätze. MVP genau ein zentraler Hill mit Befestigungs- und Versorgungsmöglichkeiten. Später mehrere POIs mit unterschiedlichen Funktionen, Karteneditor, prozedurale Kartenerzeugung, Geländearten und Höhen.

## 4. Einheiten, Inhalt und individuelle Zustände

MVP-Inhaltspaket Modern Military mit einfachen, gut erkennbaren Symbolen und Spielerfarben, ohne aufwendige Animationen. Ein Symbol entspricht einer abstrakten taktischen Einheit (einzelnes Fahrzeug, Trupp usw. als Thema), kein Modell einzelner Soldaten innerhalb eines Trupps. Alle Spieler haben im MVP Zugriff auf alle Typen derselben Fraktion. Symmetrische Startbedingungen.

Beispiel-Typen als datengetriebener Startbestand:
| Typ | Funktion |
|---|---|
| Infanterie | Günstiger, universeller Kämpfer |
| Panzer | Schwere mobile Kampfeinheit |
| Panzerabwehr | Spezialist gegen schwere Einheiten |
| Artillerie | Fernkampf, Mindestreichweite, indirektes Feuer |
| Sammler | Endliche Vorkommen und Wracks verwerten, transportieren |
| Werker | Anlagen auf diskreten Bauplätzen errichten |
| Versorger | Rohstofftransport, Munition/Treibstoff/Reparatur vor Ort |
| Geschützturm | Stationäre Verteidigung |
| Versorgungsstation | Gebäude mit eigenem begrenzten lokalen Bestand |
| HQ | Feste Hauptbasis, Sonderzustand bei Ausfall |

Einheitentyp und Gebäude vollständig über Admin-Oberfläche verwalten: neu anlegen, bearbeiten, kopieren, löschen soweit referenzielle Integrität gegeben ist. Fähigkeiten modular kombinieren; eine grundlegend neue Mechanik erfordert Code. Typattribute u.a. Kosten, Produktionsdauer, Max-HP, Bewegungsrate, Raumgröße, Sichtweite (Fog of War später), Reichweite, Mindestreichweite, Feuerrate, Trefferwahrscheinlichkeit, zufällige Schadensabweichung, Munition/Treibstoffkapazität/Verbrauch, Feuer während Bewegung, direkte/indirekte Waffen, Transport-/Versorgungskapazität, Bauleistung, Standardzielpriorisierung, Fähigkeitskennzeichen, Rückzugsschwellen.

Jede produzierte Einheit ist ein individuelles persistentes Objekt mit ID, Besitzer, Typ, Position oder Pool, Auftrag, Tätigkeit, HP, Munition, Treibstoff, Fracht, tatsächlich gezahlten Produktionskosten. Beschädigung und Verbrauch bleiben beim Rückruf erhalten. UI aggregiert Bestände nach Typ/Zustand. Kein Verlust individueller Daten beim Einlagern. Gesundheit, Munition und Treibstoff vorhanden; Treibstoffverbrauch standardmäßig deaktiviert im MVP. Wenn später aktiviert: ohne Treibstoff bewegungsunfähig, ggf. weiter kampffähig. Schaden beschränkt im MVP keine Leistung bis zur Zerstörung. Erfahrung/Veteranen, individuelle Upgrades/Ausrüstung, detaillierte Einsatzhistorie und beschädigungsabhängige Leistung später.

## 5. Auftragsbasierte Steuerung

Ein Auftrag ist das zentrale Steuerungsobjekt. Er kombiniert Einsatzauftrag, Ziel (Position, Gebiet, POI, HQ, Einheit, Ressource/Bauplatz je nach Fähigkeit), Typ oder Einheitenpaket, Entsendungsmodus, Sollwert/Rate/Budget, Priorität, optional Wegpunkte, Verhaltens- und Versorgungsprofil, Lebenszyklus und zugeordnete individuelle Einheiten.

### Einsatzaufträge
- Attack / Kill the King: Ziel angreifen, autonom vorrücken.
- Hold / King of the Hill: zur Position/ins Zielgebiet gehen, halten und verteidigen.
- Rotation: Ziel besetzen, Ersatz entsenden und Einheiten zur Versorgung ablösen; kontinuierliche Präsenz anstreben.
- Patrol: Wegpunkte wiederholt ablaufen.
- Collect: Rohstoffvorkommen/Wracks im Auftragsgebiet sammeln und abliefern.
- Build: Anlage an diskretem zulässigem Bauplatz errichten.
- Repair / Supply: eigene beschädigte oder unterversorgte Einheiten oder Stationen anfahren, versorgen/reparieren, lokale Bestände auffüllen.
- Escort: eine andere Einheit begleiten/schützen (als spezieller autonomer Auftrag, nicht allgemeine permanente Formation).
- Return to Base / Recall: zurück zu HQ bzw. zulässigem Ziel, in Pool aufnehmen, sofern Auftrag dies vorsieht.
- Keine Flaggenaufträge.

### Entsendungsmodi (unabhängig vom Auftragsziel)
1. Einmalig definierte Menge/definiertes Paket aus vorhandenen Pool-Einheiten.
2. Kontinuierliche Rate pro Simulationszeit, z.B. zwei Panzer je Minute.
3. Auftragssollstärke: alle dem Auftrag zugeordneten Einheiten zählen unabhängig von Zustand und Versorgungsunterbrechung.
4. Präsenzsollstärke: nur einsatzbereite Einheiten am Ziel plus solche auf dem Hinweg zählen; Rückmarsch/Versorgung werden vorübergehend ersetzt.
5. Rohstoff-Sollbestand am Ziel für Versorger: lokale Rohstoffe nachliefern, bis der Sollbestand erreicht ist; ausstehende Lieferungen sinnvoll berücksichtigen, um unnötige Überversorgung zu vermeiden.

Optional maximales Einheitenbudget je Auftrag, auch für Rotation, z.B. fünf präsent bei maximal acht zugeordneten Einheiten. Mehrere Aufgaben konkurrieren um Pool: Prioritäten niedrig/normal/hoch, bei gleichen Prioritäten nachvollziehbare Reihenfolge. Automatische bedarfsgerechte Produktion für nicht erfüllbare Aufträge optional; manuelle Produktion und Entsendung bleiben unabhängig möglich.

Gemeinsam entsandte Einheitenpakete (mehrere Typen/Anzahlen) im MVP; keine dauerhafte Bindung, keine Formationsbewegung, kein Zwang zur Geschwindigkeit der langsamsten Einheit. Persistente Verbände, Sollzusammensetzung, gemeinsame Bewegung, automatischer Ersatz und Formation später.

### Auftragsänderung
- Pausieren: keine weitere Entsendung; bereits eingesetzte Einheiten führen Auftrag fort.
- Ändern: Rate, Sollstärke, Priorität, Verhaltensprofil usw. ändern.
- Umleiten: neues Ziel wird direkt von zugeordneten Einheiten übernommen, ohne unnötige HQ-Rückkehr.
- Teilen (MVP): nach Typ/Anzahl einen Teil der zugeordneten Einheiten in einen neuen Auftrag übertragen (Auswahlverfahren reproduzierbar, keine Karteneinzelauswahl erforderlich).
- Rückrufen: zugeordnete Einheiten rückmarschieren und in Pool aufnehmen.
- Beenden: Auftrag auflösen, zugehörige Einheiten zurückrufen.
- Automatische temporäre Versorgung gehört zum Standardverhalten; optional deaktivierbar bzw. über Profil beeinflussbar. Einheiten behalten normalerweise ihre Auftragszuordnung in der Versorgung und setzen den Auftrag anschließend fort. HQ-Verlust ist die ausdrücklich abweichende Regel.
- Auftragsketten und bedingte Folgeaufträge später (z.B. Hill umkämpft -> halten; Hill kontrolliert -> Sollstärke sichern; überschüssige Neuankömmlinge -> HQ angreifen).

### Globale Befehle (MVP)
Rückzug zum eigenen HQ; Sammeln am Hill; alle Entsendungen stoppen; HQ verteidigen; ursprüngliche Aufträge fortsetzen. Temporäres Übersteuern statt Löschen regulärer Aufträge. Rückzug konsequent durchführen; Verteidigungsfeuer bei Typen mit Feuer während Bewegung, keine Verfolgung. Umsetzung muss zwischen Sammlern/Werkern/Versorgern und Kampfeinheiten sinnvoll unterscheiden. Automatische HQ-Verteidigung als Notfallregel, HQ-Ausfall hebt reguläre Aufträge dauerhaft auf.

### Verhaltensprofile
Aggressiv (bekämpfen/verfolgen), defensiv (Position/Route halten, in Reichweite bekämpfen), missionsorientiert (Ziel priorisieren, unnötige Gefechte meiden), ausweichend (Feind vermeiden/Alternative suchen). Standardverhalten abhängig vom Auftrag, individuell am Auftrag überschreibbar. Keine Reaktion erfordert fortlaufende Spieleranwesenheit.

## 6. Kampf

Automatische Feindbekämpfung. Zielauswahl aus erreichbaren/in Reichweite liegenden berechtigten Zielen. Einheitentyp hat Standard-Zielpriorisierung; MVP standardmäßig wirksamster Schaden gemäß Matrix, bei Gleichstand geringste Entfernung. Verhaltensprofil kann Auftragsziel, Nähe, Schwäche oder Gefährlichkeit zur Priorität machen, soweit die jeweilige Bewertung implementiert ist. Die Zielauswahl muss nachvollziehbar und in Gleichstandsfällen stabil sein.

Direkte Schadensmatrix Angreifer-Typ gegen Ziel-Typ (Einheiten und Gebäude); kein vorgeschaltetes komplexes Waffen-/Rüstungsmodell notwendig. Standardwerte im Admin editierbar, nur ein Ziel pro Angriff. Reichweite, Mindestreichweite, direkte/indirekte Schusslinie, Feuerrate, Trefferwahrscheinlichkeit, zufälliger Schaden, Munitionsverbrauch. Eigenschaft je Typ: Angriff während Bewegung möglich oder nur beim Stillstand. Direkter Beschuss braucht freie Linie, indirekter ignoriert Beschusshindernisse; übrige Angriffsbedingungen gelten.

Gleichzeitige Schadensermittlung pro Simulationstick für gleichzeitig fällige Angriffe: erst gültige Angriffe/Schäden aus Ausgangszustand erfassen, dann anwenden und Zerstörungen auflösen. Dadurch kein Reihenfolgevorteil des zuerst verarbeiteten Spielers. Seedbarer Zufall und Kampfprotokoll für Tests. HP null führt zur Zerstörung außer HQ. Gebäude/Einheiten bis dahin volle Leistung (keine HP-abhängige Reduktion im MVP). Später Flächenschaden, Deckung, Geländehöhen, Waffenmodule/Rüstungsklassen, ggf. Hinterhalt.

## 7. Wirtschaft, Produktion und Pool

Genau ein universeller Rohstoff. E=mc² als spielerische Idee eines Ressourcen-Kreislaufs, keine physikalische Simulation. Verbrauch und Zustände der Einheiten (Munition, Treibstoff, HP) sind keine separaten handelbaren Rohstoffe; Auffüllen kostet universellen Rohstoff.
- Einnahmen: endliche natürliche Vorkommen, Recycling, optional geringes HQ-Grundeinkommen. Hill-Einkommen optional.
- Ausgaben: Produktion, Bau, Reparatur, Aufmunitionierung und Betankung.
- Ressourcen nicht unbegründet doppelt zählen oder erzeugen; Recyclingquote bezogen auf tatsächlich bezahlte ursprüngliche Kosten; Parameter müssen validiert werden.
- Einheiten/Anlagen hinterlassen bei Zerstörung Wracks, von jedem Spieler verwertbar. Wracks bleiben bis vollständige Verwertung. Vollständige noch vorhandene Fracht bzw. Stationsbestände fallen zusätzlich als Rohstoff zurück. HQ ist Sonderfall ohne Zerstörungswrack.
- Sammler pendeln autonom zwischen nächster geeigneter Quelle im Auftragsgebiet und HQ/Ablieferungsort, füllen begrenzte Kapazität und setzen Sammelauftrag nach Ablieferung fort.
- Produktion benötigt Rohstoffkosten und Zeit; Pool-Limit optional. Gemeinsame Produktionswarteschlange manueller und automatisch erzeugter Aufträge mit Prioritäten; bei gleicher Priorität FIFO. Standard ein Produktionsplatz im HQ, mehrere parallel konfigurierbar. Begonnene Produktionen normalerweise abschließen (HQ-Ausfall Ausnahme).
- Kosten bei tatsächlichem Produktionsbeginn je Einheit abbuchen, nicht gesamte Warteschlange reservieren. Nicht finanzierbare Aufträge warten; kleinere finanzierbare Aufgaben dürfen nach definierter Prioritätsregel nicht unnötig blockiert werden.
- Abstrakter HQ-Pool: produzierte Einheiten bis Entsendung nicht als Kartenobjekte sichtbar; Rückkehr lagert ein, keine automatische Heilung ohne Zeit/Kosten. Nur einsatzbereite Einheiten normal entsenden, Notfall-HQ-Verteidigung auch unvollständig versorgt/beschädigt. Bei HQ-Ausfall siehe Sonderregel.
- Konfigurierbare konkurrierende Verwendungsprioritäten für HQ-Notfälle, Munition/Treibstoff, Reparatur, Produktion, Bau. Richtwert: Verteidigung kritisch; Versorgung/Reparatur hoch; Produktion/Bau normal. Optionale Rohstoffreserve ausschließlich für Versorgung und Notfälle; reguläre Produktion/Bau darf sie nicht verbrauchen.

## 8. Versorgung und Bau

### Versorgung
Drei Zustandsgrößen HP, Munition, Treibstoff (Treibstoffverbrauch im MVP aus). Konfigurierbare Rückzugsschwellen je Typ/Auftrag, z.B. HP 30 %, Munition 15 %, ggf. Treibstoffreserve Rückweg + Puffer; Beispiele nicht final ausbalanciert.
- Profile: Auftrag fortsetzen, Rückkehr zur Versorgung mit Wiederaufnahme, Rotation mit Ersatz, Vor-Ort-Versorgung durch Versorger bzw. Station.
- HQ bietet zeit- und rohstoffabhängige Reparatur/Aufmunitionierung/Betankung; mehrere Funktionen können unabhängig parametriert werden.
- MVP mobile Versorger mit begrenzter Frachtkapazität, Nachschub, Reparatur sowie optional Betankung; Escort-/Pendeldienst.
- Lokale Rohstoffbestände für Hill-Versorgungsstation, keine Teleportation von HQ-Rohstoffen. Versorger laden am HQ, transportieren Rohstoffe physisch zur Station oder versorgen Einheiten aus ihrer Fracht. Station verbraucht für Versorgung/Reparatur ihren eigenen Bestand.
- Sollbestand am Ziel als Nachschubauftrag. Unterbrechung der Nachschublinie kann den Hill von Versorgung abschneiden.

### Gebäude
HQ fest. Sonstige Gebäude nur auf diskreten Bauplätzen an POIs; im MVP zentraler Hill mit Geschützturm und Versorgungsstation. Kein freier Basisbau, keine willkürliche Wegblockade durch Bau. Barrikaden, separate Reparatur-/Produktionsanlagen und weitere Depots später.
- Werker müssen vor Ort sein; Kosten bei tatsächlichem Baubeginn, Bauzeit/Bauleistung. Mehrere Werker addieren ihre Bauleistung, maximale Zahl pro Baustelle konfigurierbar.
- Begonnene Anlage angreifbar; bei zerstörtem/abgezogenem Werker bleibt Baufortschritt erhalten, anderer Werker kann fortsetzen. Bei Zerstörung Anlage/Baustelle frei für Neubau und Recycling nach definierter Kostenbasis.
- Neubau erfordert eigene Kontrolle, in umkämpfter/feindlicher Zone gesperrt, bestehender Bau unterbrochen.
- Bestehende eigene Geschütztürme und Versorgungsstationen bleiben auch in umkämpftem oder gegnerisch kontrolliertem Gebiet aktiv, kampf-/ressourcenabhängig. Eigentum bleibt bis zur Zerstörung; kein Übernehmen intakter Anlagen im MVP. Freie Bauplätze erst nach Zerstörung/Entfernung nutzbar.
- Zerstörte Station hinterlässt Recyclingwert und kompletten Restbestand. Beschädigte Gebäude volle Leistung bis zur Zerstörung; später Leistungseinbußen und intakte Eroberung.

## 9. Zeit, Multiplayer, Sicht und Spielzustand

Serverautoritative tickbasierte kontinuierliche Simulation. Zeitparameter beziehen sich auf Simulationszeit; Faktor bestimmt Verhältnis zur realen Zeit. Tickrate und Spielgeschwindigkeit getrennt konfigurierbar, ohne dass Änderung des Faktors Kosten/Schaden pro Simulationszeit verzerrt. Schnelle Sitzungen und mehrtägige asynchrone Partien möglich; keine fest vereinbarte Dauer. Beispielhafte Testwerte: HQ->Hill 30 s, HQ->Gegner 60 s, einfacher Kämpfer 5 s Produktion bei 1x, keine finalen Balancingwerte.

Abstimmung über Pause, Fortsetzung und Änderung der Geschwindigkeit: einstimmig unter verbleibenden stimmberechtigten Spielern; keine Antwort ist keine Zustimmung, Timeout konfigurierbar. Admin im Entwicklungsmodus unabhängig davon. Während Pause dürfen Spieler lokal/private Planungsänderungen vornehmen; sie sind erst bei Fortsetzung gleichzeitig wirksam UND für Gegner sichtbar. Kein Gegner kann vorab durch gemeinsame Daten/Events API Änderungen sehen. Spielzeitfenster und ggf. später WEGO auf Grundlage derselben Simulationszeit als Ausbau.

MVP volle Kartensicht, einschließlich gegnerischer Einheiten, Gebäude, Rohstoffbestand, Wirtschaft und Produktion. Sichtbarkeit gegnerischer Aufträge/Entsendungsraten und Planungsabsichten ist nicht zwingend; konkret noch als UX-/Regelfrage zu klären. Vor Wiederaufnahme einer Pause absolut keine fremden Planungsänderungen sichtbar. Fog of War später bzw. optionale Regel nach Implementierung, Sichtweite bereits im Modell.

Private Lobby: Partie erstellen, Karte/Teilnehmerzahl/Regelwerk/Content-Pack/Geschwindigkeit wählen, Einladung per Spielcode/Link, Name/Farbe/ggf. Fraktion, alle bereit -> gemeinsamer Start. Gastzugang und optional Benutzerkonto; Gastidentität persistent, Schließen/Öffnen des Browsers führt zu derselben Partie/Spieleridentität. Robust gegen Verbindungsabbrüche. Später öffentliche Suche, Matchmaking, Ranking, Turniere, Zuschauer, strategische KI.

## 10. Smartphone-Spieloberfläche

Hochformat primär, Querformat später optional. Gut erkennbare Symbole in Spielerfarbe mit Zustand (HP/Munition/Fracht/Auftragsstatus nach Bedarf), Karte verschieben/zoomen, übersichtliche Darstellung auch bei kleinen mobilen Einheitenströmen. Kompakte Rohstoff-, Bestands- und Auftragsanzeige. Kein Desktop-RTS mit Mikromanagement oder umfangreiche Tabellen auf dem Telefon.

Auftragserteilung in beide Richtungen:
- Ziel auf Karte antippen, kontextabhängigen Einsatzauftrag und Typ/Paket, Entsendungsmodus, Menge/Rate/Sollwert, Priorität, ggf. weitere Parameter wählen.
- Einheitentyp/Paket aus Pool oder Produktionsübersicht wählen, dann Ziel und Auftrag.
- Auftragsansicht zeigt Anzahl am Ziel/unterwegs/in Versorgung, Sollwerte, Budget, Erfüllbarkeit und Pausenstatus. Editieren, teilen, umleiten, zurückrufen, beenden.
- Produktion/Pool, aktive Aufträge, Karte, globale Befehle, Pausenabstimmung zugänglich. Keine individuelle Mikrosteuerung über Kartenauswahl nötig.
- Automatische Ereignisliste, Prioritäten, Ereignis antippen -> Karte zentrieren. Wichtige Ereignisse seit letztem Besuch zusammenfassen (HQ bedroht/ausgeschaltet/reaktiviert, Hill verloren/erobert, blockierte Aufträge, erschöpfte Quellen, Verluste). Kein gesonderter Inaktivitätsmodus; bestehende Autonomie und HQ-Verteidigung gelten für alle. Web-Push, individuelle Schwellen, Ereignisbündelung und Gefechtsberichte später.

## 11. Spielwelt und Datenkonfiguration

Content-Packs sind geschlossene, in sich abgestimmte Spielwelten, dürfen innerhalb derselben Spielwelt asymmetrische Fraktionen enthalten (z.B. Menschen gegen Aliens). Keine beliebige Mischung unabhängiger Content-Packs. Beispiele: Modern Military (MVP), Medieval Military, Fantasy, Animal Kingdom, Alien Invasion. Rollen/Fähigkeiten wiederverwendbar, Darstellung und thematische Interpretation je Pack.

Drei Ebenen:
- Content-Pack: Fraktionen, Typen, Gebäude, Namen, Symbole, Fähigkeiten.
- Regelwerk: versionierte Parameter, konkrete Eigenschaften der Typen, Matrix, Wirtschaft, Versorgung, Siegbedingungen.
- Partie: Karte, Teilnehmer, Startbestände, Startgebäude/-einheiten, Spielgeschwindigkeit, aktivierte Regeln und konkrete Regelwerksversion.

MVP symmetrische Fraktion, alle Typen verfügbar, kein Forschungsbaum/Deck/Portfolio. Startbedingungen konfigurierbar (nur HQ+Rohstoffe oder vorgegebene Pool-/Startobjekte, Produktionskapazität, Einheitengrenze). Später asymmetrische Fraktionen, begrenztes vorab zusammengestelltes Portfolio, Spezialisierungen und ggf. Upgrades.

## 12. Abgrenzungen und zu klärende Detailfragen

Das Konzept enthält keine verbindlichen Zahlen für Schaden, Kosten, Lebenspunkte, Kartenmaße, Bewegungstempo, Tickintervall, Bau-/Versorgungsrate, Default-Siegpunkte oder zeitliche Balancingschwellen. Alle sind initiale Testparameter mit Admin-Konfiguration. Konkrete Werte erst in Sandbox/Tests abstimmen.

Bei Umsetzung ausdrücklich spezifizieren und testen: simultane HQ-Verluste und Gleichstand, Behandlung eines Spielers mit deaktiviertem HQ und ausschließlich nicht kampffähigen Überlebenden, sichtbare Gegnerinformationen außerhalb Pause, genaue Unterbrechung/Verlust bereits finanzierter Produktion und Baukosten bei HQ-Ausfall/Zerstörung, Verteilungsregeln bei Prioritätsgleichstand, exakte Reparatur-/Versorgungsraten und lokale Kapazitäten, Wahl von Einheiten bei Auftragsteilung, Definition von einsatzbereit, kollisionsbedingtes Warten, Stabilität der Gebietskontrolle und Abstimmungs-Timeouts. Diese Punkte sind keine stillschweigend neu getroffenen Designentscheidungen.

Für Technik, Admin, Testbarkeit und Live-Änderungen siehe [Technisches Konzept](technik-und-admin.md). Für MVP-Reihenfolge und Ausbau siehe [Roadmap](roadmap.md).

