# Privater Spieltest auf einem Linux-Server

Der Server benötigt Docker Compose. Handy und Docker-Rechner müssen im selben LAN sein. Der Proxy lauscht auf allen IPv4-Schnittstellen unter Port 8080. PostgreSQL und FastAPI haben keine Host-Ports. Für den LAN-Test läuft der Zugriff per HTTP. Port 8080 nur aus dem Testnetz erreichbar machen und am Router keine Portweiterleitung einrichten.

## Start

Vom Repository aus die Vorlage nach .env.playtest kopieren. Das Datenbankpasswort und die drei Tokens jeweils unabhängig mit `openssl rand -hex 32` erzeugen. Das hexadezimale Passwort kann direkt in der Datenbank-URL verwendet werden. Die Partei-Tokens aus der Konfiguration dienen dem direkten API-Test. Die Lobby vergibt ihre eigenen Tokens automatisch.

```bash
cp -n .env.playtest.example .env.playtest
chmod 600 .env.playtest
docker compose --env-file .env.playtest -p ctm-playtest -f compose.playtest.yaml config --quiet
docker compose --env-file .env.playtest -p ctm-playtest -f compose.playtest.yaml up -d --build --wait
```

Auf dem Docker-Rechner mit `curl --fail http://127.0.0.1:8080/health` prüfen. Auf dem Handy `http://LAN-IP:8080/` öffnen und LAN-IP durch die Adresse des Docker-Rechners ersetzen, etwa `http://192.168.1.42:8080/`. Die Adresse `0.0.0.0` ist die Bind-Adresse des Servers.


## Abnahme mit zwei Browsern

1. Beide öffnen `http://LAN-IP:8080/`. Die Lobby zeigt die aktuelle Partie und die Plätze Blau und Rot.
2. Name und freien Platz wählen. Bei leerer Übersicht **Spiel starten** drücken. Der zweite Spieler wählt **Beitreten**. Beide wechseln auf dieselbe Spieladresse `/game/<id>`. Die Startseite bleibt die Lobby. Der Browser erhält den Partei-Token automatisch und behält ihn beim Neuladen desselben Tabs. **Platz freigeben** macht den Sitz wieder verfügbar.
3. Sammeln, Produktion und Entsendung aus dem Pool prüfen. Im Admin das Skinset wechseln und den Wechsel in beiden Browsern beobachten.
4. Bei laufendem Spiel den API-Dienst mit dem folgenden Befehl neu starten. Beide Browser sollen sich wieder verbinden. Tick, Ressourcen und laufende Aufträge sollen aus dem letzten bestätigten Stand fortgesetzt werden.

```bash
docker compose --env-file .env.playtest -p ctm-playtest -f compose.playtest.yaml restart api
```

## Backup und Wiederherstellung prüfen

Die Sicherung enthält Partie und Journal. Den Datenbankdump vertraulich aufbewahren.

```bash
umask 077
docker compose --env-file .env.playtest -p ctm-playtest -f compose.playtest.yaml exec -T db pg_dump -U ctm -d ctm -Fc > ctm-playtest.dump
```

Einen frischen Projektnamen für die Wiederherstellungsprobe wählen. Die Probe startet nur PostgreSQL und API und belegt keinen Host-Port. Die API prüft beim Start das Journal und lädt den Spielstand.

```bash
docker compose --env-file .env.playtest -p ctm-restore-test -f compose.playtest.yaml up -d --wait db
docker compose --env-file .env.playtest -p ctm-restore-test -f compose.playtest.yaml exec -T db pg_restore -U ctm -d ctm --exit-on-error < ctm-playtest.dump
docker compose --env-file .env.playtest -p ctm-restore-test -f compose.playtest.yaml up -d --build --wait api
docker compose --env-file .env.playtest -p ctm-restore-test -f compose.playtest.yaml down
```

**Betriebsgrenze:** Eine gemeinsame Zweierpartie. Teilnehmer im LAN können die Live-Karte einsehen. Die Partei-Tokens schützen die Befehle. Der Server hat noch keine Lobby oder personenbezogenen Konten.
