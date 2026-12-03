#!/bin/bash -eu
#
# Copyright this project and it's contributors
# SPDX-License-Identifier: Apache-2.0
#
# Builds the Atheris fuzz harnesses in fuzz/ for ClusterFuzzLite.

pip3 install --no-cache-dir --require-hashes -r .clusterfuzzlite/requirements.txt

# Fail fast with exact file/line details if Python 3.11 cannot compile any module
python3 -m compileall -f -q lfx_tac_actions fuzz

# Bundle Cairo/X11 shared libraries omitted by PyInstaller's default exclusion list
CAIRO_LIB=$(ldconfig -p | awk '/libcairo\.so\.2 / {print $NF; exit}')
EXTRA_BINS=()
while IFS= read -r lib; do
  case "$(basename "$lib")" in
    libc.so*|libm.so*|libpthread.so*|libdl.so*|librt.so*|ld-linux*|libgcc_s.so*|libstdc++.so*|libasan*|libubsan*) ;;
    *) EXTRA_BINS+=(--add-binary "$lib:.") ;;
  esac
done < <(ldd "$CAIRO_LIB" | awk '/=> \// {print $3}')
EXTRA_BINS+=(--add-binary "$CAIRO_LIB:.")

for fuzzer in fuzz/fuzz_*.py; do
  name=$(basename -s .py "$fuzzer")

  compile_python_fuzzer "$fuzzer" \
    --paths=. \
    --paths=fuzz \
    --collect-submodules lfx_tac_actions \
    --collect-all cairocffi \
    --collect-all cairosvg \
    --collect-all jaraco \
    "${EXTRA_BINS[@]}"

  if [ -d "fuzz/corpus/$name" ]; then
    zip -qj "$OUT/${name}_seed_corpus.zip" "fuzz/corpus/$name"/*
  fi
done

