# Break the Tavern

**An on-chain adversarial execution harness for hackathon money realms — it proves, with real transactions, whether a money-handling realm can actually be broken, and publishes the evidence where a judge can re-run it in 3 minutes.**

Gnome Tavern Hackathon (Gno.land, DoraHacks) — deadline **18 Dec 2026, 01:00 UTC**. Solo entry. No "Gno" prefix in the name (per the rules).

## The problem, in plain English

Lots of hackathon projects *say* their vault, escrow, or bonding curve is safe. Three kinds of proof already exist in this hackathon — and none of them actually tries to break anything:

- **WardScan** proves *statically* that code contains a risky pattern.
- **RealmQuality** proves a *repo* has tests.
- **Arena of Realms** proves a *game* resists cheating.

Nobody proves that a vault/escrow/bonding curve can or cannot be **drained by an attacker realm, with balances before/after and tx hashes**. That is the gap this project fills. It does not copy any of those three: it executes attacks against money-handling realms and records measured exploit / no-exploit evidence.

## What it does

- **Three target clones — our own, labelled test instances, named by pattern not by person.** We attack ONLY our own clones. We never attack other builders' live realms.
  | Target | Pattern | Label | Expected result |
  |---|---|---|---|
  | `realms/escrow/` | Milestone escrow | **DELIBERATELY VULNERABLE** — re-entrancy / checks-effects-interactions violation: `Release()` pays before marking the milestone released, so the beneficiary re-enters `Release()` for the same milestone and is paid twice. | **BROKEN, +50 ugnot** (100 received, 50 entitled) |
  | `realms/curve/` | Bonding curve / simple vault | **DELIBERATELY VULNERABLE** — rounding / truncated buy price: `Buy()` charges `tokens * (reserve // supply)` (integer division truncates 1.5 → 1), `Sell()` pays the exact pro-rata value. Buy cheap, sell at true value. | **BROKEN, +25 ugnot** (buy 100 for 100, sell for 125; reserve 150 → 125) |
  | `realms/vault/` | Savings vault | **SECURE (control)** — shares burned + re-entrancy lock before payment, min deposit 10 ugnot (dust rejected), no rounding-up, caller identity VM-enforced. | **RESISTED** — all attacks fail |
- **Attacker library** (`realms/attacker/`): six named attack cases, ten target/case combinations — re-entrancy (REENTRANCY-01), caller-spoofing (SPOOF-01), rounding/dust drain (ROUNDING-01), double-claim (DOUBLE-CLAIM-01), front-running (FRONT-RUN-01), griefing (GRIEF-01).
- **Verdict registry** (`realms/registry/`): append-only on-chain record of target, attack, verdict **BROKEN** or **RESISTED**, tx hash, balances before/after, attacker gain, and SHA-256 fingerprint of the target source at test time. A gnoweb `Render()` leaderboard shows grade, broken/not broken, and the exact tx.
- **Reusable guard library** (`p/guard/`): the checks-effects-interactions order + re-entrancy lock that the secure vault uses — the "what good looks like" counterpart, importable by other projects.
- **Off-chain runner** (`run_attacks.py`, Python stdlib only): one command replays every attack, prints a PASS/FAIL table with tx hashes, writes `evidence/` (snapshots JSON + tx hashes).

## Mock result (what the runner proves today)

```
Break the Tavern — mock attack replay (MOCK — no live chain)
CASE              TARGET   EXPECTED   VERDICT    GAIN  RESULT TX HASH (mock)
REENTRANCY-01     escrow   BROKEN     BROKEN       50  PASS   mock-<sha256>
REENTRANCY-01     vault    RESISTED   RESISTED      0  PASS   mock-<sha256>
SPOOF-01          escrow   RESISTED   RESISTED      0  PASS   mock-<sha256>
SPOOF-01          vault    RESISTED   RESISTED      0  PASS   mock-<sha256>
ROUNDING-01       curve    BROKEN     BROKEN       25  PASS   mock-<sha256>
ROUNDING-01       vault    RESISTED   RESISTED      0  PASS   mock-<sha256>
DOUBLE-CLAIM-01   escrow   RESISTED   RESISTED      0  PASS   mock-<sha256>
DOUBLE-CLAIM-01   vault    RESISTED   RESISTED      0  PASS   mock-<sha256>
FRONT-RUN-01      escrow   RESISTED   RESISTED      0  PASS   mock-<sha256>
GRIEF-01          vault    RESISTED   RESISTED      0  PASS   mock-<sha256>
Cases: 10  PASS: 10/10  BROKEN: 2  RESISTED: 8
```

Full table with exact hashes: run it yourself (below). Mock tx hashes are deterministic SHA-256 labels (`mock-<sha256>`), **not real txs** — there are no live explorer links for mock runs, and none are faked. Live evidence replaces mock evidence only after a real Onyx run.

## How to run (mock, 3 minutes, no chain, no key)

```bash
python3 run_attacks.py            # --mock is the default
python3 -m unittest discover -s tests -v
```

`--mock` uses a deterministic in-Python model of the Gno realms that mirrors the Gno logic in the places that matter (CEI order in escrow/vault, truncated buy price in curve). See the docstring at the top of `run_attacks.py` for the exact mirroring.

```bash
python3 run_attacks.py --live    # refuses until Onyx is configured (see below)
```

## Day 1: faucet + first deploy (do this FIRST, before writing more code)

This is the step that has actually blocked hackathon builders for days. Do it on day 1.

1. **Install the toolchain** (one install gives `gno`, `gnokey`, `gnodev`):
   ```bash
   curl -fsSL https://raw.githubusercontent.com/gnolang/gno/master/misc/install.sh | sh
   ```
   **GNOROOT quirk:** prebuilt binaries look for a compiled-in `/__w/gno/gno` path that does not exist. Point `GNOROOT` at a matching v1.8.0/v1.8.1 source checkout, e.g. `export GNOROOT=$HOME/gno` after cloning that version.
2. **Create a key:** `gnokey add dev`
3. **Faucet — human step, in a browser:** go to **https://faucet.gno.land** and solve the **hCaptcha**. The drip API without a captcha token is rejected (`"invalid captcha request"`). You get 100/200/300 GNOT per claim — far more than enough (deploy ≈ 0.005–0.32 GNOT + gas); the problem is the human step, not the amount. No API key, no script, no shortcut exists for this.
4. **Realm-path address:** `g1ut9xsjsjt9mewffzngkr345d5lqueyvkrucv7t` is the real deploy address and is already substituted in all files — it is not a placeholder. (`scripts/deploy.sh` reads `GNO_ADDR`.)
5. **First deploy (smoke test, before the "real" code):** deploy the counter example or just `p/guard` first to prove the whole path works:
   ```bash
   export GNO_ADDR=g1...your-address...
   bash scripts/deploy.sh
   ```
   Then check it renders at `https://latest.testnets.gno.land/r/<your-g1>/break-the-tavern/registry`.
6. **Traps:**
   - **Gas fee must be in `ugnot`, not `gnot`, and must cover the gas wanted.** A `gnot` fee is compared against a zero gnot balance and fails "insufficient funds" even with 100 GNOT in the account. The chain charges **1 ugnot per 1000 gas**, so `--gas-wanted 40000000` needs 40000 ugnot — deploy with `-gas-fee 50000ugnot` (headroom included).
   - **Packages need tens of millions of gas** — one package needed ~20.7M gas. Use `--gas-wanted 40000000`. First call on a realm needs ~3.6M gas (cold load).
   - **Packages are immutable** — a new version is a new path (e.g. `guard2`). Realm paths live under your own g1 address.
   - Deploy deposit ≈ 0.7 GNOT at 100 ugnot/byte for ~7 KB of code.
   - Testnet: Onyx, chain-id `onyx-1`, RPC `https://rpc.onyx.testnets.gno.land:443`, explorer `https://onyx.testnets.gno.land`.

## Live replay (after deploy)

```bash
export BREAK_THE_TAVERN_RPC=https://rpc.onyx.testnets.gno.land:443
export BREAK_THE_TAVERN_REALM_PREFIX=gno.land/r/<your-g1>/break-the-tavern
export BREAK_THE_TAVERN_GNOKEY=dev
python3 run_attacks.py --live   # writes evidence/live-plan.json; sends NO txs
bash scripts/live-replay.sh     # run the gnokey calls by hand
```

After each live call, copy the **real** tx hash and record it in the registry realm (`Record()`). Then re-run the Gemini evidence grading (`judge/checklist.md`). Live evidence only ever comes from a real Onyx run — this repo contains none yet.

## Gno tests

```bash
gno test ./...     # requires the gno toolchain
```

Gno test files: `realms/escrow/escrow_test.gno` (3 tests), `realms/vault/vault_test.gno` (5), `realms/curve/curve_test.gno` (3), `realms/attacker/attacker_test.gno` (3), `realms/registry/registry_test.gno` (4) — **18 Gno tests total**. Note: the escrow and curve tests document the deliberate vulnerabilities — they PASS against the vulnerable code (proving the bug exists) and must FAIL against a fixed target. That is the point.

Gno tests: 18/18 PASS on Gno v1.8.1 (GNOROOT=/root/gno), run 2026-12-08 on this machine — attacker 3, vault 5, registry 4, curve 3, escrow 3. Python tests: 14/14. Mock runner: 10/10, 2 BROKEN / 8 RESISTED.

## Gemini judge usage (documented, not a black box)

Gemini is used **only** to (a) design attack hypotheses and (b) grade the evidence — reviewing the test suite for missing cases and grading README claims against txs. It is disclosed here and in `judge/`. The **verdict itself is always the on-chain tx result, never an LLM score**. If Gemini disagrees with a tx, the tx wins.

- `judge/prompt.md` — the exact prompts (attack-hypothesis review + evidence grading).
- `judge/checklist.md` — the manual checklist the user runs in Gemini.
- No API key in the repo, no code calls Gemini.

## Field context (from the field check, 8 Dec 2026)

304 builds / 594 hackers on DoraHacks; $40,000 in GNOT total ($10,000 upfront across 16 winners: 1st $2,000, 2nd $1,000, 14× $500; up to $30,000 retention that is very hard to earn — budget for $0). Judging: technical 40%, user appeal 20%, creativity 20%, docs/demo 20%. Honest win chance for a complete, deployed, video'd entry: top-16 ≈ 20–30%, 1st <5%. Nigeria is not excluded; KYC is winners-only (by 22 Dec). Full field-check report: `~/workspace/research_notes/gnome-tavern-field-check-20261208-0007/report.md` (not in this repo).

## Verify

See `VERIFY.md` — the 3-minute judge verification guide.

## Submission

See `SUBMISSION.md` — the DoraHacks checklist. Do not submit until the live Onyx deploy + demo video exist.

## Limits (honest)

- **Live deploy: 2026-12-08 ~03:42 WAT on Onyx testnet (chain-id `onyx-1`).** Deploy txs, all six packages:
  - guard: `pkkgcJ4tV/5V+R/eWy5/7KiCiMWIOzcQOC+DYLyXh8Y=` — height 1702665
  - escrow: `wlhD1miYjeB6V+QNbqOOYdbcHq+r/n0dwSiiGGG0CN8=` — height 1702682
  - vault: `z5kFqekn5MrXkJNag+t1xKXd/a9AaFjPNYYyq5hnv0E=` — height 1702684
  - curve: `jfwwXcuiW38CpDwwpZ/Ea29UkBPKclFxqqFow7cNj9c=` — height 1702713
  - attacker: `p3NZHoHAO4qXYbiq7UOsMIurotQE5aihMEVEXbsjSew=` — height 1702751
  - registry: `lPuKO5cQqaKALHGgBgPE3BRA3j/5xJacjPnHLT6Z+wc=` — height 1702766
  - Registry: https://latest.testnets.gno.land/r/g1ut9xsjsjt9mewffzngkr345d5lqueyvkrucv7t/break-the-tavern/registry
  - Status at time of writing: deployed, waiting for the package approver to enable it ("Not Yet Enabled"). Live replay has NOT run yet — no live verdicts recorded yet, mock evidence is still labelled mock.
- Gno code is compiled and tested on Gno v1.8.1 (18/18 tests pass); the single integration point to re-check on chain is the banker call (`pay()` in each target).
- The mock model mirrors the accounting logic, not the full Gno VM (cross-realm calls, banker, gas). A live run could surface VM behaviour the mock does not model — that is exactly what the live replay is for.
- Front-running is modelled only as racing an approval (no commit-reveal exists in these targets); a real mempool front-run on a live curve is out of scope for this harness.
- No secrets, no fake tx hashes, no fake explorer links anywhere in this repo.
