# macOS 26.5 Darwin export inventory

`darwin_macos_26.5.json` is the bundled arm64 inventory for macOS 26.5.
Generate its stubs with:

```sh
python3 -m tools.apple_sdk_gen --sdk-version 26.5 \
  --frameworks CoreGraphics,Network,Security
```

The source-backed export selection uses:

- [Apple's macOS 26.5 source distribution](https://github.com/apple-oss-distributions/distribution-macOS/tree/83390100289cedfe669c31a96c94326d31afa1ed).
  Use the C installation produced from this release. Compile references
  for the public headers with pinned Clang and inspect their undefined
  Mach-O symbols. Use the published
  [Libsystem component selection](https://github.com/apple-oss-distributions/Libsystem/blob/c23b51183e46e613375dc7639fb4bf11fbf59ba8/xcodescripts/linker_arguments.sh)
  and verified providers on macOS 26.5.2 build 25F84. The supplemental
  source evidence covers Libc's forwarding, stack and fortify symbols,
  the XNU syscall and MIG interfaces, dyld's assembly, libunwind,
  CommonCrypto, and Libnotify. The emitter retains 40 library
  documents with their target-specific exports and reexports.
- [objc4 at the matching distribution pin](https://github.com/apple-oss-distributions/objc4/tree/ebfe77e64331034c867285a95d3ac205203291d5).
  Extract public declarations with clang-installapi. Also qualify the
  compiler ABI from the published objc4 declarations and
  [Clang's ARC specification](https://github.com/llvm/llvm-project/blob/85ac560262434c9ccfc0c183ec22d4138ed647fb/clang/docs/AutomaticReferenceCounting.rst)
  and code generation. Retain the matching deployed exports.
  Clang emits a reference to `__objc_empty_cache` for Objective-C class
  definitions. Pinned
  [objc4 source](https://github.com/apple-oss-distributions/objc4/blob/ebfe77e64331034c867285a95d3ac205203291d5/runtime/objc-cache.mm#L215-L231)
  defines it as global data and both deployed runtime slices export it.
  An AppKit delegate class linked and ran on each target through this export.
  Objective-C code that sends a message to `super` and synthesizes an
  atomic retained property also imports `objc_msgSendSuper2`,
  `objc_getProperty`, and `objc_setProperty_atomic`. The pinned
  [arm64 messenger assembly](https://github.com/apple-oss-distributions/objc4/blob/ebfe77e64331034c867285a95d3ac205203291d5/runtime/Messengers.subproj/objc-msg-arm64.s#L683-L699)
  and [property accessors](https://github.com/apple-oss-distributions/objc4/blob/ebfe77e64331034c867285a95d3ac205203291d5/runtime/objc-accessors.mm)
  define all three, and the installed macOS 26.5.2 runtime exports them
  from `/usr/lib/libobjc.A.dylib`. The OpenCV Cocoa backend imports
  them through compiler-generated code.
  [Clang 21.1.6](https://github.com/llvm/llvm-project/blob/a832a5222e489298337fbb5876f8dcaf072c5cca/clang/lib/CodeGen/CGException.cpp#L103)
  emits `__objc_personality_v0` for Objective-C exception handling, including
  cleanup of `__block` captures. The pinned objc4
  [ABI header](https://github.com/apple-oss-distributions/objc4/blob/ebfe77e64331034c867285a95d3ac205203291d5/runtime/objc-abi.h#L385-L394)
  declares it and the [runtime](https://github.com/apple-oss-distributions/objc4/blob/ebfe77e64331034c867285a95d3ac205203291d5/runtime/objc-exception.mm#L300-L325)
  defines it. On macOS 26.5.2 an arm64 block client binds the Mach-O name
  `___objc_personality_v0` through `/usr/lib/libobjc.A.dylib`.
- [LLVM 23.1.2 Darwin libc++ ABI lists](https://github.com/llvm/llvm-project/tree/85ac560262434c9ccfc0c183ec22d4138ed647fb/libcxx/lib/abi)
  and [libc++abi export lists](https://github.com/llvm/llvm-project/tree/85ac560262434c9ccfc0c183ec22d4138ed647fb/libcxxabi/lib).
  Retain symbols present in the selected ABI and the corresponding
  deployed export table. Preserve verified symbol reexports and weak
  exports.

Apple's [`sandbox_init(3)` manual](https://man.freebsd.org/cgi/man.cgi?manpath=macOS+26.7&query=sandbox_init&sektion=3)
documents two deprecated functions and five named-profile constants.
The installed macOS 26.5.2 arm64e runtime exports all seven from
`/usr/lib/system/libsystem_sandbox.dylib`. An arm64 client built with
the Xcode 26.5 header has matching `libSystem` imports at deployment
targets 11.0 and 26.5. It reads the five profile names and checks
that an unknown profile returns an error that `sandbox_free_error` frees.

GNU Make uses the POSIX process environment directly. Apple's pinned
[dyld implementation](https://github.com/apple-oss-distributions/dyld/blob/fd8d0c4d52320ebf64db34f3cb280310d905c5ae/libdyld/libdyldGlue.cpp#L1206-L1212)
defines the `environ` data object. Both deployed slices export it from
libdyld. A C client linked through libSystem and read the same environment
as `_NSGetEnviron()` at deployment minima 11.0 and 26.5 on both CPUs.

The public DNS-SD API
[`PeerConnectionRelease`](https://developer.apple.com/documentation/dnssd/peerconnectionrelease%28_%3A_%3A_%3A_%3A%29?language=objc)
is documented as available since macOS 10.12. The installed macOS 26.5.2
arm64e runtime exports it from `/usr/lib/system/libsystem_dnssd.dylib`.
An arm64 client references its address and binds through `-lSystem`, as
with Xcode 26.5, at deployment targets 11.0 and 26.5.

Apple Libc builds out-of-line character classification and conversion
functions through [isctype.c](https://github.com/apple-oss-distributions/Libc/blob/4e34d0559e3a1b081afeb8604d9e204a1f31321d/locale/isctype.c).
Run clang-installapi over the installed `_ctype.h` with
`-D_DONT_USE_CTYPE_INLINE_` to obtain the client declarations for both
targets. The 23 names exported by each deployed libsystem_c slice are
also in Xcode 26.5. Two extra header declarations, `_tolower` and
`_toupper`, have macro implementations in the ordinary header mode
and have no matching runtime export. A client forced to use real
external references ran at deployment minima 11.0 and 26.5 on both CPUs.

For the wide-character calls, Apple Libc's [public header](https://github.com/apple-oss-distributions/Libc/blob/4e34d0559e3a1b081afeb8604d9e204a1f31321d/include/___wctype.h)
supplies the declarations and implementations. Its
[out-of-line build](https://github.com/apple-oss-distributions/Libc/blob/4e34d0559e3a1b081afeb8604d9e204a1f31321d/locale/iswctype.c)
externalizes the inline definitions. Codex's tree-sitter scanners import
`iswalnum`, `iswalpha`, `iswdigit`, and `iswspace` in an arm64 build.
The macOS 26.5.2 runtime exports all four from libsystem_c.

Apple Libc's [public `mpool.h`](https://github.com/apple-oss-distributions/Libc/blob/4e34d0559e3a1b081afeb8604d9e204a1f31321d/include/mpool.h)
and [pool implementation](https://github.com/apple-oss-distributions/Libc/blob/4e34d0559e3a1b081afeb8604d9e204a1f31321d/db/mpool/FreeBSD/mpool.c)
supply seven pool functions in the shipped client configuration.
The macOS 26.5.2 runtime exports all seven from libsystem_c. Xcode's
reference stub groups the Apple Silicon exports under `arm64e-macos`.
Both Apple ld and LLVM LLD bind ordinary arm64 calls through libSystem
at deployment targets 11.0 and 26.5. The generated arm64 stub matches
the reference imports and passes a page write/read round trip with both
linkers on the installed runtime.

The arm64 preview also includes the compiler-rt bindings previously
qualified for the C SDK. The installed macOS 26.5.2 runtime confirms the
names in each provider. A single arm64 client referencing all 21
symbols links through libSystem with the same Mach-O import names and
owners as the Xcode 26.5 comparison at deployment minima 11 and 26.5.
The C installation continues to ship its public headers.

| Provider | Source of the linker names |
| --- | --- |
| libsystem_kernel | [XNU's syscall table](https://github.com/apple-oss-distributions/xnu/blob/ac9718fb1af618d5ce8678d0dc6e8a58f252216f/bsd/kern/syscalls.master) and [Libsyscall fork assembly](https://github.com/apple-oss-distributions/xnu/blob/ac9718fb1af618d5ce8678d0dc6e8a58f252216f/libsyscall/custom/__fork.s) |
| libsystem_malloc | [libmalloc's zone globals and implementation](https://github.com/apple-oss-distributions/libmalloc/blob/c49dafa25f1efe8607701ae6014a663ad2ee437f/src/malloc.c) |
| libdyld | [dyld's inspection declarations](https://github.com/apple-oss-distributions/dyld/blob/fd8d0c4d52320ebf64db34f3cb280310d905c5ae/include/mach-o/dyld_priv.h) |
| libdispatch | [libdispatch's Mach interface](https://github.com/apple-oss-distributions/libdispatch/blob/701f4d1a24ae9c6863901bbbb22624b7d1b87321/private/mach_private.h) |
| libsystem_platform | [libplatform's lock interface](https://github.com/apple-oss-distributions/libplatform/blob/b7ed7cf5cf7dd12b98672435db2225a860f199d8/private/os/lock_private.h) and [ucontext implementation](https://github.com/apple-oss-distributions/libplatform/tree/b7ed7cf5cf7dd12b98672435db2225a860f199d8/src/ucontext) |
| libsystem_c | Libc's [realpath](https://github.com/apple-oss-distributions/Libc/blob/4e34d0559e3a1b081afeb8604d9e204a1f31321d/stdlib/FreeBSD/realpath.c) and [fileno](https://github.com/apple-oss-distributions/Libc/blob/4e34d0559e3a1b081afeb8604d9e204a1f31321d/stdio/FreeBSD/fileno.c) |

The arm64 `libc++abi.tbd` also includes the four direct exports from
[LLVM 21.1.6's Darwin export list](https://github.com/llvm/llvm-project/blob/a832a5222e489298337fbb5876f8dcaf072c5cca/libcxxabi/lib/symbols-not-reexported.exp).
LLVM's CMake rules export the three RTTI objects and the primary-exception
routine from libc++abi. The installed 26.5.2 dylib confirms all four as
strong exports. The ASan and UBSan comparison links bind them directly
to `/usr/lib/libc++abi.dylib` with Xcode 26.5.

Swift's published [OS API notes](https://github.com/swiftlang/swift/blob/272c466e47507c4c6359f30ab8c9ceea5e7c216d/apinotes/os.apinotes#L45-L56)
name `os_log_is_enabled`, `os_log_is_debug_enabled`, and
`os_log_type_enabled`. All three are strong exports of
`/usr/lib/system/libsystem_trace.dylib` on macOS 26.5.2 (25F84). An
arm64 object built from the Xcode 26.5 declarations uses the same
`libSystem` imports and returns the same three predicate results with
the generated stub at deployment targets 11.0 and 26.5.

Swift's [OS API notes](https://github.com/swiftlang/swift/blob/272c466e47507c4c6359f30ab8c9ceea5e7c216d/apinotes/os.apinotes#L57-L67)
also name `os_signpost_enabled`, `os_signpost_id_generate`,
`os_signpost_id_make_with_pointer`, and the helper
`_os_signpost_emit_with_name_impl`. Apple's
[signpost documentation](https://developer.apple.com/documentation/os/os_signpost_emit_with_type)
describes the public emit macro. The macOS 26.5.2 runtime exports all
four names from `/usr/lib/system/libsystem_trace.dylib`. An arm64 client
that creates both kinds of identifiers and uses the interval and event
macros imports all four through `libSystem` with Xcode 26.5 and the
generated stub at deployment targets 11.0 and 26.5.

Apple's [Activity Tracing documentation](https://developer.apple.com/documentation/os/collecting-log-messages-in-activities)
defines the public activity functions and macro behavior. An
[MIT-licensed client](https://gist.github.com/zwaldowski/49f61292757f86d7d036a529f2d04f0c)
identifies several backing functions and both parent activity constants.
The installed macOS 26.5.2 (25F84) runtime exports all 11 names from
`/usr/lib/system/libsystem_trace.dylib`. The comparison client checks
the addresses of both constants against their runtime symbols, executes
block and function callbacks, and retrieves an activity identifier.
At deployment targets 11.0 and 26.5, Apple ld and LLVM LLD each produce
the same imports with Xcode 26.5 and the generated stub.

The arm64 inventory uses provider evidence from the arm64e runtime.
Xcode 26.5 is a comparison reference. The arm64 C, Objective-C ARC
and C++ probes link against the inventory. `pipe` links and runs.
`pipe2` and `dup3` are absent from this SDK version.

Apple documents [`xpc_date_create_from_current`](https://developer.apple.com/documentation/xpc/xpc_date_create_from_current%28%29?language=objc)
as available since macOS 10.7. The arm64e export table of the installed
macOS 26.5.2 (25F84) image lists `_xpc_date_create_from_current` as a
strong export of `/usr/lib/system/libxpc.dylib`. A standalone arm64 C
client targeting macOS 11 links through `libSystem` and runs on that OS.

For the other XPC C functions, use the `occ` entries in Apple's
[XPC DocC index](https://developer.apple.com/tutorials/data/index/xpc).
Fetch the function pages, select the C-family variants, and match the
`c:@F@` identifiers with a macOS declaration to the strong exports in
the same runtime image. This yields 166 functions including the date API.
`xpc_debugger_api_misuse_info` is documented for debugger use and is
absent from the deployed export table.

The arm64 link probe references all 166 names through `-lSystem` at
deployment targets 11.0 and 26.5. Both builds have the same imports as
the Xcode 26.5 comparison and load on macOS 26.5.2. The runtime smoke
test calls the date, dictionary, and connection APIs. Header availability
is tracked separately.

The same index has 22 macOS C-family activity key variables, including
[`XPC_ACTIVITY_INTERVAL`](https://developer.apple.com/documentation/xpc/xpc_activity_interval?language=objc).
Each page identifies the variable by its C name, and the installed
arm64e libxpc confirms the strong data export. Arm64 probes bind all 22
names through `-lSystem` with Xcode 26.5 and the generated stub at
deployment targets 11.0 and 26.5. The runtime smoke test reads two keys.

Use the matching 26.5 distribution's
[WebKit compatibility declarations](https://github.com/apple-oss-distributions/WebKit/blob/2a36545bf8dd89a417b724184900270fb2f523aa/Source/WTF/wtf/spi/darwin/XPCSPI.h)
for seven public type macros and four public error macros. The fallback
branch declares the backing objects by C name and maps each macro to its
object. The installed arm64e libxpc exports all 11 as strong data.
Arm64 clients bind them through `-lSystem` with the same imports as Xcode
26.5 at deployment targets 11.0 and 26.5. A runtime client checks the
dictionary and error object types and reads the error description key.

The remaining 16 public macro bindings use the installed macOS 26.5.2
libxpc export table and per-object runtime checks. The
[XPC DocC index](https://developer.apple.com/tutorials/data/index/xpc) names
the public macros. The two Boolean constructors return the exported
singletons. `xpc_type_get_name` describes 11 of the 12 type objects, and
an inactive session and a rich error from failed activation confirm the
respective type identities through `xpc_get_type`. The peer-signing export
is an XPC error object, and the exported event key is a data pointer.
A comparison client built using Xcode 26.5 checks that each public macro
has the same value as the corresponding object looked up in libxpc.
All 16 strong imports bind through `-lSystem` with the generated stub and
the reference at deployment targets 11.0 and 26.5. Executions used macOS
26.5.2. The release inventory records the bindings without importing
Xcode headers or tables.
