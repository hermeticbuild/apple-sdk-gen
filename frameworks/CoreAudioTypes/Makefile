CORE_AUDIO_TYPES_RECORDS := AudioBuffer AudioBufferList AudioClassDescription \
	AudioStreamPacketDependencyDescription AudioStreamPacketDescription AudioValueRange AudioValueTranslation

CoreAudioTypes: require-stage
	$(call stage-framework-headers,CoreAudioTypes,$(if $(call generated-bundle,CoreAudioTypes),DocCEnums DocCAudioRecords))
	$(call write-tbd,CoreAudioTypes)
	$(if $(call generated-bundle,CoreAudioTypes),$(call install-audio-docc-enums,CoreAudioTypes,--type-aliases AVAudioInteger))
	$(call append-docc-records,CoreAudioTypes,$(CORE_AUDIO_TYPES_RECORDS))
	$(if $(call generated-bundle,CoreAudioTypes),PYTHONPATH="$(abspath ..)" "$(INPUTS)/python/bin/python" generate_docc_records.py \
		"$(INPUTS)/docc" CoreAudioTypes AudioChannelDescription AudioChannelLayout SMPTETime AudioTimeStamp AudioFormatListItem \
		> "$(STAGE)/CoreAudioTypes.framework/Headers/DocCAudioRecords.h")

test-CoreAudioTypes:
	$(call test-framework-headers,CoreAudioTypes)
