CORE_AUDIO_TYPES_RECORDS := AudioBuffer AudioBufferList AudioClassDescription \
	AudioStreamPacketDependencyDescription AudioStreamPacketDescription AudioValueRange AudioValueTranslation

CoreAudioTypes: require-stage
	$(call stage-framework-headers,CoreAudioTypes,$(if $(call generated-bundle,CoreAudioTypes),DocCEnums))
	$(call write-tbd,CoreAudioTypes)
	$(if $(call generated-bundle,CoreAudioTypes),$(call install-audio-docc-enums,CoreAudioTypes,--type-aliases AVAudioInteger))
	$(call append-docc-records,CoreAudioTypes,$(CORE_AUDIO_TYPES_RECORDS))

test-CoreAudioTypes:
	$(call test-framework-headers,CoreAudioTypes)
