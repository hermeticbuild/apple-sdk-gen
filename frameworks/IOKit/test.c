#include <IOKit/audio/IOAudioTypes.h>
#include <IOKit/scsi/SCSICmds_INQUIRY_Definitions.h>
#include <IOKit/scsi/SCSICmds_REPORT_LUNS_Definitions.h>
#include <IOKit/serial/IOSerialKeys.h>
#include <IOKit/serial/ioss.h>
#include <IOKit/storage/ata/IOATAStorageDefines.h>
#include <IOKit/storage/ata/ATASMARTLib.h>
#include <IOKit/usb/USBSpec.h>

#include "../test-abi.h"

_Static_assert(kIOAudioEngineCurrentStatusStructVersion == 2, "IOAudioEngineStatus version");
_Static_assert(sizeof(IOAudioEngineStatus) == 20, "IOAudioEngineStatus");
FIELD_AT(IOAudioEngineStatus, fLastLoopTime, 8);
FIELD_AT(IOAudioEngineStatus, fEraseHeadSampleFrame, 16);

_Static_assert(sizeof(IOAudioStreamFormat) == 24, "IOAudioStreamFormat");
FIELD_AT(IOAudioStreamFormat, fBitDepth, 12);
FIELD_AT(IOAudioStreamFormat, fDriverTag, 20);

_Static_assert(sizeof(IOAudioTimeStamp) == 64, "IOAudioTimeStamp");
FIELD_AT(IOAudioTimeStamp, fSMPTETime, 32);
FIELD_AT(IOAudioTimeStamp, fFlags, 56);

_Static_assert(sizeof(SCSICmd_INQUIRY_StandardData) == 36, "standard inquiry response");
FIELD_AT(SCSICmd_INQUIRY_StandardData, VENDOR_IDENTIFICATION, 8);
_Static_assert(sizeof(REPORT_LUNS_LOGICAL_UNIT_ADDRESSING) == 2, "logical-unit addressing");

_Static_assert(IOSSDATALAT == 0x80085400UL, "serial latency ioctl");
_Static_assert(sizeof(kIOCalloutDeviceKey) == sizeof("IOCalloutDevice"), "serial callout key");

_Static_assert(kATAIdentifyFirmwareRevision == 23, "ATA identify word offset");
_Static_assert(sizeof(ATASMARTData) == 512, "ATA SMART data");
FIELD_AT(ATASMARTData, checksum, 511);

_Static_assert(kUSBbEndpointDirectionMask == 0x80, "USB endpoint direction mask");
