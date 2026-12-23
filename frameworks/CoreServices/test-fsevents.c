#if __has_feature(modules)
#include <CoreFoundation/CoreFoundation.h>
@import CoreServices.FSEvents;
#else
#include <CoreServices/CoreServices.h>
#endif
#include <stddef.h>

_Static_assert(sizeof(FSEventStreamEventId) == 8, "event ID ABI");
_Static_assert(sizeof(FSEventStreamContext) == 40, "context ABI");
_Static_assert(offsetof(FSEventStreamContext, copyDescription) == 32, "context callback ABI");
_Static_assert(kFSEventStreamCreateFlagUseCFTypes == 0x01, "CF paths");
_Static_assert(kFSEventStreamCreateFlagFileEvents == 0x10, "create flags ABI");
_Static_assert(kFSEventStreamCreateFlagUseExtendedData == 0x40, "extended paths");
_Static_assert(kFSEventStreamEventFlagItemCloned == 0x00400000, "event flags ABI");

#pragma clang diagnostic push
#pragma clang diagnostic ignored "-Wdeprecated-declarations"
static void (*volatile schedule)(FSEventStreamRef, CFRunLoopRef, CFStringRef) = FSEventStreamScheduleWithRunLoop;
#pragma clang diagnostic pop
static void (*volatile flush)(FSEventStreamRef) = FSEventStreamFlushSync;

static void changed(ConstFSEventStreamRef stream, void *info, size_t count,
                    void *paths, const FSEventStreamEventFlags *flags,
                    const FSEventStreamEventId *ids) {}

int main(void) {
    if (!schedule || !flush ||
        !CFEqual(kFSEventStreamEventExtendedDataPathKey, CFSTR("path")) ||
        !CFEqual(kFSEventStreamEventExtendedFileIDKey, CFSTR("fileID")))
        return 2;
    const void *directory = CFSTR("/tmp");
    CFArrayRef paths = CFArrayCreate(NULL, &directory, 1, &kCFTypeArrayCallBacks);
    FSEventStreamContext context = {0};
    FSEventStreamRef stream = FSEventStreamCreate(NULL, changed, &context, paths,
        kFSEventStreamEventIdSinceNow, 0.1, kFSEventStreamCreateFlagFileEvents);
    CFRelease(paths);
    if (!stream)
        return 1;
    FSEventStreamSetDispatchQueue(stream, dispatch_get_global_queue(0, 0));
    Boolean started = FSEventStreamStart(stream);
    if (started)
        FSEventStreamStop(stream);
    FSEventStreamInvalidate(stream);
    FSEventStreamRelease(stream);
    return !started;
}
