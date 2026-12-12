# docuscan
Python based docx/docm static analyzer created for CS-4910's course project.
Nothing in the document is ever opened or executed.

## Features
- **Metadata**: Extract document properties (author, timestamps, etc.).
- **External URLs**: Extract external relationships and prints them defanged
- **Macros**: Extract full source code of every VBA module, detecting suspicious behavior such as auto-run, entry points, suspect keywords, IoCs, and encoded strings using [oletools](https://github.com/decalage2/oletools), and assigns a hueristic risk rating (NONE, LOW, MEDIUM, HIGH).
- **Embedded Files**: Lists files found under `word/embeddings/` with their SHA-256 hash, identifies the real file type from its contents (rather than name), and assigns a risk rating from the content type and extension. The tool also flags and executables disguised behind harmless extensions
- **safe output**: All untrusted text (macro code, filenames, properties) are sanitized before output. This allows control characters and escape sequences to be shown literally rather than being interpreted by the terminal
## Limitations
- Heavily obfuscated macros can score low ratings despite being dangerous
- ActiveX controls and other hiding places outside `word/embeddings/` are not inspected
- Defanging only occurs for external relationships but not on URLs in other categories
## Future Works
- Automated hash upload to virustotal to check for known malicious files
- Finer tune arguments so the user can customize what they want to scan for
- Analysis of text in the word document itself
## How to Install
### 1. Install Dependencies
```bash
pip3 install -r docuscan/requirements.txt
```
### 2. Run the program
```bash
python3 docuscan/docuscan.py suspect_word_file.docx
```
