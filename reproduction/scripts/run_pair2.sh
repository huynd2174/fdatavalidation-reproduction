#!/bin/bash
RB=${REPRO_BASE:-$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)/work}; S=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)   # RB: folder with the clone, the environments and the outputs
until grep -q PAIR_DONE $RB/probe/pair.log; do sleep 2; done
cd $S; export REPRO_WORK=$RB/w MPLBACKEND=Agg REPRO_OUT=$RB/probe; O=$RB/probe/python_builds_large.jsonl
for e in flatpak exact flatpak exact exact flatpak; do export LD_LIBRARY_PATH=; [ $e != exact ] && export LD_LIBRARY_PATH=$RB/fpy/$e/lib; $RB/$e/bin/python e10_cause_probe.py $e rdf $O 7; done; echo PAIR2_DONE >> $RB/probe/pair.log
