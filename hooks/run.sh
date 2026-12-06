#!/bin/sh
# Runs an Averforge hook script for Claude Code: sh run.sh <path to the hook's .py file> [arguments].
# Uses python3, or python where only that works (on Windows python3 is often a stub that fails).
# With neither, the risk gate blocks the tool call (exit 2) and the Handoff hook does nothing.
for p in python3 python; do
  if command -v "$p" >/dev/null 2>&1 && "$p" -c '' 2>/dev/null; then
    exec "$p" "$@"
  fi
done
case "$1" in
  *risk_gate.py) echo 'averforge risk gate: python3 or python not found, so this tool call cannot be checked. Blocked.' >&2; exit 2 ;;
esac
exit 0
