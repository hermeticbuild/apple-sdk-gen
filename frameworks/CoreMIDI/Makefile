CORE_MIDI_DOCC = $(call generated-bundle,CoreMIDI)
CORE_MIDI_EXPORTS = $(STAGE)/.coremidi-exports
CORE_MIDI_DOCC_C_TYPES = \
	MIDIClientRef MIDIEndpointRef MIDIDeviceListRef MIDIEntityRef MIDIPortRef MIDISetupRef \
	MIDIThruConnectionRef
CORE_MIDI_DOCC_NO_ARGS = \
	MIDIBluetoothDriverActivateAllConnections MIDIGetDriverIORunLoop MIDIGetNumberOfDestinations \
	MIDIGetNumberOfExternalDevices MIDIGetNumberOfSources MIDIRestart
CORE_MIDI_DOCC_PACKET_RECORDS = MIDIPacket MIDIPacketList MIDIEventPacket MIDIEventList
CORE_MIDI_DOCC_RECORDS = \
	MIDINotification MIDIIOErrorNotification MIDIObjectAddRemoveNotification MIDIObjectPropertyChangeNotification \
	MIDIMessage_64 MIDIMessage_96 MIDIMessage_128 MIDISysexSendRequest MIDISysexSendRequestUMP \
	MIDIControlTransform MIDITransform MIDIThruConnectionEndpoint MIDIThruConnectionParams MIDIValueMap
CORE_MIDI_EMIT_RECORDS = PYTHONPATH="$(abspath ..)" "$(INPUTS)/python/bin/python" \
	generate_docc_records.py "$(INPUTS)/docc" CoreMIDI

CoreMIDI: require-stage
	$(call stage-framework-headers,CoreMIDI,$(if $(CORE_MIDI_DOCC),DocCEnums DocCObjCEnums DocCExterns DocCRecords DocCRecordFunctions DocCProtocols))
ifneq ($(CORE_MIDI_DOCC),)
	$(call install-docc-protocols,CoreMIDI,--complete)
	$(call install-audio-docc-enums,CoreMIDI,--type-aliases MIDIUInteger4 MIDIChannelNumber MIDIUInteger7 MIDITimeStamp MIDIUniqueID)
	$(call install-audio-docc-objc-enums,CoreMIDI)
	$(call install-docc-externs,CoreMIDI,--c-typedefs $(CORE_MIDI_DOCC_C_TYPES) --void-prototypes $(CORE_MIDI_DOCC_NO_ARGS))
	set -e; { \
		printf '#pragma once\n#pragma pack(push, 4)\n'; \
		$(CORE_MIDI_EMIT_RECORDS) $(CORE_MIDI_DOCC_PACKET_RECORDS); \
		printf '#pragma pack(pop)\n'; \
		$(CORE_MIDI_EMIT_RECORDS) $(CORE_MIDI_DOCC_RECORDS); \
		printf '#ifdef __OBJC__\n'; \
		$(CORE_MIDI_EMIT_RECORDS) MIDICIDeviceIdentification; \
		printf '#endif\n'; \
	} > "$(STAGE)/CoreMIDI.framework/Headers/DocCRecords.h"
	"$(PYTHON)" generate_docc_externs.py "$(CORE_MIDI_DOCC)/Headers/CoreMIDI.h" \
		CoreMIDI/docc-record-functions.txt "$(STAGE)/CoreMIDI.framework/Headers/DocCRecordFunctions.h"
	cat CoreMIDI/exports.list CoreMIDI/docc-externs.txt CoreMIDI/docc-record-functions.txt > "$(CORE_MIDI_EXPORTS)"
	$(call write-tbd,CoreMIDI,$(CORE_MIDI_EXPORTS))
	rm "$(CORE_MIDI_EXPORTS)"
else
	$(call write-tbd,CoreMIDI,CoreMIDI/exports.list)
endif

test-CoreMIDI:
	$(call test-framework-link,CoreMIDI)
