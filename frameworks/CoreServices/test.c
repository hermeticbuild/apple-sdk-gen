#include <CoreServices/CoreServices.h>

_Static_assert(paramErr == -50 && userCanceledErr == -128, "CarbonCore status codes");
_Static_assert(sizeof(BigEndianUnsignedLong) == sizeof(unsigned long), "CarbonCore endian layout");

static OSStatus (*volatile flipData)(OSType, OSType, SInt16, void *, ByteCount, Boolean) = CoreEndianFlipData;

int main(void) {
    if (!flipData || Endian32_Swap(0x11223344) != 0x44332211)
        return 1;
    CFStringRef type = UTTypeCreatePreferredIdentifierForTag(
        kUTTagClassFilenameExtension, CFSTR("xml"), NULL);
    if (!type)
        return 2;
    int failed = !UTTypeEqual(type, kUTTypeXML) ||
                 !UTTypeConformsTo(type, CFSTR("public.text"));
    CFRelease(type);
    return failed;
}
