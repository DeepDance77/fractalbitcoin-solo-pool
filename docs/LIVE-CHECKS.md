# Live-Prüfungen (nur mit echter Fractal-Bitcoin-Node auf Mainnet möglich)

Die Mining-Funktion ist **nicht als produktionsreif freigegeben**.

Reihenfolge nach dem Start der Node (synchron):
1. `scripts/gbt_dump.py`: zeigt die rohe Blockvorlage und ob der Pool sie versteht. **Ausgabe schicken**, falls etwas nicht passt.
2. `scripts/mainnet_proposal_check.py --address <deine Adresse>`: baut einen Block mit Nonce 0 und lässt die Node prüfen (nichts wird eingereicht). Erwartung „GÜLTIG"; die Gegenproben müssen abgelehnt werden.
3. Miner anschließen; Shares prüfen.

Aufruf auf dem Pi: `curl -s https://raw.githubusercontent.com/<OWNER>/fractalbitcoin-solo-pool/main/scripts/<skript>.py | docker exec -i <web-container> python - [--address <adresse>]`

| Offen | Status |
|---|---|
| Node baut und startet (amd64, arm64) | im GitHub-Lauf „Node-Image“; Ergebnis siehe `docs/01-messung.md` |
| Vorlagenform, Coinbase, Blockannahme im Regtest | im GitHub-Lauf „Regtest gegen echte Node“; **nicht gemessen, solange der Lauf nicht grün ist** |
| Blockvorlage im Mainnet (`scripts/gbt_dump.py`), AuxPoW- und Direkt-Blöcke | ungeprüft |
| Sync der Mainnet-Kette auf dem Pi, Platzbedarf | ungeprüft |
| Start der Node auf dem Raspberry Pi 5 (arm64) | ungeprüft |
| Reife 100 an der Node | ungeprüft |
| Echter Blockfund | nicht erfolgt |
| Hard Forks / Updates des Projekts | Node-Version regelmäßig prüfen (Release v0.4.0: Hard Fork bei Höhe 2.100.000) |

## Im Mainnet gemeldet (Betreiber, Stand 2026-12-20)
- [x] Node synchronisiert, Blockvorlage im Mainnet (`scripts/gbt_dump.py`) und Miner-Anbindung grün. Quelle: Meldung des Betreibers im Chat („alles erledigt und grün“), **ohne Logs, Messwerte oder Fotos**; von uns nicht nachgeprüft.
- **Kein Blockfund** gemeldet. Ein Dauertest (mehrere Tage, Neustarts, Node im Rückstand) ist nicht belegt. Der Pool bleibt **nicht produktionsreif freigegeben**.
