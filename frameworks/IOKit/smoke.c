#if __has_feature(modules)
@import IOKit;
@import IOKit.audio;
@import IOKit.avc;
@import IOKit.firewire;
@import IOKit.graphics;
@import IOKit.hid;
@import IOKit.hidsystem;
@import IOKit.i2c;
@import IOKit.kext;
@import IOKit.network;
@import IOKit.ps;
@import IOKit.pwr_mgt;
@import IOKit.sbp2;
@import IOKit.scsi;
@import IOKit.storage;
#else
#include <IOKit/IOKitLib.h>
#include <IOKit/audio/IOAudioLib.h>
#include <IOKit/avc/IOFireWireAVCConsts.h>
#include <IOKit/firewire/IOFireWireFamilyCommon.h>
#include <IOKit/graphics/IOAccelTypes.h>
#include <IOKit/hid/IOHIDManager.h>
#include <IOKit/hid/IOHIDUsageTables.h>
#include <IOKit/hidsystem/IOLLEvent.h>
#include <IOKit/i2c/IOI2CInterface.h>
#include <IOKit/kext/KextManager.h>
#include <IOKit/network/IOEthernetStats.h>
#include <IOKit/ps/IOPowerSources.h>
#include <IOKit/pwr_mgt/IOPMLib.h>
#include <IOKit/sbp2/IOFireWireSBP2Lib.h>
#include <IOKit/scsi/SCSITaskLib.h>
#include <IOKit/storage/IOCDTypes.h>
#endif

#include "../test-abi.h"

_Static_assert(kAVCAcceptedStatus == 0x09, "AVC accepted status");
_Static_assert(sizeof(FWAddress) == 8, "FireWire address layout");
FIELD_AT(FWAddress, addressLo, 4);
_Static_assert(sizeof(IOAccelSurfaceInformation) == 88, "graphics surface layout");
FIELD_AT(IOAccelSurfaceInformation, pixelFormat, 44);
_Static_assert(kHIDPage_GenericDesktop == 0x01 && kHIDUsage_KeyboardA == 0x04, "HID usage assignments");
_Static_assert(sizeof(NXEventData) == 48 && NX_KEYDOWN == 10, "HID event ABI");
_Static_assert(sizeof(IOI2CRequest) == 124, "I2C request layout");
FIELD_AT(IOI2CRequest, completion, 60);
FIELD_AT(IOI2CRequest, replyBuffer, 76);
_Static_assert(sizeof(IOEthernetStats) == 216, "Ethernet statistics layout");
FIELD_AT(IOEthernetStats, dot3RxExtraEntry, 120);
_Static_assert(sizeof(IOFireWireSBP2LibLUNInterface) == 16 * sizeof(void *), "SBP2 LUN interface slots");
_Static_assert(sizeof(SCSITaskDeviceInterface) == 11 * sizeof(void *), "SCSI task device interface");
FIELD_AT(SCSITaskDeviceInterface, CreateSCSITask, 10 * sizeof(void *));
typedef SCSITaskInterface **(*CreateSCSITaskProc)(void *);
_Static_assert(__builtin_types_compatible_p(
    __typeof__(((SCSITaskDeviceInterface *)0)->CreateSCSITask), CreateSCSITaskProc),
    "SCSI task factory type");

static __typeof__(&IOPMAssertionCreateWithName) volatile createAssertion = &IOPMAssertionCreateWithName;
static __typeof__(&IOPMAssertionRelease) volatile releaseAssertion = &IOPMAssertionRelease;
static __typeof__(&KextManagerCopyLoadedKextInfo) volatile copyKextInfo = &KextManagerCopyLoadedKextInfo;
static IOReturn (*volatile sendI2CRequest)(IOI2CConnectRef, IOOptionBits, IOI2CRequest *) = IOI2CSendRequest;

int main(void) {
    if (!createAssertion || !releaseAssertion || !copyKextInfo || !sendI2CRequest)
        return 1;

    IOHIDManagerRef manager = IOHIDManagerCreate(kCFAllocatorDefault, kIOHIDOptionsTypeNone);
    if (!manager)
        return 2;
    CFRelease(manager);

    if (CDConvertMSFToLBA((CDMSF){0, 2, 3}) != 3)
        return 3;

    if (CFEqual(kIOSCSITaskDeviceInterfaceID, kIOSCSITaskInterfaceID))
        return 6;

    CFMutableDictionaryRef matching = IOServiceMatching("IOService");
    if (!matching)
        return 4;
    CFRelease(matching);

    CFTypeRef powerSources = IOPSCopyPowerSourcesInfo();
    if (powerSources)
        CFRelease(powerSources);

    io_registry_entry_t root = IORegistryGetRootEntry(MACH_PORT_NULL);
    if (!root)
        return 5;
    return IOObjectRelease(root) != KERN_SUCCESS;
}
