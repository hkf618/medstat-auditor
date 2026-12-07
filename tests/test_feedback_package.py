import hashlib
import io
import json
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[1]
URL = "https://medstat-auditor-feedback.neighborlyseal.chatgpt.site/"
COMMANDS = ("纠正这条判断", "补报一个漏检")


class FeedbackPackage(unittest.TestCase):
    def test_installer_and_feedback(self):
        manifest = json.loads((ROOT / "MANIFEST.json").read_text(encoding="utf8"))
        version = manifest["version"]
        archive = ROOT / "packages" / ("MedStat_Auditor_WorkBuddy_" + version.replace(".", "_") + ".zip")
        with ZipFile(archive) as installer:
            expected = {item["path"] for item in manifest["files"]}
            self.assertEqual(set(installer.namelist()), expected | {"MANIFEST.json"})
            self.assertEqual(installer.read("MANIFEST.json"), (ROOT / "MANIFEST.json").read_bytes())
            for item in manifest["files"]:
                contents = installer.read(item["path"])
                self.assertEqual(contents, (ROOT / item["path"]).read_bytes())
                self.assertEqual(hashlib.sha256(contents).hexdigest(), item["sha256"])
                if item["path"].endswith(".docx"):
                    with ZipFile(io.BytesIO(contents)) as doc:
                        paragraphs = ET.fromstring(doc.read("word/document.xml"))
                        final = paragraphs.findall(".//{*}body/{*}p")[-1]
                        footer = "".join(final.itertext())
                        self.assertTrue(all(cmd in footer for cmd in COMMANDS))
                        links = ET.fromstring(doc.read("word/_rels/document.xml.rels"))
                        self.assertIn(URL, [rel.get("Target") for rel in links])
            entry = installer.read("medstat-auditor/SKILL.md").decode()
            self.assertIn("version: " + version, entry)
            self.assertTrue(all(cmd in entry for cmd in COMMANDS))
            self.assertIn(URL, entry)
