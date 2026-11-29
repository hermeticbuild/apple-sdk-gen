CORE_AUDIO_C_TYPES = AudioDeviceID AudioDevicePropertyID AudioHardwarePropertyID AudioStreamID

CoreAudio: require-stage
	$(call stage-local-framework,CoreAudio,CoreAudio/exports.list)
	$(if $(call generated-bundle,CoreAudio),$(call install-docc-externs,CoreAudio,--c-typedefs $(CORE_AUDIO_C_TYPES) \
		--void-prototypes AudioGetCurrentHostTime AudioGetHostClockFrequency AudioGetHostClockMinimumTimeDelta AudioHardwareUnload))
	$(if $(call generated-bundle,CoreAudio),$(call merge-generated-stub,CoreAudio))

test-CoreAudio:
	$(call test-framework-link,CoreAudio)
