"""Node-Status aus Bitcoin-Core-RPCs (Phase 3).

Feldnamen (gemessen an Core 32.1, Regtest): getblockchaininfo, getnetworkinfo, getmininginfo
(difficulty, networkhashps als einzelne Zahlen; es gibt nur einen Algorithmus).

Wichtige Regeln (siehe docs/01-bestandsaufnahme.md, Abschnitt 11):
- getblockchaininfo.difficulty ist die Difficulty des LETZTEN Blocks . Sie ist nur Anzeige,
  niemals Grundlage fuer die Blockpruefung.
- Das Target des naechsten PoW-Blocks liefert nur getblocktemplate (Phase 4).
  Bis dahin sind next_bits/next_target/pow_reward_units None.
"""
from __future__ import annotations

import time
from dataclasses import asdict, dataclass, field
from typing import Any

from fbcommon.rpc import RpcAuthError, RpcClient, RpcConnectionError, RpcError, RpcTimeout, RpcWarmup

SYNC_TOLERANCE_BLOCKS = 2
STALE_TIP_SECONDS = 2 * 3600
# Waehrend des ersten Blockladens haelt die Node ihre Sperren lange; Statusabfragen antworten dann oft erst nach vielen Sekunden.
STATUS_TIMEOUT = 45.0
OPTIONAL_TIMEOUT = 20.0


@dataclass
class NodeStatus:
    state: str = "offline"  # offline | auth_error | starting | busy | syncing | no_peers | synced
    message: str = ""
    chain: str | None = None
    blocks: int | None = None
    headers: int | None = None
    ibd: bool | None = None
    sync_percent_estimate: float | None = None  # verificationprogress*100, nur Schaetzung
    sync_blocks_percent: float | None = None  # blocks/headers*100
    best_hash: str | None = None
    tip_time: int | None = None
    tip_age_seconds: int | None = None
    difficulty_tip: float | None = None  # Difficulty des letzten Blocks (nur Anzeige)
    difficulty_pow: float | None = None  # getdifficulty: aktuelle Difficulty fuer SHA256d
    network_hashps: float | None = None  # Schaetzung des Core fuer SHA256d (letzte 120 SHA256d-Bloecke), nicht garantiert zuverlaessig
    peers: int | None = None
    peers_in: int | None = None
    peers_out: int | None = None
    subversion: str | None = None
    fullversion: str | None = None
    size_on_disk: int | None = None
    warnings: str = ""
    mining_ready: bool = False
    mining_ready_reason: str = ""
    next_bits: str | None = None  # Phase 4 (aus getblocktemplate)
    next_target: str | None = None  # Phase 4
    pow_reward_units: int | None = None  # Phase 4 (coinbasevalue), Einheiten, COIN=1e8
    degraded: list[str] = field(default_factory=list)  # Abfragen, die fehlgeschlagen sind
    updated_at: int = 0

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


def _opt(rpc: RpcClient, status: NodeStatus, method: str, params: list | None = None) -> Any:
    """Optionale Abfrage: Fehler fuehren nicht zum Abbruch, nur zu 'degraded'."""
    try:
        return rpc.call(method, params, timeout=OPTIONAL_TIMEOUT)
    except (RpcError, RpcConnectionError, RpcAuthError):
        status.degraded.append(method)
        return None


def fetch_node_status(rpc: RpcClient, now: int | None = None) -> NodeStatus:
    st = NodeStatus(updated_at=int(now if now is not None else time.time()))
    try:
        info = rpc.call("getblockchaininfo", None, STATUS_TIMEOUT)
    except RpcWarmup as exc:
        st.state, st.message = "starting", exc.message
        return st
    except RpcAuthError:
        st.state, st.message = "auth_error", "RPC-Zugangsdaten abgelehnt"
        return st
    except RpcTimeout as exc:
        # Die Node nimmt Verbindungen an, antwortet aber nicht rechtzeitig (meist: starker Sync). Das ist nicht "nicht erreichbar".
        st.state, st.message = "busy", str(exc)
        return st
    except (RpcConnectionError, RpcError) as exc:
        st.state, st.message = "offline", str(exc)
        return st

    st.chain = info.get("chain")
    st.blocks = info.get("blocks")
    st.headers = info.get("headers")
    st.ibd = info.get("initialblockdownload")
    st.best_hash = info.get("bestblockhash")
    st.tip_time = info.get("time")
    st.size_on_disk = info.get("size_on_disk")
    st.warnings = info.get("warnings") or ""
    st.difficulty_tip = info.get("difficulty")
    vp = info.get("verificationprogress")
    if isinstance(vp, (int, float)):
        st.sync_percent_estimate = round(min(max(vp, 0.0), 1.0) * 100, 2)
    if isinstance(st.blocks, int) and isinstance(st.headers, int) and st.headers > 0:
        st.sync_blocks_percent = round(min(st.blocks / st.headers, 1.0) * 100, 2)
    if isinstance(st.tip_time, int):
        st.tip_age_seconds = max(0, st.updated_at - st.tip_time)

    net = _opt(rpc, st, "getnetworkinfo")
    if net:
        st.peers = net.get("connections")
        st.peers_in = net.get("connections_in")
        st.peers_out = net.get("connections_out")
        st.subversion = net.get("subversion")
        st.fullversion = net.get("fullversion")

    mining = _opt(rpc, st, "getmininginfo")
    if mining:
        hps = mining.get("networkhashps")
        if isinstance(hps, (int, float)) and not isinstance(hps, bool):
            st.network_hashps = hps
        diff = mining.get("difficulty")
        if isinstance(diff, (int, float)) and not isinstance(diff, bool):
            st.difficulty_pow = diff

    behind = (st.headers - st.blocks) if isinstance(st.headers, int) and isinstance(st.blocks, int) else 0
    if st.ibd or behind > SYNC_TOLERANCE_BLOCKS:
        st.state = "syncing"
    elif st.peers == 0:
        st.state = "no_peers"
    else:
        st.state = "synced"

    # getblocktemplate verlangt Peers und Sync nur auf Mainnet (Core: !IsTestChain()).
    if st.ibd:
        st.mining_ready, st.mining_ready_reason = False, "Node synchronisiert noch (Initial Block Download)"
    elif st.chain == "main" and not st.peers:
        st.mining_ready, st.mining_ready_reason = False, "Keine Peers verbunden (Mainnet verlangt mindestens einen)"
    elif behind > SYNC_TOLERANCE_BLOCKS:
        st.mining_ready, st.mining_ready_reason = False, "Node liegt hinter den bekannten Headern"
    else:
        st.mining_ready, st.mining_ready_reason = True, "Voraussetzungen fuer getblocktemplate erfuellt"

    if isinstance(st.tip_age_seconds, int) and st.tip_age_seconds > STALE_TIP_SECONDS and st.state == "synced":
        st.message = "Letzter Block ist aelter als 2 Stunden"
    return st


def merge_busy(prev: dict[str, Any] | None, st: NodeStatus) -> dict[str, Any]:
    """Antwortet die Node nur verzoegert ("busy"), bleiben die letzten bekannten Werte stehen (mit neuem Status und Zeit),
    statt alles auf "-" zu setzen. Gibt es noch keine Werte, bleibt der Status leer."""
    cur = st.to_dict()
    if st.state != "busy" or not prev or prev.get("blocks") is None:
        return cur
    out = dict(prev)
    out.update(state="busy", message=st.message, updated_at=st.updated_at, mining_ready=False,
               mining_ready_reason="Node antwortet verzoegert (stark ausgelastet)")
    return out
