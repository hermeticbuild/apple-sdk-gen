#import <AVFoundation/AVCaptureSession.h>
#import <AVFoundation/AVAssetWriterInput.h>

int main(void) {
    @autoreleasepool {
        AVCaptureSession *session = [AVCaptureSession new];
        session.sessionPreset = AVCaptureSessionPresetMedium;
        AVAssetWriterInput *input = [AVAssetWriterInput assetWriterInputWithMediaType:AVMediaTypeVideo
                                                                      outputSettings:nil];
        CGRect rect = AVMakeRectWithAspectRatioInsideRect(
            CGSizeMake(2, 1), CGRectMake(0, 0, 8, 8));
        AVMetadataIdentifier identifier = AVMetadataCommonIdentifierTitle;
        AVMetadataKey key = AVMetadataCommonKeyTitle;
        AVMetadataObjectType objectType = AVMetadataObjectTypeQRCode;
        AVCaptureReactionType reaction = AVCaptureReactionTypeHeart;
        NSString *reactionImage = AVCaptureReactionSystemImageNameForType(reaction);
        return input == nil || !AVMediaTypeAudio || !identifier || !key ||
            !objectType || !reactionImage ||
            rect.size.width != 8 || rect.size.height != 4 ||
            ![session.sessionPreset isEqualToString:AVCaptureSessionPresetMedium];
    }
}
