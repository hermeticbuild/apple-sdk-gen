#include <DiskArbitration/DiskArbitration.h>

int main(void) {
    return DASessionGetTypeID() == 0 || DADiskGetTypeID() == 0 ||
           CFGetTypeID(kDADiskDescriptionVolumeNameKey) != CFStringGetTypeID();
}
