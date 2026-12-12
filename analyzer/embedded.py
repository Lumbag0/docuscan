import hashlib
from dataclasses import dataclass, field
from pathlib import PurePosixPath
from typing import List
from zipfile import ZipFile
from math import pow

EMBEDDINGS_PREFIX = "word/embeddings/"

# Number of leading bytes for magic-number match
HEAD_SIZE = 16

# Skip hashing entries larger than this to protect against zip-bombs
MAX_HASH_SIZE = 100 * (pow(1024, 2))

EXE_EXTS = {
    ".exe",
    ".dll",
    ".scr",
    ".com",
    ".msi",
    ".bat",
    ".cmd",
    ".ps1",
    ".vbs",
    ".vbe",
    ".js",
    ".jse",
    ".wsf",
    ".hta",
    ".lnk",
    ".jar",
    ".cpl"
}

MACRO_EXTS = {
    ".docm",
    ".xlsm",
    ".pptm",
    ".dotm",
    ".xlam"
}

MAGIC = [
    (b"MZ", "PE Executable", "HIGH"),
    (b"x7fELF", "ELF executable", "HIGH"),
    (b"#!", "Script", "HIGH"),
    (b"\xd0\xcf\x11\xe0\xa1\xb1\x1a\xe1", "OLE compund file", "MEDIUM"),
    (b"{\\rtf", "RTF document", "MEDIUM"),
    (b"PK\x03\x04", "ZIP / OOXML", "LOW"),
    (b"%PDF", "PDF", "LOW")
]

# The lower the number, the more severe
_RISK_ORDER = {"HIGH": 0, "MEDIUM": 1, "LOW": 2}

@dataclass
class EmbeddedFile:
    """
        Details about a file found under embeddings
    """
    path: str
    size: int
    kind: str = "Unknown"
    sha256: str = ""
    risk: str = "LOW"
    reasons: List[str] = field(default_factory=list)

    def _raise_risk(self, level: str, reason: str) -> None:
        """
            Record why something looks risky and increase risk level
            Level will only go up not down
        """
        self.reasons.append(reason)

        if _RISK_ORDER[level] < _RISK_ORDER[self.risk]:
            self.risk = level

def scan_embedded_objects(zpath: ZipFile) -> List[EmbeddedFile]:
    """
        Return every file under embeddings (most dangerous first)
    """
    found = []

    for info in zpath.infolist():
        # Skip any directory entries and anything outside embeddings
        if info.is_dir() or not info.filename.startswith(EMBEDDINGS_PREFIX):
            continue

        entry = EmbeddedFile(path=info.filename, size=info.file_size)
        ext = PurePosixPath(info.filename).suffix.lower()

        # Read file in chunks so big files are never fully in memory
        head = b""
        if info.file_size <= MAX_HASH_SIZE:
            digest = hashlib.sha256()
            with zpath.open(info) as fh:
                head = fh.read(HEAD_SIZE)
                digest.update(head)

                while chunk := fh.read(pow(1024, 2)):
                    digest.update(chunk)

            entry.sha256 = digest.hexdigest()

        else:
            entry.reasons.append("File too large to hash")

        # Identify real file type from files magic bytes
        for magic, kind, level in MAGIC:
            if head.startswith(magic):
                entry.kind = kind

                if level != "LOW":
                    entry._raise_risk(level, f"Content is a {kind}")

                break

        # Check the extension as an additional signal that something is up
        if ext in EXE_EXTS:
            entry._raise_risk("HIGH", f"Executable/script extension ({ext})")

        elif ext in MACRO_EXTS:
            entry._raise_risk("MEDIUM", f"Macro-enabled Office file ({ext})")

        # Call out any executable hiding behind a harmless extension
        if entry.risk == "HIGH" and ext not in EXE_EXTS and entry.kind != "Unknown":
            entry.reasons.append(f"Disguised: extension '{ext or 'none'}' does not match the content")

        found.append(entry)

    return sorted(found, key=lambda e: (_RISK_ORDER[e.risk], e.path))