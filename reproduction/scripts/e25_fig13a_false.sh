#!/bin/bash
# Where can Fig. 13a's "false" for P2 on DP1 come from? Runs the authors' own Fig. 14b benchmark of commit fe91780 (tree 6d7245f5) from a
# graph without leftover checkers, stops it after 21,472 rows, and asks the Fig. 13a query. 20 hash seeds, 3 at a time (verdicts only, no timing).
# Needs e7_prepare_history.sh. Output: $REPRO_BASE/e25/fig13a_false_by_seed.csv
RB=${REPRO_BASE:-$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)/work}; S=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd); PY=${PY:-$RB/main/bin/python}
export RB S PY MPLBACKEND=Agg T0=$RB/hist/trees/6d7245f5; mkdir -p $RB/e25
one() { W=$RB/e25/r$1; rm -rf $W; mkdir -p $W/run; cp -r $T0 $W/tree; G=$W/tree/FederatedComputationalGovernance/SemanticDataModel/sdm.ttl; sed -i "s#$T0#$W/tree#g" $G
  $PY - $G <<'P'
import sys
from rdflib import Graph, Namespace
g = Graph().parse(sys.argv[1]); tb = Namespace("http://www.semanticweb.org/acraf/ontologies/2024/healthmesh/tbox#")
for pc in set(g.subjects(tb.accordingTo, None)): g.remove((pc, None, None))
g.remove((None, tb.result, None)); g.serialize(sys.argv[1], format="turtle")
P
  cp $G $W/before.ttl; B=$W/tree/Connector/ValidationFramework/experiments/framework_comparision/framework_benchmark.py
  sed -i 's/            iteration += 1/            iteration += 1\n            if iteration == 6: break/' $B
  (cd $W/run; PYTHONHASHSEED=$1 PYTHONPATH=$W/tree timeout 300 $PY $B > out.txt 2>&1)
  $PY $S/e25_fig13a_false.py $W/before.ttl $G $W/o.csv > /dev/null; echo "$1,21472,$(tail -n +2 $W/o.csv | cut -d, -f3)"; rm -rf $W; }
export -f one; { echo seed,largest_size,stored_verdict_of_p2_on_dp1; seq 1 20 | xargs -P 3 -I{} bash -c 'one {}' | sort -n; } | tee $RB/e25/fig13a_false_by_seed.csv
