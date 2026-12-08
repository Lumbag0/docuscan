"""
    Extract VBA macros from the DOCM file
"""
from oletools.olevba import VBA_Parser
from utils import print_info

def extract_macros(docm_file):
    """
        Extracts macros from the document using VBA parser
        If found, store the name of the function as the key and the code as the content
        If no macros are found, then None is returned
    """
    extracted_macros = {}
    parser = VBA_Parser(docm_file)
    if parser.detect_vba_macros():
        for (_, _, name, code) in parser.extract_all_macros():
            extracted_macros[name] = code
        return extracted_macros
    else:
        print_info("No Macros Detected")
        return None