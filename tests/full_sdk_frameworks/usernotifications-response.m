#import <UserNotifications/UserNotifications.h>

@interface NotificationHandler : NSObject <UNUserNotificationCenterDelegate>
@end

@implementation NotificationHandler
- (void)userNotificationCenter:(UNUserNotificationCenter *)center
 didReceiveNotificationResponse:(UNNotificationResponse *)response
         withCompletionHandler:(void (^)(void))completion {
    completion();
}
@end
