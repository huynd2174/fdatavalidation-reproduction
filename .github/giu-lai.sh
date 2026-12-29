#!/bin/bash
# Lưu cả thư mục kết quả của một job vào nhánh ket-qua-chung-minh, dù kết quả thế nào. Nhiều job cùng đẩy, nên thử lại khi bị chen.
f=$(cd "$1" && pwd); n=$(basename "$f"); t=$(mktemp -d); git config --global user.name github-actions; git config --global user.email github-actions@users.noreply.github.com
U=$(git config remote.origin.url); H=$(git config --get http.https://github.com/.extraheader); B=ket-qua-chung-minh
for i in $(seq 25); do
  rm -rf "$t"/r; git -c "http.https://github.com/.extraheader=$H" clone -q --depth 1 -b $B "$U" "$t"/r 2>/dev/null || { git init -q -b $B "$t"/r; git -C "$t"/r remote add origin "$U"; }
  mkdir -p "$t/r/lan-$GITHUB_RUN_ID"; cp -R "$f" "$t/r/lan-$GITHUB_RUN_ID/"; git -C "$t"/r add -A; git -C "$t"/r commit -qm "$n, run $GITHUB_RUN_ID"
  git -C "$t"/r -c "http.https://github.com/.extraheader=$H" push -q origin $B && exit 0; sleep $((RANDOM % 15 + 3))
done; exit 1
