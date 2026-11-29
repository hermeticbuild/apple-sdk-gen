#import <AppKit/NSShadow.h>
#import <AppKit/NSImage.h>

_Static_assert(NSImageCacheDefault == 0 && NSImageCacheNever == 3, "AppKit cache values");
#if TARGET_ABI_USES_IOS_VALUES
_Static_assert(NSImageResizingModeTile == 0 && NSImageResizingModeStretch == 1, "resizing values");
#else
_Static_assert(NSImageResizingModeStretch == 0 && NSImageResizingModeTile == 1, "resizing values");
#endif
_Static_assert(NSTIFFCompressionNone == 1 && NSTIFFCompressionLZW == 5, "TIFF values");
_Static_assert(NSVisualEffectMaterialSidebar == 7 && NSWindowStyleMaskClosable == 2,
               "material and window style values");
_Static_assert(sizeof(NSEdgeInsets) == 4 * sizeof(CGFloat), "edge insets ABI");

@interface WindowDelegate : NSObject <NSWindowDelegate>
@end
@implementation WindowDelegate
@end

int main(void) {
    @autoreleasepool {
        NSImage *image = [NSImage imageWithSystemSymbolName:@"checkmark"
                                    accessibilityDescription:@"Checked"];
        if (!image)
            return 1;
        [image setTemplate:YES];
        image.cacheMode = NSImageCacheNever;
        image.capInsets = (NSEdgeInsets){1, 2, 3, 4};
        NSEdgeInsets insets = image.capInsets;
        NSShadow *shadow = [[NSShadow alloc] init];
        shadow.shadowOffset = (NSSize){4, 5};
        NSSize offset = shadow.shadowOffset;
        NSColor *color = [NSColor colorWithSRGBRed:0.25 green:0.5 blue:0.75 alpha:0.5];
        CGFloat red, green, blue, alpha;
        [color getRed:&red green:&green blue:&blue alpha:&alpha];
        WindowDelegate *delegate = [[WindowDelegate alloc] init];
        return !image.isTemplate || image.cacheMode != NSImageCacheNever ||
            insets.top != 1 || insets.left != 2 || insets.bottom != 3 || insets.right != 4 ||
            offset.width != 4 || offset.height != 5 ||
            red != 0.25 || green != 0.5 || blue != 0.75 || alpha != 0.5 ||
            ![delegate conformsToProtocol:@protocol(NSWindowDelegate)];
    }
}
