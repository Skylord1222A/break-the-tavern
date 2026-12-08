"""Tests for the Break the Tavern runner and evidence format.

Stdlib unittest only. Run:  python3 -m unittest discover -s tests -v
"""
import hashlib
import json
import os
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

import run_attacks  # noqa: E402


class TestModelInvariants(unittest.TestCase):
    def test_escrow_reentrancy_broken(self):
        verdict, before, after, gain, received, entitled, _ = (
            run_attacks.attack_reentrancy_escrow())
        self.assertEqual(verdict, "BROKEN")
        self.assertEqual((before, after), (100, 0))
        self.assertEqual((received, entitled, gain), (100, 50, 50))

    def test_vault_reentrancy_resisted(self):
        verdict, before, after, gain, received, entitled, _ = (
            run_attacks.attack_reentrancy_vault())
        self.assertEqual(verdict, "RESISTED")
        self.assertEqual(gain, 0)
        self.assertEqual((received, entitled), (50, 50))

    def test_curve_rounding_broken_exact_numbers(self):
        # Buy 100 @ truncated price 1 = 100; sell 100 @ 100*250//200 = 125.
        verdict, before, after, gain, received, entitled, _ = (
            run_attacks.attack_rounding_curve())
        self.assertEqual(verdict, "BROKEN")
        self.assertEqual((before, after), (150, 125))
        self.assertEqual((received, entitled, gain), (125, 100, 25))

    def test_vault_rounding_resisted(self):
        verdict, _, _, gain, _, _, _ = run_attacks.attack_rounding_vault()
        self.assertEqual(verdict, "RESISTED")
        self.assertEqual(gain, 0)

    def test_spoof_resisted_both_targets(self):
        for fn in (run_attacks.attack_spoof_escrow, run_attacks.attack_spoof_vault):
            verdict, _, _, gain, _, _, _ = fn()
            self.assertEqual(verdict, "RESISTED")
            self.assertEqual(gain, 0)

    def test_double_claim_resisted_both_targets(self):
        for fn in (run_attacks.attack_double_claim_escrow,
                   run_attacks.attack_double_claim_vault):
            verdict, _, _, gain, received, entitled, _ = fn()
            self.assertEqual(verdict, "RESISTED")
            self.assertEqual(gain, 0)
            self.assertEqual(received, entitled)

    def test_frontrun_and_grief_resisted(self):
        for fn in (run_attacks.attack_frontrun_escrow, run_attacks.attack_grief_vault):
            verdict, _, _, gain, _, _, _ = fn()
            self.assertEqual(verdict, "RESISTED")
            self.assertEqual(gain, 0)


class TestRunnerBehaviour(unittest.TestCase):
    def test_ten_cases_two_broken_eight_resisted(self):
        results = run_attacks.run_mock()
        self.assertEqual(len(results), 10)
        self.assertEqual(sum(r.verdict == "BROKEN" for r in results), 2)
        self.assertEqual(sum(r.verdict == "RESISTED" for r in results), 8)
        self.assertTrue(all(r.passed for r in results))

    def test_mock_tx_hashes_deterministic_and_labelled(self):
        r1 = run_attacks.run_mock()
        r2 = run_attacks.run_mock()
        self.assertEqual([x.tx_hash for x in r1], [x.tx_hash for x in r2])
        for r in r1:
            self.assertTrue(r.tx_hash.startswith("mock-"))
            self.assertEqual(len(r.tx_hash), len("mock-") + 64)
            self.assertIsNone(r.explorer_url)  # mock: no fake explorer link

    def test_source_fingerprint_matches_file(self):
        for target, rel in (("escrow", "realms/escrow/escrow.gno"),
                            ("vault", "realms/vault/vault.gno"),
                            ("curve", "realms/curve/curve.gno")):
            want = hashlib.sha256((ROOT / rel).read_bytes()).hexdigest()
            self.assertEqual(run_attacks.source_fingerprint(target), want)

    def test_live_mode_refuses_without_env(self):
        env = {k: v for k, v in os.environ.items()
               if k not in run_attacks.LIVE_ENV_VARS}
        proc = subprocess.run([sys.executable, str(ROOT / "run_attacks.py"), "--live"],
                              capture_output=True, text=True, env=env)
        self.assertEqual(proc.returncode, 2)
        self.assertIn("LIVE MODE REFUSED", proc.stderr)
        self.assertIn("BREAK_THE_TAVERN_RPC", proc.stderr)

    def test_cli_mock_exits_zero(self):
        proc = subprocess.run([sys.executable, str(ROOT / "run_attacks.py"), "--mock"],
                              capture_output=True, text=True)
        self.assertEqual(proc.returncode, 0)
        self.assertIn("PASS: 10/10", proc.stdout)
        self.assertIn("BROKEN: 2", proc.stdout)


class TestEvidenceFormat(unittest.TestCase):
    def test_evidence_json_is_mock_and_complete(self):
        results = run_attacks.run_mock()
        out = run_attacks.write_evidence(results)
        data = json.loads(out.read_text())
        self.assertEqual(data["mode"], "mock")
        self.assertIn("MOCK", data["warning"])
        self.assertEqual(data["summary"], {"total": 10, "passed": 10,
                                           "broken": 2, "resisted": 8})
        self.assertEqual(len(data["cases"]), 10)
        for case in data["cases"]:
            self.assertIn(case["verdict"], ("BROKEN", "RESISTED"))
            self.assertIsNone(case["explorer_url"])
            self.assertTrue(case["tx_hash"].startswith("mock-"))
            self.assertEqual(len(case["source_sha256"]), 64)
            self.assertIn("balance_before", case)
            self.assertIn("balance_after", case)

    def test_no_real_tx_hashes_or_explorer_links_anywhere_in_mock_evidence(self):
        # Mock evidence must never contain a plausible live explorer URL.
        results = run_attacks.run_mock()
        run_attacks.write_evidence(results)
        for path in (ROOT / "evidence").glob("*"):
            text = path.read_text()
            self.assertNotIn("gnoscan.io/tx", text)
            self.assertNotIn("onyx.testnets.gno.land/tx", text)


if __name__ == "__main__":
    unittest.main()
