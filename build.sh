#!/usr/bin/env bash
# macOS/Linux 构建（发布档 + 驱动静态链接 + 压缩加密单包内嵌）：./build.sh [zanc 额外参数]  → build/mac/legend
set -euo pipefail
cd "$(dirname "$0")"
ZAN_HOME="${ZAN_HOME:-$(cd "$(dirname "$0")" && while [ "$PWD" != "/" ] && [ ! -d "$PWD/zan-lang" ]; do cd ..; done; [ -d "$PWD/zan-lang" ] && echo "$PWD/zan-lang" || echo "$HOME/Desktop/zan-lang")}"
ZAN_PKG_ARGS=()
if [ ! -d "$ZAN_HOME/packages" ]; then
  ZAN_PACKAGES_DIR="${ZAN_PACKAGES_DIR:-$(dirname "$ZAN_HOME")/zan-packages-split}"
  [ -d "$ZAN_PACKAGES_DIR" ] && ZAN_PKG_ARGS=(--pkg-dir "$ZAN_PACKAGES_DIR")
fi
if [ "$(uname)" = Darwin ] && [ -z "${DYLD_LIBRARY_PATH:-}" ]; then
  for d in "$HOME/.homebrew/opt/llvm/lib" "$(dirname "$(dirname "$ZAN_HOME")")/.homebrew/opt/llvm/lib" /opt/homebrew/opt/llvm/lib /usr/local/opt/llvm/lib; do
    if [ -d "$d" ]; then export DYLD_LIBRARY_PATH="$d"; break; fi
  done
fi
OUT="${OUT:-build/mac/legend}"
mkdir -p "$(dirname "$OUT")"
python3 tools/tr_tables.py client/src >/dev/null       # 数据表字面量 → LgTrData.zan
python3 ../tools/lang.py gen client/src                 # lang/*.json → LangData.zan
python3 tools/pack_assets.py assets build/assets.pak    # 压缩并流加密全套美术资源 → build/assets.pak
rm -f "$OUT"   # 先删旧产物：编译失败时 test -x 才能报错，不会误用旧二进制
"$ZAN_HOME/build/zanc" client/src ../common/kit ../common/platform/src \
  --embed build/assets.pak=assets.pak --icon assets/icon.png \
  -D ZAN_GUI_WITH_CPU --auto-stdlib --package-project "$ZAN_HOME" ${ZAN_PKG_ARGS[@]+"${ZAN_PKG_ARGS[@]}"} \
  --publish --strip --no-strict-null --link-mode static "$@" -o "$OUT" 2>&1 \
  | grep -v -E "debug info with an invalid version|duplicate libraries|nounwind|^Optimization report|^  (Escape|ARC|DCE|Devirt):|static-driver library" || true
test -x "$OUT"
