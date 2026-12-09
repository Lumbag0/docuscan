#!/usr/bin/env python3
from argparse import ArgumentParser
from utils import banner, print_error, detect_word_format, print_info, print_properties
from analyzer import Properties, extract_macros, Relationships
from pathlib import Path
from zipfile import ZipFile

def main():
    """
        Argument parsing
    """
    format = None
    properties = None
    macros = None

    parser = ArgumentParser(
        prog="Docuscan",
        description="Static analyzer for docx and docm files"
    )
    parser.add_argument(
        "filename", help="Document file to analyze"
    )

    args = parser.parse_args()
    filename = args.filename

    """
        File validation
    """
    # Check that the file exists
    if not Path(filename).is_file():
        print_error(f"the file {filename} does not exist")
        exit(1)

    print(banner())

    with ZipFile(filename) as zpath:
        with open(f"{filename}", "rb") as file_bytes:
            # Auto detect the format of the word document (DOCM or DOCX)
            format = detect_word_format(file_bytes, zpath)

            # Exit if format is invalid
            if format == None or format == "unknown":
                print_error(f"{filename} is not a DOCX or DOCM file")
                exit(1)

            """
                Get File Properties
            """
            file_properties = Properties(file_bytes, zpath)
            properties = file_properties.extract_properties()

        """
            Macro Extraction (DOCM)
        """
        if format == "docm":
            macros = extract_macros(filename)

        """
            External Relationship Identification
        """
        relationships_cls = Relationships(zpath)
        external_urls = relationships_cls.extract_external_urls()

        if external_urls is None:
            print_info("No external urls detected!")

    print_properties(properties)
    
if __name__ == "__main__":
    main()