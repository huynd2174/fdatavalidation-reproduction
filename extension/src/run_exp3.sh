#!/bin/bash
# TN3: J tiến trình song song, mỗi tiến trình giữ riêng một lõi (theo slot của xargs); mọi planner chịu cùng điều kiện.
# Tham số: kịch bản, số data product, biến thể, số lần, tệp kết quả
export PY=${PY:-python} J=${J:-3}
LINES_=${LINES_:-"own 90 head,nov2024,DSV+ 1 own_90.csv
shared 60 head,DSV+,-memo 2 shared_60.csv
own 60 head,nov2024,DSV+ 1 own_60a.csv
own 60 head,nov2024,DSV+ 1 own_60b.csv
own 60 head,nov2024,DSV+ 1 own_60c.csv
own 60 DSV+,-inplace,-dispatch,-prepared,-memo,-batch 3 abl_own_60.csv
own 40 head,nov2024,DSV+ 3 own_40.csv
own 30 head,nov2024,DSV+ 3 own_30.csv
shared 60 DSV+,-inplace,-dispatch,-prepared,-memo,-batch 3 abl_shared_60.csv
shared 30 head,DSV+ 3 shared_30.csv
own 20 head,nov2024,DSV+ 3 own_20.csv
own 10 head,nov2024,DSV+ 3 own_10.csv
own 150 DSV+ 3 own_150.csv
shared 150 DSV+ 3 shared_150.csv"}
echo "$LINES_" | xargs -P $J -L 1 --process-slot-var=SLOT bash -c \
  'taskset -c $((SLOT + 1)) $PY exp3_planner.py "$@" > /dev/null || echo FAIL "$@"' _
