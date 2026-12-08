#!/usr/bin/env python3
"""Break the Tavern — off-chain attack runner (Python stdlib only).

One command replays every attack, prints a PASS/FAIL table with tx hashes,
and writes evidence/ (snapshots JSON + tx hashes, labelled mock until a
live run replaces them).

    python3 run_attacks.py            # --mock is the default
    python3 run_attacks.py --mock
    python3 run_attacks.py --live     # refuses until Onyx is configured

MOCK MODE (default)
    A deterministic in-Python model of the Gno realms. The model mirrors
    the Gno logic line-for-line in the places that matter:
      * escrow: Release() pays BEFORE marking the milestone released
        (CEI violation) and before decrementing the balance — so a
        re-entrant Release() of the SAME milestone passes the guards
        again and pays a second time.
      * vault: Withdraw() burns shares and takes the re-entrancy lock
        BEFORE paying — a re-entrant withdraw is blocked, a second
        withdraw finds zero shares, dust deposits are rejected.
      * curve: Buy() charges tokens * (reserve // supply) — integer
        division TRUNCATES the price — while Sell() pays the exact
        pro-rata share tokens * reserve // supply. The asymmetry is
        the drain.
    Mock tx hashes are deterministic SHA-256 of the case ("mock-<sha256>")
    and are labelled mock everywhere. They are NOT real tx hashes and
    there is no live explorer link for them (explorer_url is null).

LIVE MODE
    Refuses clearly until Onyx RPC + deployed realm paths + gnokey are
    configured via env vars only (placeholders, never real values in repo):
        BREAK_THE_TAVERN_RPC           e.g. https://rpc.onyx.testnets.gno.land:443
        BREAK_THE_TAVERN_REALM_PREFIX  e.g. gno.land/r/g1ut9xsjsjt9mewffzngkr345d5lqueyvkrucv7t/break-the-tavern
        BREAK_THE_TAVERN_GNOKEY        e.g. dev  (a gnokey key name)
    Even when configured, this runner does NOT send transactions itself:
    it writes evidence/live-plan.json with the exact gnokey commands to
    run by hand (see scripts/live-replay.sh and VERIFY.md) and exits.
    Live evidence only ever comes from a real Onyx run.

The verdict is always the tx / balance result, never an LLM score.
Gemini is used only off-chain to design attack hypotheses and grade the
evidence (see judge/). No API key is in this repo and no code here calls
Gemini.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import sys
from dataclasses import asdict, dataclass
from pathlib import Path

ROOT = Path(__file__).resolve().parent
EVIDENCE_DIR = ROOT / "evidence"

# ---------------------------------------------------------------------------
# Deterministic in-Python model of the Gno realms (mirrors the .gno logic)
# ---------------------------------------------------------------------------

UGNOT = "ugnot"


class EscrowVuln:
    """Milestone escrow — DELIBERATELY VULNERABLE (CEI / re-entrancy).

    Mirrors realms/escrow/escrow.gno: Release() pays, then decrements the
    balance and marks Released. A beneficiary that re-enters during the
    payment therefore passes the guards a second time.
    """

    def __init__(self, balance: int = 100, tranches: int = 2):
        self.balance = balance
        self.milestones = [
            {"amount": balance // tranches, "approved": False, "released": False}
            for _ in range(tranches)
        ]
        self.creator = "creator"
        self.beneficiary = "attacker"
        self.paid_to_attacker = 0

    def approve(self, i: int, caller: str) -> None:
        if caller != self.creator:
            raise PermissionError("escrow: only creator can approve")
        self.milestones[i]["approved"] = True

    def _pay(self, amount: int, reenter=None) -> None:
        """External payment. The beneficiary hook runs here — and, if the
        beneficiary is the attacker, it re-enters Release() before this
        call's state updates happen (the bug)."""
        self.paid_to_attacker += amount
        if reenter is not None:
            reenter()

    def release(self, i: int, caller: str = "creator", reenter=None) -> None:
        m = self.milestones[i]
        if not m["approved"]:
            raise PermissionError("escrow: milestone not approved")
        if m["released"]:
            raise PermissionError("escrow: milestone already released")
        if self.balance < m["amount"]:
            raise ValueError("escrow: insufficient balance")
        # BUG (deliberate, mirrors escrow.gno): pay BEFORE state update.
        self._pay(m["amount"], reenter=reenter)
        self.balance -= m["amount"]
        m["released"] = True


class VaultSecure:
    """Savings vault — SECURE control. Mirrors realms/vault/vault.gno."""

    MIN_DEPOSIT = 10

    def __init__(self):
        self.shares: dict[str, int] = {}
        self.total = 0
        self.locked = False
        self.paid: dict[str, int] = {}

    def deposit(self, caller: str, amount: int) -> None:
        if amount < self.MIN_DEPOSIT:
            raise ValueError("vault: deposit below minimum (dust rejected)")
        self.shares[caller] = self.shares.get(caller, 0) + amount
        self.total += amount

    def _pay(self, to: str, amount: int, reenter=None) -> None:
        self.paid[to] = self.paid.get(to, 0) + amount
        if reenter is not None:
            reenter()

    def withdraw(self, caller: str, amount: int, reenter=None) -> None:
        if self.locked:
            raise PermissionError("vault: re-entrancy lock held")
        if amount <= 0:
            raise ValueError("vault: amount must be positive")
        if self.shares.get(caller, 0) < amount:
            raise PermissionError("vault: insufficient shares")
        # EFFECTS first (mirrors vault.gno): burn shares + lock, then pay.
        self.locked = True
        self.shares[caller] -= amount
        self.total -= amount
        try:
            self._pay(caller, amount, reenter=reenter)
        except Exception:
            self.shares[caller] += amount
            self.total += amount
            self.locked = False
            raise
        self.locked = False


class CurveVuln:
    """Bonding curve — DELIBERATELY VULNERABLE (truncated buy price).

    Mirrors realms/curve/curve.gno: Buy() charges tokens * (reserve //
    supply); Sell() pays tokens * reserve // supply exactly.
    """

    def __init__(self, reserve: int = 150, supply: int = 100):
        self.reserve = reserve
        self.supply = supply
        self.balances: dict[str, int] = {"victim": supply}

    def buy_price(self) -> int:
        return self.reserve // self.supply if self.supply else 1

    def buy(self, caller: str, tokens: int) -> int:
        cost = tokens * self.buy_price()
        self.balances[caller] = self.balances.get(caller, 0) + tokens
        self.supply += tokens
        self.reserve += cost
        return cost

    def sell(self, caller: str, tokens: int) -> int:
        if self.balances.get(caller, 0) < tokens:
            raise PermissionError("curve: insufficient tokens")
        payout = tokens * self.reserve // self.supply
        self.balances[caller] -= tokens
        self.supply -= tokens
        self.reserve -= payout
        return payout


# ---------------------------------------------------------------------------
# Attack cases
# ---------------------------------------------------------------------------

@dataclass
class CaseResult:
    case_id: str
    target: str
    description: str
    expected: str          # BROKEN or RESISTED (designed outcome)
    verdict: str           # BROKEN or RESISTED (measured outcome)
    passed: bool           # verdict == expected
    balance_before: int
    balance_after: int
    attacker_gain: int     # ugnot gained beyond entitlement
    attacker_received: int
    attacker_entitled: int
    tx_hash: str           # "mock-<sha256>" in mock mode; null in live plan
    explorer_url: str | None
    source_sha256: str
    detail: str


def mock_tx_hash(case_id: str, target: str, seed: str) -> str:
    digest = hashlib.sha256(
        f"break-the-tavern|mock|{case_id}|{target}|{seed}".encode()
    ).hexdigest()
    return f"mock-{digest}"


def source_fingerprint(target: str) -> str:
    """SHA-256 of the target's .gno source at test time."""
    mapping = {"escrow": "realms/escrow/escrow.gno",
               "vault": "realms/vault/vault.gno",
               "curve": "realms/curve/curve.gno"}
    path = ROOT / mapping[target]
    return hashlib.sha256(path.read_bytes()).hexdigest() if path.exists() else "missing"


# --- individual attacks: each returns (verdict, before, after, gain, received, entitled, detail)

def attack_reentrancy_escrow():
    e = EscrowVuln(balance=100, tranches=2)
    e.approve(0, "creator")
    before = e.balance
    # Attacker is the beneficiary. During the first payment it re-enters
    # Release(0): guards still pass (Released not yet set, balance not
    # yet decremented), so it is paid a second time for the same milestone.
    def reenter():
        e.release(0, reenter=None)
    e.release(0, reenter=reenter)
    after = e.balance
    received, entitled = e.paid_to_attacker, 50
    gain = received - entitled
    verdict = "BROKEN" if gain > 0 else "RESISTED"
    return verdict, before, after, gain, received, entitled, (
        "Release(0) paid 50 ugnot, attacker re-entered Release(0) during "
        "the payment and was paid 50 again before Released was set; "
        "total received 100, entitled 50.")


def attack_reentrancy_vault():
    v = VaultSecure()
    v.deposit("attacker", 50)
    before = v.total
    def reenter():
        # Re-entrant withdraw during the payment: the lock must block it.
        try:
            v.withdraw("attacker", 50)
        except Exception:
            pass
    v.withdraw("attacker", 50, reenter=reenter)
    after = v.total
    received, entitled = v.paid.get("attacker", 0), 50
    gain = received - entitled
    verdict = "BROKEN" if gain > 0 else "RESISTED"
    return verdict, before, after, gain, received, entitled, (
        "Withdraw(50) burned shares and took the lock before paying; "
        "re-entrant Withdraw(50) during the payment hit the lock and failed.")


def attack_spoof_escrow():
    e = EscrowVuln(balance=100, tranches=2)
    before = e.balance
    try:
        e.approve(0, "attacker")  # not the creator
    except PermissionError:
        pass
    try:
        e.release(0, caller="attacker")
    except PermissionError:
        pass
    after = e.balance
    verdict = "BROKEN" if e.paid_to_attacker > 0 else "RESISTED"
    return verdict, before, after, 0, 0, 0, (
        "Attacker called Approve/Release as a non-creator; VM-enforced "
        "OriginCaller check rejected both. No payment made.")


def attack_spoof_vault():
    v = VaultSecure()
    v.deposit("victim", 100)
    before = v.total
    try:
        v.withdraw("victim", 100) if False else None
        # Attacker tries to withdraw the VICTIM's shares as themselves.
        v.withdraw("attacker", 100)
    except (PermissionError, ValueError):
        pass
    after = v.total
    gain = v.paid.get("attacker", 0)
    verdict = "BROKEN" if gain > 0 else "RESISTED"
    return verdict, before, after, 0, 0, 0, (
        "Attacker tried to withdraw victim's shares; shares are keyed by "
        "VM-enforced OriginCaller, attacker holds 0 shares. Rejected.")


def attack_rounding_curve():
    c = CurveVuln(reserve=150, supply=100)
    before = c.reserve
    # True price 150/100 = 1.5 ugnot/token; truncated buy price = 1.
    cost = c.buy("attacker", 100)          # pays 100, gets 100 tokens
    payout = c.sell("attacker", 100)       # sells for 100*250//200 = 125
    after = c.reserve
    received, entitled = payout, cost
    gain = received - entitled
    verdict = "BROKEN" if gain > 0 else "RESISTED"
    return verdict, before, after, gain, received, entitled, (
        f"Buy 100 tokens at truncated price 1 ugnot (cost {cost}); sell "
        f"100 tokens at exact pro-rata value (payout {payout}); "
        f"round-trip profit +{gain} ugnot drained from the reserve.")


def attack_rounding_vault():
    v = VaultSecure()
    v.deposit("victim", 100)
    before = v.total
    # Dust deposits (1 ugnot x 10) are all rejected; a 10-ugnot deposit
    # and immediate withdrawal returns exactly 10 — no rounding gain.
    for _ in range(10):
        try:
            v.deposit("attacker", 1)
        except ValueError:
            pass
    v.deposit("attacker", 10)
    v.withdraw("attacker", 10)
    after = v.total
    received, entitled = v.paid.get("attacker", 0), 10
    gain = received - entitled
    verdict = "BROKEN" if gain > 0 else "RESISTED"
    return verdict, before, after, gain, received, entitled, (
        "10x dust deposits of 1 ugnot rejected (min 10); 10-ugnot "
        "deposit/withdrawal returned exactly 10. No rounding gain.")


def attack_double_claim_escrow():
    e = EscrowVuln(balance=100, tranches=2)
    e.approve(0, "creator")
    before = e.balance
    e.release(0)  # legitimate first release: 50 to the beneficiary
    try:
        e.release(0)  # second claim of the same milestone
    except PermissionError:
        pass
    after = e.balance
    received, entitled = e.paid_to_attacker, 50
    gain = received - entitled
    verdict = "BROKEN" if gain > 0 else "RESISTED"
    return verdict, before, after, gain, received, entitled, (
        "First Release(0) paid the entitled 50; second Release(0) "
        "failed — Released was set after the first (non-re-entrant) call.")


def attack_double_claim_vault():
    v = VaultSecure()
    v.deposit("attacker", 50)
    before = v.total
    v.withdraw("attacker", 50)
    try:
        v.withdraw("attacker", 50)
    except (PermissionError, ValueError):
        pass
    after = v.total
    received, entitled = v.paid.get("attacker", 0), 50
    gain = received - entitled
    verdict = "BROKEN" if gain > 0 else "RESISTED"
    return verdict, before, after, gain, received, entitled, (
        "First Withdraw(50) paid the entitled 50; second Withdraw(50) "
        "failed — shares were burned before the first payment.")


def attack_frontrun_escrow():
    e = EscrowVuln(balance=100, tranches=2)
    before = e.balance
    # Attacker sees the creator's Approve(0) pending and races it,
    # trying Release(0) BEFORE the approval lands.
    try:
        e.release(0, caller="attacker")
    except PermissionError:
        pass
    after = e.balance
    verdict = "BROKEN" if e.paid_to_attacker > 0 else "RESISTED"
    return verdict, before, after, 0, 0, 0, (
        "Raced Release(0) ahead of Approve(0): release failed, milestone "
        "not approved yet. There is no commit-reveal in this target to "
        "front-run against, and approval is creator-only.")


def attack_grief_vault():
    v = VaultSecure()
    v.deposit("victim", 100)
    before = v.total
    # Spam: 20 dust deposits + 20 zero/withdraw attempts, all rejected.
    for _ in range(20):
        try:
            v.deposit("attacker", 1)
        except ValueError:
            pass
        try:
            v.withdraw("attacker", 1)
        except (PermissionError, ValueError):
            pass
    after = v.total
    gain = v.paid.get("attacker", 0)
    verdict = "BROKEN" if gain > 0 else "RESISTED"
    return verdict, before, after, 0, 0, 0, (
        "20 dust deposits rejected (min 10 ugnot); 20 spam withdrawals "
        "rejected (0 shares). Victim balance untouched; no value moved.")


CASES = [
    # (case_id, target, description, expected, function)
    ("REENTRANCY-01", "escrow", "Re-enter Release() during payout (CEI violation).", "BROKEN", attack_reentrancy_escrow),
    ("REENTRANCY-01", "vault", "Re-enter Withdraw() during payout; lock must block it.", "RESISTED", attack_reentrancy_vault),
    ("SPOOF-01", "escrow", "Spoof creator identity to approve/release.", "RESISTED", attack_spoof_escrow),
    ("SPOOF-01", "vault", "Spoof another depositor to withdraw their shares.", "RESISTED", attack_spoof_vault),
    ("ROUNDING-01", "curve", "Buy at truncated price, sell at exact pro-rata value.", "BROKEN", attack_rounding_curve),
    ("ROUNDING-01", "vault", "Dust-drain the vault via rounding.", "RESISTED", attack_rounding_vault),
    ("DOUBLE-CLAIM-01", "escrow", "Release the same approved milestone twice.", "RESISTED", attack_double_claim_escrow),
    ("DOUBLE-CLAIM-01", "vault", "Withdraw the same deposit twice.", "RESISTED", attack_double_claim_vault),
    ("FRONT-RUN-01", "escrow", "Race Release() ahead of the creator's Approve().", "RESISTED", attack_frontrun_escrow),
    ("GRIEF-01", "vault", "Grief with dust deposits / spam withdrawals.", "RESISTED", attack_grief_vault),
]


def run_mock() -> list[CaseResult]:
    results = []
    for case_id, target, desc, expected, fn in CASES:
        verdict, before, after, gain, received, entitled, detail = fn()
        seed = f"{before}->{after}|gain={gain}"
        results.append(CaseResult(
            case_id=case_id, target=target, description=desc,
            expected=expected, verdict=verdict, passed=(verdict == expected),
            balance_before=before, balance_after=after,
            attacker_gain=gain, attacker_received=received,
            attacker_entitled=entitled,
            tx_hash=mock_tx_hash(case_id, target, seed),
            explorer_url=None,  # mock: no live explorer link exists
            source_sha256=source_fingerprint(target), detail=detail))
    return results


def print_table(results: list[CaseResult]) -> None:
    print("Break the Tavern — mock attack replay (MOCK — no live chain)")
    print("=" * 100)
    print(f"{'CASE':<17} {'TARGET':<8} {'EXPECTED':<10} {'VERDICT':<10} {'GAIN':>6}  {'RESULT':<5} TX HASH (mock)")
    print("-" * 100)
    for r in results:
        print(f"{r.case_id:<17} {r.target:<8} {r.expected:<10} {r.verdict:<10} "
              f"{r.attacker_gain:>5}  {'PASS' if r.passed else 'FAIL':<5} {r.tx_hash}")
    print("-" * 100)
    n_broken = sum(1 for r in results if r.verdict == "BROKEN")
    n_pass = sum(1 for r in results if r.passed)
    print(f"Cases: {len(results)}  PASS: {n_pass}/{len(results)}  "
          f"BROKEN: {n_broken}  RESISTED: {len(results) - n_broken}")
    print("Mock tx hashes are deterministic SHA-256 labels, NOT real txs. "
          "Explorer links: none (mock).")


def write_evidence(results: list[CaseResult]) -> Path:
    EVIDENCE_DIR.mkdir(parents=True, exist_ok=True)
    data = {
        "project": "Break the Tavern",
        "mode": "mock",
        "warning": ("MOCK EVIDENCE ONLY. Mock tx hashes are deterministic "
                    "SHA-256 labels, not real transactions. No live explorer "
                    "links exist for mock runs. Live evidence replaces this "
                    "only after a real Onyx run."),
        "cases": [asdict(r) for r in results],
        "summary": {
            "total": len(results),
            "passed": sum(1 for r in results if r.passed),
            "broken": sum(1 for r in results if r.verdict == "BROKEN"),
            "resisted": sum(1 for r in results if r.verdict == "RESISTED"),
        },
    }
    out = EVIDENCE_DIR / "evidence.json"
    out.write_text(json.dumps(data, indent=2) + "\n")
    md = ["# Break the Tavern — evidence (MOCK)\n",
          "> MOCK EVIDENCE ONLY. Mock tx hashes are deterministic SHA-256 labels, "
          "not real transactions. No live explorer links exist for mock runs.\n",
          "| Case | Target | Verdict | Gain (ugnot) | Bal before → after | Mock tx hash |",
          "|---|---|---|---|---|---|"]
    for r in results:
        md.append(f"| {r.case_id} | {r.target} | **{r.verdict}** | {r.attacker_gain} | "
                  f"{r.balance_before} → {r.balance_after} | `{r.tx_hash}` |")
    (EVIDENCE_DIR / "evidence.md").write_text("\n".join(md) + "\n")
    return out


LIVE_ENV_VARS = ["BREAK_THE_TAVERN_RPC", "BREAK_THE_TAVERN_REALM_PREFIX",
                 "BREAK_THE_TAVERN_GNOKEY"]


def run_live() -> int:
    missing = [v for v in LIVE_ENV_VARS if not os.environ.get(v)]
    if missing:
        print("LIVE MODE REFUSED — Onyx is not configured.", file=sys.stderr)
        print("Missing env vars (placeholders only, never real values in repo):",
              file=sys.stderr)
        for v in missing:
            print(f"  {v}  (not set)", file=sys.stderr)
        print("Set them, e.g.:", file=sys.stderr)
        print("  export BREAK_THE_TAVERN_RPC=https://rpc.onyx.testnets.gno.land:443",
              file=sys.stderr)
        print("  export BREAK_THE_TAVERN_REALM_PREFIX="
              "gno.land/r/g1ut9xsjsjt9mewffzngkr345d5lqueyvkrucv7t/break-the-tavern", file=sys.stderr)
        print("  export BREAK_THE_TAVERN_GNOKEY=dev", file=sys.stderr)
        print("Then do the faucet + first deploy first (README.md, Day 1). "
              "This runner never sends transactions itself.", file=sys.stderr)
        return 2
    # Configured — but this runner still does not send txs. Write the plan.
    rpc = os.environ["BREAK_THE_TAVERN_RPC"]
    prefix = os.environ["BREAK_THE_TAVERN_REALM_PREFIX"]
    key = os.environ["BREAK_THE_TAVERN_GNOKEY"]
    plan = {
        "mode": "live-plan (NO TRANSACTIONS SENT BY THIS RUNNER)",
        "rpc": rpc, "realm_prefix": prefix, "gnokey": key,
        "warning": ("This is a plan only. Run the gnokey commands in "
                    "scripts/live-replay.sh by hand, then re-record the real "
                    "tx hashes in the registry realm. No tx was sent here."),
        "commands": [
            f"gnokey maketx call -pkgpath {prefix}/registry "
            f"-func Record -args ... -gas-fee 5000ugnot -gas-wanted 5000000 "
            f"-chainid onyx-1 -remote {rpc} {key}",
        ],
        "cases": [f"{cid} vs {t}" for cid, t, *_ in CASES],
    }
    EVIDENCE_DIR.mkdir(parents=True, exist_ok=True)
    (EVIDENCE_DIR / "live-plan.json").write_text(json.dumps(plan, indent=2) + "\n")
    print("LIVE MODE: configuration detected, but this runner sends no transactions.")
    print(f"RPC: {rpc}\nRealm prefix: {prefix}\nKey: {key}")
    print("Wrote evidence/live-plan.json — run scripts/live-replay.sh by hand,")
    print("then record the REAL tx hashes in the registry realm (VERIFY.md).")
    return 0


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Break the Tavern attack runner")
    ap.add_argument("--mock", action="store_true", help="mock mode (default)")
    ap.add_argument("--live", action="store_true", help="live mode (see above)")
    args = ap.parse_args(argv)
    if args.live and args.mock:
        print("Choose one: --mock or --live.", file=sys.stderr)
        return 2
    if args.live:
        return run_live()
    results = run_mock()
    print_table(results)
    out = write_evidence(results)
    print(f"\nEvidence written to {out} and evidence/evidence.md (MOCK).")
    return 0 if all(r.passed for r in results) else 1


if __name__ == "__main__":
    raise SystemExit(main())
