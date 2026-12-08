#!/usr/bin/env python3
from argparse import ArgumentParser
from utils import banner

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

    print(banner())

if __name__ == "__main__":
    main()