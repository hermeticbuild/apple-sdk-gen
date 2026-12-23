/* Use both frame silo callbacks in C and Objective-C. */
#include <VideoToolbox/VideoToolbox.h>

#ifdef __OBJC__
NSErrorDomain errorDomain(void) {
    return VTFrameProcessorErrorDomain;
}
#endif

static OSStatus visit(void *context, CMSampleBufferRef sample) {
    return 0;
}

OSStatus readSamples(VTFrameSiloRef silo, CMTimeRange range) {
    OSStatus status = VTFrameSiloCallFunctionForEachSampleBuffer(silo, range, NULL, visit);
    if (status)
        return status;
    return VTFrameSiloCallBlockForEachSampleBuffer(silo, range, ^OSStatus(CMSampleBufferRef sample) {
        return 0;
    });
}
