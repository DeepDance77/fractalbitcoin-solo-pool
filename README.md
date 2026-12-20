# Fractal Bitcoin Solo Pool

Eigene Fractal-Bitcoin-Full-Node (FB) mit Stratum-V1-Solo-Mining-Pool für Raspberry Pi 5 (ARM64), 5tratumOS und Umbrel.

## Funktionsübersicht
- Fractal Bitcoin v0.4.0 (Fork von Bitcoin Core 29, aus dem Quellcode gebaut) als eigener Container (RPC bleibt intern), eigener Stratum-V1-Solo-Pool (SHA256d), ein Pool-Prozess mit Dashboard.
- Blockfindung zuerst: jeder Hash ≤ Netzwerk-Target wird gebaut, gegengeprüft, mit Journal eingereicht und bis zur Reife verfolgt; Datenbank und Oberfläche sind davon unabhängig.
- VarDiff je Miner, Miner-Verwaltung, Hashrate-Fenster, Blockhistorie, Diagnose-Export je Block, Backup/Restore.
- Dashboard (React): Übersicht, Miner, Blöcke, Diagnose, Verbindung, Einstellungen.
- Keine privaten Schlüssel im Pool: Auszahlung per Coinbase direkt an **deine** Adresse.

## Status: in Entwicklung (0.1.0)
Der Pool entstand aus dem Bitcoin Solo Pool und wurde für Fractal Bitcoin angepasst. Die Node wird aus dem Quellcode gebaut (das Projekt bietet nur x86_64-Binaries). Ob sie startet und ob der Pool gegen die echte Node im Regtest Blöcke findet, zeigen die GitHub-Läufe; Ergebnisse stehen in [`docs/01-messung.md`](docs/01-messung.md). **Nicht gelaufen:** Mainnet-Sync, Mainnet-Blockbau, Raspberry Pi, umbrelOS, 5tratumOS, echter Blockfund. Die Mining-Funktion ist **nicht als produktionsreif freigegeben**. Offene Prüfungen: [`docs/LIVE-CHECKS.md`](docs/LIVE-CHECKS.md). Der Node-Quellcode wurde nicht auf Schadcode geprüft. **Hinweise:** Fractal-Adressen sehen aus wie Bitcoin-Adressen (`1…`, `3…`, `bc1q…`); der Pool kann sie nicht unterscheiden. Merged Mining und direkt geschürfte Blöcke haben getrennte Schwierigkeit; ein Heimminer findet nur direkt geschürfte Blöcke. Die Kette ist groß (Projektangabe 800 GB bis 2 TB, geprunt ca. 300 GB).

**Mainnet (Meldung des Betreibers, 2026-12-20, nicht nachgeprüft):** Node synchronisiert, Blockvorlage im Mainnet (`scripts/gbt_dump.py`) und Miner-Anbindung grün. Kein Blockfund, kein Dauertest; weiterhin nicht produktionsreif freigegeben. Einzelheiten: [`docs/LIVE-CHECKS.md`](docs/LIVE-CHECKS.md).

Läuft neben den anderen Solo Pools (Peercoin, eCash, DigiByte, Bitcoin Cash, BCH2) auf demselben Pi: eigene Ports (Dashboard 8788, Stratum 9883, P2P 8336 auf dem Host).

## Systemvoraussetzungen
Raspberry Pi 5 (4 GB, besser 8 GB) mit SSD, oder ein AMD64-/ARM64-Linux-Rechner; Docker mit Compose; ausreichend Speicher für die Blockchain (ab 100 GB frei empfohlen, oder `PRUNE_MB` setzen); Internet für die Node.

## Installation
- **Raspberry Pi 5 / Debian / Ubuntu:** [`docs/16-raspberry-pi.md`](docs/16-raspberry-pi.md). Kurzfassung: `cp .env.example .env`, `docker compose up -d`, Dashboard `http://<IP>:8788` (kein Passwort, nur im Heimnetz betreiben).
- **Umbrel:** eigener App-Store, siehe [`docs/18-umbrel.md`](docs/18-umbrel.md).
- **5tratumOS:** [`docs/17-5tratumos.md`](docs/17-5tratumos.md) (Einbindung fremder Stores ungeklärt).

## Auszahladresse (Wallet)
Der Pool hält keine Schlüssel. Erzeuge eine Adresse in **deiner eigenen** Wallet, die Fractal-Bitcoin-Adressen verwaltet (die Adresse sieht aus wie eine Bitcoin-Adresse), trage sie im Dashboard unter *Einstellungen → Auszahlung* ein und bestätige. Die Adresse muss zum Netz passen (Mainnet `1…`, `3…` oder `bc1q…`; Taproot `bc1p…` wird abgelehnt). Block-Belohnungen werden direkt an sie ausgezahlt, reif nach 100 Blöcken (Regeln der Node, im Regtest nicht ausgewertet). Details: [`docs/06-coinbase.md`](docs/06-coinbase.md).

## Miner einrichten
URL `stratum+tcp://<IP-des-Pools>:9883`, Benutzer `<Adresse>.<Workername>` (oder nur der Workername, wenn die Adresse eingestellt ist), Passwort `x`. Die Seite *Verbindung* im Dashboard zeigt kopierfertige Angaben.

## Difficulty
Share-Difficulty ist je Miner fest oder automatisch (VarDiff: Minimum, Maximum, Zielzeit, Intervall). Sie hat mit dem Netzwerk-Target nichts zu tun: **Jeder** Share wird zusätzlich gegen das echte Ziel geprüft. Siehe [`docs/09-vardiff.md`](docs/09-vardiff.md).

## Blockfindung und Diagnose
Ablauf und Statuswerte: [`docs/08-blockeinreichung.md`](docs/08-blockeinreichung.md). Je Block gibt es einen Diagnose-Export mit Header-Gegenprobe: [`docs/13-diagnostik.md`](docs/13-diagnostik.md). Testminer und Regtest: [`docs/14-testumgebung.md`](docs/14-testumgebung.md).

## Backup, Restore, Updates
Dashboard → *Einstellungen → Backup* erzeugt und stellt Datenbank-Sicherungen wieder her (Details [`docs/11-backend.md`](docs/11-backend.md)). Die Blockchain muss nicht gesichert werden. Updates: Version aktualisieren (`git pull` bzw. neue Images, dann `docker compose up -d`); Daten liegen in Volumes und werden nie gelöscht. Versionierung: SemVer, siehe [`docs/19-lizenzen-abhaengigkeiten.md`](docs/19-lizenzen-abhaengigkeiten.md).

## Fehlerbehebung
| Symptom | Prüfen |
|---|---|
| Keine Jobs / Miner bekommt nichts | Dashboard → Übersicht → Node: synchron? Auszahladresse gesetzt? |
| Miner „unauthorized" | Benutzername `<Adresse>.<Worker>`; Adresse zum Netz passend |
| Dashboard zeigt „Aktualisierung per Abfrage" | WebSocket blockiert (Proxy); funktioniert trotzdem |
| Verbindungsseite zeigt Container-Adresse | Dashboard über die LAN-IP aufrufen oder `POOL_HOST` setzen |
| Block „abgelehnt" | Diagnose-Export des Blocks öffnen und mitschicken |
| Pi: Container startet neu | `sh scripts/pi_check.sh` ausführen |

## Tests ausführen
Nur Python 3.11+ nötig, keine Zusatzpakete:
```
PYTHONPATH=common:backend:tests:stratum python3 -m unittest discover -s tests
```
Frontend: `cd frontend && npm install && npm test`.

## Dokumentation
- [`docs/02-architektur.md`](docs/02-architektur.md) Architektur
- [`docs/03-node.md`](docs/03-node.md) Bitcoin-Node-Container
- [`docs/04-rpc-vorlagen.md`](docs/04-rpc-vorlagen.md) RPC und Blockvorlagen
- [`docs/05-stratum.md`](docs/05-stratum.md) Stratum-V1-Server
- [`docs/06-coinbase.md`](docs/06-coinbase.md) Coinbase und Auszahladresse
- [`docs/07-shares.md`](docs/07-shares.md) Share-Validierung und SHA256d
- [`docs/12-dashboard.md`](docs/12-dashboard.md) Web-Dashboard
- [`docs/13-diagnostik.md`](docs/13-diagnostik.md) Mining-Diagnose und Export
- [`docs/14-testumgebung.md`](docs/14-testumgebung.md) Testminer, Szenarien, Regtest
- [`docs/15-docker.md`](docs/15-docker.md) Docker, Compose, Images
- [`docs/16-raspberry-pi.md`](docs/16-raspberry-pi.md) Raspberry Pi 5
- [`docs/17-5tratumos.md`](docs/17-5tratumos.md) 5tratumOS
- [`docs/18-umbrel.md`](docs/18-umbrel.md) Umbrel
- [`docs/08-blockeinreichung.md`](docs/08-blockeinreichung.md) Blockbau, Einreichung und Status
- [`docs/09-vardiff.md`](docs/09-vardiff.md) VarDiff (Share-Difficulty je Miner)
- [`docs/10-miner-verwaltung.md`](docs/10-miner-verwaltung.md) Miner-Verwaltung und Hashrate
- [`docs/11-backend.md`](docs/11-backend.md) Backend, Datenbank, API, Zugriffsschutz
- [`docs/19-lizenzen-abhaengigkeiten.md`](docs/19-lizenzen-abhaengigkeiten.md) Lizenzen, Versionierung, Workflows
- [`docs/LIVE-CHECKS.md`](docs/LIVE-CHECKS.md) Prüfungen, die nur auf echter Hardware möglich sind

## Lizenz
[PolyForm Strict License 1.0.0](LICENSE): Nutzung für nichtkommerzielle Zwecke ist erlaubt (privat, Hobby, Bildung, gemeinnützig). Verändern, Weiterbauen, Weitergeben und kommerzielle Nutzung sind ohne Erlaubnis des Urhebers nicht erlaubt. Name und Logo „DeepDance“ gehören dem Projekt. Fremde Bestandteile (Bitcoin Core, Bibliotheken) behalten ihre eigenen Lizenzen, siehe [`docs/19-lizenzen-abhaengigkeiten.md`](docs/19-lizenzen-abhaengigkeiten.md). Enthält keinen Code aus 5tratumOS, AxeSuite oder ckpool.
