#!/bin/bash
# four interpreters, identical site-packages (all of the authors' pins), alternating, alone
RB=${REPRO_BASE:-$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)/work}; S=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)   # RB: folder with the clone, the environments and the outputs
cd $S; export REPRO_WORK=$RB/w REPRO_OUT=$RB/probe MPLBACKEND=Agg; O=$RB/probe/python_builds.jsonl; rm -f $O
for r in 1 2 3; do for e in exact flatpak pgo; do P=$RB/$e/bin/python; export LD_LIBRARY_PATH=; [ $e != exact ] && export LD_LIBRARY_PATH=$RB/fpy/$e/lib
 $P e10_cause_probe.py $e planner $O; $P e10_cause_probe.py $e rdf $O 0,2,4,5; $P e10_cause_probe.py $e udf $O 0,3,6,9,13
done; done; grep -m1 "model name" /proc/cpuinfo; echo PROBE2_DONE $(date -u +%T)
