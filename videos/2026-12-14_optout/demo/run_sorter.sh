#!/usr/bin/env bash
# Runs the call-sorter prompt over every transcript in transcripts/ with claude -p.
# Usage: ./run_sorter.sh            (from inside demo/)
set -u
cd "$(dirname "$0")"
PROMPT=$(sed -n '/<!-- prompt-start -->/,/<!-- prompt-end -->/p' ../deliverable/OPTOUT_call-sorter-prompt.md | sed '1d;$d')
for f in transcripts/*.txt; do
  echo "=== $f"
  env -u CLAUDECODE claude -p "$PROMPT

TRANSCRIPT:
$(cat "$f")" --output-format text < /dev/null 2>/dev/null
  echo
done
