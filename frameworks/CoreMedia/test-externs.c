#include <CoreMedia/CMTag.h>

static CMTag media_type_video(void) {
    return kCMTagMediaTypeVideo;
}

#include <CoreMedia/CoreMedia.h>
#include <CoreMedia/CMSampleBuffer.h>
#include <CoreMedia/CMSync.h>
#include <CoreMedia/CMTagCollection.h>
#include <CoreMedia/CMTimeRange.h>
#include <stddef.h>

#ifdef __cplusplus
#define VERIFY_TYPE(expression, type) static_assert(__is_same(decltype(expression), type), #expression)
#else
#define VERIFY_TYPE(expression, type) _Static_assert(__builtin_types_compatible_p(__typeof__(expression), type), #expression)
#endif

typedef OSStatus (*CreateAudioClock)(CFAllocatorRef, AudioDeviceID, CMClockRef *);
typedef OSStatus (*GetAudioDevice)(CMClockRef, CFStringRef *, AudioDeviceID *, Boolean *);
typedef OSStatus (*SetAudioDevice)(CMClockRef, AudioDeviceID);
typedef Boolean (*TagFilter)(CMTag, void *);
typedef OSStatus (*GetFilteredTags)(CMTagCollectionRef, CMTag *, CMItemCount, CMItemCount *, TagFilter, void *);

VERIFY_TYPE(&CMAudioDeviceClockCreateFromAudioDeviceID, CreateAudioClock);
VERIFY_TYPE(&CMAudioDeviceClockGetAudioDevice, GetAudioDevice);
VERIFY_TYPE(&CMAudioDeviceClockSetAudioDeviceID, SetAudioDevice);
VERIFY_TYPE(&CMTagCollectionGetTagsWithFilterFunction, GetFilteredTags);
VERIFY_TYPE(&kCMTagMediaTypeVideo, const CMTag *);
VERIFY_TYPE((CMTagCollectionTagFilterFunction)0, TagFilter);
VERIFY_TYPE((CMSampleBufferMakeDataReadyHandler)0, OSStatus (^)(CMSampleBufferRef));

_Static_assert(sizeof(CMTag) == 16, "CMTag ABI");
_Static_assert(offsetof(CMTag, category) == 0, "CMTag category offset");
_Static_assert(offsetof(CMTag, dataType) == 4, "CMTag data type offset");
_Static_assert(offsetof(CMTag, value) == 8, "CMTag value offset");
_Static_assert(sizeof(CMSampleTimingInfo) == 72, "CMSampleTimingInfo ABI");
_Static_assert(offsetof(CMSampleTimingInfo, decodeTimeStamp) == 48, "decode timestamp offset");
_Static_assert(sizeof(CMTimeMapping) == 96, "CMTimeMapping ABI");
_Static_assert(offsetof(CMTimeMapping, target) == 48, "mapping target offset");

static Boolean matches_tag(CMTag tag, void *context) {
    return CMTagEqualToTag(tag, *(const CMTag *)context);
}

int main(void) {
    CMTag original = media_type_video();
    CMTag returned;
    CMItemCount count = 0;
    CMTagCollectionRef tags;
    if (CMTagCollectionCreate(NULL, &original, 1, &tags) != 0)
        return 1;

    OSStatus status = CMTagCollectionGetTagsWithFilterFunction(tags, &returned, 1, &count, matches_tag, &original);
    CFRelease(tags);
    if (status != 0 || count != 1 || !CMTagEqualToTag(original, returned))
        return 2;

    CMTime time = CMTimeMakeWithSeconds(0.5, 24);
    return time.value != 12 || time.timescale != 24 || CMTimeGetSeconds(time) != 0.5;
}
