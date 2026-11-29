#ifdef __OBJC__
@import OpenAL;
#else
#include <OpenAL/OpenAL.h>
#endif

#include "../test-abi.h"

FUNCTION_TYPE(alGetError, ALenum, void);
FUNCTION_TYPE(alcGetError, ALCenum, ALCdevice *);
FUNCTION_TYPE(alutInit, ALvoid, ALint *, ALbyte **);
FUNCTION_TYPE(alutExit, ALvoid, void);
FUNCTION_TYPE(alutLoadWAVFile, ALvoid, ALbyte *, ALenum *, ALvoid **, ALsizei *, ALsizei *);
FUNCTION_TYPE(alutLoadWAVMemory, ALvoid, ALbyte *, ALenum *, ALvoid **, ALsizei *, ALsizei *);
FUNCTION_TYPE(alutUnloadWAV, ALvoid, ALenum, ALvoid *, ALsizei, ALsizei);

_Static_assert(ALC_MAC_OSX_CONVERT_DATA_UPON_LOADING == 0xF001, "OpenAL macOS extension selector");

int main(void) {
    return 0;
}
