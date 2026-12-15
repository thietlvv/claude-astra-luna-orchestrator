#!/bin/sh
# Install an astra-orchestrator profile for Claude Code into another repository.
# Copies profiles/<profile>/.claude/ to <target>/.claude/ and adds CLAUDE.md.
set -eu
here=$(cd "$(dirname "$0")" && pwd)
profiles="pro plus pro-max-2-subagents plus-max-2-subagents GPT6-SolMax-LunaMax GPT6-SolMedium-LunaMax"

printf 'Target repository path: '
IFS= read -r target || exit 1
[ -d "$target" ] || { echo "Not a directory: $target" >&2; exit 1; }
target=$(cd "$target" && pwd)
[ "$target" = "$here" ] && { echo "Choose a repository other than this one." >&2; exit 1; }

i=1; for p in $profiles; do echo "  $i) $p"; i=$((i+1)); done
printf 'Select profile [1-6] (default 1): '
IFS= read -r choice || choice=""
[ -z "$choice" ] && choice=1
profile=""; i=1
for p in $profiles; do
  if [ "$choice" = "$i" ] || [ "$choice" = "$p" ]; then profile=$p; fi
  i=$((i+1))
done
[ -n "$profile" ] || { echo "Unknown profile: $choice" >&2; exit 1; }
src="$here/profiles/$profile/.claude"

confirm() { printf '%s [y/N] ' "$1"; IFS= read -r a || a=""; case "$a" in y|Y|yes|YES) return 0;; *) return 1;; esac; }

# .claude/ files: ask before replacing any file that already exists
find "$src" -type f | while IFS= read -r f; do
  rel=${f#"$src"/}; dst="$target/.claude/$rel"
  if [ -e "$dst" ] && ! cmp -s "$f" "$dst"; then
    confirm "Replace existing .claude/$rel?" </dev/tty || { echo "  kept .claude/$rel"; continue; }
  fi
  mkdir -p "$(dirname "$dst")"; cp "$f" "$dst"; echo "  wrote .claude/$rel"
done

# CLAUDE.md: create, or append the policy once
if [ ! -e "$target/CLAUDE.md" ]; then
  cp "$here/CLAUDE.md" "$target/CLAUDE.md"; echo "  wrote CLAUDE.md"
elif grep -q 'astra-orchestrator' "$target/CLAUDE.md"; then
  echo "  CLAUDE.md already mentions astra-orchestrator, left as is"
else
  { echo; sed '1d' "$here/CLAUDE.md"; } >> "$target/CLAUDE.md"; echo "  appended to CLAUDE.md"
fi
echo "Installed profile '$profile' into $target"
echo "Next: cd \"$target\" && claude   (trust the folder when asked)"
