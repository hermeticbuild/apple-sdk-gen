#if __has_feature(modules)
@import IOKit;
@import IOKit.audio;
@import IOKit.kext;
@import IOKit.ps;
@import IOKit.pwr_mgt;
#else
#include <IOKit/IOKitLib.h>
#include <IOKit/audio/IOAudioLib.h>
#include <IOKit/kext/KextManager.h>
#include <IOKit/ps/IOPowerSources.h>
#include <IOKit/pwr_mgt/IOPMLib.h>
#endif

static __typeof__(&IOPMAssertionCreateWithName) volatile createAssertion = &IOPMAssertionCreateWithName;
static __typeof__(&IOPMAssertionRelease) volatile releaseAssertion = &IOPMAssertionRelease;
static __typeof__(&KextManagerCopyLoadedKextInfo) volatile copyKextInfo = &KextManagerCopyLoadedKextInfo;

int main(void) {
    if (!createAssertion || !releaseAssertion || !copyKextInfo)
        return 1;

    CFMutableDictionaryRef matching = IOServiceMatching("IOService");
    if (!matching)
        return 2;
    CFRelease(matching);

    CFTypeRef powerSources = IOPSCopyPowerSourcesInfo();
    if (powerSources)
        CFRelease(powerSources);

    io_registry_entry_t root = IORegistryGetRootEntry(MACH_PORT_NULL);
    if (!root)
        return 3;
    return IOObjectRelease(root) != KERN_SUCCESS;
}
