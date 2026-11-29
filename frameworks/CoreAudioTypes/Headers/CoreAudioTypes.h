#pragma once
#include <MacTypes.h>
#include <os/availability.h>

typedef UInt32 AudioChannelLabel API_AVAILABLE(macos(10.2));
typedef UInt32 AudioChannelLayoutTag API_AVAILABLE(macos(10.2));
typedef UInt32 AudioFormatID;
typedef UInt32 AudioFormatFlags;

typedef struct AudioStreamBasicDescription {
    Float64 mSampleRate;
    AudioFormatID mFormatID;
    AudioFormatFlags mFormatFlags;
    UInt32 mBytesPerPacket;
    UInt32 mFramesPerPacket;
    UInt32 mBytesPerFrame;
    UInt32 mChannelsPerFrame;
    UInt32 mBitsPerChannel;
    UInt32 mReserved;
} AudioStreamBasicDescription;

#if __has_include(<CoreAudioTypes/DocCEnums.h>) && __has_include(<CoreFoundation/CFAvailability.h>)
#include <CoreAudioTypes/DocCEnums.h>
#include <CoreAudioTypes/DocCAudioRecords.h>
#endif
