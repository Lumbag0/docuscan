"""
    Identifiy external relationships within the word document
"""
import xml.etree.ElementTree as ET

class Relationships:
    opened_file = None
    ext_relationships = []

    def __init__(self, opened_file):
        self.opened_file = opened_file

    def extract_external_urls(self):
        try:
            core = ET.fromstring(self.opened_file.read("word/_rels/document.xml.rels"))

            for element in core:
                type = str(element.attrib["Type"]).split("/")[-1]
                target_mode = str(element.attrib.get("TargetMode")).lower()

                if type == "hyperlink" and target_mode == "external":
                    # Obtain the URL and defang it by replacing HTTP with hxxp and replacing every . with [.]
                    url = str(element.attrib.get("Target")).replace("http", "hxxp").replace(".", "[.]")
                    self.ext_relationships.append(url)

        except KeyError as error:
            return None

        if self.ext_relationships.count == 0:
            return None

        return self.ext_relationships