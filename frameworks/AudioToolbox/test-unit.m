#import <AudioToolbox/AUAudioUnit.h>
#import <AVFAudio/AVFAudio.h>

int main(void) {
    @autoreleasepool {
        _Static_assert(AUAudioUnitBusTypeInput == 1 && AUAudioUnitBusTypeOutput == 2, "audio unit bus values");
        AUAudioUnitPreset *preset = [AUAudioUnitPreset new];
        preset.name = @"preset";
        preset.number = 12;
        if (preset.number != 12 || ![preset.name isEqualToString:@"preset"]) return 4;
        if (((NSDictionary *)@{}).count != 0) return 6;
        AUParameterTree *tree = [AUParameterTree createTreeWithChildren:@[]];
        if (tree == nil || tree.allParameters.count != 0) return 5;
        if (![AUAudioUnit instancesRespondToSelector:@selector(reset)]) return 1;
        if (![AUAudioUnit instancesRespondToSelector:@selector(allocateRenderResourcesAndReturnError:)]) return 2;
#if __ENVIRONMENT_MAC_OS_X_VERSION_MIN_REQUIRED__ >= 130000
        if ([AVSpeechSynthesisProviderAudioUnit superclass] != [AUAudioUnit class]) return 3;
#endif
        return 0;
    }
}
