#!/bin/bash
# TN1: chạy tuần tự từng tiến trình. Tham số 1: k lớn nhất cho công cụ bảng (mặc định 15 = 21.987.328 dòng)
PY=${PY:-python}; K=${1:-15}; KS=$(for k in 0 3 6 9 11 13 15; do [ $k -le $K ] && echo $k; done | paste -sd,)
$PY exp1_scale.py 3 exp1_tabular.csv original:$KS dsv_pandas:$KS dsv_duckdb:$KS dsv_duckdb1:$KS pandas_manual:$KS pandera:$KS great_expectations:$KS
$PY exp1_scale.py 3 exp1_shacl.csv shacl_paper:0,3,5,6 shacl_fair_rdfs:0,3,6,7 shacl_fair:0,3,6,9
