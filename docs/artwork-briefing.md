# Artwork-Auftrag für Claude Code

Erstelle die originalen 2D-Kartensymbole für das Content-Pack **Modern Military** von Conquer the Map. Liefere zuerst einen kleinen, direkt prüfbaren Satz für die laufende Sandbox und danach die übrigen MVP-Symbole. Die folgenden Gestaltungsvorgaben konkretisieren das Spieldesign für diesen Auftrag. Sie sind keine neuen Spielregeln.

## Arbeitsbereich

Lies [Spieldesign](spieldesign.md) Abschnitte 3, 4 und 10. Sieh dir [Map.vue](../web/src/Map.vue), [style.css](../web/src/style.css), [p0.json](../scenarios/p0.json) und das Feld Kind.symbol in [world.py](../backend/engine/world.py) zur Einordnung an.

Lege alle Lieferdateien unter `web/public/art/modern-military/` an. Beschränke Änderungen auf dieses Verzeichnis. Die Anbindung in Vue und später PixiJS übernimmt Codex. Belasse bestehende Inline-Symbole, Layout, Datenmodell, Regeln, Szenarien und Abhängigkeiten unverändert. Keine neuen Build-Werkzeuge voraussetzen.

## Bildsprache

Die Karte wirkt wie eine ruhige, dunkelgrüne topografische Einsatzkarte. Der Blick soll zuerst die Parteien und ihre Positionen erfassen, dann Einheitentyp und Zustand. Zeichne reduzierte geometrische Piktogramme mit klaren Negativräumen und wiederkehrenden Strichstärken. Ein Zeichen steht für eine taktische Einheit. Die mobile Ansicht ist der Maßstab.

- Priorisiere eine erkennbare Außenform. Vermeide winzige Details, Perspektive, Fototexturen, Glanz, Schatten, Schrift, Zahlen und eingebrannte Beleuchtung.
- Mobile Kämpfer wirken kompakt, Unterstützer haben offene Nutzformen, Gebäude eine klare Grundlinie. Bei Waffen eine einheitliche Ausrichtung nach rechts verwenden. Die Orientierung vermittelt keine Spielrichtung.
- Verwende eigene Formen. Keine kopierten Karten, Spielelemente, Icon-Pakete, realen Verbandszeichen, Marken, Nationalflaggen oder politischen Insignien. Capture the Flag ist vollständig gestrichen.
- Liefere statische Grafik. Keine Animation, Kartenhintergründe mit eingebauten Hindernissen, UI-Neugestaltung oder zusätzlichen Einheitentypen.

## Lieferliste

Dateinamen sind zugleich stabile Symbolschlüssel. Die Spalte Motiv ist ein Gestaltungsvorschlag. Die Unterscheidbarkeit der genannten Paare ist wichtiger als die konkrete Zeichnung.

| Reihenfolge | Datei | Motiv und Erkennungsmerkmal |
|---|---|---|
| A | units/infantry.svg | Breiter Trupprahmen mit diagonalem Kreuz. Auch klein als Infanterie lesbar |
| A | units/tank.svg | Abgerundete Kettenwanne in Draufsicht mit kurzem seitlichem Rohr |
| A | buildings/hq.svg | Breites Dach, offene Einfahrt, markante Silhouette der Hauptbasis |
| A | buildings/tower.svg | Schmaler Sockel mit deutlich überstehendem Geschützkopf |
| A | units/supply.svg | Mobiler Versorger mit Ladekasten und zwei Rädern. Keine medizinischen Schutzzeichen |
| A | terrain/hill.svg | Zwei versetzte Gipfel. Kein Kontrollkreis im Motiv |
| A | terrain/source.svg | Gestapelte kantige Rohstoffstücke, deutlich vom Fels unterscheidbar |
| A | terrain/rock.svg | Bruchkante mit wenigen Schraffurstrichen für ein unpassierbares Hindernis |
| B | units/anti-tank.svg | Spitze Keilform mit kurzem Abschussrohr, keine Panzerwanne |
| B | units/artillery.svg | Langes schräges Rohr mit Stütze, klar vom Geschützturm getrennt |
| B | units/collector.svg | Offene Schaufel mit einem Rohstoffstück, vom Versorger unterscheidbar |
| B | units/worker.svg | Einfacher Schraubenschlüssel mit breiter Maulöffnung |
| B | buildings/station.svg | Fester Lagersockel mit zwei Vorratsmodulen, keine Räder |
| B | terrain/wreck.svg | Gebrochene Wanne mit breiter Lücke, keine aktive Einheit |
| B | terrain/construction.svg | Offenes Gerüst mit Querstrebe, kein eingebauter Fortschrittsbalken |

A umfasst acht Dateien. Die fünf Typenschlüssel hq, infantry, tank, tower und supply existieren bereits. Die aktuelle Karte zeigt nur einen Teil davon. Das Szenario verwendet beispielsweise den Typnamen armor mit dem Symbol tank. B umfasst sieben weitere Dateien zur späteren Integration. Neue Symbolschlüssel allein schalten keine Spielfunktion frei.

## Technischer Vertrag

- Genau eine transparente, eigenständige SVG je Eintrag. UTF-8, `xmlns="http://www.w3.org/2000/svg"`, `viewBox="0 0 64 64"`, Breite und Höhe 64. Optische Mitte bei (32,32). Einschließlich Konturen in beiden Achsen innerhalb 4 bis 60 bleiben. Gleichmäßige optische Größe über den Satz.
- Monochrome Maske mit explizitem Weiß `#ffffff` und transparenten Aussparungen. Unbemalte Flächen explizit mit `fill="none"` markieren. Keine fest eingezeichnete Spielerfarbe. Codex färbt die Maske zur Laufzeit über CSS oder Sprite-Tönung. Keine Abhängigkeit von vererbtem currentColor bei extern geladenen Dateien.
- Richtwert für Striche 5–6 Einheiten bei 64er Zeichenfläche, für wichtige Lücken mindestens 5. Striche skalieren mit. Einfache Pfade und geometrische Grundformen, konsistente Abschlüsse und Ecken. Keine externen Referenzen, IDs mit globalem Bezug, Skripte, Eventhandler, eingebetteten Bitmaps, Schriften, Filter oder Stylesheets. Ziel unter 4 KiB je SVG.
- Außenring, Auswahl, HP, Teamfarbe, Fracht, Text, Reichweite, Kontrollfläche, Kollisionsgrenze und Baufortschritt zeichnet der Renderer separat. Fels und Hill sind Motive innerhalb der vom Server vorgegebenen Fläche. Kein visuelles Versprechen einer anderen Kollisionsgeometrie.
- Flaches `manifest.json` mit einem Eintrag je Schlüssel. Jeder Eintrag enthält relativen Pfad und deutsche Bezeichnung. Beispiel für die Struktur

```json
{
  "tank": {"src": "units/tank.svg", "label": "Panzer"},
  "hq": {"src": "buildings/hq.svg", "label": "Hauptquartier"}
}
```

## Vorschau und Abnahme

Liefere im selben Verzeichnis eine eigenständige `preview.html`, die die echten SVG-Dateien anhand des Manifests lädt und ohne externe Ressourcen anzeigt. Nach `cd web && npm run dev -- --host 127.0.0.1` ist sie unter [lokaler Vorschau](http://127.0.0.1:5173/art/modern-military/preview.html) erreichbar.

1. Zeige jedes Motiv beschriftet in 16, 24, 32 und 48 CSS-Pixeln auf Kartenhintergrund #182c29 und #31493f. Verwende für die Vorschau Blau #66ceff und Koralle #ff8777 auf dunklem Träger #102020. Terrain erhält Hill #dfeca0, Rohstoff #f3bd64 und Fels #81928b. Farben drei und vier bleiben frei austauschbar.
2. Zeige zusätzlich eine unbeschriftete Gruppe mit 20 gemischten Markern in einem 360 Pixel breiten Beispiel. Der heutige Ringdurchmesser entspricht bei 360 Pixel Kartenbreite etwa 31 Pixeln, das innere Zeichen etwa 20 Pixeln. Prüfe genau diese Größe, mit HP-Leiste und ausgewähltem Marker. Bei 16 Pixeln dürfen wichtige Lücken nicht zulaufen.
3. Vergleiche Panzer/Artillerie/Turm, Sammler/Versorger/Station, HQ/Station und Quelle/Fels/Wrack in derselben Farbe. Bei Verwechslung die Silhouette überarbeiten. Prüfe Überlappungen, abgeschnittene Konturen und horizontales Scrollen bei 360 Pixeln.
4. Prüfe alle SVGs auf gültiges XML, eindeutige Schlüssel, vorhandene Dateien und erfolgreiche Anzeige ohne Konsolenfehler. Dokumentiere in einer kurzen README im Lieferverzeichnis Herkunft, geprüfte Größen und verbleibende Einschränkungen.
5. Melde nach Abschluss Lieferpfad, Prüfergebnisse und eventuelle Abweichungen. Keine Änderungen außerhalb des Artwork-Verzeichnisses und kein automatischer Push.
