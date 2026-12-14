# Messung der Fractal-Bitcoin-Node

## Aus dem Quellcode gelesen (nicht gemessen)
Quelle: `github.com/fractal-bitcoin/fractal`, Zweig `fractal-29.x`, Tag `v0.4.0`, Commit `8c22167f04250c7dd03afe46af4158bd08001183` (MIT, `COPYING`). Gelesen: `src/kernel/chainparams.cpp`, `src/validation.cpp`, `src/pow.cpp`, `src/consensus/*`.

| Punkt | Wert im Quelltext |
|---|---|
| Basis | Fork von Bitcoin Core 29 (CMake) |
| Magic | `d99e94b9` |
| P2P-Port / RPC-Port | 8333 / 8332 (Mainnet) |
| Adress-Präfixe | P2PKH 0, P2SH 5, Bech32 `bc` (wie Bitcoin) |
| Blockzeit | `nPowTargetSpacing` 30 s; Legacy 45 s; AuxPoW 90 s |
| Coinbase-Reife | `COINBASE_MATURITY` 100 |
| Belohnung | `GetBlockSubsidy`: 25 FB, nach `nSubsidyHalvingInterval` 2.100.000 Blöcken wird der Wert um einen Schritt mehr verschoben (Code: `halvings++`); die genaue aktuelle Belohnung liefert die Node als `coinbasevalue` |
| Merged Mining | Namecoin-artiger AuxPoW; getrennte Schwierigkeit (`nBitsAuxPow`) für AuxPoW-Blöcke |
| Seeds | `dnsseed-mainnet.fractalbitcoin.io`, `dnsseed-mainnet.unisat.io` |
| Genesis-Hash | gleich dem von Bitcoin (`000000000019d668…8ce26f`) |
| Release v0.4.0 | Hard Fork bei Höhe 2.100.000 (laut Release-Seite) |

## Gemessen im GitHub-Lauf
Wird nach dem ersten grünen Lauf von „Node-Image“ und „Regtest gegen echte Node“ eingetragen. **Bis dahin ist nichts davon an der echten Node gemessen.**

## Nicht gemessen
Mainnet-Blockvorlage, Mainnet-Sync und Größe der Kette (das Projekt nennt 800 GB bis 2 TB für einen vollen Knoten, ca. 300 GB im Prune-Modus), Verhalten auf dem Raspberry Pi 5, Blockfund mit echtem Miner.
