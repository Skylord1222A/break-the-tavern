# SUBMISSION.md — DoraHacks checklist (Gnome Tavern Hackathon)

Deadline: **18 Dec 2026, 01:00 UTC (02:00 WAT)**. Judging 18–21 Dec; winners announced 21 Dec; KYC deadline 22 Dec; prizes paid 23–24 Dec in GNOT.

**Do NOT submit until every box below is ticked. Mock-only is not submittable — the rules require a live testnet deploy.**

## DoraHacks submission checklist

- [ ] **Live Onyx testnet deploy link** — registry realm rendering the leaderboard:
      `https://latest.testnets.gno.land/r/g1ut9xsjsjt9mewffzngkr345d5lqueyvkrucv7t/break-the-tavern/registry`
      (deployed 2026-12-08 — tx `lPuKO5cQqaKALHGgBgPE3BRA3j/5xJacjPnHLT6Z+wc=`, height 1702766; waiting for the package approver — "Not Yet Enabled")
- [ ] **Public repo** — push this folder to a public GitHub repo (do NOT push yet from this build; the user pushes when ready). Repo must be public; link is required in the DoraHacks header.
- [ ] **Demo video (required)** — record the project working: the mock replay, then the LIVE break on Onyx (escrow re-entrancy +50 ugnot, curve rounding +25 ugnot, vault resisting). Show the registry leaderboard and at least one tx on the Onyx explorer. No slides-only video.
- [ ] **Short description** (use on DoraHacks):
      > "Break the Tavern" proves, with real transactions, whether a money-handling Gno realm can actually be broken. It attacks its own clones of a milestone escrow, a savings vault, and a bonding curve with six named attacks (re-entrancy, caller-spoofing, rounding/dust, double-claim, front-running, griefing) and records BROKEN / RESISTED verdicts with tx hashes, balances before/after, and source fingerprints in an on-chain registry with a gnoweb leaderboard. Two targets are deliberately vulnerable (escrow +50 ugnot, curve +25 ugnot); the vault resists. Gemini designs the attack hypotheses and grades the evidence; the verdict is always the tx, never an LLM score.
- [ ] **README** explaining what the project does and how to use it — done (`README.md`).
- [ ] **Genuine Gno component** — realms + a package (`p/guard/`). Done in code; live deploy pending.
- [ ] **Project name has no "Gno" prefix** — the name is "Break the Tavern". Do not rename it with a Gno prefix.
- [ ] **No copied work** — targets are our own clones named by pattern, not by person. Do NOT copy WardScan, RealmQuality, or Arena of Realms. Do NOT attack other builders' live realms.
- [ ] **Solo entry** — 1 member. No entry fee. Nigeria is not excluded; KYC is winners-only.
- [x] **Gno tests run and passing** — `gno test ./...` → 18/18 PASS on Gno v1.8.1 (GNOROOT=/root/gno), run 2026-12-08.
- [ ] **Python tests passing** — 14/14. Done (see VERIFY.md).
- [ ] **Mock runner green** — `python3 run_attacks.py` → 10/10 PASS, 2 BROKEN / 8 RESISTED. Done.
- [ ] **Gemini judge review done** — `judge/checklist.md` completed, `judge/review-log.md` written. NOT DONE YET (manual, user runs in Gemini).
- [ ] **Live evidence replaces mock evidence** — real tx hashes in the registry realm and in `evidence/` after the Onyx replay. NOT DONE YET.
- [ ] **No secrets in the repo** — no keys, no `.env`, no real tx hashes invented. `.gitignore` covers keys/`.env`. Check with `git status` before pushing.

## After submitting

- Keep the realms live on Onyx through judging (18–21 Dec).
- If you win: KYC by 22 Dec (W-8BEN for non-US individuals), payout 23–24 Dec in GNOT.
- Retention ($30k pool) is budgeted at $0 — it needs mainnet, 100 users, 1,500 txs, and monthly releases over 6 months. Do not plan on it.
