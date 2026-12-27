#!/bin/bash
# Rebuild the authors' interpreter. Their pycaret log (DataProductLayer/DataProduct3/Code/logs.log, commit 9918558) prints
#   python: 3.11.9 (main, Nov 10 2011, 15:00:00) [GCC 13.2.0]     platform: Linux-6.1.0-26-amd64-x86_64-with-glibc2.38
# The build date is the SOURCE_DATE_EPOCH (1320937200) of the Freedesktop SDK, the Flatpak runtime. Release 23.08.17 has Python 3.11.9, gcc 13.2.0.
# Options below: freedesktop-sdk-23.08.17, elements/components/python3.bst and include/flags.yml. LTO, but no --enable-optimizations (no PGO).
# "pgo" is the same source and flags plus --enable-optimizations: the only difference between the two is PGO.
RB=${REPRO_BASE:-$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)/work}; S=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)   # RB: folder with the clone, the environments and the outputs
# usage: e11_build_python.sh [folder that holds cpython-3.11.9] [variants, default "flatpak pgo"]
set -e; B=${1:-$RB/fpy}; cd $B/cpython-3.11.9
export CFLAGS="-O2 -pipe -g -Wp,-D_FORTIFY_SOURCE=2 -Wp,-D_GLIBCXX_ASSERTIONS -fexceptions -fstack-protector-strong -grecord-gcc-switches -fasynchronous-unwind-tables -fstack-clash-protection -fcf-protection -fno-omit-frame-pointer"
export CXXFLAGS="$CFLAGS" LDFLAGS="-Wl,-z,relro,-z,now -Wl,--as-needed"
for v in ${2:-flatpak pgo}; do
  mkdir -p b_$v; cd b_$v; X=; [ $v = pgo ] && X=--enable-optimizations
  ../configure --prefix=$B/$v --enable-shared --without-ensurepip --with-system-expat --with-system-ffi --enable-loadable-sqlite-extensions --with-dbmliborder=gdbm --with-lto $X > c.log 2>&1
  LDFLAGS="$LDFLAGS" make -j4 > m.log 2>&1; make install > i.log 2>&1; cd ..
  LD_LIBRARY_PATH=$B/$v/lib $B/$v/bin/python3.11 -VV; date -u +%T
done
