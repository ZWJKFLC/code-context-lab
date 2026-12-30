#!/usr/bin/env bash
set -eu
if (( $# < 2 )) || [[ ! -d $1 ]]; then
  printf '%s\n' '用法  bash locate.sh 目录 关键词 [更多关键词...]' >&2
  exit 2
fi
dir=$1
shift
args=()
for term in "$@"; do
  [[ -n $term ]] || { echo '关键词不能为空' >&2; exit 2; }
  args+=(-e "$term")
done
rg --no-config --color=never --no-heading -n -H -F --max-columns 180 \
  --max-columns-preview "${args[@]}" -- "$dir" |
  awk 'NR <= 12 {print} NR == 13 {print "只显示前 12 行，请缩小范围。"}'
exit "${PIPESTATUS[0]}"
