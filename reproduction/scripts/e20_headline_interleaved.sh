#!/bin/bash
# Headline ratio of Fig. 14b at 343,552 rows, measured in one session: UDF, RDFValidator, UDF. usage: e20_headline_interleaved.sh <out.jsonl>
RB=${REPRO_BASE:-$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)/work}; S=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd); O=$(realpath -m "$1"); cd $S
P=$RB/flatpak/bin/python; export LD_LIBRARY_PATH=$RB/fpy/flatpak/lib REPRO_WORK=$RB/w MPLBACKEND=Agg REPRO_OUT=$RB/interleaved
$P e10_cause_probe.py before udf $O 9,9,9; $P e10_cause_probe.py full rdf $O 9; $P e10_cause_probe.py after udf $O 9,9,9; echo HEADLINE_DONE
