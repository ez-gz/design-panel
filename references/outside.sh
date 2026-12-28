#!/bin/bash
# outside.sh <run folder>: four outside runs at once. Needs outside/code (a copy of the code with NO data or names, plus RULES.md),
# outside/audit.txt and outside/ideas.txt (from briefs/outside.md). Takes up to 15 minutes; start it before the judges.
# Optional and macOS only (sandbox-exec). Needs the agy and devin CLIs; swap in the ones you have.
# These tools can read the whole disk, so the sandbox hides personal folders from them.
set -u; J=$(cd "$1/outside" && pwd -P); mkdir -p "$J/w"; O="$(dirname "$J")/out"
cat > "$J/deny.sb" <<S
(version 1)
(allow default)
(deny file-read* (subpath "$HOME/Desktop") (subpath "$HOME/Documents") (subpath "$HOME/Downloads") (subpath "$HOME/.claude") (subpath "$HOME/.codex"))
(allow file-read-metadata)
(allow file-read* (subpath "$J"))
S
S=(/usr/bin/sandbox-exec -f "$J/deny.sb")
AGY=(agy --mode auto --model "${AGY_MODEL:-gemini-4-neon-high}" --print-timeout 900s -p)
DEV=(devin --permission-mode normal --respect-workspace-trust false --verbosity 0)
(cd "$J/code" && "${S[@]}" "${AGY[@]}" "$(cat "$J/audit.txt")" > "$J/w/audit-agy.txt" 2> "$J/w/e1" </dev/null) &
(cd "$J/w"    && "${S[@]}" "${AGY[@]}" "$(cat "$J/ideas.txt")" > "$O/ideas-agy.txt" 2> "$J/w/e2" </dev/null) &
(cd "$J/code" && "${S[@]}" "${DEV[@]}" --model "${DEVIN_AUDIT:-swe-2-1-low}" --prompt-file "$J/audit.txt" -p > "$J/w/audit-devin.txt" 2> "$J/w/e3" </dev/null) &
(cd "$J/w"    && "${S[@]}" "${DEV[@]}" --model "${DEVIN_IDEAS:-gpt-6-2-sol-high}" --prompt-file "$J/ideas.txt" -p > "$O/ideas-devin.txt" 2> "$J/w/e4" </dev/null) &
wait; wc -c "$J"/w/audit-* "$O"/ideas-*; head -c 300 "$J"/w/e?
