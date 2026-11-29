#import <CoreData/CoreData.h>
#import <CoreData/NSAttributeDescription.h>
#import <CoreData/NSFetchRequestExpression.h>
#import <CoreData/NSFetchedResultsController.h>
#import <CoreData/NSManagedObjectContext.h>

@interface FetchedResultsDelegate : NSObject <NSFetchedResultsControllerDelegate>
@end
@implementation FetchedResultsDelegate
@end

static inline NSString * _Nullable checkFetchedResultsDelegate(
    id<NSFetchedResultsControllerDelegate> delegate,
    NSFetchedResultsController *controller, NSManagedObjectID *object,
    id<NSFetchedResultsSectionInfo> section, NSString *name,
    NSDiffableDataSourceSnapshot<NSString *, NSManagedObjectID *> *snapshot,
    NSOrderedCollectionDifference<NSManagedObjectID *> *difference) {
    [delegate controllerWillChangeContent:controller];
    [delegate controller:controller didChangeObject:object atIndexPath:nil
                         forChangeType:NSFetchedResultsChangeDelete newIndexPath:nil];
    [delegate controller:controller didChangeSection:section atIndex:0
                         forChangeType:NSFetchedResultsChangeInsert];
    [delegate controllerDidChangeContent:controller];
    [delegate controller:controller didChangeContentWithSnapshot:snapshot];
    [delegate controller:controller didChangeContentWithDifference:difference];
    return [delegate controller:controller sectionIndexTitleForSectionName:name];
}

int main(void) {
    @autoreleasepool {
        NSAttributeDescription *attribute = [NSAttributeDescription new];
        attribute.name = @"count";
        attribute.attributeType = NSInteger64AttributeType;
        NSManagedObjectContext *context = [[NSManagedObjectContext alloc]
            initWithConcurrencyType:NSMainQueueConcurrencyType];
        NSFetchRequestResultType results = NSDictionaryResultType | NSCountResultType;
        NSExpressionType expressionType = NSFetchRequestExpressionType;
        return attribute.attributeType != 300 || context.concurrencyType != 2 ||
               results != 6 || expressionType != (NSExpressionType)50;
    }
}
