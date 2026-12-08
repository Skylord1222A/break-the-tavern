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

## 4. Check the live evidence (after the live deploy — the step that matters most)

- Open the registry realm at the live link in SUBMISSION.md. Its `Render()` leaderboard must show the verdicts, the attacker gains, and the **exact real tx hashes**.
- Pick one BROKEN verdict (escrow REENTRANCY-01, +50 ugnot). Paste its tx hash into the Onyx explorer (`https://onyx.testnets.gno.land`). The tx must exist, and the balances before/after in the registry must match the tx.
- Pick one RESISTED verdict. There must be a recorded tx for the attempt (failed or no-gain) — a RESISTED claim with no tx is un-evidenced.
- If step 4 cannot be checked (no live link yet), the entry is **mock-only** and should be scored as such. Do not accept mock hashes as live proof.

## 5. Check the Gno tests (requires the toolchain)

```bash
gno test ./...
```

Expected: **18 Gno tests** (escrow 3, vault 5, curve 3, attacker 3, registry 4). **Status at build time: NOT RUN** — no `gno`/`go` toolchain was available on the build machine, so no Gno test run is claimed. Run it yourself; if it fails, the Gno code (not the mock) is the source of truth and the README's claims must be corrected to match.

## 6. Check the Gemini judge disclosure

- `judge/prompt.md` — the exact prompts used.
- `judge/checklist.md` — the manual checklist.
- `judge/review-log.md` — created after the manual Gemini runs; if it does not exist yet, the Gemini review has not been done.
- No API key anywhere in the repo (`grep -r -i "api.key\|sk-\|GEMINI_API_KEY" .` should return nothing except the checklist's "no API key" statements).
- The verdict is the tx result, never an LLM score. If any README claim rests only on a Gemini answer, it is unsupported.

## What "good" looks like

- Mock replay: 10/10 PASS, 2 BROKEN / 8 RESISTED, exact gains +50 / +25.
- Python tests: 14/14 OK.
- Live: registry leaderboard with real tx hashes that resolve on Onyx, balances matching, one BROKEN escrow tx and one BROKEN curve tx, eight RESISTED txs.
- Gno tests: 18/18 passing under `gno test` (to be confirmed on a machine with the toolchain).
