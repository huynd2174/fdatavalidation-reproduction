#!/bin/bash
# Tạo thư mục làm việc: clone mã của tác giả ở đúng commit và dựng các môi trường Python.
# Dùng: ./setup.sh [main] [ml] [ext] [ext9] [exact]      mặc định: main ml ext ext9
#   main, ml, ext, ext9: xem requirements/. exact: toàn bộ requirements.txt của tác giả, dùng cho e10 và e12b.
# Thư mục làm việc: work/ trong repo, đổi bằng biến REPRO_BASE. Cần git và uv (pip install uv).
set -euo pipefail
ROOT=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd); B=${REPRO_BASE:-$ROOT/work}; mkdir -p "$B/w"
URL=https://github.com/HealthMesh/Fdatavalidation; COMMIT=9b88655
[ -d "$B/repo" ] || git clone -q "$URL" "$B/repo"
git -C "$B/repo" checkout -q $COMMIT
[ -e "$B/w/Fdatavalidation" ] || git clone -q "$B/repo" "$B/w/Fdatavalidation"
git -C "$B/w/Fdatavalidation" checkout -q $COMMIT
[ $# -gt 0 ] || set -- main ml ext ext9
for e in "$@"; do
  r="$ROOT/requirements/$e.txt"; [ "$e" = exact ] && r="$B/repo/requirements.txt"
  [ -f "$r" ] || { echo "Không có môi trường '$e'"; exit 1; }
  v=3.11; [ "$e" = ext9 ] && v=3.12
  [ -d "$B/$e" ] || uv venv -q --python $v "$B/$e"
  uv pip install -q --python "$B/$e/bin/python" -r "$r"; echo "xong: $e ($("$B/$e/bin/python" -V))"
done
