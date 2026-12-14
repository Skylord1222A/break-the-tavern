# VERIFY.md — 3-minute judge verification guide

For a judge (or anyone) checking this entry. No key, no account, no chain needed for steps 1–3. Step 4 needs the live deploy link from SUBMISSION.md.

## 1. Replay every attack (1 minute)

```bash
python3 run_attacks.py
```

Expected output (mock — labelled as such):

```
Cases: 10  PASS: 10/10  BROKEN: 2  RESISTED: 8
```

The table lists all 10 cases: REENTRANCY-01 vs escrow **BROKEN, gain +50 ugnot**; ROUNDING-01 vs curve **BROKEN, gain +25 ugnot**; the other 8 **RESISTED, gain 0**. If any line says FAIL, the mock model disagrees with the designed outcome — that is a real defect, report it.

Mock tx hashes look like `mock-<64 hex chars>`. They are deterministic SHA-256 labels, **not real txs**. There are no explorer links for mock runs — if you see one, it is fake; there is not one in this repo.

## 2. Run the Python tests (1 minute)

```bash
python3 -m unittest discover -s tests -v
```

Expected: **14 tests, all passing** (`OK`). These test the model invariants (exact gains: escrow +50, curve +25), the evidence format (mock labelling, no fake explorer links, SHA-256 fingerprints matching the `.gno` files), and that `--live` refuses without env vars.

## 3. Check the evidence files (30 seconds)

```bash
cat evidence/evidence.json
cat evidence/evidence.md
```

Check: `mode` is `"mock"`, the warning says MOCK, every case has `balance_before` / `balance_after`, `attacker_gain`, a `mock-` tx hash, `explorer_url: null`, and a 64-char `source_sha256` that matches the target's `.gno` file:

```bash
sha256sum realms/escrow/escrow.gno realms/vault/vault.gno realms/curve/curve.gno
```

Compare with the `source_sha256` values in `evidence/evidence.json`.

Live evidence is kept separately in `evidence/live-evidence.md` (real Onyx tx hashes, heights, revert payloads, and the curve3 fingerprint `ccc4bed0…`) — never mixed into the mock files.

## 4. Check the live evidence on Onyx (the step that matters most)

- Open the live registry realm: `https://onyx.testnets.gno.land/r/g1ut9xsjsjt9mewffzngkr345d5lqueyvkrucv7t/break-the-tavern/registry`
  (or `gnokey query vm/qrender --remote https://rpc.onyx.testnets.gno.land:443 --data "gno.land/r/g1ut9xsjsjt9mewffzngkr345d5lqueyvkrucv7t/break-the-tavern/registry:"` — no key needed; or read-only RPC `abci_query` with base64 path/data).
- The leaderboard must read **`Verdicts: 11 — BROKEN: 1, RESISTED: 10`** with these rows (full ledger with every setup/attack/Record tx + height: `evidence/live-evidence.md`):

  | Target | Attack | Verdict | Gain | Proof tx |
  |---|---|---|---|---|
  | escrow | REENTRANCY-01 | RESISTED | 0 | `EjprPWBamAm0ny4MIdiIzakRnqBQoVYfUPuDd7Pf/vE=` |
  | escrow | DOUBLE-CLAIM-01 | RESISTED | 0 | `2nKD4jZRyif+l9W8vhESW5DrqFPdRT1Cr/+40i+JeXY=` |
  | escrow | FRONT-RUN-01 | RESISTED | 0 | `WyQpCcApdTZIUe82s+MqrmYFavZVpQF2Np13hteEbKA=` |
  | vault | ROUNDING-01 | RESISTED | 0 | `z0OxesyjJWehFMthrqM4efjCXiW8xeiI4dakAslAZ08=` |
  | vault | GRIEF-01 | RESISTED | 0 | `nljk5lrx5fpzkwM5rWSTmvKFiciIp60kxsFB5ixv+40=` |
  | curve | ROUNDING-01 | **BROKEN** | **25** | `oAsbyQbd+Ae/qwCgCMuHr2dS1thgvr5jWOS0/SEbeEg=` |
  | vault | REENTRANCY-01 | RESISTED | 0 | `NRUOmFLBefvd+T4pV5ZMwn1eqd7tzCeRKp9MWCkBb6g=` |
  | vault | DOUBLE-CLAIM-01 | RESISTED | 0 | `oVGwTlwRqaopnboR9e1pDhJuwh0ixcdPgpVm3umr+EU=` |
  | vault | DOUBLE-CLAIM-01 | RESISTED | 0 | `oVGwTlwRqaopnboR9e1pDhJuwh0ixcdPgpVm3umr+EU=` (duplicate row — see below) |
  | escrow | SPOOF-01 | RESISTED | 0 | `HkB1lTn0LREJWRZ7ADpfO/uGfIiOEn04i/dlIvH3DyY=` (reporter: probe `g1qzvlty…`) |
  | vault | SPOOF-01 | RESISTED | 0 | `QoXLU2Iypen3mv/NfBj8zUu6uyD02SvvVhCZqnUKxGU=` (reporter: probe `g1qzvlty…`) |

- Check the BROKEN verdict: proof tx `oAsbyQbd+Ae/qwCgCMuHr2dS1thgvr5jWOS0/SEbeEg=` (h1847013) paid **125 ugnot** from curve3 realm `g1tnsdpq80tjz6sfwgr6pjc27en2pvum9ugaugl8` to dev, after Buy(100) paid 100 ugnot (tx `JzZkZD9BI6dBAoxBflaZNz/2cHIiJ43kKbnAxRag1As=`, h1846992). Reserve on curve3 is 125 ugnot; gain beyond entitlement 25. The live curve target's source fingerprint on-chain is curve3 (`ccc4bed0…`), because v1 `curve` had a non-crossing Seed and `curve2` rejected coins (`UnobservedSendError`) — see the README story; curve3 keeps the vulnerable truncated price logic unchanged.
- Check a RESISTED verdict: each cites a real failed/no-gain tx — e.g. probe's spoof `HkB1lTn0…` decoded via RPC `GET https://rpc.onyx.testnets.gno.land/tx?hash=0x<hex>` returns revert `escrow: only creator can approve`; `QoXLU2Iy…` returns `vault: insufficient shares`; `oVGwTlw…` returns `vault: insufficient shares`. Decode a tx hash to hex with `printf '<base64 hash>' | base64 -d | xxd -p -c 64`. Function-level reverts live in `tx_result.ResponseBase.Data` (base64-encoded `errors.errorString`) even when the tx envelope says `success:true`.
- **Duplicate-row disclosure (verify it yourself):** the Case 8 `vault | DOUBLE-CLAIM-01 | RESISTED` row appears twice because its `Record()` call was submitted twice — once at block height **1864228** (visible in `block_results?height=1864228`: registry `StorageDepositEvent`, 1076 bytes / 107600 ugnot) and once as tx `G+dtyGRahZbBJq3zb73CyqVDCNqfkt6qxjbPpNTeiE0=` at height **1864244**. Both rows are identical, the registry is append-only with no delete, and the honest count is **11 rows = 10 named live cases + 1 accidental duplicate**.
- Live vs mock: the mock expects 2 BROKEN (escrow +50, curve +25) and 8 RESISTED; the live chain has 1 BROKEN (curve +25) and 9 RESISTED. The escrow `Release()` CEI bug is still in the code, but Gno v1.8.1's banker does not fire a recipient receive hook, so the re-entry attempt is the sequential second `Release(0)`, which reverts `escrow: milestone already released` — recorded RESISTED with gain 0, not the mock's +50.
- Do not accept mock hashes (`mock-…`) as live proof; live hashes are base64 32-byte tx hashes ending in `=` and resolve on Onyx.

## 5. Check the Gno tests (requires the toolchain)

```bash
gno test ./...
```

Expected: **18 Gno tests** (escrow 3, vault 5, curve 3, attacker 3, registry 4). **Status: 18/18 PASS on Gno v1.8.1 (GNOROOT=/root/gno), run 2026-12-08.** Run it yourself; if it fails, the Gno code (not the mock) is the source of truth and the README's claims must be corrected to match.

## 6. Check the Gemini judge disclosure

- `judge/prompt.md` — the exact prompts used.
- `judge/checklist.md` — the manual checklist.
- `judge/review-log.md` — created after the manual Gemini runs; if it does not exist yet, the Gemini review has not been done.
- No API key anywhere in the repo (`grep -r -i "api.key\|sk-\|GEMINI_API_KEY" .` should return nothing except the checklist's "no API key" statements).
- The verdict is the tx result, never an LLM score. If any README claim rests only on a Gemini answer, it is unsupported.

## What "good" looks like

- Mock replay: 10/10 PASS, 2 BROKEN / 8 RESISTED, exact gains +50 / +25 (labelled MOCK).
- Python tests: 14/14 OK.
- Live on Onyx: registry leaderboard `Verdicts: 11 — BROKEN: 1, RESISTED: 10` (10 named cases + 1 disclosed duplicate row); real tx hashes resolve via the Onyx RPC; one BROKEN verdict (curve ROUNDING-01, +25 ugnot, proof tx `oAsbyQbd…`); nine RESISTED verdicts each with a real failed/no-gain tx; two rows reported by the `probe` key. Live divergences from mock (escrow re-entrancy RESISTED because v1.8.1 has no receive hook; curve live target is curve3) are disclosed in README, SUBMISSION and `evidence/live-evidence.md`.
- Gno tests: 18/18 passing under `gno test ./...` on Gno v1.8.1 (verified 2026-12-08).
