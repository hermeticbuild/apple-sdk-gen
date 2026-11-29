CORE_AUDIO_C_TYPES = AudioDeviceID AudioDevicePropertyID AudioHardwarePropertyID AudioStreamID
CORE_AUDIO_DOCC_RECORDS = AudioHardwareIOProcStreamUsage AudioStreamRangedDescription

CoreAudio: require-stage
	$(call stage-framework-headers,CoreAudio,$(if $(call generated-bundle,CoreAudio),DocCEnums DocCExterns DocCRecords AudioHardware))
	$(call write-tbd,CoreAudio,CoreAudio/exports.list)
	$(if $(call generated-bundle,CoreAudio),$(call install-audio-docc-enums,CoreAudio))
	$(if $(call generated-bundle,CoreAudio),$(call install-docc-externs,CoreAudio,--c-typedefs $(CORE_AUDIO_C_TYPES) \
		--void-prototypes AudioGetCurrentHostTime AudioGetHostClockFrequency AudioGetHostClockMinimumTimeDelta AudioHardwareUnload))
	$(if $(call generated-bundle,CoreAudio),PYTHONPATH="$(abspath ..)" "$(INPUTS)/python/bin/python" generate_docc_records.py \
		"$(INPUTS)/docc" CoreAudio $(CORE_AUDIO_DOCC_RECORDS) > "$(STAGE)/CoreAudio.framework/Headers/DocCRecords.h")
	$(if $(call generated-bundle,CoreAudio),$(call merge-generated-stub,CoreAudio))

test-CoreAudio:
	$(call test-framework-link,CoreAudio)
