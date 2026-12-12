import re
from typing import TYPE_CHECKING, Iterable, Mapping, Optional, Sequence
from colorama import Fore, Style, init

# Avoid circular import if analyzer imports from utils
if TYPE_CHECKING:
    from analyzer.embedded import EmbeddedFile
    from analyzer.macros import MacroReport

# Reset color after every print
init(autoreset=True)

HEADER_WIDTH = 100

BANNER = r"""
     _____                    _____
    |  __ \                  / ____|
    | |  | | ___   ___ _   _| (___   ___ __ _ _ __
    | |  | |/ _ \ / __| | | |\___ \ / __/ _` | '_ \
    | |__| | (_) | (__| |_| |____) | (_| (_| | | | |
    |_____/ \___/ \___|\__,_|_____/ \___\__,_|_| |_|

    A Word Document Analyzer
    Written by: Ethan Capehart, Nathan Galay
"""

# Split macro source on real line endings only
_LINE_BREAK = re.compile(r"\r\n|\r|\n")

# Macro finding categories stylized
_CATEGORY_STYLE = {
    "AutoExec": ("AUTO-RUN", Fore.RED, 0),
    "Suspicious": ("SUSPICIOUS", Fore.RED, 1),
    "IOC": ("IOC", Fore.CYAN, 2),
    "Obfuscation": ("ENCODED", Fore.YELLOW, 3),
    "Hex String": ("ENCODED", Fore.YELLOW, 3),
    "Base64 String": ("ENCODED", Fore.YELLOW, 3)
}

# Used for any category oletools reports that we dont know about
_DEFAULT_STYLE = ("OTHER", Fore.YELLOW, 4)

# Color Scale for macro risks
_RISK_COLOR = {
    "HIGH": Fore.RED,
    "MEDIUM": Fore.YELLOW,
    "LOW": Fore.CYAN,
    "NONE": Fore.GREEN
}

# Color for per-file risk of embedded files
_EMBED_RISK_COLOR = {
    "HIGH": Fore.RED,
    "MEDIUM": Fore.YELLOW,
    "LOW": Fore.GREEN
}

def _colorize(text: str, color: str) -> str:
    """
        Wrap text in a color and reset the style after
    """
    return f"{color}{text}{Style.RESET_ALL}"

def _print_tagged(symbol: str, color: str, message: str, label: str = "") -> None:
    """
        Shared formatter for lines
            [+] LABEL: Message
            [-] message
    """
    prefix = f"[{_colorize(symbol, color)}]"

    if label:
        print(f"{prefix} {_colorize(label, color)}: {message}")
    else:
        print(f"{prefix} {message}")

def _print_header(title: str, width: int = HEADER_WIDTH) -> None:
    """
        Print out a centered section header with dashes
    """
    print(f" {title} ".center(width, "-"))

def _sanitize(text: str) -> str:
    """
        Make any untrusted text safe to print to the terminal
    """
    out = []
    for ch in text:
        if ch == "\t":
            # Indent
            out.append("    ")

        elif ch.isprintable():
            # Normal characters
            out.append(ch)

        else:
            cp = ord(ch)
            if cp <= 0xFF:
                out.append(f"\\x{cp:02x}")

            elif cp <= 0xFFFF:
                out.append(f"\\u{cp:04x}")

            else:
                out.append(f"\\U{cp:08x}")

    return "".join(out)

def banner() -> str:
    """
        Return program banner
    """
    return BANNER

def print_error(error_msg: str) -> None:
    """
        Print an error message to the terminal
    """
    _print_tagged("+", Fore.RED, error_msg, label="ERROR")

def print_info(info_msg: str) -> None:
    """
        Print an informational message to the terminal
    """
    _print_tagged("+", Fore.CYAN, info_msg, label="INFO")

def print_item(item_msg: str) -> None:
    """
        Print an item to the terminal
    """
    _print_tagged("-", Fore.GREEN, _sanitize(item_msg))

def print_properties(props: Optional[Mapping[str, object]]) -> None:
    """
        Print the document's metadata
    """
    _print_header("PROPERTIES")

    if not props:
        print_info("No properties detected!")

    else:
        for key, item in props.items():
            print_item(f"{key}: {item}")

    print()

def print_external_urls(urls: Optional[Iterable[str]]) -> None:
    """
        Print external URLs found in the document relationships
    """
    _print_header("URLS (DEFANGED)")

    if not urls:
        print_info("No external urls detected!")

    else:
        for url in urls:
            print_item(url)

    print()

def print_macros(macros: Optional[Mapping[str, str]]) -> None:
    """
        Print source code of every VBA macro
    """
    _print_header("MACROS")

    if not macros:
        print_info("No macros detected!")
        print()
        return

    print_info(f"{len(macros)} macro module(s) found")
    for name, code in macros.items():
        print_item(name)

        for line in _LINE_BREAK.split(code.strip()):
            print(f"      {_sanitize(line)}")

        print()

def print_macro_findings(report: Optional["MacroReport"]) -> None:
    """
        Print the macro rating and each detection with the most concerning first
    """
    _print_header("MACRO ANALYSIS")

    if report is None:
        print_info("No macros detected!")
        print()
        return

    risk = report.risk
    print(f"[{_colorize('!', _RISK_COLOR[risk])}] " f"Risk rating: {_colorize(risk, _RISK_COLOR[risk])}")

    if not report.findings:
        print_info("Nothing suspicious detected")
        print()
        return

    # Sort by the 3rd element of each category's style
    ordered = sorted(report.findings, key=lambda f: _CATEGORY_STYLE.get(f.category, _DEFAULT_STYLE)[2])
    for f in ordered:
        label, color, _ = _CATEGORY_STYLE.get(f.category, _DEFAULT_STYLE)

        # Sanitize since the keyword and description can contains attacker-text
        print(f"[{_colorize(label, color)}] " f"{_sanitize(f.keyword)}: {_sanitize(f.description)}")

    print()

def print_macro_report(report: Optional["MacroReport"]) -> None:
    """
        Print the macro analysis followed by the full macro source
        Wrapper for print_macro_findings and print_macros
    """
    if report is None:
        _print_header("MACROS")
        print_info("No macros detected!")
        print()
        return

    print_macro_findings(report)
    print_macros(report.modules)

def print_embedded_files(files: Optional[Sequence["EmbeddedFile"]]) -> None:
    """
        Print embedded files with most dangerous first
    """
    _print_header("EMBEDDED FILES")

    if not files:
        print_info("No embedded files detected!")
        print()
        return

    print_info(f"{len(files)} embedded file(s) found")
    for f in files:
        color = _EMBED_RISK_COLOR[f.risk]

        # Santize path
        print(f"[{_colorize(f.risk, color)}] {_sanitize(f.path)}")
        print(f"      Type: {_sanitize(f.kind)}")
        print(f"      Size: {f.size:,} bytes")
        if f.sha256:
            print(f"      SHA256: {f.sha256}")

        for reason in f.reasons:
            print(f"      {_colorize('!', color)} {_sanitize(reason)}")
        print()

