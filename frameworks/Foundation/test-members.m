#import <Foundation/Foundation.h>
#import <Foundation/NSFilePresenter.h>
#import <Foundation/NSURLSession.h>

@interface SDKMemberProbe : NSObject <NSFilePresenter, NSURLSessionDownloadDelegate>
@end

@implementation SDKMemberProbe
- (NSURL * _Nullable)presentedItemURL {
    return nil;
}
- (NSOperationQueue *)presentedItemOperationQueue {
    return [NSOperationQueue new];
}
- (void)URLSession:(NSURLSession *)session
        downloadTask:(NSURLSessionDownloadTask *)downloadTask
    didFinishDownloadingToURL:(NSURL *)location {}
@end

void relinquishFile(id<NSFilePresenter> presenter) {
    [presenter relinquishPresentedItemToReader:^(void (^_Nullable reacquire)(void)) {
        if (reacquire) {
            reacquire();
        }
    }];
}

void reportWebSocketClose(id<NSURLSessionWebSocketDelegate> delegate, NSURLSession *session,
                          NSURLSessionWebSocketTask *task) {
    [delegate URLSession:session webSocketTask:task
        didCloseWithCode:NSURLSessionWebSocketCloseCodeNormalClosure reason:nil];
}

int main(void) {
    @autoreleasepool {
        NSString *text = [@"sdk probe" stringByReplacingOccurrencesOfString:@"probe" withString:@"test"];
        NSMutableArray<NSString *> *items = [NSMutableArray arrayWithCapacity:1];
        [items insertObject:text atIndex:0];
        return [items indexOfObject:@"sdk test" inRange:NSMakeRange(0, items.count)] != 0;
    }
}
