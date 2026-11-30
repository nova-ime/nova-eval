#!/bin/sh
# 编译 rime_replay。
#   系统里装了 librime 开发包（有 pkg-config 的 rime.pc）：直接 ./replay/build.sh
#   用自己编译的 librime：RIME_INCLUDE=<含 rime_api.h 的目录> RIME_LIB=<含 librime 的目录或库文件> ./replay/build.sh
set -e
D=$(cd "$(dirname "$0")" && pwd)
CC=${CC:-cc}
if [ -n "$RIME_INCLUDE" ] || [ -n "$RIME_LIB" ]; then
  : "${RIME_INCLUDE:?需要同时设置 RIME_INCLUDE}"
  : "${RIME_LIB:?需要同时设置 RIME_LIB}"
  if [ -f "$RIME_LIB" ]; then  # 直接给库文件，例如 lib/librime.1.dylib
    FLAGS="-I$RIME_INCLUDE $RIME_LIB -Wl,-rpath,$(cd "$(dirname "$RIME_LIB")" && pwd)"
  else
    FLAGS="-I$RIME_INCLUDE -L$RIME_LIB -lrime -Wl,-rpath,$RIME_LIB"
  fi
elif pkg-config --exists rime 2>/dev/null; then
  FLAGS=$(pkg-config --cflags --libs rime)
else
  echo "找不到 librime：请安装 librime 开发包，或设置 RIME_INCLUDE 和 RIME_LIB" >&2
  exit 1
fi
# shellcheck disable=SC2086
$CC -O2 -o "$D/rime_replay" "$D/rime_replay.c" $FLAGS
echo "已生成 $D/rime_replay"
