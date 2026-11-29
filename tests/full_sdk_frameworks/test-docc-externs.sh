#!/usr/bin/env bash
# Each public umbrella must declare its selected names, and its own stub must link them.
set -eu
clang=$1
sdk=$2
run=$3
work=$(mktemp -d "${TMPDIR:-/tmp}/framework-externs.XXXXXX")
trap 'rm -rf -- "$work"' EXIT

for fw in Foundation AppKit CoreMedia AVFoundation; do
  names="../../frameworks/$fw/docc-externs.txt"
  {
    printf '#include <%s/%s.h>\n' "$fw" "$fw"
    awk '{print "__attribute__((used)) static __typeof__(&" $1 ") const use_" $1 " = &" $1 ";"}' "$names"
    printf 'int main(void) { return 0; }\n'
  } > "$work/client"
  language=objective-c
  if [[ $fw == CoreMedia ]]; then language=c; fi
  "$clang" --no-default-config -target arm64-apple-macos15.0 -isysroot "$sdk" \
    -x "$language" -fno-modules -fblocks -std=c11 -Werror -Wno-deprecated-declarations \
    -fuse-ld=lld "$work/client" -framework "$fw" -o "$work/client-bin"
  if [[ $run == 1 ]]; then "$work/client-bin"; fi
  echo "$fw selected externs passed"
done
