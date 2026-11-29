APPKIT_STAGE = $(STAGE)/AppKit.framework
APPKIT_DOCC_HEADER = $(GENERATED_FRAMEWORKS)/AppKit.framework/Headers/AppKit.h
APPKIT_DOCC_HEADER_ROUTES := $(shell cat AppKit/docc-header-routes.txt)
APPKIT_DOCC_STRING_TYPES = \
	NSAboutPanelOptionKey NSAccessibilityActionName NSAccessibilityAnnotationAttributeKey \
	NSAccessibilityAttributeName NSAccessibilityFontAttributeKey NSAccessibilityNotificationName \
	NSAccessibilityNotificationUserInfoKey NSAccessibilityOrientationValue \
	NSAccessibilityParameterizedAttributeName NSAccessibilityRole \
	NSAccessibilityRulerMarkerTypeValue NSAccessibilityRulerUnitValue NSAccessibilitySearchKey \
	NSAccessibilitySortDirectionValue NSAccessibilitySubrole NSAnimatablePropertyKey \
	NSAttributedStringDocumentAttributeKey NSAttributedStringDocumentReadingOptionKey \
	NSAttributedStringDocumentType NSBindingInfoKey NSBindingName NSBindingOption \
	NSBitmapImageRepPropertyKey NSCollectionViewSupplementaryElementKind NSColorSpaceName \
	NSDefinitionOptionKey NSDefinitionPresentationType NSDeviceDescriptionKey \
	NSDraggingImageComponentKey NSFontCollectionActionTypeKey NSFontCollectionMatchingOptionKey \
	NSFontCollectionName NSFontCollectionUserInfoKey NSFontDescriptorAttributeName \
	NSFontDescriptorFeatureKey NSFontDescriptorSystemDesign NSFontDescriptorTraitKey \
	NSFontDescriptorVariationKey NSFontTextStyle NSGraphicsContextAttributeKey \
	NSGraphicsContextRepresentationFormatName NSImageHintKey NSPasteboardDetectionPattern \
	NSPasteboardMetadataType NSPasteboardName NSPasteboardReadingOptionKey NSPasteboardType \
	NSPasteboardTypeFindPanelSearchOptionKey NSPasteboardTypeTextFinderOptionKey \
	NSPopoverCloseReasonValue NSPrintInfoAttributeKey NSPrintJobDispositionValue \
	NSPrintPanelAccessorySummaryKey NSPrintPanelJobStyleHint NSRuleEditorPredicatePartKey \
	NSRulerViewUnitName NSServiceProviderName NSSharingServiceName NSSpeechCommandDelimiterKey \
	NSSpeechDictionaryKey NSSpeechErrorKey NSSpeechMode NSSpeechPhonemeInfoKey NSSpeechPropertyKey \
	NSSpeechStatusKey NSSpeechSynthesizerInfoKey NSTextCheckingOptionKey NSTextContentType \
	NSTextEffectStyle NSTextHighlightColorScheme NSTextHighlightStyle NSTextLayoutSectionKey \
	NSTextListMarkerFormat NSTextTabOptionKey NSToolbarItemIdentifier NSToolbarUserInfoKey \
	NSTouchBarItemIdentifier NSUserInterfaceItemIdentifier NSViewAnimationEffectName \
	NSViewAnimationKey NSViewFullScreenModeOptionKey NSVoiceAttributeKey NSVoiceGenderName \
	NSWorkspaceDesktopImageOptionKey NSWorkspaceFileOperationName NSWorkspaceLaunchConfigurationKey
APPKIT_DOCC_VOID_PROTOTYPES = NSApplicationLoad NSAvailableWindowDepths \
	NSDisableScreenUpdates NSEnableScreenUpdates NSUpdateDynamicServices

AppKit: require-stage Foundation QuartzCore
AppKit: $(filter ApplicationServices CoreGraphics,$(FRAMEWORKS))
	@test -f "$(OBJC4_INSTALL)/usr/include/objc/NSObject.h" || { echo "Set OBJC4_INSTALL to the pinned objc4 installation." >&2; exit 1; }
	$(call stage-framework-headers,AppKit,NSColor NSResponder NSApplication NSEvent NSGraphicsContext NSScreen NSView NSCell NSControl NSSlider NSTextField NSAlert NSImage NSImageRep NSBitmapImageRep NSWindow DocCImage DocCEnums DocCExterns DocCInterfaces DocCProtocols DocCCompleteProtocols DocCMembers $(APPKIT_DOCC_HEADER_ROUTES))
	PYTHONPATH="$(abspath ..)" "$(PYTHON)" generate_docc_enums.py \
		"$(APPKIT_DOCC_HEADER)" AppKit/docc-enums.txt "$(APPKIT_STAGE)/Headers/DocCEnums.h"
	$(call install-docc-externs,AppKit,$(APPKIT_DOCC_STRING_TYPES) --c-typedefs NSFontWidth \
		--void-prototypes $(APPKIT_DOCC_VOID_PROTOTYPES))
	patch -f -s -F 0 -V none "$(APPKIT_STAGE)/Headers/DocCExterns.h" AppKit/docc-externs.patch
	$(call install-docc-classes,AppKit,DocCInterfaces)
	$(call install-docc-protocols,AppKit)
	PYTHONPATH="$(abspath ..)" "$(PYTHON)" -m frameworks.generate_docc_protocol_contracts "$(APPKIT_DOCC_HEADER)" \
		AppKit/docc-complete-protocols.txt "$(APPKIT_STAGE)/Headers/DocCCompleteProtocols.h" \
		--cache "$(INPUTS)/docc/cache.db" --framework appkit --sdk-version "$(patsubst macosx%,%,$(SDK))" \
		--pointer-alias NSAccessibilityLoadingToken --pointer-alias NSPointPointer \
		--pointer-alias NSRangePointer --pointer-alias NSPasteboardType --pointer-alias SEL \
		--owner-path NSAccessibilityElement=/documentation/appkit/nsaccessibilityelementprotocol \
		--owner-path NSWritingToolsCoordinatorDelegate=/documentation/appkit/nswritingtoolscoordinator/delegate-swift.protocol
	patch -f -s -F 0 -V none "$(APPKIT_STAGE)/Headers/DocCCompleteProtocols.h" AppKit/docc-complete-protocols.patch
	$(call install-docc-members,AppKit)
	@set -eu; \
		declarations=$$(sed -n '/^@interface NSImage[[:space:]]*:/,/^@end$$/p' "$(APPKIT_DOCC_HEADER)"); \
		test -n "$$declarations" || { echo "Missing NSImage declaration in $(APPKIT_DOCC_HEADER)." >&2; exit 1; }; \
		{ cat AppKit/NSImage-preamble.h; printf '\n%s\n\n#endif\n' "$$declarations"; } \
			> "$(APPKIT_STAGE)/Headers/DocCImage.h"
	$(call installapi,$(objc-installapi) \
		-install_name /System/Library/Frameworks/AppKit.framework/Versions/C/AppKit \
		-reexport_library "$(FOUNDATION_STAGE)/Foundation.tbd" \
		$(if $(filter ApplicationServices,$(FRAMEWORKS)),-reexport_library "$(APPLICATION_SERVICES_STAGE)/ApplicationServices.tbd") \
		-extra-public-header "$(APPKIT_STAGE)/Headers/AppKit.h" \
		-extra-public-header "$(APPKIT_STAGE)/Headers/DocCExterns.h" \
		-extra-public-header "$(APPKIT_STAGE)/Headers/DocCInterfaces.h" \
		-extra-public-header "$(APPKIT_STAGE)/Headers/DocCImage.h",$(APPKIT_STAGE)/AppKit.tbd,objective-c)
	mkdir -p "$(APPKIT_STAGE)/Versions/C"
	ln -s ../../AppKit.tbd "$(APPKIT_STAGE)/Versions/C/AppKit.tbd"

.PHONY: test-AppKit-exports test-AppKit-image test-AppKit-protocols
test-AppKit-exports:
	$(call test-sdk-link,AppKit/test-exports.c,-framework AppKit)

test-AppKit-image:
	$(call test-sdk-link,AppKit/test-image.m,-framework AppKit -framework Foundation -lobjc,-fobjc-arc)

test-AppKit-protocols: check-test-tools
	$(call test-objc-protocols,AppKit/test-protocols.m)
