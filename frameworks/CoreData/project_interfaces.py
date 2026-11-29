"""Project complete Objective-C interfaces without importing the raw umbrella."""

from pathlib import Path
import re
import sys


# DocC supplies parameterized users of these classes but elides their Objective-C
# generic parameter lists. The expression subclass also needs NSExpression's
# complete Foundation interface.
DEFERRED = {
    "NSFetchRequest", "NSAsynchronousFetchRequest", "NSAsynchronousFetchResult",
    "NSFetchedResultsController", "NSFetchRequestExpression",
    "NSFetchedResultsControllerDelegate",
}


def project(source):
    cloudkit = "#if __has_include(<CloudKit/CloudKit.h>)"
    declarations = [cloudkit + "\n#import <CloudKit/CloudKit.h>\n#endif"]
    declarations.extend(re.findall(r"^@(?:class|protocol) \w+;$", source, re.MULTILINE))
    for match in re.finditer(
        r"^(?:API_AVAILABLE\([^\n]*\)\n)?@(?:interface|protocol) (\w+)\b[^;\n]*\n.*?^@end$",
        source, re.MULTILINE | re.DOTALL,
    ):
        name = match[1]
        if name in DEFERRED:
            continue
        block = match[0]
        if name in {"NSPersistentCloudKitContainer", "NSPersistentCloudKitContainerOptions"}:
            block = f"{cloudkit}\n{block}\n#endif"
        declarations.append(block)
    if not any("@interface NSManagedObjectModel :" in declaration for declaration in declarations):
        raise ValueError("Core Data declarations missing from the generated umbrella")
    return "/* Generated from the pinned DocC snapshot. */\n#pragma once\n" + "\n\n".join(declarations) + "\n"


if __name__ == "__main__":
    header, output = map(Path, sys.argv[1:])
    output.write_text(project(header.read_text()))
