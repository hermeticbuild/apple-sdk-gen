#import <AppKit/NSLayoutManager.h>
#import <AppKit/NSSharingService.h>

@interface OptionalAppKitDelegate : NSObject <NSCloudSharingServiceDelegate, NSLayoutManagerDelegate>
@end
@implementation OptionalAppKitDelegate
@end

NSCloudKitSharingServiceOptions sharingOptions(id<NSCloudSharingServiceDelegate> delegate,
                                              NSSharingService *service, NSItemProvider *provider) {
    return [delegate optionsForSharingService:service shareProvider:provider];
}

NSUInteger generateGlyphs(id<NSLayoutManagerDelegate> delegate, NSLayoutManager *layout, const CGGlyph *glyphs,
                          const NSGlyphProperty *properties, const NSUInteger *indexes, NSFont *font, NSRange range) {
    return [delegate layoutManager:layout shouldGenerateGlyphs:glyphs properties:properties
                  characterIndexes:indexes font:font forGlyphRange:range];
}

NSControlCharacterAction controlAction(id<NSLayoutManagerDelegate> delegate, NSLayoutManager *layout,
                                       NSControlCharacterAction proposed, NSUInteger index) {
    return [delegate layoutManager:layout shouldUseAction:proposed forControlCharacterAtIndex:index];
}
