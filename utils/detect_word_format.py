from zipfile import ZipFile, BadZipFile

OLE_MAGIC = b"\xD0\xCF\x11\xE0\xA1\xB1\x1A\xE1"
ZIP_MAGIC = b"PK\x03\x04"

DOCX_TYPE = "wordprocessingml.document.main+xml"
DOCM_TYPE = "document.macroEnabled.main+xml"

def detect_word_format(file_bytes, file_opened):
    header = file_bytes.read(8)

    if header.startswith(ZIP_MAGIC):
        return _check_ooxml(file_opened)

def _check_ooxml(file_opened):
    try:
        content_types = file_opened.read("[Content_Types].xml").decode("utf-8", "ignore")

    except (BadZipFile, KeyError):
        return "unknown"

    if DOCM_TYPE in content_types:
        return "docm"

    elif DOCX_TYPE in content_types:
        return "docx"

    else:
        return "unknown"
