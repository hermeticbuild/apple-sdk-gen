#pragma once
#include <MacTypes.h>

#ifdef __cplusplus
extern "C" {
#endif

typedef UInt32 MIDIObjectRef;
typedef MIDIObjectRef MIDIDeviceRef;

extern ItemCount MIDIGetNumberOfDevices(void);
extern MIDIDeviceRef MIDIGetDevice(ItemCount index);

#ifdef __cplusplus
}
#endif

#if __has_include(<CoreMIDI/DocCEnums.h>) && __has_include(<CoreFoundation/CFAvailability.h>)
#include <CoreMIDI/DocCEnums.h>
#endif

#if __has_include(<CoreMIDI/DocCExterns.h>) && __has_include(<CoreFoundation/CoreFoundation.h>)
#include <Availability.h>
#include <CoreFoundation/CoreFoundation.h>
#include <CoreMIDI/DocCExterns.h>
#endif
