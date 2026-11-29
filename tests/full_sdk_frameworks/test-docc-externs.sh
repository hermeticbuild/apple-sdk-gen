#!/usr/bin/env bash
# Each public umbrella must declare its selected names, and its own stub must link them.
set -eu
clang=$1
sdk=$2
run=$3
sdk_version=$(plutil -extract Version raw -o - "$sdk/SDKSettings.json")
work=$(mktemp -d "${TMPDIR:-/tmp}/framework-externs.XXXXXX")
trap 'rm -rf -- "$work"' EXIT

for names in ../../frameworks/*/docc-externs.txt; do
  fw=$(basename "$(dirname "$names")")
  {
    printf '#include <%s/%s.h>\n' "$fw" "$fw"
    # Allow references to every API in this SDK while preserving weak imports
    # for declarations newer than the client's deployment target.
    printf '#define SDK_CLIENT __attribute__((used, availability(macos, introduced=%s)))\n' "$sdk_version"
    awk '{print "static SDK_CLIENT __typeof__(&" $1 ") const use_" $1 " = &" $1 ";"}' "$names"
    printf 'int main(void) { return 0; }\n'
  } > "$work/client"
  case "$fw" in
    AudioToolbox|CoreAudio|CoreFoundation|CoreMedia|CoreMIDI|CoreVideo) language=c ;;
    *) language=objective-c ;;
  esac
  "$clang" --no-default-config -target arm64-apple-macos15.0 -isysroot "$sdk" \
    -x "$language" -fno-modules -fblocks -std=c11 -Werror -Wno-deprecated-declarations \
    -fuse-ld=lld "$work/client" -framework "$fw" -o "$work/client-bin"
  if [[ $run == 1 ]]; then "$work/client-bin"; fi
  echo "$fw selected externs passed"
done
