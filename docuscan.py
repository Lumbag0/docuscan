#!/usr/bin/env python3
from argparse import ArgumentParser
from utils import banner, print_error, detect_word_format
from pathlib import Path

def main():
    """
        Argument parsing
    """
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

    # Autodetect the format
    format = detect_word_format(filename)

    if format == None or format == "unknown":
        print_error(f"{filename} is not a DOCX or DOCM file")
        exit(1)


if __name__ == "__main__":
    main()