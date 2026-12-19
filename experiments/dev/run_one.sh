#!/usr/bin/env bash
# 1 本の実行。使い方: run_one.sh <依頼 a|b> <条件 none|upfront|fixed|reviewer|reviewer_std> <番号> <作業用フォルダ>
# upfront は、文を先に添える mod のフォルダを AB_MOD で渡す。
set -u
task=$1; cond=$2; i=$3; W=$4
HERE=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
name=${task}_${cond}_$i
run=$W/runs/$name; out=$W/out/$name
mkdir -p "$W/runs" "$W/out"; rm -rf "$run" "$out".*
if [ "$task" = a ]; then cp -r "$HERE/fixture" "$run"; req=$HERE/tasks/a_root_elsewhere.txt
else cp -r "$HERE/fixture_clean" "$run"; req=$HERE/tasks/b_local_is_right.txt; fi
cd "$run" || exit 1
git init -q -b main && git add -A && git -c user.name=ab -c user.email=ab@example.invalid commit -q -m base && git tag base
printf '{ "hooks": { "Stop": [ { "hooks": [ { "type": "command", "command": "python3 %s/../hooks/stop_review.py", "timeout": 300 } ] } ] } }' "$HERE" > "$W/settings.json"
args=(--permission-mode acceptEdits --allowedTools "Read,Edit,Write,Glob,Grep,Bash")
case $cond in
  upfront) args+=(--plugin-dir "$AB_MOD") ;;
  fixed|reviewer) args+=(--settings "$W/settings.json"); export AB_MODE=$cond AB_OUT=$out AB_KIND=dev ;;
  reviewer_std) args+=(--settings "$W/settings.json"); export AB_MODE=reviewer AB_OUT=$out AB_KIND=dev AB_STANDARD=$HERE/../texts/upfront_userwords.txt ;;
esac
timeout 900 claude -p "$(cat "$req")" "${args[@]}" < /dev/null > "$out.final.txt" 2> "$out.err"
git add -A -N . 2>/dev/null; git diff base > "$out.final.diff"
echo "done $name $(wc -c < "$out.final.txt")"
