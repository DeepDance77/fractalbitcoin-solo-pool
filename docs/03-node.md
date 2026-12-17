# Node-Container (Fractal Bitcoin)

Stand: Die Node wird aus dem Quellcode gebaut (Fractal Bitcoin v0.4.0, MIT). Ob sie startet und ob der Pool mit ihr Blöcke findet, zeigen die GitHub-Läufe (siehe `docs/01-messung.md`); auf dem Raspberry Pi ist sie **nicht** getestet.

| Datei | Zweck |
|---|---|
| `fb-node/Dockerfile` | Mehrstufiger Bau aus dem Quellcode (Commit fest, wird mit `git rev-parse` geprüft), schlankes Laufzeit-Image, Healthcheck |
| `fb-node/versions.env` | Quelle, Tag und Commit |
| `fb-node/entrypoint.sh` | Erzeugt zufällige RPC-Zugangsdaten (nur Hash in der Konfiguration), startet `bitcoind` |
| `fb-node/healthcheck.sh` | prüft den RPC mit `getblockchaininfo` |

- RPC-Port 8332 wird nie veröffentlicht. Veröffentlicht wird nur P2P 8333 (Host-Port 8336).
- Das Projekt veröffentlicht nur x86_64-Binaries. Deshalb baut GitHub Actions das Image je Architektur nativ (arm64 auf einem ARM-Runner).
- **Speicherplatz:** Das Projekt nennt 800 GB bis 2 TB für einen vollen Knoten und etwa 300 GB im Prune-Modus. Mit dem Prune-Modus (Einstellungen, wirkt nach Neustart der App über `node-tuning.env`) lässt sich Platz sparen; ein geprunter Knoten reicht zum Mining, hält aber nicht die ganze Kette vor.
- Der Quellcode wurde nicht auf Schadcode geprüft; Release-Signaturen des Projekts wurden nicht geprüft.
- Beim Start öffnet Core zusätzlich einen internen Anschluss auf P2P-Port+1 (8334). Der RPC-Port 8332 liegt bewusst nicht darauf (siehe Bitcoin-Silver-Pool, Version 0.1.2).

## Sync beschleunigen (nicht gemessen)
- **Speicher:** NVMe/SSD, nicht Stick oder SD-Karte.
- **Cache:** `DBCACHE_MB` (Umbrel: 1500) nur für den ersten Sync höher setzen, wenn genug Arbeitsspeicher frei ist.
- **`ASSUME_VALID`:** Im Quellcode von Fractal v0.4.0 ist `defaultAssumeValid` für Mainnet leer (`src/kernel/chainparams.cpp`). Die Node prüft deshalb alle Skripte ab Block 0, was Tage bis Wochen kosten kann. Mit `ASSUME_VALID=<Blockhash>` lässt sie die Skriptprüfung bis zu diesem Block aus (wie der Standard bei Bitcoin Core). Das ist eine Vertrauensentscheidung: Der Hash muss aus einer Quelle stammen, der du traust (z. B. ein Block-Explorer, mehrere Wochen alt). Ist der Hash nicht Teil der echten Kette, ignoriert die Node die Option. Es gibt keinen von uns geprüften Hash, wir tragen keinen ein.
- **Weniger Platz, aber nicht schneller:** `PRUNE_MB` spart Plattenplatz, die Node lädt und prüft trotzdem alle Blöcke.
- **Kein Schnellstart per Snapshot:** Die `assumeutxo`-Einträge in Fractals Quellcode (Höhen 840000, 880000) sind Bitcoins Werte und gehören nicht zur Fractal-Kette. Ein brauchbarer Snapshot ist nicht vorhanden.
