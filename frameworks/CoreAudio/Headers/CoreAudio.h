#pragma once
#include <CoreAudioTypes/CoreAudioTypes.h>

#ifdef __cplusplus
extern "C" {
#endif

typedef UInt32 AudioObjectID;
// https://developer.apple.com/documentation/coreaudio/audiodeviceid
typedef AudioObjectID AudioDeviceID;
typedef UInt32 AudioObjectPropertySelector;
typedef UInt32 AudioObjectPropertyScope;
typedef UInt32 AudioObjectPropertyElement;

typedef struct AudioObjectPropertyAddress {
    AudioObjectPropertySelector mSelector;
    AudioObjectPropertyScope mScope;
    AudioObjectPropertyElement mElement;
} AudioObjectPropertyAddress;

extern Boolean AudioObjectHasProperty(
    AudioObjectID object, const AudioObjectPropertyAddress *address);
extern OSStatus AudioObjectGetPropertyDataSize(
    AudioObjectID object, const AudioObjectPropertyAddress *address,
    UInt32 qualifierSize, const void *qualifier, UInt32 *size);

#ifdef __cplusplus
}
#endif

#if __has_include(<CoreAudio/DocCEnums.h>) && __has_include(<CoreFoundation/CFAvailability.h>)
#include <CoreAudio/DocCEnums.h>
#endif

#if __has_include(<CoreAudio/DocCExterns.h>)
#include <CoreAudio/DocCExterns.h>
#endif

#if __has_include(<CoreAudio/DocCRecords.h>)
#include <CoreAudio/DocCRecords.h>
#endif
