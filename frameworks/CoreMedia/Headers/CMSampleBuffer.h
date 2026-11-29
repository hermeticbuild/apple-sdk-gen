#pragma once

#include <CoreMedia/CoreMedia.h>

#ifdef __BLOCKS__
CF_EXTERN_C_BEGIN

// https://developer.apple.com/documentation/coremedia/cmsamplebuffercreatewithmakedatareadyhandler(_:_:_:_:_:_:_:_:_:_:_:)?language=objc
CF_EXPORT OSStatus CMSampleBufferCreateWithMakeDataReadyHandler(
    CFAllocatorRef _Nullable allocator,
    CMBlockBufferRef _Nullable dataBuffer,
    Boolean dataReady,
    CMFormatDescriptionRef _Nullable formatDescription,
    CMItemCount numSamples,
    CMItemCount numSampleTimingEntries,
    const CMSampleTimingInfo * _Nullable sampleTimingArray,
    CMItemCount numSampleSizeEntries,
    const size_t * _Nullable sampleSizeArray,
    CMSampleBufferRef _Nullable * _Nonnull sampleBufferOut CF_RETURNS_RETAINED,
    CMSampleBufferMakeDataReadyHandler _Nullable makeDataReadyHandler) API_AVAILABLE(macos(10.14.4));

CF_EXTERN_C_END
#endif
