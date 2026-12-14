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
- **Speicherplatz:** Das Projekt nennt 800 GB bis 2 TB für einen vollen Knoten und etwa 300 GB im Prune-Modus. Mit `PRUNE_MB` (Einstellungen) lässt sich Platz sparen; ein geprunter Knoten reicht zum Mining, hält aber nicht die ganze Kette vor.
- Der Quellcode wurde nicht auf Schadcode geprüft; Release-Signaturen des Projekts wurden nicht geprüft.
- Beim Start öffnet Core zusätzlich einen internen Anschluss auf P2P-Port+1 (8334). Der RPC-Port 8332 liegt bewusst nicht darauf (siehe Bitcoin-Silver-Pool, Version 0.1.2).
