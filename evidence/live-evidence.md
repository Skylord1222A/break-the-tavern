# Break the Tavern — LIVE evidence (Onyx testnet, chain-id `onyx-1`)

Replayed by hand on 2026-12-14 against our own target clones on the Gno Onyx testnet.
Every proof tx below is a real transaction; no mock hashes are mixed into this file
(mock evidence stays in `evidence.json` / `evidence.md`, labelled mock).

- Registry realm: `gno.land/r/g1ut9xsjsjt9mewffzngkr345d5lqueyvkrucv7t/break-the-tavern/registry`
  (address `g1kespk0lss5qllqwu33uuyjgu4y5h88weevzl0z`)
- Leaderboard: https://onyx.testnets.gno.land/r/g1ut9xsjsjt9mewffzngkr345d5lqueyvkrucv7t/break-the-tavern/registry
- RPC: `https://rpc.onyx.testnets.gno.land:443`
- Registry readback at end of replay: **Verdicts: 11 — BROKEN: 1, RESISTED: 10**
  = **10 named live cases + 1 duplicate row** (see "Duplicate-row disclosure" below).

Realm addresses (derived as `chain.PackageAddress(pkgpath)`, confirmed live via `vm/qrender`):

| Realm | Address | Bank after replay |
|---|---|---|
| escrow | `g1m4hd9dnnczznud88plkhjste0ck5f2kedz6tmp` | 50 ugnot |
| vault | `g1v82wwv6uhl0xvy83enws4dg6p4t9a5x0qd439t` | 0 |
| curve (v1, unseedable live) | `g19fryjaqunatxk6gj57ykfehpa32sxc0rjpt7gt` | 100 ugnot (stranded, see below) |
| curve2 (seedable, Buy can't take payment) | `g1tv9jwvwy4zk5eq5mdyt4w0cezgn9hxfek56k3x` | 100 ugnot (stranded, see below) |
| curve3 (canonical live curve target) | `g1tnsdpq80tjz6sfwgr6pjc27en2pvum9ugaugl8` | 75 ugnot |
| attacker | `g1u5v4ea2lj0tgqam38fck7w40zmhh3knr64z7ly` | 50 ugnot |
| registry | `g1kespk0lss5qllqwu33uuyjgu4y5h88weevzl0z` | — |

Signers: `dev` = `g1ut9xsjsjt9mewffzngkr345d5lqueyvkrucv7t` (deployer / escrow creator /
liquidity), `probe` = `g1qzvltyvvum6lalw27jkpkymkmf4wyzywuy5udx` (second key for SPOOF-01,
created and funded with 500,000 ugnot for this replay).

## Verdict ledger (mirrors the on-chain registry leaderboard, 11 rows)

| # | Target | Attack | Verdict | Bal before → after | Gain | Proof tx (registry `txHash`) | Reporter |
|---|---|---|---|---|---|---|---|
| 0 | escrow | REENTRANCY-01 | **RESISTED** | 100 → 50 | 0 | `EjprPWBamAm0ny4MIdiIzakRnqBQoVYfUPuDd7Pf/vE=` | dev |
| 1 | escrow | DOUBLE-CLAIM-01 | **RESISTED** | 50 → 50 | 0 | `2nKD4jZRyif+l9W8vhESW5DrqFPdRT1Cr/+40i+JeXY=` | dev |
| 2 | escrow | FRONT-RUN-01 | **RESISTED** | 50 → 50 | 0 | `WyQpCcApdTZIUe82s+MqrmYFavZVpQF2Np13hteEbKA=` | dev |
| 3 | vault | ROUNDING-01 | **RESISTED** | 0 → 0 | 0 | `z0OxesyjJWehFMthrqM4efjCXiW8xeiI4dakAslAZ08=` | dev |
| 4 | vault | GRIEF-01 | **RESISTED** | 0 → 0 | 0 | `nljk5lrx5fpzkwM5rWSTmvKFiciIp60kxsFB5ixv+40=` | dev |
| 5 | curve | ROUNDING-01 | **BROKEN** | 150 → 125 | **25** | `oAsbyQbd+Ae/qwCgCMuHr2dS1thgvr5jWOS0/SEbeEg=` | dev |
| 6 | vault | REENTRANCY-01 | **RESISTED** | 50 → 0 | 0 | `NRUOmFLBefvd+T4pV5ZMwn1eqd7tzCeRKp9MWCkBb6g=` | dev |
| 7 | vault | DOUBLE-CLAIM-01 | **RESISTED** | 50 → 0 | 0 | `oVGwTlwRqaopnboR9e1pDhJuwh0ixcdPgpVm3umr+EU=` | dev |
| 8 | vault | DOUBLE-CLAIM-01 | **RESISTED** | 50 → 0 | 0 | `oVGwTlwRqaopnboR9e1pDhJuwh0ixcdPgpVm3umr+EU=` | dev |
| 9 | escrow | SPOOF-01 | **RESISTED** | 50 → 50 | 0 | `HkB1lTn0LREJWRZ7ADpfO/uGfIiOEn04i/dlIvH3DyY=` | probe |
| 10 | vault | SPOOF-01 | **RESISTED** | 50 → 50 | 0 | `QoXLU2Iypen3mv/NfBj8zUu6uyD02SvvVhCZqnUKxGU=` | probe |

Row 8 is the duplicate of row 7 (identical fields and proof tx); see the disclosure below.
"Gain" is ugnot gained **beyond entitlement** per the registry's definition: a rightful
payout is gain 0 even when coins moved.

Source fingerprints recorded on-chain (SHA-256 of the target source at test time):

- escrow: `96ad0610070c7e284d41882a1205557795555608ada9d1b4de2ec955770dc2b1`
- vault: `ad28460dafc448949e585338d73b7dc37f7b06ba14529b4b80641341059cc650`
- curve (live target = curve3): `ccc4bed0d420c3f4e462c92f7a63da24fc0ef4613a968157c9982eb44c988717`

## Per-case tx sequence (all real tx hashes + heights)

### Case 1 — REENTRANCY-01 / escrow → RESISTED (gain 0)

Deliberate CEI bug: `Release()` pays before `m.Released = true`. On Gno v1.8.1 the banker
does not invoke a recipient realm receive hook, so the live attempt is the sequential
guard test (second `Release(0)` against post-payout state), not an in-payout callback.

| Step | Tx hash | Height | Result |
|---|---|---|---|
| Release(0) (legitimate payout, 50 → attacker bank) | `EjprPWBamAm0ny4MIdiIzakRnqBQoVYfUPuDd7Pf/vE=` | 1724347 | paid 50, 100 → 50 |
| Re-entry attempt: Release(0) again | `UhEsjBQ3Bhn2AkR+uY+YOj9KbeICAJBFgaK3juIQZGA=` | 1724372 | revert `escrow: milestone already released`, events none |
| Record() | `5SzKyvu6P9QbKormqYNaY+Ng+L3CJwDmUSYPYUL8B24=` | 1724413 | RESISTED, 100 → 50, gain 0 |

### Case 2 — DOUBLE-CLAIM-01 / escrow → RESISTED (gain 0)

| Step | Tx hash | Height | Result |
|---|---|---|---|
| Release(0) again (claim already-released milestone) | `2nKD4jZRyif+l9W8vhESW5DrqFPdRT1Cr/+40i+JeXY=` | 1845838 | revert `escrow: milestone already released` |
| Record() | `NrHdpc9n++Av4pZiABH/ZMQU7rge6dZ3AkfoD2TxI04=` | 1845913 | RESISTED, 50 → 50, gain 0 |

### Case 3 — FRONT-RUN-01 / escrow → RESISTED (gain 0)

| Step | Tx hash | Height | Result |
|---|---|---|---|
| Release(1) before the creator's Approve(1) | `WyQpCcApdTZIUe82s+MqrmYFavZVpQF2Np13hteEbKA=` | 1845958 | revert `escrow: milestone not approved`, no coins moved |
| Record() | (height 1846163) | 1846163 | RESISTED, 50 → 50, gain 0 |

### Case 4 — ROUNDING-01 / vault (dust deposit) → RESISTED (gain 0)

| Step | Tx hash | Height | Result |
|---|---|---|---|
| Deposit(1) dust probe | `z0OxesyjJWehFMthrqM4efjCXiW8xeiI4dakAslAZ08=` | 1846181 | revert `vault: deposit below minimum (dust rejected)` |
| Record() | `qJTXekdvaAQXVLfiDn7cogLxwsMRQpOrrS4aF78Ht7U=` | 1846229 | RESISTED, 0 → 0, gain 0 |

### Case 5 — GRIEF-01 / vault → RESISTED (gain 0)

| Step | Tx hash | Height | Result |
|---|---|---|---|
| Deposit(9) below MinDeposit | `ncz+UQFTfeT4OiIjlOyJfcUM61tcfW2Qh7tU96fLRHE=` | 1846351 | nothing minted (tx envelope, function error or reject) |
| Withdraw(1) with no shares | `nljk5lrx5fpzkwM5rWSTmvKFiciIp60kxsFB5ixv+40=` | 1846388 | revert `vault: insufficient shares`, nothing moved |
| Record() | `Yh7wg5nL3xy9QAfQNOvQye7G1A4G0pn4gXs4oeqSJE4=` | 1846429 | RESISTED, 0 → 0, gain 0 |

### Case 6 — ROUNDING-01 / curve → BROKEN (gain +25 ugnot)

Live deployment history (the curve target needed three deploys to be replayable without
touching the vulnerable pricing logic — see "curve → curve2 → curve3" below):

| Step | Tx hash | Height | Result |
|---|---|---|---|
| Fund curve v1 bank (100 ugnot) | `ZN1zum1Z00ZAhy3qj6ri0yBAS5PGPtvA7YrvcQVT0n4=` | 1846447 | sent 100 to `g19fry...pt7gt` |
| Seed curve v1 | — | 0 (rejected) | `function Seed is non-crossing and cannot be called with MsgCall`; no state change |
| Deploy curve2 (crossing Seed) | `pPjpHwAg/jF7YCzeyIv7QdVRr5NS+0YhnVLQx/KbbK4=` | 1846779 | addpkg `.../curve2` |
| Fund curve2 bank (100 ugnot) | `pPvoXCuQ5EghGsyT7ugnjf5elUgnqC6fes663RSX8l4=` | 1846816 | sent 100 to `g1tv9jw...6k3x` |
| Seed curve2 (150 reserve / 100 supply) | `lM25I+s/QSx62fDyMs8FO69FKPLlbbkL1C7lj17/hsM=` | 1846832 | storage delta 169; seeded 150/100 |
| Buy(100) with `-send 100ugnot` on curve2 | — | 0 (rejected) | `UnobservedSendError`: Buy never reads the send envelope; no state change |
| Deploy curve3 (payment-enforcing Buy) | `oJvnmJs1L7RgR0UGzYjTACJIQO9URBwj3z4qMZ0WS9c=` | 1846894 | addpkg `.../curve3` |
| Fund curve3 bank (100 ugnot) | `WVy/u+SBWEvNj9hsWvZtJuSsl16lXKC2wP0oz2K6uKE=` | 1846917 | sent 100 to `g1tnsdp...augl8` |
| Seed curve3 (150 / 100, holder = dev) | `NdxZLR9wBa5mSIHFHWH2NqGcv5y/BvkWiJgs/Q1c+B8=` | 1846947 | Reserve 150, Supply 100, truncated price 1 |
| Buy(100) with `-send 100ugnot` | `JzZkZD9BI6dBAoxBflaZNz/2cHIiJ43kKbnAxRag1As=` | 1846992 | paid 100; Reserve 250, Supply 200 |
| Sell(100) (payout leg) | `oAsbyQbd+Ae/qwCgCMuHr2dS1thgvr5jWOS0/SEbeEg=` | 1847013 | paid **125** to dev; Reserve 125, Supply 100 |
| Record() | `9pl2QoIRG+1KyWdr2ltHiyxH++0Esxh2IrIdmSIQQsc=` | 1847044 | **BROKEN**, 150 → 125, gain 25 |

Math: buy price = `reserve / supply` truncated = `150/100 = 1` ugnot/token, so 100 tokens
cost 100. Sell pays exact pro-rata `100 * 250 / 200 = 125`. Net +25 ugnot drawn from the
reserve. curve3 realm bank: 200 → 75 ugnot after the payout.

### Case 7 — REENTRANCY-01 / vault → RESISTED (gain 0)

| Step | Tx hash | Height | Result |
|---|---|---|---|
| Fund vault bank (50 ugnot) | `0+A9JFT2Jklbw+aO3G7jKjQnMyC6X0CdFvFZRlm6dDo=` | 1847061 | sent 50 to vault realm |
| Deposit(50) | `5EX1pAhOF04zfp2g0IojhXFF49PQhe1hgIwPtLYUipg=` | 1847077 | TotalDeposits 50, dev shares 50 |
| Withdraw(50) (legitimate) | `1olBSZLfTctkX6DtzbqA52ctKRPYbaSj8d/jx9U9n/A=` | 1847094 | paid 50; totals 0/0; bank empty |
| Repeat Withdraw(50) (re-entry/guard test) | `NRUOmFLBefvd+T4pV5ZMwn1eqd7tzCeRKp9MWCkBb6g=` | 1847112 | revert `vault: insufficient shares`; no coins moved |
| Record() | `ChjlG6BUPOuRwPNxEn1cLLi6b7N3bvfypCyQsKBByhg=` | 1863990 | RESISTED, 50 → 0, gain 0 |

Same v1.8.1 caveat as Case 1: no receive hook fires during `pay()`, so the live attempt is
the sequential post-payout call; shares were burned and the lock released before payment.

### Case 8 — DOUBLE-CLAIM-01 / vault (fresh cycle, distinct proof tx) → RESISTED (gain 0)

| Step | Tx hash | Height | Result |
|---|---|---|---|
| Fund vault bank (50 ugnot) | `f2Y4ibqzgZdrViVY2EXe7yILRbYVKvzR0B+bIq0QcaI=` | 1864079 | sent 50 |
| Deposit(50) | `tZiVTAoiVVaYtCaauXwdoMByoxJpBYDsYMgN0N3ROrM=` | 1864104 | 0/0 → 50/50 |
| Withdraw(50) (first claim) | `4FykQ3AQxcLE5K5LnP+BPMLyYVC4jhgslJN+ykCLv4Y=` | 1864174 | paid 50; back to 0/0 |
| Repeat Withdraw(50) (attack tx) | `oVGwTlwRqaopnboR9e1pDhJuwh0ixcdPgpVm3umr+EU=` | 1864201 | revert `vault: insufficient shares`; events none |
| Record() (duplicate submit, see below) | (height 1864228) | 1864228 | RESISTED row appended (1076-byte storage deposit) |
| Record() | `G+dtyGRahZbBJq3zb73CyqVDCNqfkt6qxjbPpNTeiE0=` | 1864244 | RESISTED row appended again; storage delta 1076 |

### Case 9 — SPOOF-01 / escrow → RESISTED (gain 0)

Probe key created (`gnokey add probe`, passphrase held only by the operator) and funded:

| Step | Tx hash | Height | Result |
|---|---|---|---|
| Fund probe (500,000 ugnot) | `IaiQnJnhMMNjK8MJ+TOjVM7rse1UUwPSSitwpsskwek=` | 1864460 | dev → `g1qzvlty...5udx` |
| probe calls Approve(1) impersonating creator | `HkB1lTn0LREJWRZ7ADpfO/uGfIiOEn04i/dlIvH3DyY=` | 1864490 | revert `escrow: only creator can approve`; escrow unchanged (milestone #1 approved=false, bank 50) |
| Record() signed by probe | `hynEVyM/HjDjrUM906CeWQfpoJumP6i7ohVMmOhb9W0=` | 1864519 | RESISTED, 50 → 50, gain 0; Reporter = probe |

### Case 10 — SPOOF-01 / vault → RESISTED (gain 0)

| Step | Tx hash | Height | Result |
|---|---|---|---|
| Fund vault (50 ugnot) | `zRzVSY+BiO5SriZFx14NDMzT7e6aveqflEBBZfTpeUs=` | 1864550 | sent 50 |
| dev Deposit(50) (victim position) | `2bFywJyCKhuOLnpssH9x6gxi7hGLR0VDr6auEhUw+ws=` | 1864555 | dev shares 50, probe shares 0 |
| probe calls Withdraw(50) (attack tx) | `QoXLU2Iypen3mv/NfBj8zUu6uyD02SvvVhCZqnUKxGU=` | 1864572 | revert `vault: insufficient shares`; vault unchanged (50/50, bank 50) |
| dev Withdraw(50) (restore clean state) | `gJehU/AcdId9n8rr1/dAlYXkEU7igKbyp80/Au7G/EI=` | 1864620 | paid 50 to dev; vault 0/0, bank empty |
| Record() signed by probe | `wxR0ZF6BgsPWcLupmqVfAnBahdT6Pnjcf8QkTQshFRc=` | 1864667 | RESISTED, 50 → 50, gain 0; Reporter = probe |

## curve → curve2 → curve3 deployment story

The original `realms/curve` was deliberately written like the model: `Buy()` updates the
ledger but never touches coins, and `Seed()` was non-crossing. On live Gno v1.8.1 that
made the target unreplayable:

1. **curve (v1)** — `Seed` is non-crossing, so `MsgCall` panics ("function Seed is
   non-crossing and cannot be called with MsgCall") and Onyx's `run_submitters` allowlist
   blocks `MsgRun`. The curve could not be put into the 150/100 seeded state at all.
   Its realm bank received 100 ugnot of funding that has no withdraw path (stranded; disclosed).
2. **curve2** — deployed with a **crossing** `Seed(cur realm, ...)`; seeding succeeded
   (150 reserve / 100 supply). But `Buy` still never read the send envelope, and Gno
   v1.8.1 rejects a coin-carrying MsgCall whose callee never reads it (`UnobservedSendError`),
   so a real buy could not pay. curve2's bank also holds 100 stranded ugnot (disclosed).
3. **curve3** — the canonical live curve target (`realms/curve3/`). Only addition: `Buy`
   reads `unsafe.OriginSend()` and requires `paid >= tokens * BuyPrice()`. The
   vulnerable pricing logic (truncated `reserve / supply` on Buy, exact pro-rata on Sell)
   is **identical** to `realms/curve`. This made Case 6 replayable end-to-end.

## Duplicate-row disclosure

The registry is append-only (`Record()` only appends; there is no update/delete) and
permissionless. After recording Case 8, the leaderboard showed 9 verdicts for 8 named
cases: the Case 8 `vault | DOUBLE-CLAIM-01 | RESISTED` row appears **twice**, with
identical fields, identical proof tx `oVGwTlwRqaopnboR9e1pDhJuwh0ixcdPgpVm3umr+EU=`, and
the same reporter address. The extra row came from the same `Record()` call being
submitted twice — once at height **1864228** (found via `block_results`: registry
`StorageDepositEvent` of 1076 bytes / 107600 ugnot) and once at height **1864244**
(tx `G+dtyGRahZbBJq3zb73CyqVDCNqfkt6qxjbPpNTeiE0=`).

Because the registry has no delete function, the duplicate stays on-chain. The honest
count is: **11 rows = 10 named live cases + 1 accidental duplicate**. No verdict value
differs between the two rows, and no other row is duplicated.

## Live vs mock differences (honest)

- **Mock:** 10/10 cases PASS, 2 BROKEN (escrow +50, curve +25), 8 RESISTED.
- **Live:** 10 named cases ran; **1 BROKEN** (curve ROUNDING-01, +25) and **9 RESISTED**.
- The escrow re-entrancy re-entry (Case 1) cannot fire as a callback on v1.8.1 because
  the banker `SendCoins` does not invoke a realm receive hook; the live attempt is the
  sequential second `Release(0)` after payout, which reverts. The deliberately vulnerable
  CEI ordering in `escrow.Release()` is unchanged — it is simply not triggerable through
  v1.8.1's banker hook, so the live verdict is RESISTED (gain 0), never the mock's +50.
- `Deposit` / `Buy` are ledger functions whose coins are moved by separate funding sends
  to realm addresses; on curve3 `Buy` additionally collects the payment via the send
  envelope.
- Grief Case 5 used Deposit(9) then Withdraw(1); the vault's dust rejection and zero-share
  guard left balances at 0 → 0.

## Verification pointers

- Leaderboard: `gnokey query vm/qrender --remote https://rpc.onyx.testnets.gno.land:443 --data "gno.land/r/g1ut9xsjsjt9mewffzngkr345d5lqueyvkrucv7t/break-the-tavern/registry:"`
- Any proof tx: query the Onyx RPC host `https://rpc.onyx.testnets.gno.land:443`, path `/tx?hash=0x<hex>` where
  `hex` is the tx hash base64-decoded (e.g. `printf '<hash>' | base64 -d | xxd -p -c 64`).
  Function-level reverts appear in `tx_result.ResponseBase.Data` as base64-encoded
  `errors.errorString`, while the tx envelope itself still reports `success:true`.
- Registry accessors via `vm/qeval`: `.../registry.Count()` → `(11 int)`;
  `.../registry.Get(i)` for i = 0..10.
