#import <Foundation/NSPathUtilities.h>
#import <Foundation/NSCache.h>
#import <Foundation/NSRange.h>
#import <Foundation/NSString.h>
#import <Foundation/NSOperation.h>
#import <Foundation/NSPersonNameComponents.h>
#import <Foundation/NSSortDescriptor.h>
#import <Foundation/Foundation.h>

_Static_assert(sizeof(NSRange) == 2 * sizeof(unsigned long), "NSRange ABI");
_Static_assert(__builtin_offsetof(NSRange, length) == sizeof(unsigned long), "NSRange length offset");
_Static_assert(NSDesktopDirectory == 12 && NSDownloadsDirectory == 15 && NSUserDomainMask == 1,
               "NSPathUtilities ABI");
_Static_assert(NSKeyValueSetSetMutation == 4, "key-value set mutation ABI");
_Static_assert(NSUserDirectory == 7 && NSJSONReadingFragmentsAllowed == 4,
               "search and JSON enum ABI");

static const NSKeyValueObservingOptions observationOptions =
    NSKeyValueObservingOptionNew | NSKeyValueObservingOptionOld;

int main(void) {
    @autoreleasepool {
        NSString *prefix = [NSString stringWithUTF8String:"sdk"];
        NSString *text = [prefix stringByAppendingString:@" probe"];
        NSDictionary<NSString *, NSString *> *lookup = @{prefix: text};
        NSRange range = [text rangeOfString:@"probe"];
        NSArray<NSString *> *items = [NSArray arrayWithObject:text];
        NSArray<NSString *> *desktop = NSSearchPathForDirectoriesInDomains(NSDesktopDirectory, NSUserDomainMask, NO);
        NSURLResourceKey nameKey = NSURLNameKey;
        NSAttributedStringKey attributeKey = NSInlinePresentationIntentAttributeName;
        NSCalendarIdentifier calendar = NSCalendarIdentifierGregorian;
        NSExceptionName exceptionName = NSGenericException;

        if (range.location != 4 || range.length != 5 || NSMaxRange(NSMakeRange(4, 5)) != 9 ||
            items.count != 1 || ![items.firstObject isEqualToString:@"sdk probe"] ||
            ![lookup[@"sdk"] isEqualToString:text] ||
            ![desktop.firstObject isEqualToString:@"~/Desktop"] || nameKey.length == 0 ||
            attributeKey.length == 0 || calendar.length == 0 || exceptionName.length == 0 ||
            observationOptions != 3)
            return 1;

        const unsigned char byte = 42;
        NSData *data = [NSData dataWithBytes:&byte length:1];
        NSError *error = [NSError errorWithDomain:@"sdk.probe" code:7 userInfo:nil];
        NSURL *url = [NSURL URLWithString:@"file:///tmp/sdk-probe"];
        NSOperation *operation = [[NSOperation alloc] init];
        operation.qualityOfService = NSQualityOfServiceUtility;
        operation.queuePriority = NSOperationQueuePriorityHigh;
        NSSortDescriptor *sort = [NSSortDescriptor sortDescriptorWithKey:@"name" ascending:YES];
        NSPersonNameComponents *person = [[NSPersonNameComponents alloc] init];
        person.givenName = @"Test";
        NSCache<NSString *, NSNumber *> *cache = [[NSCache alloc] init];
        [cache setObject:[NSNumber numberWithInt:42] forKey:@"answer"];
        NSNumber *answer = [cache objectForKey:@"answer"];
        return data.length != 1 || ((const unsigned char *)data.bytes)[0] != byte ||
               error.code != 7 || ![error.domain isEqualToString:@"sdk.probe"] ||
               !url.isFileURL || ![url.path isEqualToString:@"/tmp/sdk-probe"] ||
               operation.qualityOfService != NSQualityOfServiceUtility ||
               operation.queuePriority != NSOperationQueuePriorityHigh || !sort.ascending ||
               ![person.givenName isEqualToString:@"Test"] ||
               answer.integerValue != 42 ||
               [NSNumber numberWithInt:7].integerValue != 7 ||
               [NSDate dateWithTimeIntervalSince1970:42.5].timeIntervalSince1970 != 42.5;
    }
}
