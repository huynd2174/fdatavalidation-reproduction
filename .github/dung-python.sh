#!/bin/bash
# Ubuntu 24.04 (máy ảo của GitHub hoặc container): dựng Python 3.11.9 với đúng cờ biên dịch của tác giả vào work/fpy, rồi cài đúng phiên bản thư viện.
# Dùng: dung-python.sh [ml]; "ml" cài thêm môi trường có pycaret.
set -e; S=; [ "$(id -u)" = 0 ] || S=sudo
$S apt-get update -q >/dev/null; $S apt-get install -y -q build-essential git curl ca-certificates libexpat1-dev libffi-dev libsqlite3-dev libgdbm-dev libssl-dev zlib1g-dev libbz2-dev liblzma-dev libreadline-dev uuid-dev libgomp1 >/dev/null
mkdir -p work/fpy; curl -sSL https://www.python.org/ftp/python/3.11.9/Python-3.11.9.tgz | tar xz -C work/fpy; mv work/fpy/Python-3.11.9 work/fpy/cpython-3.11.9
bash reproduction/scripts/e11_build_python.sh "$PWD/work/fpy" flatpak
export LD_LIBRARY_PATH=$PWD/work/fpy/flatpak/lib; for e in main "$@"; do work/fpy/flatpak/bin/python3.11 -m venv --without-pip work/$e; done
curl -sSL https://github.com/astral-sh/uv/releases/latest/download/uv-x86_64-unknown-linux-gnu.tar.gz | tar xz -C work --strip-components 1
for e in main "$@"; do work/uv pip install -q --python work/$e/bin/python -r requirements/$e.txt; done
