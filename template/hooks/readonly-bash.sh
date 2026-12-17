#!/usr/bin/env bash
# PreToolUse hook for the read-only roles (explorer, reviewer).
# Allows a small set of read-only shell commands and blocks everything else
# with exit code 2. It is a guard, not a security boundary.
set -u

block() { echo "Blocked by readonly-bash: $1. This role is read-only; use Read, Grep, Glob or a read-only command." >&2; exit 2; }

command -v jq >/dev/null 2>&1 || block "jq is not installed, so the command cannot be checked"
cmd=$(jq -er '.tool_input.command // ""') || block "cannot read hook input"
[ -z "$cmd" ] && exit 0

case "$cmd" in *$'\n'*) block "multi-line commands are not allowed" ;; esac

# Drop harmless redirections, then refuse any other redirection or substitution.
s=$cmd
for r in '2>&1' '&>/dev/null' '2>/dev/null' '>/dev/null' '1>/dev/null'; do s=${s//"$r"/ }; done
case "$s" in
  *'>'*|*'`'*|*'$('*|*'<('*) block "redirection or command substitution" ;;
esac

# Split on control operators and check each simple command.
segs=$(printf '%s' "$s" | sed -e 's/&&/\n/g' -e 's/||/\n/g' -e 's/[;|&]/\n/g')
while IFS= read -r seg; do
  seg=${seg#"${seg%%[![:space:]]*}"}; seg=${seg%"${seg##*[![:space:]]}"}
  [ -z "$seg" ] && continue
  read -r w1 w2 _ <<<"$seg"
  case "$w1" in
    *=*) block "environment assignments are not allowed ($w1)" ;;
    cd|pwd|ls|cat|head|tail|wc|stat|file|grep|egrep|fgrep|rg|uniq|cut|tr|cmp|diff|basename|dirname|realpath|readlink|echo|printf|which|type|true|jq|du) ;;
    find)
      case " $seg " in *' -delete'*|*' -exec'*|*' -ok'*|*' -fprint'*|*' -fls'*) block "find with -delete, -exec or -fprint" ;; esac ;;
    sort|tree)
      case " $seg " in *' -o'*|*' --output'*) block "$w1 writing to a file" ;; esac ;;
    sed)
      [[ $seg =~ ^sed\ -n\ [\'\"]?[0-9]+(,[0-9\$]+)?p[\'\"]?(\ |$) ]] || block "only 'sed -n N,Mp FILE' is allowed" ;;
    git)
      sub=$w2
      if [ "$sub" = "-C" ] || [ "$sub" = "--no-pager" ]; then
        set -- $seg; shift
        [ "$1" = "-C" ] && shift 2 || shift
        sub=${1:-}
      fi
      case " $seg " in *' --output'*) block "git --output writes a file" ;; esac
      case "$sub" in
        log|diff|show|status|blame|grep|ls-files|ls-tree|rev-parse|shortlog|describe|cat-file|merge-base) ;;
        branch) case " $seg " in *' --show-current '*|*' --list '*|*' -a '*|*' -r '*) ;; *) [ "$seg" = "git branch" ] || block "git branch with arguments" ;; esac ;;
        *) block "git $sub is not a read-only subcommand" ;;
      esac ;;
    *) block "'$w1' is not on the read-only list" ;;
  esac
done <<<"$segs"
exit 0
