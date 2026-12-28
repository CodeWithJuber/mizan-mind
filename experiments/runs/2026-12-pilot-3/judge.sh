#!/bin/bash
# After the evaluation: put the numbers of results.json in the ledger under the ids that the card names, and let the kit
# judge every test by its frozen rule.
#   BURHAN=/path/to/burhankit/scripts/burhan bash judge.sh
set -euo pipefail
cd "$(dirname "$0")"
: "${BURHAN:?set BURHAN to scripts/burhan of BurhanKit}"
n=0
for part in loss presence length subject silence advice short_loss related_loss mini_loss mini_open_loss \
    short_after_one_line long_after_one_line mini_words presence_without_default; do
  for end in points low high; do
    n=$((n + 1))
    python3 "$BURHAN" evidence add "E$n" --source "results.json#$part.$end"
  done
done
python3 "$BURHAN" evidence add E43 --source "results.json#cut_off_percent_worst"
judge() { python3 "$BURHAN" verdict "$1" --evidence "$2" || echo "$1 was not judged"; }
judge S1 E3,E1
judge S2 E8,E7
judge S3 E14,E13
judge K1 E42,E40
judge K2 E11,E12,E10
judge K3 E18,E16
judge M1 E43
python3 "$BURHAN" failures
python3 "$BURHAN" status
