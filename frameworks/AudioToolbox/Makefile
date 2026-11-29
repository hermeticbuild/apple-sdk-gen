AudioToolbox: require-stage
	$(call stage-framework-headers,AudioToolbox,$(if $(call generated-bundle,AudioToolbox),DocCExterns))
	$(call write-tbd,AudioToolbox,AudioToolbox/exports.list)
	$(if $(call generated-bundle,AudioToolbox),$(call install-docc-externs,AudioToolbox))
	$(if $(call generated-bundle,AudioToolbox),$(call merge-generated-stub,AudioToolbox))

test-AudioToolbox:
	$(call test-framework-link,AudioToolbox)
