# OpenAL

Stage `al.h`, `alc.h`, `alut.h`, and `MacOSX_OALExtensions.h` verbatim from
the pinned Apple OpenAL-71 Git objects. The first three carry GNU Library
General Public License notices. `MacOSX_OALExtensions.h` carries a BSD
3-Clause notice. The local umbrella uses the guard and public include
list from OpenAL-71. A framework module map exposes that umbrella.
[Apple OSS source](https://github.com/apple-oss-distributions/OpenAL/tree/f6f9a3c01868d07937a46425fe0ce555e3341bb2/Source/OpenAL)

The pinned Xcode project sets `EXPORTED_SYMBOLS_FILE` to `OpenAL.exp`.
Its 98 active entries include the 93 AL and ALC functions and five ALUT
functions. The macOS extension header also declares procedure-pointer
types for functions clients can look up dynamically. Commented entries
in the export list remain excluded from the stub.
[Xcode project settings](https://github.com/apple-oss-distributions/OpenAL/blob/f6f9a3c01868d07937a46425fe0ce555e3341bb2/OpenALOpenSource.xcodeproj/project.pbxproj#L583)
· [Export list](https://github.com/apple-oss-distributions/OpenAL/blob/f6f9a3c01868d07937a46425fe0ce555e3341bb2/Source/OpenAL/OpenAL.exp)

The [link probe](test.c) checks the umbrella in C and the framework module
in Objective-C. It binds typed references to the five ALUT functions and
one function from each of the AL and ALC headers.
