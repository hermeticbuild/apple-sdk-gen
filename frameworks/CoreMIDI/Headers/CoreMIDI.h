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

#if defined(__OBJC__) && __has_include(<CoreMIDI/DocCObjCEnums.h>) && \
    __has_include(<Foundation/Foundation.h>) && __has_include(<CoreFoundation/CFAvailability.h>)
#include <Foundation/Foundation.h>
#include <CoreMIDI/DocCObjCEnums.h>
#if __has_include(<CoreMIDI/DocCProtocols.h>)
// https://developer.apple.com/documentation/coremidi/midiciinitiatiormuid
typedef NSNumber *MIDICIInitiatiorMUID;
#include <CoreMIDI/DocCProtocols.h>
#endif
#endif

#if __has_include(<CoreMIDI/DocCExterns.h>) && __has_include(<CoreFoundation/CoreFoundation.h>)
#include <Availability.h>
#include <CoreFoundation/CoreFoundation.h>
#include <CoreMIDI/DocCExterns.h>
#endif

#if __has_include(<CoreMIDI/DocCRecords.h>) && __has_include(<CoreFoundation/CoreFoundation.h>)
struct MIDISysexSendRequest;
struct MIDISysexSendRequestUMP;
typedef void (*MIDICompletionProc)(struct MIDISysexSendRequest *);
typedef void (*MIDICompletionProcUMP)(struct MIDISysexSendRequestUMP *);

#include <CoreMIDI/DocCRecords.h>
#include <CoreMIDI/DocCRecordFunctions.h>
#endif
