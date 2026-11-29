#import <QuartzCore/CALayer.h>

int main(void) {
    @autoreleasepool {
        CFTimeInterval now = CACurrentMediaTime();
        if (now <= 0 || CACurrentMediaTime() < now)
            return 1;

#if __has_include(<QuartzCore/DocCCRecords.h>)
        CATransform3D transform = CATransform3DMakeTranslation(2, 4, 8);
        if (transform.m41 != 2 || transform.m42 != 4 || transform.m43 != 8 ||
            !CATransform3DIsIdentity(CATransform3DIdentity) || CAFrameRateRangeDefault.preferred != 0)
            return 1;
#endif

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
