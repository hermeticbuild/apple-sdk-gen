#pragma once

/* Objective-C declarations and Swift nullability from the pinned DocC catalog.
 * See Foundation/provenance.md for requirement and type evidence. */

NS_ASSUME_NONNULL_BEGIN

@protocol NSFilePresenter <NSObject>
@required
@property (copy, readonly, nullable) NSURL *presentedItemURL;
@property (retain, readonly) NSOperationQueue *presentedItemOperationQueue;

@optional
@property (copy, readonly, nullable) NSURL *primaryPresentedItemURL API_AVAILABLE(macos(10.8));
@property (strong, readonly) NSSet<NSURLResourceKey> * _Nonnull observedPresentedItemUbiquityAttributes
    API_AVAILABLE(macos(10.13));
- (void)accommodatePresentedItemDeletionWithCompletionHandler:(void (^)(NSError * _Nullable))completionHandler;
- (void)accommodatePresentedItemEvictionWithCompletionHandler:(void (^)(NSError * _Nullable))completionHandler
    API_AVAILABLE(macos(14.4));
- (void)accommodatePresentedSubitemDeletionAtURL:(NSURL *)url
                              completionHandler:(void (^)(NSError * _Nullable))completionHandler;
- (void)presentedItemDidChange;
- (void)presentedItemDidChangeUbiquityAttributes:(NSSet<NSURLResourceKey> *)attributes API_AVAILABLE(macos(10.13));
- (void)presentedItemDidGainVersion:(NSFileVersion *)version;
- (void)presentedItemDidLoseVersion:(NSFileVersion *)version;
- (void)presentedItemDidMoveToURL:(NSURL *)newURL;
- (void)presentedItemDidResolveConflictVersion:(NSFileVersion *)version;
- (void)presentedSubitemAtURL:(NSURL *)url didGainVersion:(NSFileVersion *)version;
- (void)presentedSubitemAtURL:(NSURL *)url didLoseVersion:(NSFileVersion *)version;
- (void)presentedSubitemAtURL:(NSURL *)oldURL didMoveToURL:(NSURL *)newURL;
- (void)presentedSubitemAtURL:(NSURL *)url didResolveConflictVersion:(NSFileVersion *)version;
- (void)presentedSubitemDidAppearAtURL:(NSURL *)url;
- (void)presentedSubitemDidChangeAtURL:(NSURL *)url;
- (void)relinquishPresentedItemToReader:(void (^)(void (^ _Nullable)(void)))reader;
- (void)relinquishPresentedItemToWriter:(void (^)(void (^ _Nullable)(void)))writer;
- (void)savePresentedItemChangesWithCompletionHandler:(void (^)(NSError * _Nullable))completionHandler;
@end

@protocol NSMachPortDelegate <NSPortDelegate>
@optional
- (void)handleMachMessage:(void *)message;
@end

@protocol NSMetadataQueryDelegate <NSObject>
@optional
- (id)metadataQuery:(NSMetadataQuery *)query replacementObjectForResultObject:(NSMetadataItem *)result;
- (id)metadataQuery:(NSMetadataQuery *)query replacementValueForAttribute:(NSString *)attribute value:(id)value;
@end

API_AVAILABLE(macos(10.2))
@protocol NSNetServiceBrowserDelegate <NSObject>
@optional
- (void)netServiceBrowser:(NSNetServiceBrowser *)browser didFindDomain:(NSString *)domain moreComing:(BOOL)moreComing;
- (void)netServiceBrowser:(NSNetServiceBrowser *)browser didFindService:(NSNetService *)service moreComing:(BOOL)moreComing;
- (void)netServiceBrowser:(NSNetServiceBrowser *)browser didNotSearch:(NSDictionary<NSString *, NSNumber *> *)error;
- (void)netServiceBrowser:(NSNetServiceBrowser *)browser didRemoveDomain:(NSString *)domain moreComing:(BOOL)moreComing;
- (void)netServiceBrowser:(NSNetServiceBrowser *)browser didRemoveService:(NSNetService *)service moreComing:(BOOL)moreComing;
- (void)netServiceBrowserDidStopSearch:(NSNetServiceBrowser *)browser;
- (void)netServiceBrowserWillSearch:(NSNetServiceBrowser *)browser;
@end

API_AVAILABLE(macos(10.2))
@protocol NSNetServiceDelegate <NSObject>
@optional
- (void)netService:(NSNetService *)sender
    didAcceptConnectionWithInputStream:(NSInputStream *)inputStream
                          outputStream:(NSOutputStream *)outputStream API_AVAILABLE(macos(10.9));
- (void)netService:(NSNetService *)sender didNotPublish:(NSDictionary<NSString *, NSNumber *> *)error;
- (void)netService:(NSNetService *)sender didNotResolve:(NSDictionary<NSString *, NSNumber *> *)error;
- (void)netService:(NSNetService *)sender didUpdateTXTRecordData:(NSData *)data;
- (void)netServiceDidPublish:(NSNetService *)sender;
- (void)netServiceDidResolveAddress:(NSNetService *)sender;
- (void)netServiceDidStop:(NSNetService *)sender;
- (void)netServiceWillPublish:(NSNetService *)sender;
- (void)netServiceWillResolve:(NSNetService *)sender;
@end

API_AVAILABLE(macos(26.4))
@protocol NSPredicateValidating <NSObject>
@optional
- (BOOL)visitPredicate:(NSPredicate *)predicate error:(NSError * _Nullable * _Nullable)error;
- (BOOL)visitOperatorType:(NSPredicateOperatorType)operatorType error:(NSError * _Nullable * _Nullable)error;
- (BOOL)visitExpression:(NSExpression *)expression error:(NSError * _Nullable * _Nullable)error;
- (BOOL)visitExpressionKeyPath:(NSExpression *)expression
                         scope:(NSString * _Nullable)scope
                           key:(NSString * _Nullable)key
                         error:(NSError * _Nullable * _Nullable)error;
@end

typedef uint64_t NSTextCheckingTypes;

@protocol NSSpellServerDelegate <NSObject>
@optional
- (nullable NSArray<NSTextCheckingResult *> *)spellServer:(NSSpellServer *)sender
                                              checkString:(NSString *)stringToCheck
                                                   offset:(NSUInteger)offset
                                                    types:(NSTextCheckingTypes)checkingTypes
                                                  options:(nullable NSDictionary<NSString *, id> *)options
                                              orthography:(nullable NSOrthography *)orthography
                                                wordCount:(NSInteger *)wordCount API_AVAILABLE(macos(10.6));
- (NSRange)spellServer:(NSSpellServer *)sender
    checkGrammarInString:(NSString *)stringToCheck
                language:(nullable NSString *)language
                 details:(NSArray<NSDictionary<NSString *, id> *> * _Nullable * _Nullable)details
    API_AVAILABLE(macos(10.5));
- (void)spellServer:(NSSpellServer *)sender didForgetWord:(NSString *)word inLanguage:(NSString *)language;
- (void)spellServer:(NSSpellServer *)sender didLearnWord:(NSString *)word inLanguage:(NSString *)language;
- (NSRange)spellServer:(NSSpellServer *)sender
    findMisspelledWordInString:(NSString *)stringToCheck
                      language:(NSString *)language
                     wordCount:(NSInteger *)wordCount
                     countOnly:(BOOL)countOnly;
- (void)spellServer:(NSSpellServer *)sender
     recordResponse:(NSUInteger)response
       toCorrection:(NSString *)correction
            forWord:(NSString *)word
           language:(NSString *)language API_AVAILABLE(macos(10.7));
- (nullable NSArray<NSString *> *)spellServer:(NSSpellServer *)sender
        suggestCompletionsForPartialWordRange:(NSRange)range
                                     inString:(NSString *)string
                                     language:(NSString *)language;
- (nullable NSArray<NSString *> *)spellServer:(NSSpellServer *)sender
                         suggestGuessesForWord:(NSString *)word
                                    inLanguage:(NSString *)language;
@end

API_AVAILABLE(macos(10.2))
@protocol NSURLAuthenticationChallengeSender <NSObject>
@required
- (void)cancelAuthenticationChallenge:(NSURLAuthenticationChallenge *)challenge;
- (void)continueWithoutCredentialForAuthenticationChallenge:(NSURLAuthenticationChallenge *)challenge;
- (void)useCredential:(NSURLCredential *)credential forAuthenticationChallenge:(NSURLAuthenticationChallenge *)challenge;

@optional
- (void)performDefaultHandlingForAuthenticationChallenge:(NSURLAuthenticationChallenge *)challenge;
- (void)rejectProtectionSpaceAndContinueWithChallenge:(NSURLAuthenticationChallenge *)challenge;
@end

API_AVAILABLE(macos(10.2))
@protocol NSURLConnectionDownloadDelegate <NSURLConnectionDelegate>
@required
- (void)connectionDidFinishDownloading:(NSURLConnection *)connection destinationURL:(NSURL *)destinationURL;

@optional
- (void)connection:(NSURLConnection *)connection
       didWriteData:(long long)bytesWritten
  totalBytesWritten:(long long)totalBytesWritten
 expectedTotalBytes:(long long)expectedTotalBytes;
- (void)connectionDidResumeDownloading:(NSURLConnection *)connection
                      totalBytesWritten:(long long)totalBytesWritten
                     expectedTotalBytes:(long long)expectedTotalBytes;
@end

API_AVAILABLE(macos(10.2))
@protocol NSURLDownloadDelegate <NSObject>
@optional
- (BOOL)download:(NSURLDownload *)download canAuthenticateAgainstProtectionSpace:(NSURLProtectionSpace *)protectionSpace;
- (void)download:(NSURLDownload *)download decideDestinationWithSuggestedFilename:(NSString *)filename;
- (void)download:(NSURLDownload *)download didCancelAuthenticationChallenge:(NSURLAuthenticationChallenge *)challenge;
- (void)download:(NSURLDownload *)download didCreateDestination:(NSString *)path;
- (void)download:(NSURLDownload *)download didFailWithError:(NSError *)error;
- (void)download:(NSURLDownload *)download didReceiveAuthenticationChallenge:(NSURLAuthenticationChallenge *)challenge;
- (void)download:(NSURLDownload *)download didReceiveResponse:(NSURLResponse *)response;
- (void)download:(NSURLDownload *)download didReceiveDataOfLength:(NSUInteger)length;
- (BOOL)download:(NSURLDownload *)download shouldDecodeSourceDataOfMIMEType:(NSString *)mimeType;
- (void)download:(NSURLDownload *)download willResumeWithResponse:(NSURLResponse *)response fromByte:(long long)startingByte;
- (nullable NSURLRequest *)download:(NSURLDownload *)download
                     willSendRequest:(NSURLRequest *)request
                    redirectResponse:(nullable NSURLResponse *)redirectResponse;
- (void)downloadDidBegin:(NSURLDownload *)download;
- (void)downloadDidFinish:(NSURLDownload *)download;
- (BOOL)downloadShouldUseCredentialStorage:(NSURLDownload *)download;
@end

API_AVAILABLE(macos(10.9))
@protocol NSURLSessionDownloadDelegate <NSURLSessionTaskDelegate>
@required
- (void)URLSession:(NSURLSession *)session
        downloadTask:(NSURLSessionDownloadTask *)downloadTask
    didFinishDownloadingToURL:(NSURL *)location;

@optional
- (void)URLSession:(NSURLSession *)session
         downloadTask:(NSURLSessionDownloadTask *)downloadTask
    didResumeAtOffset:(int64_t)offset
   expectedTotalBytes:(int64_t)expectedTotalBytes;
- (void)URLSession:(NSURLSession *)session
                  downloadTask:(NSURLSessionDownloadTask *)downloadTask
                   didWriteData:(int64_t)bytesWritten
              totalBytesWritten:(int64_t)totalBytesWritten
      totalBytesExpectedToWrite:(int64_t)totalBytesExpectedToWrite;
@end

API_AVAILABLE(macos(10.15))
@protocol NSURLSessionWebSocketDelegate <NSURLSessionTaskDelegate>
@optional
- (void)URLSession:(NSURLSession *)session
      webSocketTask:(NSURLSessionWebSocketTask *)webSocketTask
   didCloseWithCode:(NSURLSessionWebSocketCloseCode)closeCode
              reason:(nullable NSData *)reason;
- (void)URLSession:(NSURLSession *)session
        webSocketTask:(NSURLSessionWebSocketTask *)webSocketTask
    didOpenWithProtocol:(nullable NSString *)protocol;
@end

NS_ASSUME_NONNULL_END
