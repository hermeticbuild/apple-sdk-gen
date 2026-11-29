#import <UserNotifications/UserNotifications.h>

@interface NotificationResponseDelegate : NSObject <UNUserNotificationCenterDelegate>
@end

@implementation NotificationResponseDelegate

- (void)userNotificationCenter:(UNUserNotificationCenter *)center
    didReceiveNotificationResponse:(UNNotificationResponse *)response
             withCompletionHandler:(void (^)(void))completionHandler {
    completionHandler();
}

@end
