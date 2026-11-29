#pragma once

#include <CoreFoundation/CFArray.h>
#include <CoreFoundation/CFBase.h>
#include <CoreFoundation/CFDictionary.h>

typedef struct __CVBuffer *CVBufferRef;
typedef CVBufferRef CVImageBufferRef;
typedef CVImageBufferRef CVPixelBufferRef;
typedef int32_t CVReturn;
typedef uint64_t CVOptionFlags;
typedef void (*CVPixelBufferReleaseBytesCallback)(void *context, const void *baseAddress);

#if __has_include(<CoreVideo/DocCEnums.h>)
#include <CoreVideo/DocCEnums.h>
#else
typedef CVOptionFlags CVPixelBufferLockFlags;
enum { kCVPixelBufferLock_ReadOnly = 1 };
#endif

#if __has_include(<CoreVideo/DocCStatusCodes.h>)
#include <CoreVideo/DocCStatusCodes.h>
#else
enum { kCVReturnSuccess = 0 };
#endif

#if __has_include(<CoreVideo/DocCPixelFormats.h>)
#include <CoreVideo/DocCPixelFormats.h>
#include <CoreVideo/DocCBayerPatterns.h>
#else
enum {
    kCVPixelFormatType_24RGB = 24,
    kCVPixelFormatType_32BGRA = 0x42475241,
    kCVPixelFormatType_422YpCbCr8 = 0x32767579,
    kCVPixelFormatType_420YpCbCr8BiPlanarFullRange = 0x34323066,
    kCVPixelFormatType_420YpCbCr8BiPlanarVideoRange = 0x34323076,
};
#endif

CF_EXTERN_C_BEGIN
CF_EXPORT CFStringRef const kCVPixelBufferWidthKey;
CF_EXPORT CFStringRef const kCVPixelBufferHeightKey;
CF_EXPORT CFStringRef const kCVPixelBufferPixelFormatTypeKey;

CF_EXPORT CVBufferRef CVBufferRetain(CVBufferRef buffer);
CF_EXPORT void CVBufferRelease(CVBufferRef buffer);
CF_EXPORT CVPixelBufferRef CVPixelBufferRetain(CVPixelBufferRef buffer);
CF_EXPORT void CVPixelBufferRelease(CVPixelBufferRef buffer);

CF_EXPORT CVReturn CVPixelBufferCreate(CFAllocatorRef allocator, size_t width, size_t height,
                                      OSType pixelFormat, CFDictionaryRef attributes,
                                      CVPixelBufferRef *buffer);
CF_EXPORT CVReturn CVPixelBufferCreateWithBytes(
    CFAllocatorRef allocator, size_t width, size_t height, OSType pixelFormat,
    void *baseAddress, size_t bytesPerRow, CVPixelBufferReleaseBytesCallback releaseBytes,
    void *context, CFDictionaryRef attributes, CVPixelBufferRef *buffer);
CF_EXPORT CVReturn CVPixelBufferLockBaseAddress(CVPixelBufferRef buffer, CVPixelBufferLockFlags flags);
CF_EXPORT CVReturn CVPixelBufferUnlockBaseAddress(CVPixelBufferRef buffer, CVPixelBufferLockFlags flags);
CF_EXPORT size_t CVPixelBufferGetWidth(CVPixelBufferRef buffer);
CF_EXPORT size_t CVPixelBufferGetHeight(CVPixelBufferRef buffer);
CF_EXPORT size_t CVPixelBufferGetWidthOfPlane(CVPixelBufferRef buffer, size_t plane);
CF_EXPORT size_t CVPixelBufferGetHeightOfPlane(CVPixelBufferRef buffer, size_t plane);
CF_EXPORT size_t CVPixelBufferGetBytesPerRow(CVPixelBufferRef buffer);
CF_EXPORT size_t CVPixelBufferGetBytesPerRowOfPlane(CVPixelBufferRef buffer, size_t plane);
CF_EXPORT void *CVPixelBufferGetBaseAddress(CVPixelBufferRef buffer);
CF_EXPORT void *CVPixelBufferGetBaseAddressOfPlane(CVPixelBufferRef buffer, size_t plane);
CF_EXPORT OSType CVPixelBufferGetPixelFormatType(CVPixelBufferRef buffer);
CF_EXPORT Boolean CVPixelBufferIsPlanar(CVPixelBufferRef buffer);
CF_EXTERN_C_END

#if __has_include(<CoreVideo/DocCExterns.h>)
#include <CoreVideo/DocCExterns.h>
#endif
#if __has_include(<CoreVideo/DocCBufferExtras.h>)
#include <CoreVideo/DocCRecords.h>
#include <CoreVideo/DocCBufferExtras.h>
#endif
#if defined(__OBJC__) && __has_include(<CoreVideo/DocCMetalExtras.h>)
#include <CoreVideo/DocCMetalExtras.h>
#endif


#if __has_include(<CoreVideo/DocCGraphicsInterop.h>) && __has_include(<CoreGraphics/CoreGraphics.h>)
#include <CoreGraphics/CoreGraphics.h>
#include <CoreVideo/DocCGraphicsInterop.h>
#endif
#if __has_include(<CoreVideo/DocCIOSurfaceInterop.h>) && __has_include(<IOSurface/IOSurface.h>)
#include <IOSurface/IOSurface.h>
#include <CoreVideo/DocCIOSurfaceInterop.h>
#endif
#if defined(__OBJC__) && __has_include(<CoreVideo/DocCMetalInterop.h>) && __has_include(<Metal/MTLPixelFormat.h>)
#include <Metal/MTLPixelFormat.h>
#include <CoreVideo/DocCMetalInterop.h>
#endif
#if __has_include(<CoreVideo/DocCOpenGLInterop.h>) && __has_include(<OpenGL/CGLTypes.h>)
#include <OpenGL/CGLTypes.h>
#include <CoreVideo/DocCOpenGLInterop.h>
#endif
