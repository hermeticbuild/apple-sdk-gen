CoreAudio: require-stage
	$(call stage-local-framework,CoreAudio,CoreAudio/exports.list)
	$(if $(call generated-bundle,CoreAudio),$(call install-docc-externs,CoreAudio))
	$(if $(call generated-bundle,CoreAudio),$(call merge-generated-stub,CoreAudio))

test-CoreAudio:
	$(call test-framework-link,CoreAudio)
