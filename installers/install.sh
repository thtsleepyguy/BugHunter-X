#!/bin/sh
# Usage: sh installers/install.sh PROJECT [codex antigravity claude opencode]
set -eu
if [ "$#" -lt 1 ]; then
    echo 'Usage: install.sh PROJECT [AGENT ...]' >&2
    exit 2
fi
project=$1
shift
# Resolve before changing into the toolkit checkout.
project=$(cd -- "$project" && pwd -P)
if [ "$#" -eq 0 ]; then set -- codex antigravity; fi
source_root=$(CDPATH= cd -- "$(dirname -- "$0")/.." && pwd -P)
cd -- "$source_root"
for agent do
    case "$agent" in codex|antigravity|claude|opencode) ;; *) echo "Unknown agent: $agent" >&2; exit 2 ;; esac
done
# One invocation preflights all selected adapters before writing any skill.
case "$#" in
  1) exec "${PYTHON:-python3}" -m bughunter_x install --project "$project" --agent "$1" ;;
  2) exec "${PYTHON:-python3}" -m bughunter_x install --project "$project" --agent "$1" --agent "$2" ;;
  3) exec "${PYTHON:-python3}" -m bughunter_x install --project "$project" --agent "$1" --agent "$2" --agent "$3" ;;
  4) exec "${PYTHON:-python3}" -m bughunter_x install --project "$project" --agent "$1" --agent "$2" --agent "$3" --agent "$4" ;;
  *) echo 'Choose one to four agents' >&2; exit 2 ;;
esac
