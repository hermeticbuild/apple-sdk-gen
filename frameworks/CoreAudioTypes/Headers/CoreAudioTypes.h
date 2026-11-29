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

// The native format mask constants have type int in plain C.
#if defined(__OBJC__) || defined(__cplusplus)
CF_ENUM(AudioFormatFlags) {
#else
enum {
#endif
#if __BYTE_ORDER__ == __ORDER_BIG_ENDIAN__
    kAudioFormatFlagsNativeEndian = kAudioFormatFlagIsBigEndian,
#else
    kAudioFormatFlagsNativeEndian = 0,
#endif
    kAudioFormatFlagsCanonical __attribute__((deprecated("The concept of canonical formats is deprecated"))) =
        kAudioFormatFlagIsFloat | kAudioFormatFlagsNativeEndian | kAudioFormatFlagIsPacked,
    kAudioFormatFlagsAudioUnitCanonical __attribute__((deprecated("The concept of canonical formats is deprecated"))) =
        kAudioFormatFlagIsFloat | kAudioFormatFlagsNativeEndian | kAudioFormatFlagIsPacked | kAudioFormatFlagIsNonInterleaved,
    kAudioFormatFlagsNativeFloatPacked =
        kAudioFormatFlagIsFloat | kAudioFormatFlagsNativeEndian | kAudioFormatFlagIsPacked,
};

#include <CoreAudioTypes/DocCAudioRecords.h>
#elif !defined(__cplusplus) && __has_feature(objc_fixed_enum)
// The channel records also need their fixed-width types in a narrow staging run.
enum AudioChannelBitmap : UInt32;
enum AudioChannelFlags : UInt32;
typedef enum AudioChannelBitmap AudioChannelBitmap;
typedef enum AudioChannelFlags AudioChannelFlags;
#else
typedef UInt32 AudioChannelBitmap;
typedef UInt32 AudioChannelFlags;
#endif
