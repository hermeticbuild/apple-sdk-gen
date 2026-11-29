#!/usr/bin/env bash
# Compare one import-only client with pinned Clang and jq. New output directory per run.
set -eu -o pipefail
if [[ $# != 8 && $# != 9 ]]; then
  echo 'usage: bash compare_entrypoint.sh REF_SDK COMPOSED_SDK LLVM TARGET LANGUAGE text|module CLIENT NEW_OUTPUT [PROFILE_FLAGS_FILE]' >&2
  exit 2
fi
reference=$1 composed=$2 clang=$3/bin/clang target=$4 lang=$5 mode=$6 client=$7 out=$8
[[ -x $clang && -f $client ]]
[[ -d $reference/System/Library/Frameworks && -d $composed/System/Library/Frameworks ]]
command -v jq >/dev/null
case $lang in
  c|objective-c) std=c11 ;;
  c++|objective-c++) std=c++20 ;;
  *) echo 'unknown language' >&2; exit 2 ;;
esac
case $mode in text|module) ;; *) echo 'unknown import mode' >&2; exit 2 ;; esac
mkdir "$out"
out=$(cd "$out" && pwd -P)
compiler_dir=$(cd "$(dirname "$clang")" && pwd -P)
clang="$compiler_dir/clang"
res=$("$clang" --no-default-config -print-resource-dir)
export LC_ALL=C
cp "$client" "$out/client"
if [[ $# == 9 ]]; then cp "$9" "$out/profile.flags"; fi
"$clang" --version > "$out/clang-version.txt"
for side in reference composed; do
  sdk=$(cd "${!side}" && pwd -P)
  d="$out/$side"
  mkdir -p "$d/graph" "$d/tmp"
  flags=("$clang" --no-default-config -target "$target" -isysroot "$sdk" -x "$lang" "-std=$std" -fblocks -nostdinc)
  case $lang in *++) flags+=(-isystem "$sdk/usr/include/c++/v1");; esac
  case $lang in objective-*) flags+=(-fobjc-arc);; esac
  flags+=(-isystem "$res/include" -isystem "$sdk/usr/include" -iframework "$sdk/System/Library/Frameworks")
  if [[ $mode == module ]]; then
    flags+=(-fmodules -fcxx-modules "-fmodules-cache-path=$d/modules")
  else
    flags+=(-fno-modules)
  fi
  if [[ -f $out/profile.flags ]]; then
    while IFS= read -r flag || [[ -n $flag ]]; do
      if [[ -n $flag ]]; then flags+=("$flag"); fi
    done < "$out/profile.flags"
  fi
  # Save a replay command for a different client using precisely this profile.
  printf '%q ' env -i PATH=/usr/bin:/bin LC_ALL=C TZ=UTC "TMPDIR=$d/tmp" "${flags[@]}" -fsyntax-only > "$d/syntax.sh"
  printf '"$@"\n' >> "$d/syntax.sh"
  if bash "$d/syntax.sh" -MD -MF "$d/input.d" "$out/client" 2>"$d/compiler.log"; then
    echo pass > "$d/status"
  else
    echo "compile failed; inspect compiler.log" > "$d/status"
    continue
  fi
  if ! bash "$d/syntax.sh" -Xclang -emit-symbol-graph -Xclang "--symbol-graph-dir=$d/graph" "$out/client" 2>"$d/extractor.log"; then
    echo 'extraction failed' > "$d/status"
    continue
  fi
  shopt -s nullglob
  graphs=("$d"/graph/*.json)
  if [[ ${#graphs[@]} == 0 ]]; then
    echo 'no graph emitted' > "$d/status"
    continue
  fi
  # Paths and source locations are evidence in the graph, never join keys.
  jq -r '.symbols[] | select((.location.uri // "") | contains("/System/Library/Frameworks/"))
    | [.kind.identifier, (.pathComponents | join("/")), ([.declarationFragments[]?.spelling] | join(""))] | @tsv' "${graphs[@]}" |
    sort -u > "$d/contracts.tsv"
  cut -f1,2 "$d/contracts.tsv" | sort -u > "$d/names.tsv"
done
for side in reference composed; do printf '%s\t' "$side"; cat "$out/$side/status"; done
if [[ -f $out/reference/names.tsv && -f $out/composed/names.tsv ]]; then
  for kind in names contracts; do
    comm -23 "$out/reference/$kind.tsv" "$out/composed/$kind.tsv" > "$out/reference-only-$kind.tsv"
    comm -13 "$out/reference/$kind.tsv" "$out/composed/$kind.tsv" > "$out/composed-only-$kind.tsv"
  done
fi
