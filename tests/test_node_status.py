import unittest

from fake_node import FakeNode, FakeRpcError, PASSWORD, USER, synced_node
from fbcommon.rpc import RPC_IN_WARMUP, RpcClient
import socket
import threading

from app.node_status import NodeStatus, fetch_node_status, merge_busy

NOW = 1_000_300


def client(fake):
    return RpcClient(fake.url, USER, PASSWORD, timeout=2)


class NodeStatusTest(unittest.TestCase):
    def test_synced_mainnet(self):
        with FakeNode() as fake:
            synced_node(fake)
            s = fetch_node_status(client(fake), now=NOW)
            self.assertEqual(s.state, "synced")
            self.assertTrue(s.mining_ready)
            self.assertEqual((s.blocks, s.headers, s.peers), (1000, 1000, 8))
            self.assertEqual(s.tip_age_seconds, 300)
            self.assertEqual(s.sync_percent_estimate, 99.99)
            self.assertEqual(s.degraded, [])

    def test_mining_values_are_single_numbers(self):
        """BTC hat einen Algorithmus: getmininginfo.difficulty und .networkhashps sind einzelne Zahlen (gemessen)."""
        with FakeNode() as fake:
            synced_node(fake)
            s = fetch_node_status(client(fake), now=NOW)
            self.assertEqual(s.difficulty_tip, 12.5)    # getblockchaininfo.difficulty (Tip, irgendein Algorithmus)
            self.assertEqual(s.difficulty_pow, 7.25)    # getmininginfo.difficulty
            self.assertEqual(s.network_hashps, 1.5e12)  # getmininginfo.networkhashps

    def test_next_target_not_invented(self):
        with FakeNode() as fake:
            synced_node(fake)
            s = fetch_node_status(client(fake), now=NOW)
            self.assertIsNone(s.next_bits)
            self.assertIsNone(s.next_target)
            self.assertIsNone(s.pow_reward_units)

    def test_initial_block_download(self):
        with FakeNode() as fake:
            synced_node(fake, blocks=400, headers=1000, ibd=True)
            s = fetch_node_status(client(fake), now=NOW)
            self.assertEqual(s.state, "syncing")
            self.assertFalse(s.mining_ready)
            self.assertEqual(s.sync_blocks_percent, 40.0)

    def test_no_peers_on_main_blocks_mining(self):
        with FakeNode() as fake:
            synced_node(fake, peers=0)
            s = fetch_node_status(client(fake), now=NOW)
            self.assertEqual(s.state, "no_peers")
            self.assertFalse(s.mining_ready)

    def test_no_peers_on_regtest_still_ready(self):
        with FakeNode() as fake:
            synced_node(fake, chain="regtest", peers=0)
            s = fetch_node_status(client(fake), now=NOW)
            self.assertTrue(s.mining_ready)

    def test_warmup(self):
        with FakeNode() as fake:
            def warm(_p):
                raise FakeRpcError(RPC_IN_WARMUP, "Verifying blocks...")
            fake.handlers["getblockchaininfo"] = warm
            s = fetch_node_status(client(fake), now=NOW)
            self.assertEqual(s.state, "starting")
            self.assertFalse(s.mining_ready)

    def test_auth_error(self):
        with FakeNode() as fake:
            s = fetch_node_status(RpcClient(fake.url, USER, "bad", timeout=2), now=NOW)
            self.assertEqual(s.state, "auth_error")

    def test_timeout_is_busy_not_offline(self):
        srv = socket.socket(); srv.bind(("127.0.0.1", 0)); srv.listen(5)       # nimmt an, antwortet nie
        port = srv.getsockname()[1]
        try:
            import app.node_status as ns
            old = ns.STATUS_TIMEOUT
            ns.STATUS_TIMEOUT = 1.0
            try:
                s = fetch_node_status(RpcClient(f"http://127.0.0.1:{port}/", USER, PASSWORD, timeout=1), now=NOW)
            finally:
                ns.STATUS_TIMEOUT = old
        finally:
            srv.close()
        self.assertEqual(s.state, "busy")
        self.assertFalse(s.mining_ready)

    def test_merge_busy_keeps_last_values(self):
        prev = NodeStatus(state="syncing", blocks=1000, headers=2000, peers=8, updated_at=1).to_dict()
        busy = NodeStatus(state="busy", message="request timed out", updated_at=99)
        m = merge_busy(prev, busy)
        self.assertEqual((m["state"], m["blocks"], m["headers"], m["peers"], m["updated_at"]), ("busy", 1000, 2000, 8, 99))
        self.assertFalse(m["mining_ready"])
        self.assertEqual(merge_busy(None, busy)["blocks"], None)                                    # ohne frueheren Stand: leer
        self.assertEqual(merge_busy(prev, NodeStatus(state="offline"))["state"], "offline")        # echtes offline bleibt offline

    def test_offline(self):
        s = fetch_node_status(RpcClient("http://127.0.0.1:1/", USER, PASSWORD, timeout=1), now=NOW)
        self.assertEqual(s.state, "offline")
        self.assertFalse(s.mining_ready)

    def test_optional_failures_are_degraded_not_fatal(self):
        with FakeNode() as fake:
            synced_node(fake)
            del fake.handlers["getmininginfo"]
            s = fetch_node_status(client(fake), now=NOW)
            self.assertEqual(s.state, "synced")
            self.assertIn("getmininginfo", s.degraded)
            self.assertIsNone(s.network_hashps)

    def test_to_dict_is_json_serialisable(self):
        import json
        with FakeNode() as fake:
            synced_node(fake)
            json.dumps(fetch_node_status(client(fake), now=NOW).to_dict())


if __name__ == "__main__":
    unittest.main()
