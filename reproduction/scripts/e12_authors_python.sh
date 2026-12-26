#!/bin/bash
# Figs. 14a-c again with the interpreter rebuilt by e11_build_python.sh and every package of the authors' requirements.txt; one process at a time.
# Same trees and scripts as e8_authors_scripts.sh. Order: one pass over everything, then the repeats.
RB=${REPRO_BASE:-$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)/work}; S=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)   # RB: folder with the clone, the environments and the outputs
T14b=$RB/hist/trees/8c25df48; THEAD=$RB/hist/trees/273448fd; OUT=$RB/fpres; PY=$RB/flatpak/bin/python
export LD_LIBRARY_PATH=$RB/fpy/flatpak/lib MPLBACKEND=Agg; mkdir -p $OUT/runs $RB/w12; echo 1000 > /proc/self/oom_score_adj; ulimit -d $((15*1024*1024))
cpu() { echo "$1 $(date -u +%T) $(grep -m1 'model name' /proc/cpuinfo | cut -d: -f2) up $(cut -d. -f1 /proc/uptime)"; }
bench() { W=$RB/w12/$5; rm -rf $W; mkdir -p $W; cp $1/Connector/ValidationFramework/experiments/framework_comparision/shacl_shape.ttl $W/; cd $W
  cp $1/FederatedComputationalGovernance/SemanticDataModel/sdm.ttl $RB/w12/sdm.bak; cpu "$5 start"
  PYTHONHASHSEED=$6 PYTHONPATH=$1 $PY $1/Connector/ValidationFramework/experiments/framework_comparision/$2 > out.txt 2>&1 & P=$!
  while kill -0 $P 2>/dev/null; do sleep 2; [ -f $3 ] && [ $(wc -l < $3) -gt $4 ] && kill $P 2>/dev/null; done; wait $P; cpu "$5 exit $?"
  cp $RB/w12/sdm.bak $1/FederatedComputationalGovernance/SemanticDataModel/sdm.ttl; cp $3 $OUT/runs/fig14b_fpy_$5.csv; rm -f temp_*.csv; }
eco() { cd $S; cpu "eco $1"; REPRO_WORK=$RB/w REPRO_OUT=$OUT $PY e4_ecosystem.py fpy_rep$1 10,20,30,40,50,60,70,80,90,100 nov2024 | tail -1; }
for r in 1 2 3; do
  bench $T14b framework_benchmark.py framework_benchmark_results.csv 16 framework_$r $r
  [ $r = 1 ] && { cd $S; cpu 14a; REPRO_WORK=$RB/w REPRO_OUT=$OUT E2_REPS=10 $RB/flatpakml/bin/python e2_policy_times.py 2>&1 | grep -v Warn | tail -12; }
  eco $r
  bench $THEAD shacl_benchmark.py shacl_benchmark_results.csv 10 shacl_$r $r
done; cpu ALL_DONE
