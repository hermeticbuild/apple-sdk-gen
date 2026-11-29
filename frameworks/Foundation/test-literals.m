#import <Foundation/Foundation.h>

#if !__has_feature(objc_constant_literals)
#error This probe requires Clang's constant Objective-C literal support.
#endif

static NSArray *const emptyArray = @[];
static NSDictionary *const emptyDictionary = @{};
static NSArray<NSNumber *> *const numbers = @[@YES, @NO, @42, @0.25f, @0.1];

// Preserve the string literal key so Clang can emit a constant dictionary.
@interface NSString (LiteralKey) <NSCopying>
@end

static NSDictionary *const dictionary = @{@"key": @"value"};

int main(void) {
    @autoreleasepool {
        return emptyArray.count != 0 || emptyDictionary.count != 0 ||
               dictionary.count != 1 || numbers.count != 5 ||
               !numbers[0].boolValue || numbers[1].boolValue ||
               numbers[2].intValue != 42 || numbers[3].floatValue != 0.25f ||
               numbers[4].doubleValue != 0.1;
    }
}
