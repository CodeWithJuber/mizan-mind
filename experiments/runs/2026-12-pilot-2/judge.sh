#!/bin/bash
# After the evaluation: put the numbers of results.json in the ledger under the ids that the card names, and let the kit
# judge every test by its frozen rule.
#   BURHAN=/path/to/burhankit/scripts/burhan bash judge.sh
set -euo pipefail
cd "$(dirname "$0")"
: "${BURHAN:?set BURHAN to scripts/burhan of BurhanKit}"
n=0
for part in loss length content working short shorter; do
  for end in points low high; do
    n=$((n + 1))
    python3 "$BURHAN" evidence add "E$n" --source "results.json#$part.$end"
  done
done
python3 "$BURHAN" evidence add E19 --source "results.json#length_minus_half_loss"
judge() { python3 "$BURHAN" verdict "$1" --evidence "$2" || echo "$1 was not judged"; }
judge S1 E3,E1
judge S2 E6,E4
judge S3 E11,E10
judge K1 E19,E4,E1
judge K2 E9,E7
judge M1 E13,E14,E15
judge P1 E17,E16
python3 "$BURHAN" failures
python3 "$BURHAN" status
