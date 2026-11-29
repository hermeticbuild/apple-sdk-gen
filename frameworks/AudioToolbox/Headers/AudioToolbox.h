#pragma once
#include <MacTypes.h>

#ifdef __cplusplus
extern "C" {
#endif

typedef struct OpaqueAudioComponent *AudioComponent;
typedef struct ComponentInstanceRecord *AudioComponentInstance;

typedef struct AudioComponentDescription {
    OSType componentType;
    OSType componentSubType;
    OSType componentManufacturer;
    UInt32 componentFlags;
    UInt32 componentFlagsMask;
} AudioComponentDescription;

extern UInt32 AudioComponentCount(const AudioComponentDescription *description);
extern AudioComponent AudioComponentFindNext(
    AudioComponent previous, const AudioComponentDescription *description);
extern OSStatus AudioComponentGetDescription(
    AudioComponent component, AudioComponentDescription *description);
extern OSStatus AudioComponentInstanceNew(
    AudioComponent component, AudioComponentInstance *instance);
extern OSStatus AudioComponentInstanceDispose(AudioComponentInstance instance);

#ifdef __cplusplus
}
#endif

#if __has_include(<AudioToolbox/DocCEnums.h>) && __has_include(<CoreFoundation/CFAvailability.h>)
#include <AudioToolbox/DocCEnums.h>
#endif

#if defined(__OBJC__) && __has_include(<AudioToolbox/DocCObjCEnums.h>) && \
    __has_include(<Foundation/Foundation.h>) && __has_include(<CoreFoundation/CFAvailability.h>)
#include <Foundation/Foundation.h>
#include <AudioToolbox/DocCObjCEnums.h>
#endif

// A selected SDK can ship the audio profile without CoreFoundation.
#if __has_include(<AudioToolbox/DocCExterns.h>) && \
    __has_include(<CoreFoundation/CFArray.h>) && \
    __has_include(<CoreFoundation/CFDictionary.h>) && \
    __has_include(<CoreFoundation/CFURL.h>)
#include <CoreFoundation/CFArray.h>
#include <CoreFoundation/CFDictionary.h>
#include <CoreFoundation/CFURL.h>
#include <stdio.h>
#include <AudioToolbox/DocCExterns.h>

#if __has_include(<AudioToolbox/DocCRecords.h>) && __has_include(<CoreAudioTypes/CoreAudioTypes.h>)
#include <CoreAudioTypes/CoreAudioTypes.h>
#include <AudioToolbox/DocCRecords.h>

#if __has_include(<AudioToolbox/DocCRecordFunctions.h>) && __has_include(<CoreAudio/CoreAudio.h>)
#include <CoreAudio/CoreAudio.h>

struct ComponentDescription;
struct FSRef;

#include <AudioToolbox/DocCRecordFunctions.h>
#endif
#endif
#endif

#if __has_include(<AudioToolbox/DocCAudioUnit.h>)
#include <AudioToolbox/DocCAudioUnit.h>
#endif

#if defined(__OBJC__) && defined(__BLOCKS__) && __has_include(<AudioToolbox/DocCProtocols.h>) && \
    __has_include(<Foundation/Foundation.h>)
#include <Foundation/Foundation.h>
// https://developer.apple.com/documentation/audiotoolbox/callhostblock
typedef NSDictionary *(^CallHostBlock)(NSDictionary *);
#include <AudioToolbox/DocCProtocols.h>
#endif
