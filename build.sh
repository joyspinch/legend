#!/usr/bin/env bash
# macOS/Linux 构建（发布档 + 驱动静态链接）：./build.sh [zanc 额外参数]  → build/mac/legend
set -euo pipefail
cd "$(dirname "$0")"
ZAN_HOME="${ZAN_HOME:-$HOME/Desktop/zan-lang}"
OUT="${OUT:-build/mac/legend}"
mkdir -p "$(dirname "$OUT")"
python3 tools/tr_tables.py client/src >/dev/null       # 数据表字面量 → LgTrData.zan
python3 ../tools/lang.py gen client/src                 # lang/*.json → LangData.zan
rm -f "$OUT"   # 先删旧产物：编译失败时 test -x 才能报错，不会误用旧二进制
"$ZAN_HOME/build/zanc" client/src ../common/kit ../common/platform/src --auto-stdlib --package-project "$ZAN_HOME" \
  --publish --link-mode static "$@" -o "$OUT" 2>&1 \
  | grep -v -E "debug info with an invalid version|duplicate libraries|nounwind|^Optimization report|^  (Escape|ARC|DCE|Devirt):|static-driver library" || true
test -x "$OUT"
