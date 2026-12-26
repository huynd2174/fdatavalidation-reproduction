#!/bin/bash
# Planner, RDFValidator, UDF and Fig. 14c measured in turn within one session, so that ratios between them do not depend on when each was run.
# The host of a cloud machine can change between sessions; seconds from different sessions must not be combined. usage: e18_interleaved.sh <rounds> <out.jsonl>
RB=${REPRO_BASE:-$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)/work}; S=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd); O=$(realpath -m "$2"); mkdir -p "$(dirname "$O")"; cd $S
P=$RB/flatpak/bin/python; export LD_LIBRARY_PATH=$RB/fpy/flatpak/lib REPRO_WORK=$RB/w MPLBACKEND=Agg REPRO_OUT=$RB/interleaved; mkdir -p $REPRO_OUT/runs
for r in $(seq 1 $1); do
  for m in "planner 0" "rdf 3,4" "udf 9,13"; do set -- $m; $P e10_cause_probe.py round$r $1 $O $2; done
  $P e4_ecosystem.py il_$r 10,20 nov2024 | sed -n "s/'/\"/g; s/^{/{\"env\": \"round$r\", \"mode\": \"eco\", /p" >> $O
done
