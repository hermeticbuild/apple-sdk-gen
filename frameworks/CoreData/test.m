#import <CoreData/CoreData.h>
#import <CoreData/NSAttributeDescription.h>
#import <CoreData/NSManagedObjectContext.h>

int main(void) {
    @autoreleasepool {
        NSAttributeDescription *attribute = [NSAttributeDescription new];
        attribute.name = @"count";
        attribute.attributeType = NSInteger64AttributeType;
        NSManagedObjectContext *context = [[NSManagedObjectContext alloc]
            initWithConcurrencyType:NSMainQueueConcurrencyType];
        NSFetchRequestResultType results = NSDictionaryResultType | NSCountResultType;
        return attribute.attributeType != 300 || context.concurrencyType != 2 || results != 6;
    }
}
