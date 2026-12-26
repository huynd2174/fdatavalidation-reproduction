#!/bin/bash
# One source tree per distinct version of planner + executor + rules + code metadata + sdm.ttl + P2 + CSV, over all commits of all branches.
# Output: $REPRO_BASE/hist/trees/<key>, map in $REPRO_BASE/hist/map.txt. Used by e7_history_p2.py and e8_authors_scripts.sh.
RB=${REPRO_BASE:-$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)/work}; S=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)   # RB: folder with the clone, the environments and the outputs
mkdir -p $RB/hist/trees; cd $RB/repo
for c in $(git log --all --reverse --format=%h); do
 git ls-tree -r --name-only $c | grep -qE '(parser|planner)/(parser|planner)\.py$' || continue
 k=$(git ls-tree -r $c | grep -E '(parser|planner)/|translator/|SemanticDataModel/sdm.ttl|p2.json|clinical_info_v2.1.csv' | awk '{print $3}' | sort | md5sum | cut -c1-8)
 [ -d $RB/hist/trees/$k ] && { echo "$c same as $k"; continue; }
 mkdir -p $RB/hist/trees/$k; git archive $c | tar -x -C $RB/hist/trees/$k --exclude='*.png'; echo "$c $k"
 grep -rl '/home/acraf/psr/Fdatavalidation' $RB/hist/trees/$k --include=*.ttl --include=*.py | xargs -r sed -i "s#/home/acraf/psr/Fdatavalidation#$RB/hist/trees/$k#g"
done | tee $RB/hist/map.txt
# 4819bfd and 238a68e renamed the rule folders but their parser.py still reads the old names
for k in 8c25df48 8a1cf371; do ln -sfn Layer1 $RB/hist/trees/$k/Connector/ValidationFramework/parser/rules/initOP; ln -sfn Layer2 $RB/hist/trees/$k/Connector/ValidationFramework/parser/rules/OPS; done
