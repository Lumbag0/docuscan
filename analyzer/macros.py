from dataclasses import dataclass, field
from typing import Dict, List, Optional
from oletools.olevba import VBA_Parser

OBFUSCATION_SUMM = {
    "Hex Strings",
    "Base64 Strings",
    "Dridex Strings",
    "VBA Obfuscated Strings"
}

@dataclass(frozen=True)
class Finding:
    """
        One detection reported by oletools
    """
    category: str
    keyword: str
    description: str

@dataclass
class MacroReport:
    # Module = {Module Name: Source Code}
    modules: Dict[str, str] = field(default_factory=dict)
    findings: List[Finding] = field(default_factory=list)

    @property
    def risk(self) ->str:
        """
            Rough estimate rating based on which categories of findings exist

            HIGH -> Runs automatically AND uses suspect keywords
            MEDIUM -> Runs automatically OR uses suspect keywords
            LOW -> Only has IOCs or encoded/obfuscated strings
            NONE -> Nothing flagged
        """
        categories = {file.category for file in self.findings}

        if "AutoExec" in categories and "Suspicious" in categories:
            return "HIGH"

        if categories & {"AutoExec", "Suspicious"}:
            return "MEDIUM"

        if categories:
            return "LOW"

        return "NONE"

def _make_findings(category: str, keyword: str, description: str) -> Finding:
    """
        Builds a finding and re-filing generic encoding summaries as 'Obfuscation'.
    """
    if category == "Suspicious" and keyword in OBFUSCATION_SUMM:
        category = "Obfuscation"

    return Finding(category, keyword, description)

def scan_macros(docm_file) -> Optional[MacroReport]:
    """
        Extract every VBA module and run oletools' detection on them

        Returns None if the document contains no macros at all.
        Accepts a string or a Path
    """
    parser = VBA_Parser(str(docm_file))
    try:
        if not parser.detect_vba_macros():
            return None

        report = MacroReport()

        # extract_all_macros returns (filename, stream_path, module_name, code)
        for _, stream_path, name, code in parser.extract_all_macros():
            # Normalize modules so if 2 macros share the same name, one doesnt silently overwrite the other
            key = name if name not in report.modules else f"{name} ({stream_path})"
            report.modules[key] = code

        results = parser.analyze_macros(show_decoded_strings=True) or []
        report.findings = [_make_findings(*r) for r in results]
        return report
    finally:
        # Release file handle
        parser.close()
