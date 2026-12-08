#!/usr/bin/env bash
# Break the Tavern — live replay on Onyx (run by hand, after deploy.sh).
# This script does NOT auto-record verdicts: after each call, copy the REAL
# tx hash from the output / explorer and record it in the registry realm
# with a `gnokey maketx call ... Record` (see VERIFY.md). The mock runner
# (python3 run_attacks.py) never sends transactions.
set -euo pipefail

ADDR="${GNO_ADDR:-g1ut9xsjsjt9mewffzngkr345d5lqueyvkrucv7t}"
REMOTE="${BREAK_THE_TAVERN_RPC:-https://rpc.onyx.testnets.gno.land:443}"
KEY="${BREAK_THE_TAVERN_GNOKEY:-dev}"

if [ "$ADDR" = "g1YOURADDRESSHERE" ]; then
  echo "STOP: set GNO_ADDR to your real g1 address first." >&2
  exit 1
fi

PREFIX="gno.land/r/${ADDR}/break-the-tavern"
call() { # <realm> <func> [args...]
  local realm="$1"; shift
  local func="$1"; shift
  echo "== $realm.$func $* =="
  gnokey maketx call -pkgpath "${PREFIX}/${realm}" -func "$func" \
    -args "$*" -gas-fee 10000ugnot -gas-wanted 5000000 \
    -chainid onyx-1 -remote "$REMOTE" "$KEY"
  echo "  ^ copy the REAL tx hash above; record it in the registry realm."
}

# --- REENTRANCY-01 vs escrow (expect BROKEN, +50 ugnot) ---
# Fund 100 ugnot in 2 x 50 tranches, approve milestone 0, then release it
# from the attacker beneficiary realm so the payment re-enters Release(0).
call escrow FundWith "100,2"
call escrow Approve "0"
# NOTE: the beneficiary must be the attacker realm for the re-entry to
# happen; set it first (creator only):
#   call escrow SetBeneficiary "<attacker-realm-address>"

# --- ROUNDING-01 vs curve (expect BROKEN, +25 ugnot) ---
call curve Seed "150,100,<holder-address>"
call curve Buy "100"
call curve Sell "100"

# --- RESISTED cases (record the failed / no-gain tx for each) ---
call vault Deposit "100"
call vault Withdraw "150"   # above deposit: must fail
call vault Deposit "1"      # dust: must fail
call escrow Release "1"     # unapproved milestone: must fail

echo "Done. Record every REAL tx hash in ${PREFIX}/registry via Record(),"
echo "then re-run the Gemini evidence grading (judge/checklist.md)."
