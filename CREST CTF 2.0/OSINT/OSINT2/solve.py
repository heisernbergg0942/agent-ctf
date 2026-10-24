#!/usr/bin/env python3
"""Recover Papertrail's flag from the authentic authors' DOCX metadata."""

import base64
from pathlib import Path
from xml.etree import ElementTree as ET
from zipfile import ZipFile

HERE = Path(__file__).resolve().parent
DOCS = HERE / "extracted" / "files"
NS = {"dc": "http://purl.org/dc/elements/1.1/"}

fragments = []
for document in DOCS.glob("doc_*.docx"):
    with ZipFile(document) as archive:
        core = ET.fromstring(archive.read("docProps/core.xml"))
    if core.findtext("dc:creator", namespaces=NS) != "R. Chen":
        continue
    description = core.findtext("dc:description", default="", namespaces=NS)
    if not description.startswith("frag="):
        continue
    # The visible title establishes the intended fragment order.
    with ZipFile(document) as archive:
        xml = archive.read("word/document.xml").decode("utf-8")
    memo_number = int(xml.split("Internal Memo #", 1)[1].split("<", 1)[0])
    fragments.append((memo_number, document.name, description.removeprefix("frag=")))

fragments.sort()
encoded = "".join(fragment for _, _, fragment in fragments)
flag = base64.b64decode(encoded).decode("ascii")

for number, name, _ in fragments:
    print(f"[+] trusted: Memo #{number} ({name}, author R. Chen)")
print(f"[+] FLAG: {flag}")
