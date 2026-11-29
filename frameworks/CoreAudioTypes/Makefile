CORE_AUDIO_TYPES_RECORDS := AudioBuffer AudioBufferList AudioClassDescription \
	AudioStreamPacketDependencyDescription AudioStreamPacketDescription AudioValueRange AudioValueTranslation

CoreAudioTypes: require-stage
	$(call stage-local-framework,CoreAudioTypes)
	$(call append-docc-records,CoreAudioTypes,$(CORE_AUDIO_TYPES_RECORDS))

test-CoreAudioTypes:
	$(call test-framework-headers,CoreAudioTypes)
