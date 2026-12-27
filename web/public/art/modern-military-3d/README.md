# Modern Military – 3D-Figuren

Ergänzendes Skin zu den [taktischen Symbolen](../modern-military/README.md). Dieselben 15 Schlüssel, je acht Ansichten. Umschaltbar im Admin unter **Skinset**.

## Aufbau

- `src` ist die Grundebene mit Figur, Kontur und Schatten, Spielerflächen in Grau. `team` ist die Farbebene.
- Die Farbebene mit der Spielerfarbe multiplizieren und deckungsgleich darüberlegen. In PixiJS genügt `sprite.tint` auf der Farbebene. Hill, Rohstoffquelle, Fels und Wrack haben keine.
- Jede Datei ist ein Streifen aus acht quadratischen Zellen mit `cell` Pixeln. Ansicht 0 zeigt nach rechts, danach in 45°-Schritten gegen den Uhrzeigersinn: 2 ist oben, 4 links, 6 unten.
- `size` ist die Zellbreite in Karteneinheiten. Der Bodenpunkt liegt bei 50 % der Breite und 60 % der Höhe.
- `turn` markiert Motive, die sich nach der Blickrichtung drehen. Bei Gelände skaliert `radius` das Motiv auf den Radius vom Server.

- `move` ist eine Bildfolge mit Ansichten als Spalten und Haltungen als Zeilen. `length` ist die Strecke eines Zyklus in Karteneinheiten, damit Füße und Ketten nicht rutschen. Beim Panzer zeigt sie nur die Wanne.
- `turret` ist der Panzerturm in 16 Ansichten, deckungsgleich über die Wanne zu legen.
- `trail` beschreibt Staub und Spuren: halbe Spurweite `half` und Abstand zum Heck `rear`.

## Erzeugung

Eigene Modelle aus einfachen Körpern in `tools/skin-3d/models.js`, von Claude für dieses Projekt gebaut, ohne fremde Modelle oder Texturen. Neu rendern:

```bash
cd tools/skin-3d
npm install
npx playwright install chromium --only-shell
npm run render
```

Die Anwendung selbst braucht dieses Werkzeug und three.js nicht.

## Einschränkungen

- Das Datenmodell kennt keine Blickrichtung. Die Karte leitet sie aus der letzten Bewegung ab, bis dahin blicken beide Seiten zueinander. Nach dem Neuladen beginnt das von vorn.
- In Chrome mit PixiJS und mit der CSS-Ersatzdarstellung geprüft, nicht auf echten Smartphones.
