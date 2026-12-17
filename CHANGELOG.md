# Änderungen

## 0.1.4
- Einstellungen zeigen ganz oben die **laufende Version** (auch in `/api/settings` und `/api/health` als `version`), damit man nach einem Update sieht, ob die neue Version wirklich läuft.
- Beim Start des Pools werden schon gespeicherte Node-Einstellungen (Datenbank-Cache, Verbindungen, Prune) in `node-tuning.env` nachgetragen, sofern sie vom Standard abweichen. Wer in 0.1.2 Werte eingetragen hat, bekommt sie so auch ohne erneutes Speichern. Die Node liest die Datei bei ihrem Start; liest sie sie vor dem Pool, braucht es einen zweiten Neustart.

## 0.1.3
- **Fehler behoben: Die Einstellungen „Datenbank-Cache“, „Maximale Verbindungen“ und „Speicher begrenzen“ hatten keine Wirkung.** Sie wurden nur im Pool gespeichert, die Node bekam ihre Werte ausschließlich aus dem Compose. Jetzt schreibt der Pool geänderte Werte in `node-tuning.env` (Geheimnis-Ordner), und die Node liest sie beim Start. Es werden nur wirklich geänderte Werte geschrieben, alles andere bleibt wie im Compose (Umbrel: Cache 1500). Die Änderung gilt nach einem Neustart der App. Nur gegen Testläufe geprüft, nicht an der echten Node.
- „Speicher begrenzen“ heißt jetzt **„Prune-Modus (Speicher begrenzen)“**, mit klarerem Hilfetext (spart Platz, macht den Sync nicht schneller, zurück auf 0 nur mit komplettem Neu-Download).

## 0.1.2
- **Node „nicht erreichbar (request timed out)“ behoben:** Beim ersten Sync antwortet die Node auf Statusabfragen oft erst nach vielen Sekunden. Die Abfrage wartet jetzt bis zu 45 s (Zusatzabfragen 20 s). Antwortet die Node trotzdem nicht rechtzeitig, zeigt das Dashboard „Beschäftigt“ und behält die letzten Werte, statt „Nicht erreichbar“ und lauter Striche. „Nicht erreichbar“ bleibt für echte Verbindungsfehler.
- Neue optionale Einstellung `ASSUME_VALID` (Hash eines Blocks, 64 Hexzeichen) für `-assumevalid`. Fractal setzt im Quellcode keinen Standardwert, die Node prüft deshalb standardmäßig jede Signatur ab Block 0, was den ersten Sync stark verlangsamt. Ohne Eintrag ändert sich nichts. Den Hash muss man aus einer Quelle nehmen, der man traut (Details in `docs/03-node.md`). **Nicht an der echten Node getestet.**

## 0.1.1
- Anzeige „Synchronisierung“ korrigiert: Sie zeigt jetzt Blöcke geteilt durch bekannte Blöcke (z. B. 312.812 von 2.388.501 = 13,1 %). Die Schätzung der Node (verificationprogress) stand bei Fractal fälschlich bei 81,64 %, weil sie sich an Zeit und Transaktionszahlen orientiert; sie steht nur noch im Hinweistext.

## 0.1.0
Erste Version des Fractal Bitcoin Solo Pools. Der Pool entstand aus dem Bitcoin Solo Pool (Stratum V1, SHA256d, Segwit-Coinbase mit Witness-Commitment, Oberfläche wie die anderen Solo Pools). Die Node ist neu.
- Node: **Fractal Bitcoin v0.4.0** (Zweig `fractal-29.x`, Fork von Bitcoin Core 29, MIT), aus dem Quellcode gebaut, weil das Projekt nur x86_64-Binaries anbietet (Commit `8c22167f…`, im Bau geprüft). P2P 8333 (Host 8336), RPC 8332 (nie veröffentlicht).
- Pool-Ports: Dashboard 8788, Stratum 9883.
- Kette laut Quellcode gelesen: 30-Sekunden-Blöcke, Adressen wie bei Bitcoin (`1…`, `3…`, `bc1q…`; der Pool kann sie nicht von Bitcoin-Adressen unterscheiden), Coinbase-Reife 100 Blöcke (101 Bestätigungen), 8 Nachkommastellen. Merged Mining (AuxPoW) und direkt geschürfte Blöcke haben eigene Schwierigkeit; ein normaler SHA256d-Miner findet nur die direkt geschürften.
- Dashboard: Kopf „DeepDance Fractal Bitcoin Solo Node“, SHA-256-Hinweis, Projekt-Reiter, Spendenzeile (BCH, DGB, BTC), zweisprachig (DE/EN), eigenes Symbol (Sierpinski-Dreieck, kein offizielles Fractal-Logo).
- **Nicht geprüft:** Mainnet-Sync, Blockbau im Mainnet, Raspberry Pi, echter Blockfund. Ergebnisse der Läufe gegen die echte Node stehen in `docs/01-messung.md`, sobald sie vorliegen. Nicht als produktionsreif freigegeben. Der Node-Quellcode wurde nicht auf Schadcode geprüft.
