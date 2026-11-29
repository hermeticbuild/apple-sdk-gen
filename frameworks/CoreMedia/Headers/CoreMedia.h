#pragma once

#include <CoreAudio/CoreAudio.h>
#include <CoreFoundation/CFRunLoop.h>
#include <CoreVideo/CoreVideo.h>
#include <dispatch/dispatch.h>

// https://developer.apple.com/documentation/coremedia/cmtagcollectionref
typedef const struct OpaqueCMTagCollection *CMTagCollectionRef API_AVAILABLE(macos(14.0));

typedef int64_t CMTimeValue;
typedef int32_t CMTimeScale;
#include <CoreMedia/DocCEnums.h>
#include <CoreMedia/DocCConstants.h>

// Native tag status values cross-checked by PyObjC's Core Media tests.
// https://github.com/ronaldoussoren/pyobjc/blob/3da6df922074bfacd677991eb4a57ac65d218b62/pyobjc-framework-CoreMedia/PyObjCTest/test_cmtagcollection.py
// https://github.com/ronaldoussoren/pyobjc/blob/3da6df922074bfacd677991eb4a57ac65d218b62/pyobjc-framework-CoreMedia/PyObjCTest/test_cmformatdescription.py
enum API_AVAILABLE(macos(14.0)) {
    kCMTagCollectionError_AllocationFailed = -15741,
    kCMTagCollectionError_ExhaustedBufferSize = -15748,
    kCMTagCollectionError_InternalError = -15742,
    kCMTagCollectionError_InvalidTag = -15743,
    kCMTagCollectionError_InvalidTagCollectionData = -15745,
    kCMTagCollectionError_InvalidTagCollectionDataVersion = -15747,
    kCMTagCollectionError_InvalidTagCollectionDictionary = -15744,
    kCMTagCollectionError_NotYetImplemented = -15749,
    kCMTagCollectionError_ParamErr = -15740,
    kCMTagCollectionError_TagNotFound = -15746,
};

enum API_AVAILABLE(macos(14.0)) : uint32_t {
    kCMTaggedBufferGroupFormatType_TaggedBufferGroup = 1952606066,
};
typedef int64_t CMTimeEpoch;

typedef struct {
    CMTimeValue value;
    CMTimeScale timescale;
    CMTimeFlags flags;
    CMTimeEpoch epoch;
} CMTime;

typedef struct {
    CMTime start;
    CMTime duration;
} CMTimeRange;

typedef struct {
    int32_t width;
    int32_t height;
} CMVideoDimensions;

typedef const struct opaqueCMFormatDescription *CMFormatDescriptionRef;
typedef CMFormatDescriptionRef CMVideoFormatDescriptionRef;
typedef struct opaqueCMSampleBuffer *CMSampleBufferRef;

// https://developer.apple.com/documentation/coremedia/cmbuffercallbacks
typedef CFComparisonResult (*CMBufferCompareCallback)(CFTypeRef buffer1, CFTypeRef buffer2, void *refcon);
typedef Boolean (*CMBufferGetBooleanCallback)(CFTypeRef buffer, void *refcon);
typedef size_t (*CMBufferGetSizeCallback)(CFTypeRef buffer, void *refcon);
typedef CMTime (*CMBufferGetTimeCallback)(CFTypeRef buffer, void *refcon);

// Field types are documented by DocC. Xamarin's native binding gives their order.
// https://github.com/dotnet/macios/blob/3009694c636914dfae3893a8bc34f1d88d98532e/src/CoreMedia/CMTag.cs
typedef uint64_t CMTagValue API_AVAILABLE(macos(14.0));
typedef struct API_AVAILABLE(macos(14.0)) CMTag {
    CMTagCategory category;
    CMTagDataType dataType;
    CMTagValue value;
} CMTag API_AVAILABLE(macos(14.0));

CF_EXTERN_C_BEGIN
CF_EXPORT const CMTime kCMTimeZero;
CF_EXPORT const CMTime kCMTimePositiveInfinity;
CF_EXPORT CMTime CMTimeMake(CMTimeValue value, CMTimeScale timescale);
// Apple DocC documents both as external entry points.
// https://developer.apple.com/documentation/coremedia/cmtime-api?language=objc
CF_EXPORT Float64 CMTimeGetSeconds(CMTime time) API_AVAILABLE(macos(10.7));
CF_EXPORT CMTime CMTimeMakeWithSeconds(Float64 seconds, int32_t preferredTimescale) API_AVAILABLE(macos(10.7));
CF_EXPORT CMTime CMTimeMultiply(CMTime time, int32_t multiplier);
CF_EXPORT CMTimeRange CMTimeRangeMake(CMTime start, CMTime duration);
CF_EXPORT CMVideoDimensions CMVideoFormatDescriptionGetDimensions(CMVideoFormatDescriptionRef description);
CF_EXPORT CVImageBufferRef CMSampleBufferGetImageBuffer(CMSampleBufferRef buffer);
CF_EXPORT CMTime CMSampleBufferGetOutputPresentationTimeStamp(CMSampleBufferRef buffer);
CF_EXTERN_C_END
