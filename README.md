# Break the Tavern

**Tested by Break the Tavern** — an on-chain adversarial execution harness that proves, with real transactions, whether a money-handling Gno realm can actually be broken.

Gnome Tavern Hackathon (Gno.land, DoraHacks) — deadline **18 Dec 2026, 01:00 UTC**. Solo entry. No "Gno" prefix in the name (per the rules).

## 1. Customer

**Gno builders deploying money-handling realms to mainnet** — milestone escrows, savings vaults, bonding curves, staking and payment-split realms that hold user funds.

**The pain: an exploit or fund loss before launch.** Passing unit tests and a clean static scan do not answer the question every depositor asks — *can an attacker actually drain this realm?* The funds are at risk the moment the realm goes live, and a post-launch incident is unrecoverable.

## 2. Offer / business

- **Paid adversarial testing, per realm deployment or upgrade.** Each run attacks a labelled clone of the realm with the named attack library (re-entrancy, caller-spoofing, rounding/dust, double-claim, front-running, griefing), measures balances before/after, and records a BROKEN or RESISTED verdict with the proof tx.
- **Repeat runs per change.** Every deployment or upgrade gets a fresh run; each verdict carries the target's source SHA-256 fingerprint, so a re-run after a fix ties the new verdict to the exact code tested.
- **Public verdict registry as a trust signal.** Verdicts are appended to a permissionless on-chain registry with a gnoweb leaderboard. A builder can point depositors or judges at the registry row and the real tx — the verdict is the on-chain tx result, never an LLM score.
- **Honest status: no users and no revenue yet.** Nobody has paid for a run. Pricing, demand and the go-to-market are unvalidated hypotheses; what exists is the working harness and the live proof in section 3, not traction.

## 3. Live proof (Onyx testnet, replayed 2026-12-14)

**10 named cases, 10 distinct proof transactions: 1 BROKEN / 9 RESISTED**, all against our own cloned targets on Onyx testnet (`onyx-1`). Registry readback: **`Verdicts: 11 — BROKEN: 1, RESISTED: 10`** = **10 named live cases + 1 duplicate Case 8 `Record()` row** (disclosed below).

- **On-chain registry leaderboard:** https://onyx.testnets.gno.land/r/g1ut9xsjsjt9mewffzngkr345d5lqueyvkrucv7t/break-the-tavern/registry
- **Full ledger (every tx hash, height and revert payload):** [`evidence/live-evidence.md`](evidence/live-evidence.md)

| Target | Attack | Live verdict | Gain (ugnot) | Bal before → after | Proof tx |
|---|---|---|---|---|---|
| escrow | REENTRANCY-01 | **RESISTED** | 0 | 100 → 50 | `EjprPWBamAm0ny4MIdiIzakRnqBQoVYfUPuDd7Pf/vE=` |
| escrow | DOUBLE-CLAIM-01 | **RESISTED** | 0 | 50 → 50 | `2nKD4jZRyif+l9W8vhESW5DrqFPdRT1Cr/+40i+JeXY=` |
| escrow | FRONT-RUN-01 | **RESISTED** | 0 | 50 → 50 | `WyQpCcApdTZIUe82s+MqrmYFavZVpQF2Np13hteEbKA=` |
| vault | ROUNDING-01 | **RESISTED** | 0 | 0 → 0 | `z0OxesyjJWehFMthrqM4efjCXiW8xeiI4dakAslAZ08=` |
| vault | GRIEF-01 | **RESISTED** | 0 | 0 → 0 | `nljk5lrx5fpzkwM5rWSTmvKFiciIp60kxsFB5ixv+40=` |
| curve | ROUNDING-01 | **BROKEN** | **25** | 150 → 125 | `oAsbyQbd+Ae/qwCgCMuHr2dS1thgvr5jWOS0/SEbeEg=` |
| vault | REENTRANCY-01 | **RESISTED** | 0 | 50 → 0 | `NRUOmFLBefvd+T4pV5ZMwn1eqd7tzCeRKp9MWCkBb6g=` |
| vault | DOUBLE-CLAIM-01 | **RESISTED** | 0 | 50 → 0 | `oVGwTlwRqaopnboR9e1pDhJuwh0ixcdPgpVm3umr+EU=` |
| escrow | SPOOF-01 | **RESISTED** | 0 | 50 → 50 | `HkB1lTn0LREJWRZ7ADpfO/uGfIiOEn04i/dlIvH3DyY=` |
| vault | SPOOF-01 | **RESISTED** | 0 | 50 → 50 | `QoXLU2Iypen3mv/NfBj8zUu6uyD02SvvVhCZqnUKxGU=` |

**Duplicate-row disclosure.** The registry is append-only and has no delete. The Case 8 `Record()` call was submitted twice, so the `vault | DOUBLE-CLAIM-01 | RESISTED` row appears twice with identical fields and proof tx `oVGwTlwRqaopnboR9e1pDhJuwh0ixcdPgpVm3umr+EU=`. The duplicate landed at height **1864228** (found via `block_results`: 1076-byte registry storage deposit) and the pasted tx `G+dtyGRahZbBJq3zb73CyqVDCNqfkt6qxjbPpNTeiE0=` at height **1864244**. Honest count: **11 rows = 10 named live cases + 1 accidental duplicate**; no other row is duplicated and no verdict conflicts. The leaderboard's `RESISTED: 10` is therefore 9 named RESISTED cases + 1 duplicate.

**Live vs mock (honest).** The mock model expects 2 BROKEN (+50 escrow, +25 curve) and 8 RESISTED; the live chain produced **1 BROKEN (curve, +25 ugnot)** and **9 RESISTED**. The escrow `Release()` CEI bug is still in the code, but Gno v1.8.1's banker does not invoke a recipient receive hook, so re-entry cannot fire as an in-payout callback — the live attempt is the sequential second `Release(0)`, which reverts `escrow: milestone already released` (recorded RESISTED, gain 0). The two SPOOF-01 attempts were signed by a second key (`probe`, `g1qzvltyvvum6lalw27jkpkymkmf4wyzywuy5udx`): VM-enforced caller identity rejected both, and `probe` filed those two verdicts itself, showing the registry is permissionless. The live curve target is `realms/curve3/` — see the curve → curve2 → curve3 story below.

## 4. Shareable verdict badge / report example

A verdict can be pasted into a builder's README, announcement or submission. Plain Markdown — no image service, no API key, no account. Example for the live BROKEN verdict:

> **Tested by Break the Tavern** — ROUNDING-01 on `curve`: **BROKEN**, attacker gain **+25 ugnot**
> Balances 150 → 125 ugnot · Source SHA-256 `ccc4bed0d420c3f4e462c92f7a63da24fc0ef4613a968157c9982eb44c988717`
> Proof tx `oAsbyQbd+Ae/qwCgCMuHr2dS1thgvr5jWOS0/SEbeEg=` · [registry leaderboard](https://onyx.testnets.gno.land/r/g1ut9xsjsjt9mewffzngkr345d5lqueyvkrucv7t/break-the-tavern/registry)

Example for a live RESISTED verdict:

> **Tested by Break the Tavern** — ROUNDING-01 on `vault`: **RESISTED**, attacker gain **0 ugnot**
> Balances 0 → 0 ugnot · Source SHA-256 `ad28460dafc448949e585338d73b7dc37f7b06ba14529b4b80641341059cc650`
> Proof tx `z0OxesyjJWehFMthrqM4efjCXiW8xeiI4dakAslAZ08=` · [registry leaderboard](https://onyx.testnets.gno.land/r/g1ut9xsjsjt9mewffzngkr345d5lqueyvkrucv7t/break-the-tavern/registry)

Report template (one verdict row = one report):

```markdown
> **Tested by Break the Tavern** — <ATTACK> on `<target>`: **<BROKEN|RESISTED>**, attacker gain **<n> ugnot**
> Balances <before> → <after> ugnot · Source SHA-256 `<64-hex>`
> Proof tx `<base64 tx hash>` · Registry <leaderboard link>
```

Every field comes from the on-chain `Record()` row; the proof tx resolves on Onyx. A BROKEN badge means an attacker realm measurably gained ugnot beyond entitlement; RESISTED means the attack produced no gain.

## 5. Builder CTA — submit your own realm clone for testing

Have a money-handling realm you want tested? Submit a clone, not your live realm:

1. **Fork this repo** and add a labelled clone of your realm under `realms/<your-target>/` (same layout as `realms/vault/`: `gnomod.toml` + `<name>.gno`). Name it by pattern, not by person.
2. **Wire the attack cases:** add your target to the six attack cases in `realms/attacker/` and to the deterministic model in `run_attacks.py`, plus Gno tests that assert the expected BROKEN/RESISTED outcome.
3. **Run it locally:** `python3 run_attacks.py` (mock replay) and `gno test ./...` (Gno tests) must be green before anything is deployed.
4. **Deploy the clone to Onyx testnet, run the attack txs, and `Record()` each verdict** (target, attack, result, proof tx, balances before/after, gain, source SHA-256) to the registry — or open a PR/issue with the clone and its test plan.

**External realms: permission only.** We test your own clone of your own realm. To test a realm you do not own, get explicit permission from its owner first; we never attack other builders' live realms or anyone's mainnet funds without permission, and no testnet run in this repo targeted a third party. Today all testing is on testnet — do not point this at mainnet funds.

## 6. Honest limits

- **Own clones only.** Every live verdict is against our own cloned targets, not third-party or production code. The results prove the harness and the pattern; they are not an audit of anyone else's realm.
- **Sequential re-entry caveat.** Escrow's CEI bug is real in the code and reproduces in the mock (+50 ugnot), but Gno v1.8.1's banker does not fire a recipient receive hook, so live re-entry is the sequential second `Release(0)` which reverts `escrow: milestone already released`. The live escrow verdict is RESISTED, gain 0 — not the mock's +50.
- **Testnet only (Onyx, `onyx-1`).** No mainnet deployment and no real funds; all ugnot is testnet. Two earlier curve deploys (`curve`, `curve2`) each hold 100 stranded testnet ugnot with no withdraw path, disclosed in `evidence/live-evidence.md`.
- **Registry has 11 rows for 10 named cases** because Case 8's `Record()` was submitted twice; the registry is append-only with no delete, and the duplicate is disclosed above.
- **Mock != live.** The mock mirrors accounting logic, not the Gno VM (cross-realm calls, banker, gas). Live divergences are recorded rather than back-fitted, and the live curve target is `curve3`.
- **No users, no revenue, no mainnet.** The offer in section 2 is a proposal backed by the working harness and live proof, not a claim of customers or income.

## What it does

- **Three target clones — our own, labelled test instances, named by pattern not by person.** We attack ONLY our own clones. We never attack other builders' live realms.
  | Target | Pattern | Label | Expected result |
  |---|---|---|---|
  | `realms/escrow/` | Milestone escrow | **DELIBERATELY VULNERABLE** — re-entrancy / checks-effects-interactions violation: `Release()` pays before marking the milestone released, so the beneficiary re-enters `Release()` for the same milestone and is paid twice. | **BROKEN, +50 ugnot** (100 received, 50 entitled) |
  | `realms/curve/` | Bonding curve / simple vault | **DELIBERATELY VULNERABLE** — rounding / truncated buy price: `Buy()` charges `tokens * (reserve // supply)` (integer division truncates 1.5 → 1), `Sell()` pays the exact pro-rata value. Buy cheap, sell at true value. | **BROKEN, +25 ugnot** (buy 100 for 100, sell for 125; reserve 150 → 125) |
  | `realms/vault/` | Savings vault | **SECURE (control)** — shares burned + re-entrancy lock before payment, min deposit 10 ugnot (dust rejected), no rounding-up, caller identity VM-enforced. | **RESISTED** — all attacks fail |

  The "Expected result" column is the **mock model's** designed outcome. On the live Onyx replay the curve target is `realms/curve3/` (same vulnerable pricing, payment-enforcing `Buy`) and the escrow re-entrancy attempt resolves to RESISTED because v1.8.1 has no receive hook — see section 3, "Live replay details" and [`evidence/live-evidence.md`](evidence/live-evidence.md).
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

Full table with exact hashes: run it yourself (below). Mock tx hashes are deterministic SHA-256 labels (`mock-<sha256>`), **not real txs** — there are no live explorer links for mock runs, and none are faked.

## Live replay details

### curve → curve2 → curve3 deployment story

The live `curve` verdict used **`realms/curve3/`**, the third deploy of the same deliberately vulnerable pricing logic:

1. **`realms/curve` (v1)** — `Seed` was non-crossing, so `MsgCall` cannot call it (`function Seed is non-crossing and cannot be called with MsgCall`), and Onyx's `run_submitters` allowlist blocks `MsgRun`. The curve could never be seeded to 150/100 live. Its realm bank received 100 ugnot (tx `ZN1zum1Z00ZAhy3qj6ri0yBAS5PGPtvA7YrvcQVT0n4=`, h1846447) with no withdraw path — stranded, disclosed.
2. **`realms/curve2`** — added a crossing `Seed(cur realm, ...)`; deployed (tx `pPjpHwAg/jF7YCzeyIv7QdVRr5NS+0YhnVLQx/KbbK4=`, h1846779) and seeded 150/100 live (tx `lM25I+s/QSx62fDyMs8FO69FKPLlbbkL1C7lj17/hsM=`, h1846832). But `Buy` still never read the send envelope, so a coin-carrying MsgCall was rejected (`UnobservedSendError`); curve2 could not take payment. Its bank also holds 100 stranded ugnot (tx `pPvoXCuQ5EghGsyT7ugnjf5elUgnqC6fes663RSX8l4=`, h1846816) — disclosed.
3. **`realms/curve3`** — canonical live curve target. Only addition: `Buy` reads `unsafe.OriginSend()` and requires `paid >= tokens * BuyPrice()`. The vulnerable pricing (truncated `reserve / supply` on Buy, exact pro-rata on Sell) is identical to `realms/curve`. Deployed (tx `oJvnmJs1L7RgR0UGzYjTACJIQO9URBwj3z4qMZ0WS9c=`, h1846894), funded, seeded 150/100, then Buy(100) for 100 ugnot and Sell(100) for 125 ugnot — +25 ugnot drain recorded BROKEN.

### Live evidence files

`evidence/live-evidence.md` holds the complete live ledger: realm addresses, all 11 registry rows, per-case tx sequences with hashes/heights/reverts (Cases 1–10), the curve deployment story and the duplicate-row disclosure. Live evidence is kept strictly separate from the mock files (`evidence/evidence.json`, `evidence/evidence.md`), which stay labelled MOCK.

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
   Then check it renders at `https://onyx.testnets.gno.land/r/<your-g1>/break-the-tavern/registry`.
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

After each live call, copy the **real** tx hash and record it in the registry realm (`Record()`). Then re-run the Gemini evidence grading (`judge/checklist.md`). Live evidence only ever comes from a real Onyx run — the 2026-12-14 live replay is recorded in [`evidence/live-evidence.md`](evidence/live-evidence.md); mock evidence stays labelled mock in `evidence/evidence.json` / `evidence/evidence.md`.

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

## Live deployment record and limits detail

- **Live deploy: 2026-12-08 ~03:42 WAT on Onyx testnet (chain-id `onyx-1`), enabled and replayable.** Deploy txs, six packages:
  - guard: `pkkgcJ4tV/5V+R/eWy5/7KiCiMWIOzcQOC+DYLyXh8Y=` — height 1702665
  - escrow: `wlhD1miYjeB6V+QNbqOOYdbcHq+r/n0dwSiiGGG0CN8=` — height 1702682
  - vault: `z5kFqekn5MrXkJNag+t1xKXd/a9AaFjPNYYyq5hnv0E=` — height 1702684
  - curve: `jfwwXcuiW38CpDwwpZ/Ea29UkBPKclFxqqFow7cNj9c=` — height 1702713
  - attacker: `p3NZHoHAO4qXYbiq7UOsMIurotQE5aihMEVEXbsjSew=` — height 1702751
  - registry: `lPuKO5cQqaKALHGgBgPE3BRA3j/5xJacjPnHLT6Z+wc=` — height 1702766
  - Later live deploys for the curve replay: curve2 `pPjpHwAg/jF7YCzeyIv7QdVRr5NS+0YhnVLQx/KbbK4=` (h1846779), curve3 `oJvnmJs1L7RgR0UGzYjTACJIQO9URBwj3z4qMZ0WS9c=` (h1846894) — see the curve → curve2 → curve3 story above.
  - Registry (live leaderboard, Onyx): https://onyx.testnets.gno.land/r/g1ut9xsjsjt9mewffzngkr345d5lqueyvkrucv7t/break-the-tavern/registry
  - Status: enabled and replayed 2026-12-14 — **10 named live cases recorded (11 rows incl. 1 duplicate, disclosed), 1 BROKEN (curve ROUNDING-01, +25 ugnot), 9 RESISTED**. All proof txs in `evidence/live-evidence.md`.
- **Live replay divergences from mock:** Gno v1.8.1's banker has no recipient receive hook, so the escrow re-entrancy re-entry runs as the sequential post-payout guard test and records RESISTED (not the mock's +50). `Deposit`/`Buy` ledger calls need a separate funding send to the realm bank; `Buy` on curve3 reads the send envelope. The original `curve` (non-crossing Seed) and `curve2` (Buy ignoring `-send`) each hold 100 stranded ugnot from failed live attempts — no withdraw function exists; both are labeled and disclosed, and curve3 is the live target for the curve verdict.
- **Duplicate registry row:** Case 8's Record was submitted twice (duplicate at h1864228 plus the pasted tx at h1864244); the registry is append-only with no delete. Honest count: 11 rows = 10 named cases + 1 duplicate.
- The mock model still expects 2 BROKEN (escrow +50, curve +25) and 8 RESISTED; it labels itself mock and is kept separate from the live ledger.
- Gno code is compiled and tested on Gno v1.8.1 (18/18 tests pass); the single integration point to re-check on chain is the banker call (`pay()` in each target).
- The mock model mirrors the accounting logic, not the full Gno VM (cross-realm calls, banker, gas). A live run could surface VM behaviour the mock does not model — that is exactly what the live replay is for.
- Front-running is modelled only as racing an approval (no commit-reveal exists in these targets); a real mempool front-run on a live curve is out of scope for this harness.
- No secrets, no fake tx hashes, no fake explorer links anywhere in this repo.
