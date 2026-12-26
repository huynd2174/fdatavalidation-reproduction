#!/bin/bash
# Conditions closest to the authors': their own scripts, unmodified, alone on the machine, one process at a time.
# framework_benchmark.py : tree of commit 4819bfd (2024-11-24 09:05, last commit before their run logged at 23:03 that day).
#   Its parser.py reads rules/initOP and rules/OPS, but the same commit renamed them to rules/Layer1 and rules/Layer2; two symlinks restore the names.
# shacl_benchmark.py     : same timed code in 9918558 (which added their CSV) and today.
# policy_times.py        : same timed code in 8326dc3 (which added the figure) and today.
# ulimit -d 15 GB stands in for their 16 GB machine and keeps the container alive.
RB=${REPRO_BASE:-$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)/work}; S=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)   # RB: folder with the clone, the environments and the outputs
T14b=$RB/hist/trees/8c25df48; THEAD=$RB/hist/trees/273448fd; OUT=$RB/seq/runs; PY=$RB/main/bin/python
export MPLBACKEND=Agg; mkdir -p $OUT $RB/w8; echo 1000 > /proc/self/oom_score_adj; ulimit -d $((15*1024*1024))
bench() { # tree script csv rows_to_stop(0 = until it breaks) tag seed
  W=$RB/w8/$5; rm -rf $W; mkdir -p $W; cp $1/Connector/ValidationFramework/experiments/framework_comparision/shacl_shape.ttl $W/; cd $W
  cp $1/FederatedComputationalGovernance/SemanticDataModel/sdm.ttl $RB/w8/sdm.bak
  PYTHONHASHSEED=$6 PYTHONPATH=$1 $PY $1/Connector/ValidationFramework/experiments/framework_comparision/$2 > out.txt 2>&1 & P=$!
  while kill -0 $P 2>/dev/null; do sleep 2; [ $4 -gt 0 ] && [ -f $3 ] && [ $(wc -l < $3) -gt $4 ] && kill $P; done; wait $P; echo "$5 exit $? $(date -u +%T)"
  cp $RB/w8/sdm.bak $1/FederatedComputationalGovernance/SemanticDataModel/sdm.ttl
  cp $3 $OUT/fig14b_authors_$5.csv; grep -m1 -A3 "AbstractOP" out.txt | tr '\n' ' '; tail -n2 *.log 2>/dev/null; rm -f temp_*.csv; }
echo start $(date -u +%T)
bench $T14b framework_benchmark.py framework_benchmark_results.csv 0 framework_1 1
bench $T14b framework_benchmark.py framework_benchmark_results.csv 16 framework_2 2
bench $T14b framework_benchmark.py framework_benchmark_results.csv 16 framework_3 3
bench $THEAD shacl_benchmark.py shacl_benchmark_results.csv 10 shacl_1 1
bench $THEAD shacl_benchmark.py shacl_benchmark_results.csv 10 shacl_2 2
bench $THEAD shacl_benchmark.py shacl_benchmark_results.csv 0 shacl_3 3
cd $S; export REPRO_WORK=$RB/w REPRO_OUT=$RB/seq
for r in 2 3; do $PY e4_ecosystem.py seqA_rep$r 10,20,30,40,50,60,70,80,90,100 nov2024; done
REPRO_OUT=$RB/seq/e2 E2_REPS=10 $RB/ml/bin/python e2_policy_times.py 2>&1 | grep -v Warn
echo finished $(date -u +%T)
