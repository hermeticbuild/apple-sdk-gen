#include <CoreMIDI/CoreMIDI.h>

#include "../test-abi.h"

FUNCTION_TYPE(MIDIGetNumberOfDevices, ItemCount, void);
FUNCTION_TYPE(MIDIGetDevice, MIDIDeviceRef, ItemCount);
_Static_assert(sizeof(MIDIDeviceRef) == 4, "MIDIDeviceRef");

#if __has_include(<CoreMIDI/DocCRecords.h>)
_Static_assert(_Alignof(MIDIPacket) == 4, "MIDIPacket alignment");
_Static_assert(__builtin_offsetof(MIDIPacketList, packet) == 4, "MIDIPacketList packet");
_Static_assert(_Alignof(MIDIEventPacket) == 4, "MIDIEventPacket alignment");
_Static_assert(__builtin_offsetof(MIDIEventList, packet) == 8, "MIDIEventList packet");
_Static_assert(sizeof(MIDIMessage_128) == 16, "MIDIMessage_128 size");
_Static_assert(_Alignof(MIDISysexSendRequest) == _Alignof(void *), "packing restored");
#endif

int main(void) {
#if __has_include(<CoreMIDI/DocCRecords.h>)
    MIDIThruConnectionParams params = { .numSources = 1, .numDestinations = 1 };
    MIDIThruConnectionParamsInitialize(&params);
    return params.numSources != 0 || params.numDestinations != 0;
#endif
    return 0;
}
