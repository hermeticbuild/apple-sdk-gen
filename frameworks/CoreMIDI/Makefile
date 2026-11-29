CORE_MIDI_DOCC = $(call generated-bundle,CoreMIDI)
CORE_MIDI_EXPORTS = $(STAGE)/.coremidi-exports

CoreMIDI: require-stage
	$(call stage-framework-headers,CoreMIDI,$(if $(CORE_MIDI_DOCC),DocCExterns))
ifneq ($(CORE_MIDI_DOCC),)
	$(call install-docc-externs,CoreMIDI)
	cat CoreMIDI/exports.list CoreMIDI/docc-externs.txt > "$(CORE_MIDI_EXPORTS)"
	$(call write-tbd,CoreMIDI,$(CORE_MIDI_EXPORTS))
	rm "$(CORE_MIDI_EXPORTS)"
else
	$(call write-tbd,CoreMIDI,CoreMIDI/exports.list)
endif

test-CoreMIDI:
	$(call test-framework-link,CoreMIDI)
