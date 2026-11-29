#import <Foundation/Foundation.h>

int main(void) {
    @autoreleasepool {
        NSString *text = [@"sdk probe" stringByReplacingOccurrencesOfString:@"probe" withString:@"test"];
        NSMutableArray<NSString *> *items = [NSMutableArray arrayWithCapacity:1];
        [items insertObject:text atIndex:0];
        return [items indexOfObject:@"sdk test" inRange:NSMakeRange(0, items.count)] != 0;
    }
}
