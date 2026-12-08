from zipfile import ZipFile, BadZipFile

OLE_MAGIC = b"\xD0\xCF\x11\xE0\xA1\xB1\x1A\xE1"
ZIP_MAGIC = b"PK\x03\x04"

DOCX_TYPE = "wordprocessingml.document.main+xml"
DOCM_TYPE = "document.macroEnabled.main+xml"

def detect_word_format(file):
    with open(file, "rb") as file:
        header = file.read(8)

        if header.startswith(ZIP_MAGIC):
            return _check_ooxml(file)

    return None

def _check_ooxml(path):
    try:
        with ZipFile(path) as zpath:
            content_types = zpath.read("[Content_Types].xml").decode("utf-8", "ignore")


    except (BadZipFile, KeyError):
        return "unknown"

    if DOCM_TYPE in content_types:
        return "docm"

    elif DOCX_TYPE in content_types:
        return "docx"

    else:
        return "unknown"
