#!/usr/bin/env bash
# Break the Tavern — deploy to Onyx testnet (run by hand, on your machine).
# Prereqs (do these FIRST, day 1 — see README.md):
#   1. Install the toolchain:
#        curl -fsSL https://raw.githubusercontent.com/gnolang/gno/master/misc/install.sh | sh
#      If `gno` complains about GNOROOT, point GNOROOT at a matching
#      v1.8.0/v1.8.1 source checkout (see README.md "GNOROOT quirk").
#   2. Create a key and fund it at https://faucet.gno.land (human hCaptcha
#      in a browser — the drip API without a captcha token is rejected).
#        gnokey add dev
#   3. Replace g1ut9xsjsjt9mewffzngkr345d5lqueyvkrucv7t below with your REAL g1 address.
#      Do NOT deploy under the placeholder.
set -euo pipefail

ADDR="${GNO_ADDR:-g1ut9xsjsjt9mewffzngkr345d5lqueyvkrucv7t}"
REMOTE="${BREAK_THE_TAVERN_RPC:-https://rpc.onyx.testnets.gno.land:443}"
KEY="${BREAK_THE_TAVERN_GNOKEY:-dev}"

if [ "$ADDR" = "g1YOURADDRESSHERE" ]; then
  echo "STOP: set GNO_ADDR to your real g1 address first." >&2
  echo "  export GNO_ADDR=g1..." >&2
  exit 1
fi

# Packages first (immutable — a new version is a new path), then realms.
# Packages need tens of millions of gas: --gas-wanted 40000000.
# Gas fee MUST be in ugnot, not gnot.
echo "== p/guard =="
gnokey maketx addpkg -pkgpath "gno.land/p/${ADDR}/break-the-tavern/guard" \
  -pkgdir ./p/guard -gas-fee 50000ugnot -gas-wanted 40000000 \
  -chainid onyx-1 -remote "$REMOTE" "$KEY"

for realm in escrow vault curve attacker registry; do
  echo "== realms/$realm =="
  gnokey maketx addpkg -pkgpath "gno.land/r/${ADDR}/break-the-tavern/${realm}" \
    -pkgdir "./realms/${realm}" -gas-fee 50000ugnot -gas-wanted 40000000 \
    -chainid onyx-1 -remote "$REMOTE" "$KEY"
done

echo "Deployed. Live at:"
echo "  https://latest.testnets.gno.land/r/${ADDR}/break-the-tavern/registry"
echo "Next: scripts/live-replay.sh"
