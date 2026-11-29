"""Stage the Foundation types needed by CloudKit's public declarations."""

from pathlib import Path
import re
import sys

from tools.apple_sdk_gen.supplements.enum_values import get_case_value


def require_one(source: str, pattern: str, name: str) -> str:
    matches = re.findall(pattern, source, re.MULTILINE | re.DOTALL)
    if len(matches) != 1:
        raise ValueError(f"expected one {name} declaration, found {len(matches)}")
    return matches[0]


def project(source: str) -> str:
    declarations = ["/* Generated from the pinned DocC snapshot. */", "#pragma once"]
    declarations.append(require_one(source, r"^@class NSCoder;$", "NSCoder"))
    declarations.append(require_one(source, r"^@class NSExtensionContext;$", "NSExtensionContext"))
    declarations.append(require_one(source, r"^typedef struct _NSZone NSZone [^\n]*;$", "NSZone"))
    for name in ("NSCoding", "NSSecureCoding", "NSExtensionRequestHandling", "NSCopying", "NSMutableCopying"):
        declarations.append(require_one(
            source,
            rf"^API_AVAILABLE\([^\n]*\)\n@protocol {name}(?: <\w+>)?\n.*?^@end$",
            name,
        ))
    for name in ("NSQualityOfService", "NSOperationQueuePriority"):
        declaration = require_one(
            source,
            rf"^enum [^\n]*\b{name} : NSInteger \{{\n.*?^\}};\ntypedef enum {name} [^\n]*;",
            name,
        )
        entries = declaration.splitlines()[1:-2]
        if not entries:
            raise ValueError(f"{name} has no enum values")
        for entry in entries:
            case = re.fullmatch(r"\s*([A-Za-z_]\w*) = (.+),", entry)
            if not case or get_case_value(case[1]) != case[2]:
                raise ValueError(f"{name} has an unverified enum value: {entry.strip()}")
        declarations.append(declaration)
    for name in ("NSOperation", "NSSortDescriptor", "NSPersonNameComponents"):
        declarations.append(require_one(
            source,
            rf"^API_AVAILABLE\([^\n]*\)\n@interface {name} : NSObject\n.*?^@end$",
            name,
        ))
    return "\n\n".join(declarations) + "\n"


if __name__ == "__main__":
    source, destination = map(Path, sys.argv[1:])
    try:
        destination.write_text(project(source.read_text()))
    except (OSError, ValueError) as error:
        raise SystemExit(f"{source}: {error}") from error
