#include <CoreMedia/CMFormatDescription.h>
#include <CoreMedia/CMSampleBuffer.h>

OSStatus createAudioFormat(const AudioStreamBasicDescription *asbd,
                           CMAudioFormatDescriptionRef _Nullable * _Nonnull format) {
    return CMAudioFormatDescriptionCreate(NULL, asbd, 0, NULL, 0, NULL, NULL, format);
}

OSStatus createAudioFormatWithoutResult(const AudioStreamBasicDescription *asbd) {
    return CMAudioFormatDescriptionCreate(NULL, asbd, 0, NULL, 0, NULL, NULL, NULL); // expected-error {{null passed to a callee that requires a non-null argument}}
}

OSStatus getPacketDescriptions(CMSampleBufferRef sample,
                               const AudioStreamPacketDescription * _Nullable * _Nullable packets) {
    return CMSampleBufferGetAudioStreamPacketDescriptionsPtr(sample, packets, NULL);
}

OSStatus getPacketDescriptionsWithoutResult(CMSampleBufferRef sample) {
    return CMSampleBufferGetAudioStreamPacketDescriptionsPtr(sample, NULL, NULL);
}

OSStatus getPacketDescriptionsWithoutSample(void) {
    return CMSampleBufferGetAudioStreamPacketDescriptionsPtr(NULL, NULL, NULL); // expected-error {{null passed to a callee that requires a non-null argument}}
}
