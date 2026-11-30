#!/bin/sh
# Read-only check of the real summary against this tool's rules.
# It only reads the target file; it writes nothing and touches no network.
# Run from inside this folder: sh run_on_summary.sh [FILE]
set -eu
TARGET="${1:-../opp-547-38-gfx950-mi355x-summary/SUMMARY.md}"
if [ ! -f "$TARGET" ]; then
  echo "UNCONFIRMED: target not found: $TARGET"
  echo "This script was never able to read the real file from here; upload,"
  echo "editing or posting are all outside it."
  exit 1
fi
# sha256 before and after proves the run did not change the file.
BEFORE=$(sha256sum "$TARGET" | cut -d' ' -f1)
python3 parse_steps.py "$TARGET"
AFTER=$(sha256sum "$TARGET" | cut -d' ' -f1)
if [ "$BEFORE" = "$AFTER" ]; then
  echo "read-only confirmed: sha256 unchanged $BEFORE"
else
  echo "FAIL: file changed ($BEFORE -> $AFTER)"
  exit 1
fi
