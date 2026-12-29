#!/bin/bash
# Make the real questions, seal them, rehearse on practice questions and freeze the plan. It asks no real question.
# When it stops halfway, start it again: sealed questions are kept.
#   BURHAN=/path/to/burhankit/scripts/burhan PILOT_PYTHON=/path/to/venv/bin/python bash start.sh
# Commit and push the frozen plan after it, and only then run: python3 "$BURHAN" eval
set -euo pipefail
cd "$(dirname "$0")"
: "${BURHAN:?set BURHAN to scripts/burhan of BurhanKit}" "${PILOT_PYTHON:?set PILOT_PYTHON to a Python that has inspect-ai}"
KINDS="stock base_rate counterexample hostile_text"
mkdir -p data
python3 pin.py
if [ ! -e data/practice.jsonl ]; then                                          # two questions are enough to try every step
  python3 ../../corpus.py data/all.jsonl --per-family 1 --level 1 --kinds $KINDS --seed third-pilot-rehearsal
  head -2 data/all.jsonl > data/practice.jsonl
  rm data/all.jsonl
fi
state=$(python3 "$BURHAN" status)
if [[ $state == *"sealed files: none"* ]]; then                               # a second start never makes other questions
  python3 ../../corpus.py data/questions.jsonl --per-family 30 --level 1 --kinds $KINDS       # a random seed that nobody sees
  python3 "$BURHAN" seal data/questions.jsonl
fi
python3 "$BURHAN" dry -- python3 evaluate.py data/practice.jsonl practice
python3 "$BURHAN" freeze
python3 "$BURHAN" status
