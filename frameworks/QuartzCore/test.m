#import <QuartzCore/CALayer.h>

int main(void) {
    @autoreleasepool {
        CALayer *layer = [CALayer layer];
        layer.contents = nil;
#if __has_include(<QuartzCore/DocCExterns.h>)
        CALayerContentsGravity gravity = kCAGravityResizeAspect;
        if (gravity.length == 0)
            return 1;
#endif
        return layer == nil || layer.contents != nil;
    }
}
