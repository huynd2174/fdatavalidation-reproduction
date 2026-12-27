#!/bin/bash
# Commit one raw result file to the branch ket-qua-may-khac; other jobs push there too, so retry.
f=$(realpath "$1"); t=$(mktemp -d); git config --global user.name github-actions; git config --global user.email github-actions@users.noreply.github.com
U=$(git config remote.origin.url); H=$(git config --get http.https://github.com/.extraheader)
for i in $(seq 8); do
  rm -rf "$t"/r; git -c "http.https://github.com/.extraheader=$H" clone -q --depth 1 -b ket-qua-may-khac "$U" "$t"/r 2>/dev/null || { git init -q -b ket-qua-may-khac "$t"/r; git -C "$t"/r remote add origin "$U"; }
  cp "$f" "$t"/r/; git -C "$t"/r add -A; git -C "$t"/r commit -qm "$(basename "$f")"
  git -C "$t"/r -c "http.https://github.com/.extraheader=$H" push -q origin ket-qua-may-khac && exit 0; sleep $((RANDOM % 20 + 5))
done; exit 1
