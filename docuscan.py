#!/usr/bin/env python3

import sys
from argparse import ArgumentParser, Namespace
from dataclasses import dataclass, field
from pathlib import Path
from typing import List, Optional
from zipfile import BadZipFile, ZipFile

from analyzer import (
    Properties,
    Relationships,
    scan_embedded_objects,
    scan_macros
)

from analyzer.embedded import EmbeddedFile
from analyzer.macros import MacroReport

from utils import (
    banner,
    detect_format,
    print_embedded_files,
    print_error,
    print_external_urls,
    print_macro_report,
    print_properties
)

VALID_FORMATS = {"docx", "docm"}

@dataclass
class ScanResults:
    """
        Everything the analyzers found in the passed document
    """
    format: str
    properties: dict
    external_urls: Optional[list] = None
    embedded_files: List[EmbeddedFile] = field(default_factory=list)
    macros: Optional[MacroReport] = None

class ScanError(Exception):
    """
        Raised for any user-facing failures
    """

def parse_args() -> Namespace:
    """
        Define and parse the command-line arguments
    """
    parser = ArgumentParser(
        prog="DocuScan",
        description="Static analyzer for docx and docm files"
    )

    parser.add_argument("filename", type=Path, help="Document to analyze")
    return parser.parse_args()

def scan(path: Path) -> ScanResults:
    """
        Run every analyzer against the passed document and return the results
    """
    if not path.is_file():
        raise ScanError(f"The file {path} does not exist")

    try:
        with ZipFile(path) as zpath, open(path, "rb") as file_bytes:
            doc_format = detect_format(file_bytes, zpath)

            if doc_format not in VALID_FORMATS:
                raise ScanError(f"{path} is not a DOCX or DOCM file")

            result = ScanResults(
                format=doc_format,
                properties=Properties(file_bytes, zpath).extract_properties(),
                external_urls=Relationships(zpath).extract_external_urls(),
                embedded_files=scan_embedded_objects(zpath),
                macros=scan_macros(path)
            )

    except BadZipFile:
        raise ScanError(f"{path} is not a valid Office document")

    return result

def report(result: ScanResults) -> None:
    """
        Print the scan results, one section at a time
    """
    print_properties(result.properties)
    print_external_urls(result.external_urls)
    print_macro_report(result.macros)
    print_embedded_files(result.embedded_files)

def main() -> int:
    args = parse_args()
    print(banner())

    try:
        result = scan(args.filename)

    except ScanError as error:
        print_error(str(error))
        return 1

    report(result)
    return 0

if __name__ == "__main__":
    sys.exit(main())
