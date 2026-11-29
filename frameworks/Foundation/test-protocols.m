#import <Foundation/NSFileManager.h>
#import <Foundation/NSKeyedArchiver.h>
#import <Foundation/NSPort.h>
#import <Foundation/NSPredicateValidating.h>
#import <Foundation/NSStream.h>
#import <Foundation/NSURLSession.h>
#import <Foundation/NSXMLParser.h>

@interface OptionalFoundationDelegate : NSObject <NSFileManagerDelegate, NSKeyedUnarchiverDelegate,
    NSMachPortDelegate, NSStreamDelegate, NSURLSessionDataDelegate, NSURLSessionStreamDelegate,
    NSXMLParserDelegate>
@end
@implementation OptionalFoundationDelegate
@end

BOOL shouldCopy(id<NSFileManagerDelegate> delegate, NSFileManager *manager, NSError *error,
                NSURL *source, NSURL *destination) {
    return [delegate fileManager:manager shouldProceedAfterError:error
                copyingItemAtURL:source toURL:destination];
}

id _Nullable decodedObject(id<NSKeyedUnarchiverDelegate> delegate, NSKeyedUnarchiver *unarchiver) {
    return [delegate unarchiver:unarchiver didDecodeObject:nil];
}

void handleEvents(id<NSMachPortDelegate> port, NSPortMessage *message, id<NSStreamDelegate> streamDelegate,
                  NSStream *stream, NSStreamEvent event) {
    [port handlePortMessage:message];
    [streamDelegate stream:stream handleEvent:event];
}

void receiveSessionEvents(id<NSURLSessionDataDelegate> delegate, NSURLSession *session,
                          NSURLSessionDataTask *task, NSCachedURLResponse *response) {
    [delegate URLSession:session didBecomeInvalidWithError:nil];
    [delegate URLSession:session task:task needNewBodyStreamFromOffset:0
        completionHandler:^(NSInputStream * _Nullable stream) { (void)stream; }];
    [delegate URLSession:session dataTask:task willCacheResponse:response
        completionHandler:^(NSCachedURLResponse * _Nullable cached) { (void)cached; }];
}

void receiveStreams(id<NSURLSessionStreamDelegate> delegate, NSURLSession *session,
                    NSURLSessionStreamTask *task, NSInputStream *input, NSOutputStream *output) {
    [delegate URLSession:session streamTask:task didBecomeInputStream:input outputStream:output];
}

NSData * _Nullable resolveEntity(id<NSXMLParserDelegate> delegate, NSXMLParser *parser, NSString *name) {
    return [delegate parser:parser resolveExternalEntityName:name systemID:nil];
}

API_AVAILABLE(macos(26.4))
BOOL validatePredicate(id<NSPredicateValidating> delegate, NSPredicate *predicate,
                       NSError * _Nullable __autoreleasing * _Nullable error) {
    return [delegate visitPredicate:predicate error:error] && [delegate visitPredicate:predicate error:NULL];
}
