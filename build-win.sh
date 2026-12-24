#!/usr/bin/env bash
# Windows x64 单文件发布构建（无控制台窗口 + 自定义多分辨率 ICO 图标 + 压缩加密资源内嵌 + -Oz 全体积优化）
# 用法：./build-win.sh [zanc 额外参数]  → build/win/legend.exe
set -euo pipefail
cd "$(dirname "$0")"

ZAN_HOME="${ZAN_HOME:-$(cd "$(dirname "$0")" && while [ "$PWD" != "/" ] && [ ! -d "$PWD/zan-lang" ]; do cd ..; done; [ -d "$PWD/zan-lang" ] && echo "$PWD/zan-lang" || echo "$HOME/Desktop/zan-lang")}"
ZAN_PKG_ARGS=()
if [ ! -d "$ZAN_HOME/packages" ]; then
  ZAN_PACKAGES_DIR="${ZAN_PACKAGES_DIR:-$(dirname "$ZAN_HOME")/zan-packages-split}"
  [ -d "$ZAN_PACKAGES_DIR" ] && ZAN_PKG_ARGS=(--pkg-dir "$ZAN_PACKAGES_DIR")
fi

OUT="${OUT:-build/win/legend.exe}"
mkdir -p "$(dirname "$OUT")" build

# 先用当前环境 python3（含 Pillow）完成数据表、多语言与资源压缩加密打包
python3 tools/tr_tables.py client/src >/dev/null       # 数据表字面量 → LgTrData.zan
python3 ../tools/lang.py gen client/src                 # lang/*.json → LangData.zan
python3 tools/pack_assets.py assets build/assets.pak    # 压缩并流加密全套美术资源 → build/assets.pak

# 再注入 LLVM / LLD 工具链路径（跨平台 win-x64 构建需要 llvm-ar / lld-link / libLLVM.dylib）
if [ "$(uname)" = Darwin ]; then
  for cand in \
    "${LLVM_LIB_DIR:-}" \
    "$HOME/.homebrew/opt/llvm/lib" \
    "$(dirname "$(dirname "$ZAN_HOME")")/.homebrew/opt/llvm/lib" \
    /opt/homebrew/opt/llvm/lib \
    /opt/homebrew/opt/llvm@20/lib \
    /usr/local/opt/llvm/lib; do
    if [ -n "$cand" ] && [ -f "$cand/libLLVM.dylib" ]; then
      export DYLD_LIBRARY_PATH="$cand${DYLD_LIBRARY_PATH:+:$DYLD_LIBRARY_PATH}"
      llvm_bin="${cand%/lib}/bin"
      [ -d "$llvm_bin" ] && export PATH="$llvm_bin:$PATH"
      break
    fi
  done
  for hbin in \
    "$HOME/.homebrew/opt/lld/bin" \
    "$(dirname "$(dirname "$ZAN_HOME")")/.homebrew/opt/lld/bin" \
    /opt/homebrew/opt/lld/bin; do
    [ -d "$hbin" ] && export PATH="$hbin:$PATH"
  done
fi

SHIM_ARGS=()
PIPELINE="$ZAN_HOME/scripts/zan_release_pipeline.py"
if [ -f "$PIPELINE" ]; then
  SHIM_OBJ="$(python3 "$PIPELINE" build-win-shim build)"
  [ -f "$SHIM_OBJ" ] && SHIM_ARGS=(--link-obj "$SHIM_OBJ")
fi

rm -f "$OUT"
"$ZAN_HOME/build/zanc" client/src ../common/kit ../common/platform/src \
  --target win-x64 --subsystem windows --prefer-high-performance-gpu \
  --icon assets/icon.ico --embed build/assets.pak=assets.pak \
  ${SHIM_ARGS[@]+"${SHIM_ARGS[@]}"} \
  -D ZAN_GUI_WITH_CPU --auto-stdlib --package-project "$ZAN_HOME" ${ZAN_PKG_ARGS[@]+"${ZAN_PKG_ARGS[@]}"} \
  --publish -Oz --codegen-units 1 --runtime-from-source --strip --no-strict-null --link-mode static "$@" -o "$OUT" 2>&1 \
  | grep -v -E "debug info with an invalid version|duplicate libraries|nounwind|^Optimization report|^  (Escape|ARC|DCE|Devirt):|static-driver library" || true

test -f "$OUT"
ls -lh "$OUT"
