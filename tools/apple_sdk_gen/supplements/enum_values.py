"""Known enum case values for Apple frameworks.

The documentation API provides enum case names but not their numeric values.
This module provides the canonical values for the most commonly used enums
so the generated headers produce correct code.

For enums not listed here, the generator uses auto-increment (0, 1, 2, ...)
for regular enums and power-of-two (1, 2, 4, 8, ...) for NS_OPTIONS bitmasks.
"""

from __future__ import annotations

from .cfnetwork import CFNETWORK_ENUM_VALUES
from .audio_enum_values import AUDIO_ENUM_CASE_MACOS_INTRODUCTIONS, AUDIO_ENUM_VALUES
from .foundation_appkit_enum_values import FOUNDATION_APPKIT_ENUM_VALUES
from .native_framework_enum_values import NATIVE_FRAMEWORK_ENUM_VALUES
from .coregraphics_enum_values import CORE_GRAPHICS_ENUM_VALUES
from .corevideo_enum_values import CORE_VIDEO_ENUM_VALUES
from .coremedia_enum_values import CORE_MEDIA_ENUM_VALUES
from .corefoundation_enum_values import CORE_FOUNDATION_ENUM_VALUES
from .test_backed_enum_values import TEST_BACKED_ENUM_VALUES

_TEST_BACKED_CASES = {
    name: value for entries in TEST_BACKED_ENUM_VALUES.values() for name, value in entries.items()
}

# case_name -> numeric value (as a string for direct emission)
KNOWN_ENUM_VALUES: dict[str, str] = {
    **CFNETWORK_ENUM_VALUES,
    # Core Data native values from the MIT-licensed .NET Apple bindings.
    # https://github.com/dotnet/macios/blob/36c7da52d3f0a7d66adca044040db5eb6231f5bd/src/CoreData/Enums.cs
    # https://github.com/dotnet/macios/blob/36c7da52d3f0a7d66adca044040db5eb6231f5bd/src/coredata.cs
    "NSBinaryDataAttributeType": "1000",
    "NSBooleanAttributeType": "800",
    "NSCompositeAttributeType": "2100",
    "NSDateAttributeType": "900",
    "NSDecimalAttributeType": "400",
    "NSDoubleAttributeType": "500",
    "NSFloatAttributeType": "600",
    "NSInteger16AttributeType": "100",
    "NSInteger32AttributeType": "200",
    "NSInteger64AttributeType": "300",
    "NSObjectIDAttributeType": "2000",
    "NSStringAttributeType": "700",
    "NSTransformableAttributeType": "1800",
    "NSUndefinedAttributeType": "0",
    "NSURIAttributeType": "1200",
    "NSUUIDAttributeType": "1100",
    "NSBatchDeleteResultTypeCount": "2",
    "NSBatchDeleteResultTypeObjectIDs": "1",
    "NSBatchDeleteResultTypeStatusOnly": "0",
    "NSBatchInsertRequestResultTypeCount": "2",
    "NSBatchInsertRequestResultTypeObjectIDs": "1",
    "NSBatchInsertRequestResultTypeStatusOnly": "0",
    "NSStatusOnlyResultType": "0",
    "NSUpdatedObjectIDsResultType": "1",
    "NSUpdatedObjectsCountResultType": "2",
    "NSCascadeDeleteRule": "2",
    "NSDenyDeleteRule": "3",
    "NSNoActionDeleteRule": "0",
    "NSNullifyDeleteRule": "1",
    "NSAddEntityMappingType": "2",
    "NSCopyEntityMappingType": "4",
    "NSCustomEntityMappingType": "1",
    "NSRemoveEntityMappingType": "3",
    "NSTransformEntityMappingType": "5",
    "NSUndefinedEntityMappingType": "0",
    "NSFetchedResultsChangeDelete": "2",
    "NSFetchedResultsChangeInsert": "1",
    "NSFetchedResultsChangeMove": "3",
    "NSFetchedResultsChangeUpdate": "4",
    "NSFetchIndexElementTypeBinary": "0",
    "NSFetchIndexElementTypeRTree": "1",
    "NSCountResultType": "4",
    "NSDictionaryResultType": "2",
    "NSManagedObjectIDResultType": "1",
    "NSManagedObjectResultType": "0",
    "NSConfinementConcurrencyType": "0",
    "NSMainQueueConcurrencyType": "2",
    "NSPrivateQueueConcurrencyType": "1",
    "NSErrorMergePolicyType": "0",
    "NSMergeByPropertyObjectTrumpMergePolicyType": "2",
    "NSMergeByPropertyStoreTrumpMergePolicyType": "1",
    "NSOverwriteMergePolicyType": "3",
    "NSRollbackMergePolicyType": "4",
    "NSPersistentCloudKitContainerEventTypeExport": "2",
    "NSPersistentCloudKitContainerEventTypeImport": "1",
    "NSPersistentCloudKitContainerEventTypeSetup": "0",
    "NSPersistentCloudKitContainerEventResultTypeCountEvents": "1",
    "NSPersistentCloudKitContainerEventResultTypeEvents": "0",
    "NSPersistentCloudKitContainerSchemaInitializationOptionsDryRun": "2",
    "NSPersistentCloudKitContainerSchemaInitializationOptionsNone": "0",
    "NSPersistentCloudKitContainerSchemaInitializationOptionsPrintSchema": "4",
    "NSPersistentHistoryChangeTypeDelete": "2",
    "NSPersistentHistoryChangeTypeInsert": "0",
    "NSPersistentHistoryChangeTypeUpdate": "1",
    "NSPersistentHistoryResultTypeChangesOnly": "4",
    "NSPersistentHistoryResultTypeCount": "2",
    "NSPersistentHistoryResultTypeObjectIDs": "1",
    "NSPersistentHistoryResultTypeStatusOnly": "0",
    "NSPersistentHistoryResultTypeTransactionsAndChanges": "5",
    "NSPersistentHistoryResultTypeTransactionsOnly": "3",
    "NSBatchDeleteRequestType": "7",
    "NSBatchInsertRequestType": "5",
    "NSBatchUpdateRequestType": "6",
    "NSFetchRequestType": "1",
    "NSSaveRequestType": "2",
    "NSPersistentStoreUbiquitousTransitionTypeAccountAdded": "1",
    "NSPersistentStoreUbiquitousTransitionTypeAccountRemoved": "2",
    "NSPersistentStoreUbiquitousTransitionTypeContentRemoved": "3",
    "NSPersistentStoreUbiquitousTransitionTypeInitialImportCompleted": "4",
    "NSSnapshotEventMergePolicy": "64",
    "NSSnapshotEventRefresh": "32",
    "NSSnapshotEventRollback": "16",
    "NSSnapshotEventUndoDeletion": "4",
    "NSSnapshotEventUndoInsertion": "2",
    "NSSnapshotEventUndoUpdate": "8",

    # MIT-licensed macios src/AudioUnit/AUEnums.cs, AUAudioUnitBusType.
    # https://github.com/dotnet/macios/blob/36c7da52d3f0a7d66adca044040db5eb6231f5bd/src/AudioUnit/AUEnums.cs
    "AUAudioUnitBusTypeInput": "1",
    "AUAudioUnitBusTypeOutput": "2",

    # AppKit event values corroborated by the GNUstep compatibility headers.
    # https://github.com/gnustep/libs-gui/blob/af9ee9812aaef80a00645b3dcea29ab4d0eef8d8/Headers/AppKit/NSEvent.h
    # https://github.com/gnustep/libs-gui/blob/af9ee9812aaef80a00645b3dcea29ab4d0eef8d8/Headers/AppKit/NSRunningApplication.h
    "NSEventTypeApplicationDefined": "15",
    "NSEventSubtypeApplicationActivated": "1",
    "NSApplicationActivationPolicyRegular": "0",
    "NSApplicationActivationPolicyAccessory": "1",
    "NSApplicationActivationPolicyProhibited": "2",

    # Apple's CGImage Reference publishes the CGBitmapInfo bit layout.
    # https://leopard-adc.pepas.com/documentation/GraphicsImaging/Reference/CGImage/Reference/reference.html
    # The maintained .NET bindings corroborate the component and pixel format masks.
    # https://github.com/dotnet/macios/blob/36c7da52d3f0a7d66adca044040db5eb6231f5bd/src/CoreGraphics/CGImage.cs
    "kCGBitmapAlphaInfoMask": "0x1f",
    "kCGBitmapFloatComponents": "0x0100",
    "kCGBitmapFloatInfoMask": "0x0f00",
    "kCGBitmapComponentInfoMask": "0x0f00",
    "kCGBitmapByteOrderMask": "0x7000",
    "kCGBitmapByteOrderInfoMask": "0x7000",
    "kCGBitmapPixelFormatInfoMask": "0xf0000",
    "kCGBitmapByteOrderDefault": "0",
    "kCGBitmapByteOrder16Little": "0x1000",
    "kCGBitmapByteOrder32Little": "0x2000",
    "kCGBitmapByteOrder16Big": "0x3000",
    "kCGBitmapByteOrder32Big": "0x4000",

    # Quartz Display Services Reference lists the ABI order. The current
    # CGWindowLevelKey documentation adds the assistive technology level.
    # https://leopard-adc.pepas.com/documentation/GraphicsImaging/Reference/Quartz_Services_Ref/Reference/reference.html
    # https://developer.apple.com/documentation/coregraphics/cgwindowlevelkey
    "kCGBaseWindowLevelKey": "0",
    "kCGMinimumWindowLevelKey": "1",
    "kCGDesktopWindowLevelKey": "2",
    "kCGBackstopMenuLevelKey": "3",
    "kCGNormalWindowLevelKey": "4",
    "kCGFloatingWindowLevelKey": "5",
    "kCGTornOffMenuWindowLevelKey": "6",
    "kCGDockWindowLevelKey": "7",
    "kCGMainMenuWindowLevelKey": "8",
    "kCGStatusWindowLevelKey": "9",
    "kCGModalPanelWindowLevelKey": "10",
    "kCGPopUpMenuWindowLevelKey": "11",
    "kCGDraggingWindowLevelKey": "12",
    "kCGScreenSaverWindowLevelKey": "13",
    "kCGMaximumWindowLevelKey": "14",
    "kCGOverlayWindowLevelKey": "15",
    "kCGHelpWindowLevelKey": "16",
    "kCGUtilityWindowLevelKey": "17",
    "kCGDesktopIconWindowLevelKey": "18",
    "kCGCursorWindowLevelKey": "19",
    "kCGAssistiveTechHighWindowLevelKey": "20",
    "kCGNumberOfWindowLevelKeys": "21",

    # ── Foundation: NSComparisonResult ────────────────────────────────
    "NSOrderedAscending": "-1",
    "NSOrderedSame": "0",
    "NSOrderedDescending": "1",

    # ── Foundation: NSStringEncoding ──────────────────────────────────
    "NSASCIIStringEncoding": "1",
    "NSNEXTSTEPStringEncoding": "2",
    "NSJapaneseEUCStringEncoding": "3",
    "NSUTF8StringEncoding": "4",
    "NSISOLatin1StringEncoding": "5",
    "NSSymbolStringEncoding": "6",
    "NSNonLossyASCIIStringEncoding": "7",
    "NSShiftJISStringEncoding": "8",
    "NSISOLatin2StringEncoding": "9",
    "NSUnicodeStringEncoding": "10",
    "NSWindowsCP1251StringEncoding": "11",
    "NSWindowsCP1252StringEncoding": "12",
    "NSWindowsCP1253StringEncoding": "13",
    "NSWindowsCP1254StringEncoding": "14",
    "NSWindowsCP1250StringEncoding": "15",
    "NSISO2022JPStringEncoding": "21",
    "NSMacOSRomanStringEncoding": "30",
    "NSUTF16StringEncoding": "10",
    "NSUTF16BigEndianStringEncoding": "0x90000100",
    "NSUTF16LittleEndianStringEncoding": "0x94000100",
    "NSUTF32StringEncoding": "0x8c000100",
    "NSUTF32BigEndianStringEncoding": "0x98000100",
    "NSUTF32LittleEndianStringEncoding": "0x9c000100",

    # Foundation directory and domain values come from Swift Foundation's
    # FileManager.SearchPathDirectory and SearchPathDomainMask.
    # https://github.com/swiftlang/swift-foundation/blob/511394753aa873fd390674301594b4bb8460a74b/Sources/FoundationEssentials/FileManager/SwiftFileManager.swift#L170-L219
    "NSApplicationDirectory": "1",
    "NSDemoApplicationDirectory": "2",
    "NSDeveloperApplicationDirectory": "3",
    "NSAdminApplicationDirectory": "4",
    "NSLibraryDirectory": "5",
    "NSDeveloperDirectory": "6",
    "NSUserDirectory": "7",
    "NSDocumentationDirectory": "8",
    "NSDocumentDirectory": "9",
    "NSCoreServiceDirectory": "10",
    "NSAutosavedInformationDirectory": "11",
    "NSDesktopDirectory": "12",
    "NSCachesDirectory": "13",
    "NSApplicationSupportDirectory": "14",
    "NSDownloadsDirectory": "15",
    "NSInputMethodsDirectory": "16",
    "NSMoviesDirectory": "17",
    "NSMusicDirectory": "18",
    "NSPicturesDirectory": "19",
    "NSPrinterDescriptionDirectory": "20",
    "NSSharedPublicDirectory": "21",
    "NSPreferencePanesDirectory": "22",
    "NSApplicationScriptsDirectory": "23",
    "NSItemReplacementDirectory": "99",
    "NSAllApplicationsDirectory": "100",
    "NSAllLibrariesDirectory": "101",
    "NSTrashDirectory": "102",
    "NSUserDomainMask": "1",
    "NSLocalDomainMask": "2",
    "NSNetworkDomainMask": "4",
    "NSSystemDomainMask": "8",
    "NSAllDomainsMask": "0xFFFF",

    # ── Foundation: NSStringCompareOptions ────────────────────────────
    "NSCaseInsensitiveSearch": "1",
    "NSLiteralSearch": "2",
    "NSBackwardsSearch": "4",
    "NSAnchoredSearch": "8",
    "NSNumericSearch": "64",
    "NSDiacriticInsensitiveSearch": "128",
    "NSWidthInsensitiveSearch": "256",
    "NSForcedOrderingSearch": "512",
    "NSRegularExpressionSearch": "1024",

    # ── Foundation: NSURLBookmarkCreationOptions ──────────────────────
    # (bitmask – covered by OPTIONS_ENUMS fallback)

    # ── Foundation: NSCalendarUnit ────────────────────────────────────
    "NSCalendarUnitEra": "2",
    "NSCalendarUnitYear": "4",
    "NSCalendarUnitMonth": "8",
    "NSCalendarUnitDay": "16",
    "NSCalendarUnitHour": "32",
    "NSCalendarUnitMinute": "64",
    "NSCalendarUnitSecond": "128",
    "NSCalendarUnitWeekday": "512",
    "NSCalendarUnitWeekdayOrdinal": "1024",
    "NSCalendarUnitQuarter": "2048",
    "NSCalendarUnitWeekOfMonth": "4096",
    "NSCalendarUnitWeekOfYear": "8192",
    "NSCalendarUnitYearForWeekOfYear": "16384",
    "NSCalendarUnitNanosecond": "32768",
    "NSCalendarUnitCalendar": "(1 << 20)",
    "NSCalendarUnitTimeZone": "(1 << 21)",

    # ── Foundation: NSOperationQueuePriority ──────────────────────────
    "NSOperationQueuePriorityVeryLow": "-8",
    "NSOperationQueuePriorityLow": "-4",
    "NSOperationQueuePriorityNormal": "0",
    "NSOperationQueuePriorityHigh": "4",
    "NSOperationQueuePriorityVeryHigh": "8",

    # ── Foundation: NSQualityOfService ────────────────────────────────
    "NSQualityOfServiceUserInteractive": "0x21",
    "NSQualityOfServiceUserInitiated": "0x19",
    "NSQualityOfServiceUtility": "0x11",
    "NSQualityOfServiceBackground": "0x09",
    "NSQualityOfServiceDefault": "-1",

    # ── Foundation: NSURLRequestCachePolicy ───────────────────────────
    "NSURLRequestUseProtocolCachePolicy": "0",
    "NSURLRequestReloadIgnoringLocalCacheData": "1",
    "NSURLRequestReloadIgnoringLocalAndRemoteCacheData": "4",
    "NSURLRequestReturnCacheDataElseLoad": "2",
    "NSURLRequestReturnCacheDataDontLoad": "3",
    "NSURLRequestReloadRevalidatingCacheData": "5",

    # ── Foundation: NSJSONReadingOptions ──────────────────────────────
    "NSJSONReadingMutableContainers": "1",
    "NSJSONReadingMutableLeaves": "2",
    "NSJSONReadingFragmentsAllowed": "4",
    "NSJSONReadingJSON5Allowed": "8",
    "NSJSONReadingTopLevelDictionaryAssumed": "16",

    # ── Foundation: NSJSONWritingOptions ──────────────────────────────
    "NSJSONWritingPrettyPrinted": "1",
    "NSJSONWritingSortedKeys": "2",
    "NSJSONWritingFragmentsAllowed": "4",
    "NSJSONWritingWithoutEscapingSlashes": "8",

    # ── Foundation: NSDataReadingOptions ──────────────────────────────
    "NSDataReadingMappedIfSafe": "1",
    "NSDataReadingUncached": "2",
    "NSDataReadingMappedAlways": "8",

    # ── Foundation: NSPropertyListMutabilityOptions ───────────────────
    "NSPropertyListImmutable": "0",
    "NSPropertyListMutableContainers": "1",
    "NSPropertyListMutableContainersAndLeaves": "2",

    # ── Foundation: NSPropertyListFormat ──────────────────────────────
    "NSPropertyListOpenStepFormat": "1",
    "NSPropertyListXMLFormat_v1_0": "100",
    "NSPropertyListBinaryFormat_v1_0": "200",

    # ── CoreGraphics: CGBlendMode ────────────────────────────────────
    "kCGBlendModeNormal": "0",
    "kCGBlendModeMultiply": "1",
    "kCGBlendModeScreen": "2",
    "kCGBlendModeOverlay": "3",
    "kCGBlendModeDarken": "4",
    "kCGBlendModeLighten": "5",
    "kCGBlendModeColorDodge": "6",
    "kCGBlendModeColorBurn": "7",
    "kCGBlendModeSoftLight": "8",
    "kCGBlendModeHardLight": "9",
    "kCGBlendModeDifference": "10",
    "kCGBlendModeExclusion": "11",
    "kCGBlendModeHue": "12",
    "kCGBlendModeSaturation": "13",
    "kCGBlendModeColor": "14",
    "kCGBlendModeLuminosity": "15",
    "kCGBlendModeClear": "16",
    "kCGBlendModeCopy": "17",
    "kCGBlendModeSourceIn": "18",
    "kCGBlendModeSourceOut": "19",
    "kCGBlendModeSourceAtop": "20",
    "kCGBlendModeDestinationOver": "21",
    "kCGBlendModeDestinationIn": "22",
    "kCGBlendModeDestinationOut": "23",
    "kCGBlendModeDestinationAtop": "24",
    "kCGBlendModeXOR": "25",
    "kCGBlendModePlusDarker": "26",
    "kCGBlendModePlusLighter": "27",

    # ── CoreGraphics: CGLineJoin ─────────────────────────────────────
    "kCGLineJoinMiter": "0",
    "kCGLineJoinRound": "1",
    "kCGLineJoinBevel": "2",

    # ── CoreGraphics: CGLineCap ──────────────────────────────────────
    "kCGLineCapButt": "0",
    "kCGLineCapRound": "1",
    "kCGLineCapSquare": "2",

    # ── CoreGraphics: CGPathFillRule ─────────────────────────────────
    "kCGPathFillRuleWinding": "0",
    "kCGPathFillRuleEvenOdd": "1",

    # ── CoreGraphics: CGImageAlphaInfo ───────────────────────────────
    "kCGImageAlphaNone": "0",
    "kCGImageAlphaPremultipliedLast": "1",
    "kCGImageAlphaPremultipliedFirst": "2",
    "kCGImageAlphaLast": "3",
    "kCGImageAlphaFirst": "4",
    "kCGImageAlphaNoneSkipLast": "5",
    "kCGImageAlphaNoneSkipFirst": "6",
    "kCGImageAlphaOnly": "7",

    # ── CoreGraphics: CGColorRenderingIntent ─────────────────────────
    "kCGRenderingIntentDefault": "0",
    "kCGRenderingIntentAbsoluteColorimetric": "1",
    "kCGRenderingIntentRelativeColorimetric": "2",
    "kCGRenderingIntentPerceptual": "3",
    "kCGRenderingIntentSaturation": "4",

    # ── CoreGraphics: CGInterpolationQuality ─────────────────────────
    "kCGInterpolationDefault": "0",
    "kCGInterpolationNone": "1",
    "kCGInterpolationLow": "2",
    "kCGInterpolationMedium": "4",
    "kCGInterpolationHigh": "3",

    # ── CoreGraphics: CGColorSpaceModel ──────────────────────────────
    "kCGColorSpaceModelUnknown": "-1",
    "kCGColorSpaceModelMonochrome": "0",
    "kCGColorSpaceModelRGB": "1",
    "kCGColorSpaceModelCMYK": "2",
    "kCGColorSpaceModelLab": "3",
    "kCGColorSpaceModelDeviceN": "4",
    "kCGColorSpaceModelIndexed": "5",
    "kCGColorSpaceModelPattern": "6",
    "kCGColorSpaceModelXYZ": "7",

    # ── UIKit: UIViewAutoresizing ────────────────────────────────────
    "UIViewAutoresizingNone": "0",
    "UIViewAutoresizingFlexibleLeftMargin": "1",
    "UIViewAutoresizingFlexibleWidth": "2",
    "UIViewAutoresizingFlexibleRightMargin": "4",
    "UIViewAutoresizingFlexibleTopMargin": "8",
    "UIViewAutoresizingFlexibleHeight": "16",
    "UIViewAutoresizingFlexibleBottomMargin": "32",

    # ── UIKit: UIViewContentMode ─────────────────────────────────────
    "UIViewContentModeScaleToFill": "0",
    "UIViewContentModeScaleAspectFit": "1",
    "UIViewContentModeScaleAspectFill": "2",
    "UIViewContentModeRedraw": "3",
    "UIViewContentModeCenter": "4",
    "UIViewContentModeTop": "5",
    "UIViewContentModeBottom": "6",
    "UIViewContentModeLeft": "7",
    "UIViewContentModeRight": "8",
    "UIViewContentModeTopLeft": "9",
    "UIViewContentModeTopRight": "10",
    "UIViewContentModeBottomLeft": "11",
    "UIViewContentModeBottomRight": "12",

    # ── UIKit: UIControlState ────────────────────────────────────────
    "UIControlStateNormal": "0",
    "UIControlStateHighlighted": "1",
    "UIControlStateDisabled": "2",
    "UIControlStateSelected": "4",
    "UIControlStateFocused": "8",

    # ── UIKit: UIControlEvents ───────────────────────────────────────
    "UIControlEventTouchDown": "1",
    "UIControlEventTouchDownRepeat": "2",
    "UIControlEventTouchDragInside": "4",
    "UIControlEventTouchDragOutside": "8",
    "UIControlEventTouchDragEnter": "16",
    "UIControlEventTouchDragExit": "32",
    "UIControlEventTouchUpInside": "64",
    "UIControlEventTouchUpOutside": "128",
    "UIControlEventTouchCancel": "256",
    "UIControlEventValueChanged": "4096",
    "UIControlEventPrimaryActionTriggered": "8192",
    "UIControlEventEditingDidBegin": "65536",
    "UIControlEventEditingChanged": "131072",
    "UIControlEventEditingDidEnd": "262144",
    "UIControlEventEditingDidEndOnExit": "524288",
    "UIControlEventAllTouchEvents": "0x00000FFF",
    "UIControlEventAllEditingEvents": "0x000F0000",
    "UIControlEventAllEvents": "0xFFFFFFFF",

    # ── UIKit: UITextAutocapitalizationType ───────────────────────────
    "UITextAutocapitalizationTypeNone": "0",
    "UITextAutocapitalizationTypeWords": "1",
    "UITextAutocapitalizationTypeSentences": "2",
    "UITextAutocapitalizationTypeAllCharacters": "3",

    # ── UIKit: UITableViewStyle ──────────────────────────────────────
    "UITableViewStylePlain": "0",
    "UITableViewStyleGrouped": "1",
    "UITableViewStyleInsetGrouped": "2",

    # ── UIKit: UITableViewCellStyle ──────────────────────────────────
    "UITableViewCellStyleDefault": "0",
    "UITableViewCellStyleValue1": "1",
    "UITableViewCellStyleValue2": "2",
    "UITableViewCellStyleSubtitle": "3",

    # ── UIKit: UITableViewCellAccessoryType ──────────────────────────
    "UITableViewCellAccessoryNone": "0",
    "UITableViewCellAccessoryDisclosureIndicator": "1",
    "UITableViewCellAccessoryDetailDisclosureButton": "2",
    "UITableViewCellAccessoryCheckmark": "3",
    "UITableViewCellAccessoryDetailButton": "4",

    # ── UIKit: UITableViewCellSelectionStyle ─────────────────────────
    "UITableViewCellSelectionStyleNone": "0",
    "UITableViewCellSelectionStyleBlue": "1",
    "UITableViewCellSelectionStyleGray": "2",
    "UITableViewCellSelectionStyleDefault": "3",

    # ── UIKit: UIStatusBarStyle ──────────────────────────────────────
    "UIStatusBarStyleDefault": "0",
    "UIStatusBarStyleLightContent": "1",
    "UIStatusBarStyleDarkContent": "3",

    # ── UIKit: UIInterfaceOrientation ────────────────────────────────
    "UIInterfaceOrientationUnknown": "0",
    "UIInterfaceOrientationPortrait": "1",
    "UIInterfaceOrientationPortraitUpsideDown": "2",
    "UIInterfaceOrientationLandscapeLeft": "4",
    "UIInterfaceOrientationLandscapeRight": "3",

    # ── UIKit: UIUserInterfaceStyle ──────────────────────────────────
    "UIUserInterfaceStyleUnspecified": "0",
    "UIUserInterfaceStyleLight": "1",
    "UIUserInterfaceStyleDark": "2",

    # ── UIKit: UIModalPresentationStyle ──────────────────────────────
    "UIModalPresentationStyleFullScreen": "0",
    "UIModalPresentationStylePageSheet": "1",
    "UIModalPresentationStyleFormSheet": "2",
    "UIModalPresentationStyleCurrentContext": "3",
    "UIModalPresentationStyleCustom": "4",
    "UIModalPresentationStyleOverFullScreen": "5",
    "UIModalPresentationStyleOverCurrentContext": "6",
    "UIModalPresentationStylePopover": "7",
    "UIModalPresentationStyleAutomatic": "-2",

    # ── UIKit: UIModalTransitionStyle ────────────────────────────────
    "UIModalTransitionStyleCoverVertical": "0",
    "UIModalTransitionStyleFlipHorizontal": "1",
    "UIModalTransitionStyleCrossDissolve": "2",
    "UIModalTransitionStylePartialCurl": "3",

    # ── UIKit: UITextFieldViewMode ───────────────────────────────────
    "UITextFieldViewModeNever": "0",
    "UITextFieldViewModeWhileEditing": "1",
    "UITextFieldViewModeUnlessEditing": "2",
    "UITextFieldViewModeAlways": "3",

    # ── UIKit: UILayoutConstraintAxis ────────────────────────────────
    "UILayoutConstraintAxisHorizontal": "0",
    "UILayoutConstraintAxisVertical": "1",

    # ── UIKit: NSLayoutRelation ──────────────────────────────────────
    "NSLayoutRelationLessThanOrEqual": "-1",
    "NSLayoutRelationEqual": "0",
    "NSLayoutRelationGreaterThanOrEqual": "1",

    # ── UIKit: NSLayoutAttribute ─────────────────────────────────────
    "NSLayoutAttributeLeft": "1",
    "NSLayoutAttributeRight": "2",
    "NSLayoutAttributeTop": "3",
    "NSLayoutAttributeBottom": "4",
    "NSLayoutAttributeLeading": "5",
    "NSLayoutAttributeTrailing": "6",
    "NSLayoutAttributeWidth": "7",
    "NSLayoutAttributeHeight": "8",
    "NSLayoutAttributeCenterX": "9",
    "NSLayoutAttributeCenterY": "10",
    "NSLayoutAttributeLastBaseline": "11",
    "NSLayoutAttributeFirstBaseline": "12",
    "NSLayoutAttributeNotAnAttribute": "0",

    # ── UIKit: UIStackViewAlignment ──────────────────────────────────
    "UIStackViewAlignmentFill": "0",
    "UIStackViewAlignmentLeading": "1",
    "UIStackViewAlignmentTop": "1",
    "UIStackViewAlignmentFirstBaseline": "2",
    "UIStackViewAlignmentCenter": "3",
    "UIStackViewAlignmentTrailing": "4",
    "UIStackViewAlignmentBottom": "4",
    "UIStackViewAlignmentLastBaseline": "5",

    # ── UIKit: UIStackViewDistribution ───────────────────────────────
    "UIStackViewDistributionFill": "0",
    "UIStackViewDistributionFillEqually": "1",
    "UIStackViewDistributionFillProportionally": "2",
    "UIStackViewDistributionEqualSpacing": "3",
    "UIStackViewDistributionEqualCentering": "4",

    # ── CoreMedia: CMTimeFlags ───────────────────────────────────────
    "kCMTimeFlags_Valid": "1",
    "kCMTimeFlags_HasBeenRounded": "2",
    "kCMTimeFlags_PositiveInfinity": "4",
    "kCMTimeFlags_NegativeInfinity": "8",
    "kCMTimeFlags_Indefinite": "16",
    "kCMTimeFlags_ImpliedValueFlagsMask": "28",

    # ── CoreAnimation: CAEdgeAntialiasingMask ────────────────────────
    "kCALayerLeftEdge": "1",
    "kCALayerRightEdge": "2",
    "kCALayerBottomEdge": "4",
    "kCALayerTopEdge": "8",
    # https://github.com/dotnet/macios/blob/c44b15e690f573f900aebc33686cd2f3ecf76a8d/src/CoreAnimation/CAEnums.cs
    "kCALayerNotSizable": "0",
    "kCALayerMinXMargin": "1",
    "kCALayerWidthSizable": "2",
    "kCALayerMaxXMargin": "4",
    "kCALayerMinYMargin": "8",
    "kCALayerHeightSizable": "16",
    "kCALayerMaxYMargin": "32",
    "kCALayerMinXMinYCorner": "1",
    "kCALayerMaxXMinYCorner": "2",
    "kCALayerMinXMaxYCorner": "4",
    "kCALayerMaxXMaxYCorner": "8",
    "kCAConstraintMinX": "0",
    "kCAConstraintMidX": "1",
    "kCAConstraintMaxX": "2",
    "kCAConstraintWidth": "3",
    "kCAConstraintMinY": "4",
    "kCAConstraintMidY": "5",
    "kCAConstraintMaxY": "6",
    "kCAConstraintHeight": "7",
}

# Enum names that use NS_OPTIONS (bitmask) semantics.
# For unlisted cases, the generator falls back to power-of-two assignment.
OPTIONS_ENUMS: set[str] = {
    "NSStringCompareOptions",
    "NSCalendarUnit",
    "NSDataReadingOptions",
    "NSJSONReadingOptions",
    "NSJSONWritingOptions",
    "UIViewAutoresizing",
    "UIControlState",
    "UIControlEvents",
    "NSKeyValueObservingOptions",
    "NSDirectionalRectEdge",
    "NSRectEdge",
    "UISwipeGestureRecognizerDirection",
    "UIInterfaceOrientationMask",
    "CMTimeFlags",
    "CAEdgeAntialiasingMask",
    "UIDataDetectorTypes",
    "UIAccessibilityTraits",
    "NSLayoutFormatOptions",
    "CGEventFlags",
    "CGImageByteOrderInfo",
}

# DocC exposes the declarations of these internal-linkage constants
# without their initializers.
CORE_GRAPHICS_CONSTANT_INITIALIZERS = {
    # The CGImage Reference defines the host variants as native byte orders.
    # The macOS arm64 and x86_64 targets are both little-endian.
    "kCGBitmapByteOrder16Host": "kCGBitmapByteOrder16Little",
    "kCGBitmapByteOrder32Host": "kCGBitmapByteOrder32Little",
    # https://leopard-adc.pepas.com/documentation/GraphicsImaging/Reference/CGFont/CGFont.pdf
    "kCGFontIndexInvalid": "UINT16_MAX",
    "kCGFontIndexMax": "UINT16_MAX - 1",
    "kCGGlyphMax": "UINT16_MAX - 1",
}


# macOS introductions of cases added after their enum type, from the
# Objective-C variants of the respective pinned DocC pages.
ENUM_CASE_MACOS_INTRODUCTIONS = {
    "kCMProjectionType_ParametricImmersive": "26.0",  # CoreMedia CMProjectionType/parametricImmersive
    **AUDIO_ENUM_CASE_MACOS_INTRODUCTIONS,
    "NSBezelStyleAutomatic": "14.0",  # AppKit NSButton/BezelStyle/automatic
    "NSBezelStyleGlass": "26.0",  # AppKit NSButton/BezelStyle/glass
    "NSCompositeAttributeType": "14.0",  # CoreData NSAttributeType/compositeAttributeType
    "NSControlSizeExtraLarge": "26.0",  # AppKit NSControl/ControlSize/extraLarge
}


def get_case_value(case_name: str) -> str | None:
    """Look up the numeric value for a known enum case."""
    return (
        CORE_GRAPHICS_ENUM_VALUES.get(case_name)
        or CORE_VIDEO_ENUM_VALUES.get(case_name)
        or CORE_MEDIA_ENUM_VALUES.get(case_name)
        or CORE_FOUNDATION_ENUM_VALUES.get(case_name)
        or KNOWN_ENUM_VALUES.get(case_name)
        or FOUNDATION_APPKIT_ENUM_VALUES.get(case_name)
        or AUDIO_ENUM_VALUES.get(case_name)
        or NATIVE_FRAMEWORK_ENUM_VALUES.get(case_name)
        or _TEST_BACKED_CASES.get(case_name)
    )


def is_options_enum(enum_name: str) -> bool:
    """Check whether an enum uses NS_OPTIONS bitmask semantics."""
    return enum_name in OPTIONS_ENUMS


def guard_shared_enum(name: str, declaration: str) -> str:
    if name == "CGRectEdge":
        return (
            "#ifndef _APPLE_SDK_GEN_CGRECT_EDGE_DEFINED\n"
            "#define _APPLE_SDK_GEN_CGRECT_EDGE_DEFINED\n"
            f"{declaration}\n#endif"
        )
    return declaration
