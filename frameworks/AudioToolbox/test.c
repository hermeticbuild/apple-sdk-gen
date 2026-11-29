#include <AudioToolbox/AudioToolbox.h>

#include "../test-abi.h"

FUNCTION_TYPE(AudioComponentCount, UInt32, const AudioComponentDescription *);
FUNCTION_TYPE(AudioComponentFindNext, AudioComponent, AudioComponent,
              const AudioComponentDescription *);
FUNCTION_TYPE(AudioComponentGetDescription, OSStatus, AudioComponent,
              AudioComponentDescription *);
FUNCTION_TYPE(AudioComponentInstanceNew, OSStatus, AudioComponent, AudioComponentInstance *);
FUNCTION_TYPE(AudioComponentInstanceDispose, OSStatus, AudioComponentInstance);

_Static_assert(sizeof(AudioComponentDescription) == 20, "AudioComponentDescription");
FIELD_AT(AudioComponentDescription, componentType, 0);
FIELD_AT(AudioComponentDescription, componentSubType, 4);
FIELD_AT(AudioComponentDescription, componentManufacturer, 8);
FIELD_AT(AudioComponentDescription, componentFlags, 12);
FIELD_AT(AudioComponentDescription, componentFlagsMask, 16);

#if __has_include(<AudioToolbox/DocCEnums.h>)
_Static_assert(sizeof(AudioUnitRenderActionFlags) == sizeof(UInt32), "render action flags ABI");
_Static_assert(kAudioOfflineUnitRenderAction_Preflight == 32 &&
               kAudioOfflineUnitRenderAction_Render == 64 &&
               kAudioOfflineUnitRenderAction_Complete == 128, "offline render action flags");
_Static_assert(k3DMixerAttenuationCurve_Power == 0 &&
               k3DMixerAttenuationCurve_Linear == 3, "3D mixer attenuation curves");
_Static_assert((k3DMixerRenderingFlags_DistanceAttenuation |
                k3DMixerRenderingFlags_ConstantReverbBlend) == 68, "3D mixer rendering flags");
_Static_assert(sizeof(AudioFilePermissions) == sizeof(SInt8), "audio file permissions ABI");
_Static_assert(kAudioFileReadWritePermission == 3, "audio file permissions");
_Static_assert(kCAFMarkerType_RegionSyncPoint == 0x72737963, "CAF region marker");
_Static_assert(kMatrixMixerParam_PostPeakHoldLevelLinear == 8000, "matrix mixer parameter");
_Static_assert(kAudioQueueErr_InvalidBuffer == -66687, "audio queue buffer status");
_Static_assert(kAudioUnitProperty_ScheduleAudioSlice == 3300, "audio slice property");
_Static_assert(kCAF_PacketTableChunkID == 0x70616b74, "CAF packet table chunk");
#endif

#if __has_include(<AudioToolbox/DocCRecords.h>) && __has_include(<CoreAudioTypes/CoreAudioTypes.h>)
_Static_assert(sizeof(AudioQueueBuffer) == 56, "AudioQueueBuffer");
_Static_assert(sizeof(AudioUnitConnection) == 16, "AudioUnitConnection");
FIELD_AT(AudioUnitConnection, sourceOutputNumber, 8);
FIELD_AT(AudioOutputUnitStartAtTimeParams, mTimestamp, 0);
#endif

int main(void) {
    AudioComponentDescription wildcard = {0};
    if (AudioComponentCount(&wildcard) == 0)
        return 1;

#if __has_include(<AudioToolbox/DocCRecordFunctions.h>) && __has_include(<CoreAudio/CoreAudio.h>)
    AUGraph graph = NULL;
    UInt32 nodeCount = 1;
    if (NewAUGraph(&graph) != noErr ||
        AUGraphGetNodeCount(graph, &nodeCount) != noErr || nodeCount != 0 ||
        DisposeAUGraph(graph) != noErr)
        return 4;
#endif

#if __has_include(<AudioToolbox/DocCExterns.h>) && __has_include(<CoreFoundation/CFURL.h>)
    UInt32 readableTypesSize = 0;
    if (AudioFileGetGlobalInfoSize(kAudioFileGlobalInfo_ReadableTypes, 0, NULL,
                                   &readableTypesSize) != noErr || readableTypesSize == 0)
        return 3;

    MusicSequence sequence = NULL;
    if (NewMusicSequence(&sequence) != noErr || !sequence)
        return 2;
#if __has_include(<AudioToolbox/DocCRecordFunctions.h>) && __has_include(<CoreAudio/CoreAudio.h>)
    MusicTrack track = NULL;
    ExtendedNoteOnEvent note = {
        .duration = 0.25f,
        .extendedParams = { .argCount = 2, .mPitch = 60.0f, .mVelocity = 100.0f },
    };
    if (MusicSequenceNewTrack(sequence, &track) != noErr ||
        MusicTrackNewExtendedNoteEvent(track, 0.0, &note) != noErr) {
        DisposeMusicSequence(sequence);
        return 5;
    }
#endif
    return DisposeMusicSequence(sequence) != noErr;
#else
    return 0;
#endif
}
