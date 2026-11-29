"""Public CFNetwork facts missing from the DocC snapshot."""

import re

from ..models.symbol import Declaration, PlatformAvailability, Symbol, Token
from ..models.types import PlatformName, SymbolKind, TokenKind

# Apple's archived CFNetwork headers and the Apportable CFLite compatibility
# implementation publish exact C values. The macOS 26.5 headers corroborate them.
CFNETWORK_ENUM_VALUES = {
    # https://github.com/apple-oss-distributions/CFNetwork/tree/cebd0adda4350b3c916fdb0938960f49dc3c9055/Headers
    "kCFHostAddresses": "0",
    "kCFHostNames": "1",
    "kCFHostReachability": "2",
    "kCFNetDiagnosticConnectionDown": "-66557",
    "kCFNetDiagnosticConnectionIndeterminate": "-66558",
    "kCFNetDiagnosticConnectionUp": "-66559",
    "kCFNetDiagnosticErr": "-66560",
    "kCFNetDiagnosticNoErr": "0",
    "kCFNetServiceFlagIsDefault": "4",
    "kCFNetServiceFlagIsDomain": "2",
    "kCFNetServiceFlagIsRegistrationDomain": "4",
    "kCFNetServiceFlagMoreComing": "1",
    "kCFNetServiceFlagNoAutoRename": "1",
    "kCFNetServiceFlagRemove": "8",
    "kCFNetServiceMonitorTXT": "1",
    "kCFNetServicesErrorBadArgument": "-72004",
    "kCFNetServicesErrorCancel": "-72005",
    "kCFNetServicesErrorCollision": "-72001",
    "kCFNetServicesErrorInProgress": "-72003",
    "kCFNetServicesErrorInvalid": "-72006",
    "kCFNetServicesErrorNotFound": "-72002",
    "kCFNetServicesErrorTimeout": "-72007",
    "kCFNetServicesErrorUnknown": "-72000",
    "kCFStreamErrorHTTPAuthenticationBadPassword": "-1002",
    "kCFStreamErrorHTTPAuthenticationBadUserName": "-1001",
    "kCFStreamErrorHTTPAuthenticationTypeUnsupported": "-1000",
    "kCFStreamErrorHTTPBadURL": "-3",
    "kCFStreamErrorHTTPParseFailure": "-1",
    "kCFStreamErrorHTTPRedirectionLoop": "-2",
    "kCFStreamErrorSOCKS4IdConflict": "93",
    "kCFStreamErrorSOCKS4IdentdFailed": "92",
    "kCFStreamErrorSOCKS4RequestFailed": "91",
    "kCFStreamErrorSOCKS4SubDomainResponse": "2",
    "kCFStreamErrorSOCKS5BadResponseAddr": "1",
    "kCFStreamErrorSOCKS5BadState": "2",
    "kCFStreamErrorSOCKS5SubDomainMethod": "4",
    "kCFStreamErrorSOCKS5SubDomainResponse": "5",
    "kCFStreamErrorSOCKS5SubDomainUserPass": "3",
    "kCFStreamErrorSOCKSSubDomainNone": "0",
    "kCFStreamErrorSOCKSSubDomainVersionCode": "1",
    "kCFStreamErrorSOCKSUnknownClientVersion": "3",
    "kSOCKS5NoAcceptableMethod": "255",
    # https://github.com/apportable/Foundation/blob/f7fe19a8d9f98978b9dd72ae75c153943f958d5e/System/CFNetwork/include/CFNetwork/CFNetworkErrors.h
    "kCFErrorHTTPAuthenticationTypeUnsupported": "300",
    "kCFErrorHTTPBadCredentials": "301",
    "kCFErrorHTTPBadProxyCredentials": "307",
    "kCFErrorHTTPBadURL": "305",
    "kCFErrorHTTPConnectionLost": "302",
    "kCFErrorHTTPParseFailure": "303",
    "kCFErrorHTTPProxyConnectionFailure": "306",
    "kCFErrorHTTPRedirectionLoopDetected": "304",
    "kCFErrorHTTPSProxyConnectionFailure": "310",
    "kCFErrorPACFileAuth": "309",
    "kCFErrorPACFileError": "308",
    "kCFFTPErrorUnexpectedStatusCode": "200",
    "kCFHTTPCookieCannotParseCookieFile": "-4000",
    "kCFHostErrorHostNotFound": "1",
    "kCFHostErrorUnknown": "2",
    "kCFSOCKS4ErrorIdConflict": "112",
    "kCFSOCKS4ErrorIdentdFailed": "111",
    "kCFSOCKS4ErrorRequestFailed": "110",
    "kCFSOCKS4ErrorUnknownStatusCode": "113",
    "kCFSOCKS5ErrorBadCredentials": "122",
    "kCFSOCKS5ErrorBadResponseAddr": "121",
    "kCFSOCKS5ErrorBadState": "120",
    "kCFSOCKS5ErrorNoAcceptableMethod": "124",
    "kCFSOCKS5ErrorUnsupportedNegotiationMethod": "123",
    "kCFSOCKSErrorUnknownClientVersion": "100",
    "kCFSOCKSErrorUnsupportedServerVersion": "101",
    "kCFURLErrorBadServerResponse": "-1011",
    "kCFURLErrorBadURL": "-1000",
    "kCFURLErrorCallIsActive": "-1019",
    "kCFURLErrorCancelled": "-999",
    "kCFURLErrorCannotCloseFile": "-3002",
    "kCFURLErrorCannotConnectToHost": "-1004",
    "kCFURLErrorCannotCreateFile": "-3000",
    "kCFURLErrorCannotDecodeContentData": "-1016",
    "kCFURLErrorCannotDecodeRawData": "-1015",
    "kCFURLErrorCannotFindHost": "-1003",
    "kCFURLErrorCannotLoadFromNetwork": "-2000",
    "kCFURLErrorCannotMoveFile": "-3005",
    "kCFURLErrorCannotOpenFile": "-3001",
    "kCFURLErrorCannotParseResponse": "-1017",
    "kCFURLErrorCannotRemoveFile": "-3004",
    "kCFURLErrorCannotWriteToFile": "-3003",
    "kCFURLErrorClientCertificateRejected": "-1205",
    "kCFURLErrorClientCertificateRequired": "-1206",
    "kCFURLErrorDNSLookupFailed": "-1006",
    "kCFURLErrorDataLengthExceedsMaximum": "-1103",
    "kCFURLErrorDataNotAllowed": "-1020",
    "kCFURLErrorDownloadDecodingFailedMidStream": "-3006",
    "kCFURLErrorDownloadDecodingFailedToComplete": "-3007",
    "kCFURLErrorFileDoesNotExist": "-1100",
    "kCFURLErrorFileIsDirectory": "-1101",
    "kCFURLErrorHTTPTooManyRedirects": "-1007",
    "kCFURLErrorInternationalRoamingOff": "-1018",
    "kCFURLErrorNetworkConnectionLost": "-1005",
    "kCFURLErrorNoPermissionsToReadFile": "-1102",
    "kCFURLErrorNotConnectedToInternet": "-1009",
    "kCFURLErrorRedirectToNonExistentLocation": "-1010",
    "kCFURLErrorRequestBodyStreamExhausted": "-1021",
    "kCFURLErrorResourceUnavailable": "-1008",
    "kCFURLErrorSecureConnectionFailed": "-1200",
    "kCFURLErrorServerCertificateHasBadDate": "-1201",
    "kCFURLErrorServerCertificateHasUnknownRoot": "-1203",
    "kCFURLErrorServerCertificateNotYetValid": "-1204",
    "kCFURLErrorServerCertificateUntrusted": "-1202",
    "kCFURLErrorTimedOut": "-1001",
    "kCFURLErrorUnknown": "-998",
    "kCFURLErrorUnsupportedURL": "-1002",
    "kCFURLErrorUserAuthenticationRequired": "-1013",
    "kCFURLErrorUserCancelledAuthentication": "-1012",
    "kCFURLErrorZeroByteResource": "-1014",
}

# The four data declarations are public in the archived CFSocketStream.h.
# https://github.com/apple-oss-distributions/CFNetwork/blob/cebd0adda4350b3c916fdb0938960f49dc3c9055/Headers/CFSocketStream.h
# Apple's macOS 10.10 API diff records their macOS 10.6 deprecation.
# https://spec-zone.ru/RU/OSX/documentation/General/Reference/APIDiffsMacOSX10_10SeedDiff/frameworks/CFNetwork.html
CFNETWORK_LEGACY_STREAM_KEYS = (
    "kCFStreamPropertySSLPeerCertificates",
    "kCFStreamSSLAllowsAnyRoot",
    "kCFStreamSSLAllowsExpiredCertificates",
    "kCFStreamSSLAllowsExpiredRoots",
)

# Public legacy leaf header routes backed by the umbrella's declarations.
CFNETWORK_LEGACY_HEADER_NAMES = (
    "CFFTPStream",
    "CFHTTPAuthentication",
    "CFHTTPMessage",
    "CFHTTPStream",
    "CFHost",
    "CFNetDiagnostics",
    "CFNetServices",
    "CFSocketStream",
)

# These public anonymous enum declarations are absent from the generated umbrella.
CFNETWORK_LEGACY_ANONYMOUS_ENUMS = (
    "kCFNetServiceFlagIsRegistrationDomain",
    "kCFStreamErrorSOCKS4IdConflict",
    "kCFStreamErrorSOCKS4IdentdFailed",
    "kCFStreamErrorSOCKS4RequestFailed",
    "kCFStreamErrorSOCKS4SubDomainResponse",
    "kCFStreamErrorSOCKS5BadResponseAddr",
    "kCFStreamErrorSOCKS5BadState",
    "kCFStreamErrorSOCKS5SubDomainMethod",
    "kCFStreamErrorSOCKS5SubDomainResponse",
    "kCFStreamErrorSOCKS5SubDomainUserPass",
    "kCFStreamErrorSOCKSSubDomainNone",
    "kCFStreamErrorSOCKSSubDomainVersionCode",
    "kCFStreamErrorSOCKSUnknownClientVersion",
    "kSOCKS5NoAcceptableMethod",
)


def supplement_legacy_enums(header: str) -> str:
    existing = set(re.findall(r"^\s+([A-Za-z_]\w*)\s*=", header, re.M))
    missing = [name for name in CFNETWORK_LEGACY_ANONYMOUS_ENUMS if name not in existing]
    if not missing:
        return header
    lines = [f"    {name} = {CFNETWORK_ENUM_VALUES[name]}," for name in missing]
    return header + "\n".join(("", "enum {", *lines, "};", ""))


def legacy_stream_keys(symbols: list[Symbol]) -> list[Symbol]:
    available_usrs = {symbol.usr for symbol in symbols if symbol.is_objc}
    return [
        Symbol(
            identifier=name,
            title=name,
            kind=SymbolKind.VAR,
            usr=f"c:@{name}",
            objc_declaration=Declaration([Token(TokenKind.TEXT, f"extern const CFStringRef {name}")], ["occ"], []),
            availability=[PlatformAvailability(PlatformName.MACOS, "10.4", "10.6")],
        )
        for name in CFNETWORK_LEGACY_STREAM_KEYS if f"c:@{name}" not in available_usrs
    ]
