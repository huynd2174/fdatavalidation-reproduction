#!/bin/bash
# Chạy thử nhanh từng phần (vài phút) để biết repo chạy được. Đây không phải phép đo: mọi kết quả ghi vào work/check, không đụng tới results/.
# Dùng: ./check.sh (sau ./setup.sh).
ROOT=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd); export REPRO_BASE=${REPRO_BASE:-$ROOT/work}; B=$REPRO_BASE; C=$B/check
rm -rf "$C"; mkdir -p "$C/log"; export MPLBACKEND=Agg REPRO_WORK=$B/w REPRO_OUT=$C/reproduction EXT_WORK=$B/ext EXT_OUT=$C/extension; rm -f "$C/fail"
mkdir -p "$REPRO_OUT/runs" "$EXT_OUT/results/runs" "$EXT_WORK"; [ -e "$EXT_WORK/repo" ] || git clone -q "$B/repo" "$EXT_WORK/repo"
run() { n=$1; shift; t=$SECONDS; if "$@" > "$C/log/$n.txt" 2>&1; then echo "đạt    $n ($((SECONDS - t)) s)"; else echo "HỎNG   $n, xem $C/log/$n.txt"; touch "$C/fail"; fi; }
# hai nhóm chạy song song, mỗi nhóm tuần tự
(
cd "$ROOT/reproduction/scripts"
run quy_trinh_5_policy     "$B/ml/bin/python" e1_workflow.py patched 0
run hinh_13                "$B/main/bin/python" e1b_fig13_paper.py
run hinh_13a_dieu_kien     "$B/main/bin/python" e14_fig13a_conditions.py
run hinh_14a               env E2_REPS=1 "$B/ml/bin/python" e2_policy_times.py
run hinh_14b_framework     "$B/main/bin/python" e3_framework_vs_rdf.py framework p2 3 1
run hinh_14b_rdf           "$B/main/bin/python" e3_framework_vs_rdf.py shacl 0,1 all
run hinh_14c               "$B/main/bin/python" e4_ecosystem.py 0 10 nov2024
cp -r "$ROOT/reproduction" "$C/reproduction_copy"
run bang_nguyen_nhan       "$B/main/bin/python" e13_cause_table.py "$C/reproduction_copy" "$B/repo"
run mot_he_so_may          "$B/main/bin/python" e15_one_machine_factor.py "$C/reproduction_copy" "$B/repo"
run doc_so_hinh_14a        "$B/main/bin/python" e16_digitize_fig14a.py "$B/repo/Connector/ValidationFramework/experiments/policy_times/policy_times.png" "$C/fig14a.csv"
run ti_le_cung_buoi        "$B/main/bin/python" e19_ratios_between_workloads.py "$C/reproduction_copy" "$B/repo"
run p5_tra_loi             "$B/main/bin/python" e22_p5_semantics.py
run p3_kieu_du_lieu        "$B/main/bin/python" e23_p3_types.py
run so_cac_may             "$B/main/bin/python" e26_compare_machines.py "$B/repo/Connector/ValidationFramework/experiments/framework_comparision" "$C/reproduction_copy/results"
K="$C/reproduction_copy/results/chung_minh/tho"; mkdir -p "$C/chung_minh"
run cham_lan_do_chinh_thuc "$B/main/bin/python" e29_verdicts.py "$K" "$B/repo" "$C/chung_minh"
run cham_lan_do_them       "$B/main/bin/python" e29_verdicts.py "$K" "$B/repo" "$C/chung_minh" added
run hinh_14a_dieu_kien     "$B/main/bin/python" e35_fig14a_effects.py "$K" "$C/chung_minh/fig14a_conditions_effects.csv"
run so_tung_diem           "$B/main/bin/python" e31_every_point.py "$K" "$B/repo" "$C/chung_minh"
run xac_nhan_epyc_7763     "$B/main/bin/python" e33_added_runs.py "$K" "$K" "$B/repo" "$C/chung_minh" "$C/chung_minh"
) &
(
cd "$ROOT/extension/src"; export PY=$B/ext/bin/python
run mo_rong_kiem_thu         "$PY" test_ext.py
run mo_rong_toan_tu        "$PY" exp2_correctness.py a
run mo_rong_planner        "$PY" exp3_planner.py own 3 head,nov2024,DSV+ 1 check.csv
run mo_rong_quy_mo         "$PY" exp1_scale.py 1 check_tn1.csv original:0 dsv_pandas:0 dsv_duckdb:0 pandera:0 great_expectations:0 shacl_fair:0
run mo_rong_nhieu_chinh_sach "$PY" exp4_fusion.py a 2 1
run mo_rong_gop_an_toan    "$PY" exp11_secure.py
run mo_rong_doi_chieu     "$B/ext9/bin/python" exp9_joint.py check
) &
wait; [ ! -e "$C/fail" ]
