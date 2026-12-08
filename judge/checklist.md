# Gemini judge — manual checklist

No API key, no code calls Gemini. The user runs this by hand in Gemini
(gemini.google.com / Gemini app). Tick each box and paste Gemini's answers
into `judge/review-log.md` (create it; do not commit API keys — there are
none to commit).

## Before the live replay (attack-hypothesis review)

- [ ] Pasted `judge/prompt.md` § "attack-hypothesis review" + the 5 `.gno`
      files + `run_attacks.py` into Gemini.
- [ ] Gemini confirmed escrow re-entrancy gain = +50 ugnot (100 received,
      50 entitled) from the code. If it says a different number, re-check
      the arithmetic in `run_attacks.py` — do not edit the README to match
      Gemini; the tx / mock replay is the source of truth.
- [ ] Gemini confirmed curve rounding gain = +25 ugnot (buy 100 @ 1 = 100,
      sell 100 @ 125). Same rule as above if it disagrees.
- [ ] Gemini confirmed the vault's 5 invariants from the code (CEI order,
      lock, shares burned before payment, min deposit, caller identity).
- [ ] Recorded Gemini's up-to-3 new vault attack hypotheses. For each one
      that Gemini says WOULD work, either add it as a new attack case
      (with a mock replay + a Gno test) or record why it does not apply.
- [ ] Recorded any library case Gemini says does not follow from the code.
      Fixed the code or the case — whichever is wrong — and re-ran
      `python3 run_attacks.py` + the Python tests.

## After the live replay (evidence grading)

- [ ] Pasted `judge/prompt.md` § "evidence grading" + `evidence/evidence.json`
      (live) + the registry Render() output + README.md into Gemini.
- [ ] Every BROKEN verdict has a real Onyx tx hash that resolves on the
      explorer, with balances before/after matching the tx.
- [ ] Every RESISTED verdict has a recorded tx (failed or no-gain) — no
      RESISTED claim rests on "we tried it, trust us".
- [ ] Every README claim is graded SUPPORTED / UNSUPPORTED / CONTRADICTED.
      Any UNSUPPORTED or CONTRADICTED claim is fixed in the README or
      removed before submission — never left in.
- [ ] If Gemini disagrees with a tx, the TX WINS. Record the disagreement
      in `judge/review-log.md` as an open question; do not override a
      verdict with an LLM opinion.

## Rules (non-negotiable)

- The verdict is always the on-chain tx result, never an LLM score.
- Gemini designs hypotheses and grades evidence. It never sets a verdict.
- No API key in the repo, no code calls Gemini, no Gemini output is
  presented as a tx or as evidence on its own.
