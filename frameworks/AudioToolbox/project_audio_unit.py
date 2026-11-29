"""Project native audio unit types and callbacks from AudioToolbox's DocC umbrella."""

from pathlib import Path
import re
import sys


def declaration(source, pattern, name):
    matches = re.findall(pattern, source, re.MULTILINE)
    if len(matches) != 1:
        raise ValueError(f"expected one documented declaration for {name}")
    return matches[0]


def project(source):
    def block(name):
        return declaration(source, r"^typedef [^\n]*\(\^" + name + r"\)[^\n]*;$", name)

    output = ["/* Generated from the pinned AudioToolbox DocC declarations. */",
              "#pragma once", "#ifdef __BLOCKS__", "struct MIDIEventList;",
              block("AUMIDIEventListBlock"), block("AUMIDIOutputEventBlock"), "#endif",
              "#if defined(__OBJC__) && __has_include(<Foundation/Foundation.h>)",
              "#import <Foundation/Foundation.h>", "#import <AudioToolbox/DocCBusType.h>",
              "#import <AudioToolbox/DocCObjCEnums.h>",
              "@class AUParameter, AUParameterNode, AVAudioFormat;",
              "struct AUParameterAutomationEvent;", "struct AURecordedParameterEvent;"]
    for name in ("AUAudioObjectID", "AUAudioFrameCount", "AUAudioChannelCount", "AUParameterAddress",
                 "AUValue", "AUParameterObserverToken"):
        output.append(declaration(source, r"^typedef \w+ (?:\* )?" + name + r";$", name))
    for name in ("AUImplementorDisplayNameWithLengthCallback", "AUImplementorStringFromValueCallback",
                 "AUImplementorValueFromStringCallback", "AUImplementorValueObserver",
                 "AUImplementorValueProvider", "AUParameterAutomationObserver",
                 "AUParameterObserver", "AUParameterRecordingObserver"):
        output.append(block(name))
    # CF_OPTIONS exposes the enum's integer alias as the native C++ option type.
    output.append(block("AUHostTransportStateBlock").replace(
        "enum AUHostTransportStateFlags", "AUHostTransportStateFlags", 1))
    output.append("@class AUAudioUnit;")
    output.append(declaration(source, r"^(?:API_AVAILABLE\([^\n]*\)\n)?@protocol AUAudioUnitFactory [^\n]*\n"
                                      r"[\s\S]*?^@end$", "AUAudioUnitFactory"))
    output += ["#import <AudioToolbox/DocCInterfaces.h>", "#endif", ""]
    return "\n".join(output)


if __name__ == "__main__":
    header, destination = map(Path, sys.argv[1:])
    destination.write_text(project(header.read_text()))
