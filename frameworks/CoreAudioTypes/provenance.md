# CoreAudioTypes

The local C header carries forward the handwritten macOS audio profile
from the SDK Gen prototype based on `0828b2e9`. Apple documents the
`AudioStreamBasicDescription` fields and their order. The
[ABI probe](test.c) checks its size and field offsets on arm64.
The stub exports no symbols.
[Stream description documentation](https://developer.apple.com/documentation/coreaudiotypes/audiostreambasicdescription)

The [record generator](../generate_docc_records.py) reads the pinned DocC snapshot.
For each selected record it reads the macOS C declaration and the C member
pages linked by that declaration. SDK Gen's struct emitter uses DocC's
memberwise initializer to establish field order. A missing field page or
ambiguous order fails the installation. The framework test checks member
types, offsets, record sizes and alignments. Apple's SDK serves as a test
reference. Pointer nullability and optional C++ convenience members are
outside the declarations recovered from these pages.
[Core Audio types](https://developer.apple.com/documentation/coreaudiotypes)
