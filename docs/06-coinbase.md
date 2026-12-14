# Coinbase und Auszahladresse (Bitcoin)

## Auszahladresse
Base58 `1…` (P2PKH) oder `3…` (P2SH) und Bech32 `bc1q…` (P2WPKH/P2WSH); Test `tb1…`, Regtest `bcrt1…`. Taproot (`bc1p…`) wird abgelehnt, solange es nicht geprüft ist. Adressen anderer Coins werden abgelehnt. Prüfsummen sind gegen Testvektoren geprüft, Regtest-Adressen zusätzlich an der Node (Core 32.1).

Im Miner lautet der Benutzername `<Adresse>.<Workername>`, z. B. `bc1q…xyz.worker1`.

## Coinbase-Aufbau
Transaktionsversion 2, ein Input (BIP34-Höhe, Pool-Tag `/btc-solo/`, Extranonce), zwei Outputs: **dein Anteil = der ganze `coinbasevalue`** (Subvention plus Gebühren) und das Witness-Commitment (Wert 0); die Coinbase steht mit Witness im Block (Segwit ist aktiv).

## Keine Pflicht-Outputs
Aus dem Bitcoin-Pool übernommen (an Bitcoin Core 32.1 gemessen; für Fractal noch nicht gemessen): Die Coinbase eines Blocks hat nur die Auszahlung und das Witness-Commitment. Das Dashboard zeigt „Dein Anteil bei einem Blockfund“ gleich der gesamten Belohnung. Falls ein künftiges Netz-Upgrade Pflichtausgaben einführt, erkennt der Pool das an `coinbasetxn` in der Vorlage und baut dann **keinen** Block, statt einen ungültigen zu bauen.

## Gemessen und angenommen
- Für Fractal Bitcoin noch nicht gemessen (am Bitcoin Core 32.1 gemessen, Regtest): Block mit Pool-Coinbase (Tx-Version 2, Auszahlung + Witness-Commitment) wird von der Node angenommen und in die Kette aufgenommen.
- Ungeprüft: Reife 100 Blöcke auf Mainnet (Konsensregel der Node, im Regtest nicht ausgewertet).
Ein Block gilt erst als „funktioniert“, wenn `mainnet_proposal_check.py` und danach ein echter Fund bestätigt sind.
