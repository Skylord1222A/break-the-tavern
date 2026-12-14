# SUBMISSION.md — DoraHacks checklist (Gnome Tavern Hackathon)

Deadline: **18 Dec 2026, 01:00 UTC (02:00 WAT)**. Judging 18–21 Dec; winners announced 21 Dec; KYC deadline 22 Dec; prizes paid 23–24 Dec in GNOT.

**Do NOT submit until every box below is ticked.**

## DoraHacks submission checklist

- [x] **Live Onyx testnet deploy link** — registry realm rendering the leaderboard:
      `https://onyx.testnets.gno.land/r/g1ut9xsjsjt9mewffzngkr345d5lqueyvkrucv7t/break-the-tavern/registry`
      (deployed 2026-12-08 — registry tx `lPuKO5cQqaKALHGgBgPE3BRA3j/5xJacjPnHLT6Z+wc=`, height 1702766; enabled on Onyx and replayed 2026-12-14: `Verdicts: 11 — BROKEN: 1, RESISTED: 10`, i.e. 10 named live cases + 1 disclosed duplicate row).
- [ ] **Public repo** — push this folder to a public GitHub repo (do NOT push yet from this build; the user pushes when ready). Repo must be public; link is required in the DoraHacks header.
- [ ] **Demo video (required)** — record the project working: the mock replay, then the LIVE replay on Onyx — show curve ROUNDING-01 **BROKEN, +25 ugnot** (Buy 100 for 100 → Sell 100 for 125, reserve 150 → 125), the vault attacks **RESISTED**, the escrow attack **RESISTED** (v1.8.1 has no receive hook, so re-entry is the sequential guard test), and the probe-signed SPOOF-01 attempts rejected. Show the registry leaderboard and at least one live tx on the Onyx explorer. No slides-only video.
- [ ] **Short description** (use on DoraHacks):
      > "Break the Tavern" proves, with real transactions, whether a money-handling Gno realm can actually be broken. It attacks its own clones of a milestone escrow, a savings vault, and a bonding curve with six named attacks (re-entrancy, caller-spoofing, rounding/dust, double-claim, front-running, griefing) and records BROKEN / RESISTED verdicts with tx hashes, balances before/after, and source fingerprints in an on-chain registry with a gnoweb leaderboard. Live on Onyx: 10 named cases recorded — the curve's truncated buy price is BROKEN and drained +25 ugnot (buy 100 for 100, sell for 125), while the vault and escrow resist every live attempt (caller identity is VM-enforced, shares burn before payout, and v1.8.1's banker has no receive hook so escrow re-entry resolves to the sequential guard test). Gemini designs the attack hypotheses and grades the evidence; the verdict is always the tx, never an LLM score.
- [x] **README** explaining what the project does and how to use it — done (`README.md`, including live results, curve → curve2 → curve3 story, duplicate-row disclosure).
- [x] **Genuine Gno component** — realms + a package (`p/guard/`). Done in code and live on Onyx.
- [x] **Project name has no "Gno" prefix** — the name is "Break the Tavern". Do not rename it with a Gno prefix.
- [x] **No copied work** — targets are our own clones named by pattern, not by person. Do NOT copy WardScan, RealmQuality, or Arena of Realms. Do NOT attack other builders' live realms.
- [x] **Solo entry** — 1 member. No entry fee. Nigeria is not excluded; KYC is winners-only.
- [x] **Gno tests run and passing** — `gno test ./...` → 18/18 PASS on Gno v1.8.1 (GNOROOT=/root/gno), run 2026-12-08.
- [x] **Python tests passing** — 14/14. Done (see VERIFY.md).
- [x] **Mock runner green** — `python3 run_attacks.py` → 10/10 PASS, 2 BROKEN / 8 RESISTED. Done.
- [ ] **Gemini judge review done** — `judge/checklist.md` completed, `judge/review-log.md` written. NOT DONE YET (manual, user runs in Gemini).
- [x] **Live evidence replaces mock evidence** — real tx hashes recorded in the registry realm and in `evidence/live-evidence.md` (10 named live cases, all proof txs + heights + revert payloads). Mock evidence remains separately labelled in `evidence/evidence.json` / `evidence/evidence.md`.
- [ ] **No secrets in the repo** — no keys, no `.env`, no real tx hashes invented. `.gitignore` covers keys/`.env`. Check with `git status` before pushing.

## Live replay notes to keep with the submission

- **Live ledger:** 10 named cases, 10 distinct proof txs — 1 BROKEN (curve ROUNDING-01, gain 25 ugnot) and 9 RESISTED. Registry shows 11 rows because the Case 8 Record was submitted twice (duplicate at h1864228 + pasted tx h1864244); the registry is append-only with no delete, and the duplicate is disclosed in README, VERIFY and `evidence/live-evidence.md`.
- **Curve deployment history:** original `curve` v1 (`jfwwXcui…`) has a non-crossing `Seed` (unreachable via MsgCall) and 100 stranded ugnot; `curve2` (`pPjpHwAg…`) has a crossing Seed but `Buy` ignores the send envelope, rejected with `UnobservedSendError`, 100 stranded ugnot; `curve3` (`oJvnmJs1…`, realm `g1tnsdpq80tjz6sfwgr6pjc27en2pvum9ugaugl8`) adds payment-enforcement in `Buy` with the vulnerable pricing untouched, and is the live curve target.
- **SPOOF-01 signer:** a second key `probe` (`g1qzvltyvvum6lalw27jkpkymkmf4wyzywuy5udx`) signed the two spoof attempts and filed their two verdicts (permissionless registry).
- **What the live replay did not reproduce:** escrow re-entrancy as an in-payout callback (Gno v1.8.1 banker issues no receive hook) — recorded honestly as RESISTED, gain 0, not the mock's +50.

## After submitting

- Keep the realms live on Onyx through judging (18–21 Dec).
- If you win: KYC by 22 Dec (W-8BEN for non-US individuals), payout 23–24 Dec in GNOT.
- Retention ($30k pool) is budgeted at $0 — it needs mainnet, 100 users, 1,500 txs, and monthly releases over 6 months. Do not plan on it.
