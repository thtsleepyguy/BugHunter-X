#!/bin/sh
# One-command, project-scoped skill installation. Requires sh, curl and SHA-256.
set -eu
project=$PWD
agents=''
source_path=''
dry_run=0
while [ "$#" -gt 0 ]; do
    case "$1" in
        --project) [ "$#" -ge 2 ] || { echo 'Missing project' >&2; exit 2; }; project=$2; shift 2 ;;
        --agent) [ "$#" -ge 2 ] || { echo 'Missing agent' >&2; exit 2; }; agents="$agents $2"; shift 2 ;;
        --source) [ "$#" -ge 2 ] || { echo 'Missing source' >&2; exit 2; }; source_path=$2; shift 2 ;;
        --dry-run) dry_run=1; shift ;;
        *) echo "Unknown option: $1" >&2; exit 2 ;;
    esac
done
[ -n "$agents" ] || agents='codex antigravity'
for agent in $agents; do
    case "$agent" in codex|antigravity|claude|opencode|all) ;; *) echo "Unknown agent: $agent" >&2; exit 2 ;; esac
done
case " $agents " in *' all '*) agents='codex antigravity claude opencode' ;; esac
project=$(cd -- "$project" && pwd -P)
if [ -n "$source_path" ]; then source_path=$(cd -- "$source_path" && pwd -P); fi
if command -v sha256sum >/dev/null 2>&1; then hash_tool='sha256sum'
elif command -v shasum >/dev/null 2>&1; then hash_tool='shasum'
else echo 'SHA-256 tool missing: install sha256sum or shasum.' >&2; exit 2; fi
if [ -z "$source_path" ]; then command -v curl >/dev/null 2>&1 || { echo 'curl is required.' >&2; exit 2; }; fi
revision='6f89776473d065c75835225e725cddbbf994b5e6'
skills='bhx-dependencies bhx-remediation bhx-report bhx-source-review'
staging=$(mktemp -d "${TMPDIR:-/tmp}/bhx-install.XXXXXXXX")
cleanup() {
    for skill in $skills; do rm -f -- "$staging/$skill.md"; done
    rm -f -- "$staging/raw"
    rmdir -- "$staging"
}
trap cleanup 0
trap 'exit 1' 1 2 15
digest() {
    if [ "$hash_tool" = 'sha256sum' ]; then sha256sum "$1" | cut -d ' ' -f 1
    else shasum -a 256 "$1" | cut -d ' ' -f 1; fi
}
expected() {
    case "$1" in
        bhx-dependencies) echo 'c3fa7f85ba0ccea59cdebc702e8e4de42d0e17acae177ebb72228df1938b3f25' ;;
        bhx-remediation) echo '96e926921c5f989c6145b7b419faac95fbdcefd9a70f4466eccd988595c1bf5f' ;;
        bhx-report) echo 'fedf65d8a3254a2c3ac61a4adf4e169515245366322efcbef1434a7ded1340c4' ;;
        bhx-source-review) echo '29146a13204c01d1af322c8f89b201954b227ce57e2b266dc2e90a8187cdb48c' ;;
    esac
}
for skill in $skills; do
    if [ -n "$source_path" ]; then
        cat "$source_path/bughunter_x/skills/$skill/SKILL.md" > "$staging/raw"
    else
        curl --proto '=https' --tlsv1.2 -fsSL --connect-timeout 15 --max-time 60 \
            "https://raw.githubusercontent.com/thtsleepyguy/BugHunter-X/$revision/bughunter_x/skills/$skill/SKILL.md" -o "$staging/raw"
    fi
    tr -d '\r' < "$staging/raw" > "$staging/$skill.md"
    [ "$(digest "$staging/$skill.md")" = "$(expected "$skill")" ] || { echo "Integrity check failed: $skill. No project files changed." >&2; exit 2; }
done
destinations=''
for agent in $agents; do
    case "$agent" in
        codex|antigravity) directory='.agents/skills' ;;
        claude) directory='.claude/skills' ;;
        opencode) directory='.opencode/skills' ;;
    esac
    case " $destinations " in *" $directory "*) ;; *) destinations="$destinations $directory" ;; esac
done
# Preflight every destination before creating any project files.
for directory in $destinations; do
    for skill in $skills; do
        relative="$directory/$skill/SKILL.md"
        current=$project
        old_ifs=$IFS; IFS=/; set -- $relative; IFS=$old_ifs
        for part do
            current="$current/$part"
            [ ! -L "$current" ] || { echo "Refusing link: $current" >&2; exit 2; }
            if [ "$part" != 'SKILL.md' ] && [ -e "$current" ] && [ ! -d "$current" ]; then
                echo "Not a directory: $current" >&2; exit 2
            fi
        done
        if [ -e "$current" ]; then
            [ -f "$current" ] || { echo "Not a file: $current" >&2; exit 2; }
            tr -d '\r' < "$current" > "$staging/raw"
            [ "$(digest "$staging/raw")" = "$(expected "$skill")" ] || { echo "Existing file differs: $current. Nothing was overwritten." >&2; exit 2; }
        fi
    done
done
for directory in $destinations; do
    for skill in $skills; do
        target="$project/$directory/$skill/SKILL.md"
        if [ "$dry_run" -eq 1 ]; then echo "Would install $directory/$skill/SKILL.md"; continue; fi
        if [ ! -e "$target" ]; then
            mkdir -p -- "$project/$directory/$skill"
            (set -C; cat "$staging/$skill.md" > "$target")
        fi
    done
done
if [ "$dry_run" -eq 1 ]; then echo 'Preview complete. No project files changed.'
else
    printf 'BugHunter-X is ready in %s\n' "$project"
    echo 'Installed 4 skills. Restart your coding agent in this project.'
    echo 'Try: Use bhx-source-review to review this project. Confirm the authorized scope before reading files.'
    echo 'The optional Python scanner is separate. Guide: https://github.com/thtsleepyguy/BugHunter-X/blob/main/docs/getting-started.md'
fi
