"""
    Class that extracts properties of the passed file
"""
from hashlib import file_digest
import xml.etree.ElementTree as ET
from utils import print_info

class Properties:
    properties={}

    file_bytes = None
    opened_zip = None

    def __init__(self, file_bytes, opened_zip):
        self.file_bytes = file_bytes
        self.opened_zip = opened_zip

    def _generate_hash(self) -> str:
        """
            Generate a SHA256 hash of the file
        """
        return file_digest(self.file_bytes, "sha256").hexdigest()

    def extract_properties(self) -> dict:
        """
            Extract the properties of the file by iterating through the elements in "core".
            If the data within is not None, the key and data are added to the dictionary and returned
        """
        self.properties['hash'] = self._generate_hash()

        try:
            core = ET.fromstring(self.opened_zip.read("docProps/core.xml"))

            for element in core:
                key = element.tag.split("}")[-1]
                data = element.text

                if data is not None:
                    self.properties[key] = data
        except KeyError as error:
            print_info("'docProps/core.xml' does not exist in the word document, cannot extract common properties...")
            return None

        return self.properties