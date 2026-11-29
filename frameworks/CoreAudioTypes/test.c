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
