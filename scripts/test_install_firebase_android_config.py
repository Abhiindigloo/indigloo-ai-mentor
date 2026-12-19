import json
import stat
import tempfile
import unittest
from pathlib import Path

from install_firebase_android_config import PACKAGE, install


class AndroidConfigTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.src = self.root / "download.json"
        self.dst = self.root / "google-services.json"
        self.project = "mentor-test-project"
        self.app = "1:123:android:example"

    def write(self, project=None, package=PACKAGE, app=None):
        self.src.write_text(json.dumps({
            "project_info": {"project_id": project or self.project},
            "client": [{"client_info": {
                "mobilesdk_app_id": app or self.app,
                "android_client_info": {"package_name": package},
            }}],
        }))

    def apply(self):
        install(self.src, self.dst, self.project, self.app)

    def test_valid_config_and_idempotent_retry(self):
        self.write()
        self.apply()
        self.apply()
        self.assertEqual(self.src.read_bytes(), self.dst.read_bytes())
        self.assertEqual(stat.S_IMODE(self.dst.stat().st_mode) & 0o077, 0)

    def test_wrong_project(self):
        self.write(project="other-project")
        with self.assertRaises(ValueError):
            self.apply()
        self.assertFalse(self.dst.exists())

    def test_wrong_package(self):
        self.write(package="co.example.other")
        with self.assertRaises(ValueError):
            self.apply()
        self.assertFalse(self.dst.exists())

    def test_wrong_app_id(self):
        self.write(app="1:456:android:other")
        with self.assertRaises(ValueError):
            self.apply()
        self.assertFalse(self.dst.exists())

    def test_preserve_existing_config(self):
        self.write()
        self.dst.write_bytes(b"existing")
        with self.assertRaises(ValueError):
            self.apply()
        self.assertEqual(self.dst.read_bytes(), b"existing")

    def test_invalid_json(self):
        self.src.write_text("not JSON")
        with self.assertRaises(ValueError):
            self.apply()
        self.assertFalse(self.dst.exists())


if __name__ == "__main__":
    unittest.main()
