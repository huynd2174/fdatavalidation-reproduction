#!/bin/bash
# paired control at larger sizes: both interpreters alternate in one session, same packages
RB=${REPRO_BASE:-$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)/work}; S=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)   # RB: folder with the clone, the environments and the outputs
cd $S; export REPRO_WORK=$RB/w MPLBACKEND=Agg; O=$RB/probe/python_builds_large.jsonl; rm -f $O
for r in 1 2; do for e in exact flatpak; do P=$RB/$e/bin/python; export LD_LIBRARY_PATH=; [ $e != exact ] && export LD_LIBRARY_PATH=$RB/fpy/$e/lib; export REPRO_OUT=$RB/probe/pair_$e
 $P e10_cause_probe.py $e rdf $O 7; $P e4_ecosystem.py pair_$r 30,60 nov2024 | tail -1
done; done; echo PAIR_DONE $(date -u +%T) $(grep -m1 "model name" /proc/cpuinfo)
