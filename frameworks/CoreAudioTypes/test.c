#include <CoreAudioTypes/CoreAudioTypes.h>

#include "../test-abi.h"

_Static_assert(sizeof(AudioStreamBasicDescription) == 40, "AudioStreamBasicDescription");
FIELD_AT(AudioStreamBasicDescription, mSampleRate, 0);
FIELD_AT(AudioStreamBasicDescription, mFormatID, 8);
FIELD_AT(AudioStreamBasicDescription, mFormatFlags, 12);
FIELD_AT(AudioStreamBasicDescription, mBytesPerPacket, 16);
FIELD_AT(AudioStreamBasicDescription, mFramesPerPacket, 20);
FIELD_AT(AudioStreamBasicDescription, mBytesPerFrame, 24);
FIELD_AT(AudioStreamBasicDescription, mChannelsPerFrame, 28);
FIELD_AT(AudioStreamBasicDescription, mBitsPerChannel, 32);
FIELD_AT(AudioStreamBasicDescription, mReserved, 36);

#define RECORD(type, size, alignment) \
    _Static_assert(sizeof(type) == (size) && _Alignof(type) == (alignment), #type)
#define FIELD(type, member, field_type, offset) \
    FIELD_AT(type, member, offset); \
    _Static_assert(__builtin_types_compatible_p(__typeof__(((type *)0)->member), field_type), #type "." #member)

RECORD(AudioBuffer, 16, 8);
FIELD(AudioBuffer, mNumberChannels, UInt32, 0);
FIELD(AudioBuffer, mDataByteSize, UInt32, 4);
FIELD(AudioBuffer, mData, void *, 8);
RECORD(AudioBufferList, 24, 8);
FIELD(AudioBufferList, mNumberBuffers, UInt32, 0);
FIELD(AudioBufferList, mBuffers, AudioBuffer[1], 8);

RECORD(AudioClassDescription, 12, 4);
FIELD(AudioClassDescription, mType, OSType, 0);
FIELD(AudioClassDescription, mSubType, OSType, 4);
FIELD(AudioClassDescription, mManufacturer, OSType, 8);
RECORD(AudioStreamPacketDependencyDescription, 16, 4);
FIELD(AudioStreamPacketDependencyDescription, mIsIndependentlyDecodable, UInt32, 0);
FIELD(AudioStreamPacketDependencyDescription, mPreRollCount, UInt32, 4);
FIELD(AudioStreamPacketDependencyDescription, mFlags, UInt32, 8);
FIELD(AudioStreamPacketDependencyDescription, mReserved, UInt32, 12);
RECORD(AudioStreamPacketDescription, 16, 8);
FIELD(AudioStreamPacketDescription, mStartOffset, SInt64, 0);
FIELD(AudioStreamPacketDescription, mVariableFramesInPacket, UInt32, 8);
FIELD(AudioStreamPacketDescription, mDataByteSize, UInt32, 12);

RECORD(AudioValueRange, 16, 8);
FIELD(AudioValueRange, mMinimum, Float64, 0);
FIELD(AudioValueRange, mMaximum, Float64, 8);
RECORD(AudioValueTranslation, 32, 8);
FIELD(AudioValueTranslation, mInputData, void *, 0);
FIELD(AudioValueTranslation, mInputDataSize, UInt32, 8);
FIELD(AudioValueTranslation, mOutputData, void *, 16);
FIELD(AudioValueTranslation, mOutputDataSize, UInt32, 24);

#if (__has_include(<CoreAudioTypes/DocCAudioRecords.h>) && __has_include(<CoreFoundation/CFAvailability.h>)) || __has_include(<CoreAudioTypes/CoreAudioBaseTypes.h>)
_Static_assert(kAudioFormatFlagsNativeEndian == 0, "native little-endian format mask");
_Static_assert(__builtin_types_compatible_p(__typeof__(kAudioFormatFlagsNativeEndian), int), "C format flag type");
_Static_assert(kAudioFormatFlagsNativeFloatPacked == 9, "native packed float format mask");
#pragma clang diagnostic push
#pragma clang diagnostic ignored "-Wdeprecated-declarations"
_Static_assert(kAudioFormatFlagsCanonical == kAudioFormatFlagsNativeFloatPacked, "canonical format mask");
_Static_assert(kAudioFormatFlagsAudioUnitCanonical == 41, "canonical Audio Unit format mask");
#pragma clang diagnostic pop
RECORD(AudioChannelDescription, 20, 4);
FIELD(AudioChannelDescription, mChannelLabel, AudioChannelLabel, 0);
FIELD(AudioChannelDescription, mChannelFlags, AudioChannelFlags, 4);
FIELD(AudioChannelDescription, mCoordinates, Float32[3], 8);
RECORD(AudioChannelLayout, 32, 4);
FIELD(AudioChannelLayout, mChannelLayoutTag, AudioChannelLayoutTag, 0);
FIELD(AudioChannelLayout, mChannelBitmap, AudioChannelBitmap, 4);
FIELD(AudioChannelLayout, mNumberChannelDescriptions, UInt32, 8);
FIELD(AudioChannelLayout, mChannelDescriptions, AudioChannelDescription[1], 12);
RECORD(SMPTETime, 24, 4);
FIELD(SMPTETime, mType, SMPTETimeType, 8);
FIELD(SMPTETime, mFlags, SMPTETimeFlags, 12);
FIELD(SMPTETime, mFrames, SInt16, 22);
RECORD(AudioTimeStamp, 64, 8);
FIELD(AudioTimeStamp, mSMPTETime, SMPTETime, 32);
FIELD(AudioTimeStamp, mFlags, AudioTimeStampFlags, 56);
FIELD(AudioTimeStamp, mReserved, UInt32, 60);
RECORD(AudioFormatListItem, 48, 8);
FIELD(AudioFormatListItem, mASBD, AudioStreamBasicDescription, 0);
FIELD(AudioFormatListItem, mChannelLayoutTag, AudioChannelLayoutTag, 40);
#endif
