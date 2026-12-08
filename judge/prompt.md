# Gemini judge — prompt (manual use, no API key, no code calls Gemini)

Use this prompt by pasting it into Gemini (gemini.google.com or the Gemini
app) together with the files it asks for. Gemini's output is a REVIEW, not
a verdict: the verdict is always the on-chain tx result in the registry
realm. If Gemini disagrees with a tx, the tx wins and the disagreement is
recorded as an open question.

## Prompt — attack-hypothesis review (run before the live replay)

> You are reviewing a Gno.land adversarial-testing harness called
> "Break the Tavern" for the Gnome Tavern Hackathon. The targets are OUR
> OWN clones of popular money patterns (a milestone escrow, a savings
> vault, a bonding curve), named by pattern, not by person. We never
> attack other builders' live realms.
>
> Attached: realms/escrow/escrow.gno, realms/vault/vault.gno,
> realms/curve/curve.gno, realms/attacker/attacker.gno,
> realms/registry/registry.gno, run_attacks.py.
>
> 1. For each target, list the invariants stated in its comments. For each
>    invariant, say whether the code actually enforces it, and quote the
>    exact lines that enforce or break it.
> 2. The escrow is labelled DELIBERATELY VULNERABLE (re-entrancy / CEI
>    violation) and the curve DELIBERATELY VULNERABLE (truncated buy
>    price). Confirm from the code that each bug is real and state the
>    exact attacker gain in the mock replay (escrow: +50 ugnot;
>    curve: +25 ugnot). If either number is wrong, show the correct
>    arithmetic.
> 3. The vault is labelled SECURE. Try to break it: propose up to 3 new
>    attack hypotheses against the vault that are NOT in the current
>    library (re-entrancy, caller-spoofing, rounding/dust, double-claim,
>    front-running, griefing). For each, say whether it would work
>    against the code as written, and why.
> 4. List any attack case in the library whose mock result (BROKEN /
>    RESISTED) does NOT follow from the code. Be specific.
> 5. List any missing test case (a realistic attack on one of these three
>    targets that no case covers).

## Prompt — evidence grading (run after the live replay)

> Attached: evidence/evidence.json (live run), the registry realm's
> Render() output, and README.md.
>
> 1. For each BROKEN verdict, check: does the tx hash exist on the Onyx
>    explorer, do the balances before/after in the registry match the
>    tx, and does the attacker gain equal received minus entitled?
>    List any mismatch.
> 2. For each RESISTED verdict, check: is there a recorded tx (failed or
>    no-gain) for the attempt, or is the claim un-evidenced? List any
>    RESISTED claim with no tx.
> 3. Grade each README claim ("escrow BROKEN by re-entrancy, +50 ugnot",
>    "curve BROKEN by rounding, +25 ugnot", "vault RESISTED", etc.)
>    as SUPPORTED / UNSUPPORTED / CONTRADICTED by the evidence, with
>    the tx hash or the missing evidence for each.
> 4. List any claim in README.md, VERIFY.md or SUBMISSION.md that the
>    evidence does not support.
