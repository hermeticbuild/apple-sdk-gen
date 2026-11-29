#include <CoreMedia/CMBlockBuffer.h>
#include <dlfcn.h>

#include "../test-abi.h"

_Static_assert(sizeof(CMBlockBufferCustomBlockSource) == 28, "block source size");
_Static_assert(__alignof__(CMBlockBufferCustomBlockSource) == 4, "block source alignment");
FIELD_AT(CMBlockBufferCustomBlockSource, version, 0);
FIELD_AT(CMBlockBufferCustomBlockSource, AllocateBlock, 4);
FIELD_AT(CMBlockBufferCustomBlockSource, FreeBlock, 12);
FIELD_AT(CMBlockBufferCustomBlockSource, refCon, 20);

struct PackingProbe {
    char byte;
    void *pointer;
};
FIELD_AT(struct PackingProbe, pointer, 8);

static char storage[16];
static unsigned calls;

static void *allocate_block(void *context, size_t size) {
    if (context != &calls || size != sizeof(storage)) return NULL;
    ++calls;
    return storage;
}

static void free_block(void *context, void *block, size_t size) {
    if (context == &calls && block == storage && size == sizeof(storage)) ++calls;
}

// Resolve the installed functions to exercise the record ABI without adding stub exports.
typedef struct OpaqueCMBlockBuffer *BlockBufferRef;
typedef int32_t (*CreateBlockBuffer)(CFAllocatorRef, void *, size_t, CFAllocatorRef,
    const CMBlockBufferCustomBlockSource *, size_t, size_t, uint32_t, BlockBufferRef *);
typedef int32_t (*AssureBlockMemory)(BlockBufferRef);

int main(void) {
    void *core_media = dlopen("/System/Library/Frameworks/CoreMedia.framework/CoreMedia", RTLD_NOW);
    if (!core_media) return 1;
    CreateBlockBuffer create = (CreateBlockBuffer)dlsym(core_media, "CMBlockBufferCreateWithMemoryBlock");
    AssureBlockMemory assure = (AssureBlockMemory)dlsym(core_media, "CMBlockBufferAssureBlockMemory");
    if (!create || !assure) return 2;

    CMBlockBufferCustomBlockSource source = {0, allocate_block, free_block, &calls};
    BlockBufferRef buffer = NULL;
    if (create(NULL, NULL, sizeof(storage), NULL, &source, 0, sizeof(storage), 0, &buffer) || !buffer) return 3;
    if (assure(buffer) || calls != 1) return 4;
    CFRelease(buffer);
    if (calls != 2) return 5;

    source.version = 1;
    buffer = NULL;
    return !create(NULL, NULL, sizeof(storage), NULL, &source, 0, sizeof(storage), 0, &buffer) ||
        buffer || calls != 2;
}
