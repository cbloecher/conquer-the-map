# Modern Military – Kartensymbole

15 Symbole nach [Artwork-Auftrag](../../../../docs/artwork-briefing.md). `manifest.json` ordnet jedem Schlüssel Datei und deutsche Bezeichnung zu.

## Herkunft

Für dieses Projekt von Claude als SVG-Code neu gezeichnet. Keine Icon-Pakete, Vorlagen oder fremden Dateien verwendet.

## Einbindung

Weiße Maske auf transparentem Grund, 64 × 64. Färbung zur Laufzeit per CSS-Maske oder Sprite-Tönung. Ring, Auswahl, HP und Flächen zeichnet der Renderer.

## Vorschau

Im Ordner `web` mit `npm run dev -- --host 127.0.0.1` starten, dann [Vorschau öffnen](http://127.0.0.1:5173/art/modern-military/preview.html). Als lokale Datei geöffnet lädt sie das Manifest nicht.

## Geprüft am 27.12.2026

- 16, 20, 24, 32 und 48 CSS-Pixel, auf #182c29 und #31493f
- 20 Marker auf 360 Pixel Breite mit HP-Leiste, Auswahl und Überlappungen
- Verwechslungspaare aus dem Auftrag in gleicher Farbe
- XML, erlaubte Elemente und Farben, Manifest, Konturen innerhalb 4 bis 60, alle Dateien unter 1 KiB
- Vorschau in Chrome über Vite bei 360 und 1280 Pixel ohne Konsolenfehler und ohne horizontales Scrollen

## Einschränkungen

- Nicht auf echten Smartphones, in Safari oder Firefox und nicht in PixiJS geprüft.
- Der Infanterie-Rahmen mit Kreuz folgt dem Auftrag und ähnelt damit dem verbreiteten taktischen Zeichen für Infanterie. Die Ecken sind abgeschrägt.
- Fels #81928b hebt sich auf dem helleren Hintergrund #31493f nur mäßig ab. Die Farbe ist vorgegeben, die Maske lässt sich heller tönen.
- Der Fels besteht aus gebrochenen Platten. Die Schraffur ist als Spalten ausgeführt, weil einzelne Striche klein wie Regen wirkten.
- Wrack (#c3cec8) und die Farben 3 und 4 sind nur in der Vorschau gewählte Vorschläge.
