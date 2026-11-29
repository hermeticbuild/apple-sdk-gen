QUARTZ_CORE_STAGE = $(STAGE)/QuartzCore.framework
QUARTZ_CORE_DOCC_STRING_TYPES = \
	CAAnimationCalculationMode CAAnimationRotationMode CADynamicRange \
	CAEmitterLayerEmitterMode CAEmitterLayerEmitterShape CAEmitterLayerRenderMode CAGradientLayerType \
	CALayerContentsFilter CALayerContentsFormat CALayerContentsGravity CALayerCornerCurve \
	CAMediaTimingFillMode CAMediaTimingFunctionName CAScrollLayerScrollMode \
	CAShapeLayerFillRule CAShapeLayerLineCap CAShapeLayerLineJoin CATextLayerAlignmentMode \
	CATextLayerTruncationMode CAToneMapMode CATransitionSubtype CATransitionType CAValueFunctionName

QuartzCore: require-stage Foundation
	$(call stage-framework-headers,QuartzCore,CALayer $(if $(call generated-bundle,QuartzCore),DocCExterns))
	$(if $(call generated-bundle,QuartzCore),$(call install-docc-externs,QuartzCore,$(QUARTZ_CORE_DOCC_STRING_TYPES)))
	$(call installapi,$(objc-installapi) \
		-install_name /System/Library/Frameworks/QuartzCore.framework/Versions/A/QuartzCore \
		-extra-public-header "$(QUARTZ_CORE_STAGE)/Headers/QuartzCore.h" \
		$(if $(call generated-bundle,QuartzCore),-extra-public-header "$(QUARTZ_CORE_STAGE)/Headers/DocCExterns.h"),$(QUARTZ_CORE_STAGE)/QuartzCore.tbd,objective-c)
	mkdir -p "$(QUARTZ_CORE_STAGE)/Versions/A"
	ln -s ../../QuartzCore.tbd "$(QUARTZ_CORE_STAGE)/Versions/A/QuartzCore.tbd"

test-QuartzCore:
	$(call test-sdk-link,QuartzCore/test.m,-framework QuartzCore -framework Foundation -lobjc,-fobjc-arc)
