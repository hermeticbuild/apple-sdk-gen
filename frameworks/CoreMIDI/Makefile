CORE_MIDI_DOCC = $(call generated-bundle,CoreMIDI)
CORE_MIDI_EXPORTS = $(STAGE)/.coremidi-exports
CORE_MIDI_DOCC_C_TYPES = \
	MIDIClientRef MIDIEndpointRef MIDIDeviceListRef MIDIEntityRef MIDIPortRef MIDISetupRef \
	MIDIThruConnectionRef
CORE_MIDI_DOCC_NO_ARGS = \
	MIDIBluetoothDriverActivateAllConnections MIDIGetDriverIORunLoop MIDIGetNumberOfDestinations \
	MIDIGetNumberOfExternalDevices MIDIGetNumberOfSources MIDIRestart

CoreMIDI: require-stage
	$(call stage-framework-headers,CoreMIDI,$(if $(CORE_MIDI_DOCC),DocCEnums DocCExterns))
ifneq ($(CORE_MIDI_DOCC),)
	$(call install-audio-docc-enums,CoreMIDI,--type-aliases MIDIUInteger7)
	$(call install-docc-externs,CoreMIDI,--c-typedefs $(CORE_MIDI_DOCC_C_TYPES) --void-prototypes $(CORE_MIDI_DOCC_NO_ARGS))
	cat CoreMIDI/exports.list CoreMIDI/docc-externs.txt > "$(CORE_MIDI_EXPORTS)"
	$(call write-tbd,CoreMIDI,$(CORE_MIDI_EXPORTS))
	rm "$(CORE_MIDI_EXPORTS)"
else
	$(call write-tbd,CoreMIDI,CoreMIDI/exports.list)
endif

test-CoreMIDI:
	$(call test-framework-link,CoreMIDI)
