QUARTZ_CORE_STAGE = $(STAGE)/QuartzCore.framework
QUARTZ_CORE_DOCC_STRING_TYPES = \
	CAAnimationCalculationMode CAAnimationRotationMode CADynamicRange \
	CAEmitterLayerEmitterMode CAEmitterLayerEmitterShape CAEmitterLayerRenderMode CAGradientLayerType \
	CALayerContentsFilter CALayerContentsFormat CALayerContentsGravity CALayerCornerCurve \
	CAMediaTimingFillMode CAMediaTimingFunctionName CAScrollLayerScrollMode \
	CAShapeLayerFillRule CAShapeLayerLineCap CAShapeLayerLineJoin CATextLayerAlignmentMode \
	CATextLayerTruncationMode CAToneMapMode CATransitionSubtype CATransitionType CAValueFunctionName

define install-quartz-core-docc-c
	bash ../tools/fetch_docc_snapshot.sh "$(SOURCE_LOCK)" "$(INPUTS)/docc" "$(INPUTS)/downloads" --verify
	PYTHONPATH="$(abspath ..)" "$(PYTHON)" generate_docc_records.py "$(INPUTS)/docc" QuartzCore \
		CAFrameRateRange CATransform3D > "$(QUARTZ_CORE_STAGE)/Headers/DocCCRecords.h"
	"$(PYTHON)" generate_docc_externs.py \
		"$(GENERATED_FRAMEWORKS)/QuartzCore.framework/Headers/QuartzCore.h" \
		QuartzCore/docc-c-externs.txt "$(QUARTZ_CORE_STAGE)/Headers/DocCCExterns.h"
endef

QuartzCore: require-stage Foundation
	$(call stage-framework-headers,QuartzCore,CABase CALayer $(if $(call generated-bundle,QuartzCore),CAFrameRateRange CATransform3D DocCCRecords DocCCExterns DocCExterns))
	$(if $(call generated-bundle,QuartzCore),$(call install-docc-externs,QuartzCore,$(QUARTZ_CORE_DOCC_STRING_TYPES)))
	$(if $(call generated-bundle,QuartzCore),$(call install-quartz-core-docc-c))
	$(call installapi,$(objc-installapi) \
		-install_name /System/Library/Frameworks/QuartzCore.framework/Versions/A/QuartzCore \
		-extra-public-header "$(QUARTZ_CORE_STAGE)/Headers/QuartzCore.h" \
		-extra-public-header "$(QUARTZ_CORE_STAGE)/Headers/CABase.h" \
		$(if $(call generated-bundle,QuartzCore),-extra-public-header "$(QUARTZ_CORE_STAGE)/Headers/DocCCExterns.h") \
		$(if $(call generated-bundle,QuartzCore),-extra-public-header "$(QUARTZ_CORE_STAGE)/Headers/DocCExterns.h"),$(QUARTZ_CORE_STAGE)/QuartzCore.tbd,objective-c)
	mkdir -p "$(QUARTZ_CORE_STAGE)/Versions/A"
	ln -s ../../QuartzCore.tbd "$(QUARTZ_CORE_STAGE)/Versions/A/QuartzCore.tbd"

test-QuartzCore:
	$(call test-sdk-link,QuartzCore/test.m,-framework QuartzCore -framework Foundation -lobjc,-fobjc-arc)
