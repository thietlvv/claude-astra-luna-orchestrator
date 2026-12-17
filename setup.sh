#!/bin/sh
# Install the astra-orchestrator for Claude Code into another repository.
# Builds <target>/.claude/ from template/ using one line of profiles.conf,
# and creates or appends <target>/CLAUDE.md.
#
#   ./setup.sh                                   interactive
#   ./setup.sh --target ../app --profile pro     no prompts for target/profile
#   ./setup.sh --target ../app --profile pro --yes   also replace changed files
#   ./setup.sh --list                            list profiles
set -eu
here=$(cd "$(dirname "$0")" && pwd)
conf="$here/profiles.conf"
target=""; profile=""; yes=0

profiles() { grep -v '^[[:space:]]*#' "$conf" | awk 'NF {print $1}'; }
while [ $# -gt 0 ]; do
  case "$1" in
    --target) target=$2; shift 2 ;;
    --profile) profile=$2; shift 2 ;;
    --yes|-y) yes=1; shift ;;
    --list) profiles; exit 0 ;;
    -h|--help) sed -n '2,9p' "$0"; exit 0 ;;
    *) echo "Unknown option: $1" >&2; exit 1 ;;
  esac
done

if [ -z "$target" ]; then printf 'Target repository path: '; IFS= read -r target || exit 1; fi
[ -d "$target" ] || { echo "Not a directory: $target" >&2; exit 1; }
target=$(cd "$target" && pwd)
[ "$target" = "$here" ] && { echo "Choose a repository other than this one." >&2; exit 1; }

if [ -z "$profile" ]; then
  i=1; for p in $(profiles); do echo "  $i) $p"; i=$((i+1)); done
  printf 'Select profile [number or name] (default 1): '
  IFS= read -r profile || profile=""
  [ -z "$profile" ] && profile=1
fi
case "$profile" in *[!0-9]*) ;; *) profile=$(profiles | sed -n "${profile}p") ;; esac
line=$(grep -v '^[[:space:]]*#' "$conf" | awk -v p="$profile" '$1 == p')
[ -n "$line" ] || { echo "Unknown profile: $profile (see --list)" >&2; exit 1; }
set -- $line
PROFILE=$1 ROOT_MODEL=$2 ROOT_EFFORT=$3 EXEC_MODEL=$4 EXEC_EFFORT=$5 REVIEW_MODEL=$6 REVIEW_EFFORT=$7 MAXPAR=$8
# effortLevel in settings accepts up to xhigh; use `claude --effort max` for max.
SETTINGS_EFFORT=$ROOT_EFFORT; [ "$ROOT_EFFORT" = max ] && SETTINGS_EFFORT=xhigh

stage=$(mktemp -d); trap 'rm -rf "$stage"' EXIT
render() {
  sed -e "s/{{PROFILE}}/$PROFILE/g" -e "s/{{ROOT_MODEL}}/$ROOT_MODEL/g" -e "s/{{ROOT_EFFORT}}/$ROOT_EFFORT/g" \
      -e "s/{{EXEC_MODEL}}/$EXEC_MODEL/g" -e "s/{{EXEC_EFFORT}}/$EXEC_EFFORT/g" \
      -e "s/{{REVIEW_MODEL}}/$REVIEW_MODEL/g" -e "s/{{REVIEW_EFFORT}}/$REVIEW_EFFORT/g" \
      -e "s/{{MAXPAR}}/$MAXPAR/g" "$1"
}
( cd "$here/template" && find . -type f ) | while IFS= read -r rel; do
  rel=${rel#./}; mkdir -p "$stage/$(dirname "$rel")"
  render "$here/template/$rel" > "$stage/$rel"
  [ -x "$here/template/$rel" ] && chmod +x "$stage/$rel"
done
cat > "$stage/settings.json" <<JSON
{
  "\$schema": "https://json.schemastore.org/claude-code-settings.json",
  "model": "$ROOT_MODEL",
  "effortLevel": "$SETTINGS_EFFORT",
  "permissions": { "defaultMode": "default" },
  "sandbox": { "enabled": true },
  "env": {
    "CLAUDE_CODE_MAX_CONCURRENT_SUBAGENTS": "$MAXPAR",
    "CLAUDE_CODE_SUBAGENT_MODEL": "$EXEC_MODEL"
  }
}
JSON

confirm() {
  [ "$yes" = 1 ] && return 0
  ( : </dev/tty ) 2>/dev/null || return 1
  printf '%s [y/N] ' "$1"; IFS= read -r a </dev/tty || a=""
  case "$a" in y|Y|yes|YES) return 0 ;; *) return 1 ;; esac
}
( cd "$stage" && find . -type f ) | sort | while IFS= read -r rel; do
  rel=${rel#./}; dst="$target/.claude/$rel"
  if [ -e "$dst" ] && cmp -s "$stage/$rel" "$dst"; then continue; fi
  if [ -e "$dst" ] && ! confirm "Replace existing .claude/$rel?"; then echo "  kept .claude/$rel"; continue; fi
  mkdir -p "$(dirname "$dst")"; cp -p "$stage/$rel" "$dst"; echo "  wrote .claude/$rel"
done

if [ ! -e "$target/CLAUDE.md" ]; then
  cp "$here/CLAUDE.md" "$target/CLAUDE.md"; echo "  wrote CLAUDE.md"
elif grep -q 'astra-orchestrator' "$target/CLAUDE.md"; then
  echo "  CLAUDE.md already mentions astra-orchestrator, left as is"
else
  { echo; sed '1d' "$here/CLAUDE.md"; } >> "$target/CLAUDE.md"; echo "  appended to CLAUDE.md"
fi
command -v jq >/dev/null 2>&1 || echo "Note: install jq; the read-only guard for explorer and reviewer blocks all Bash without it."
echo "Installed profile '$PROFILE' into $target"
echo "Next: cd \"$target\" && claude   (trust the folder when asked)"
