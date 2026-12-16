import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from io import BytesIO

from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import image_manager as manager


class ImageManagerTests(unittest.TestCase):

    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)

        self.root = Path(self.temp.name) / "website"
        self.archive = Path(self.temp.name) / "archive"

        (self.root / "images").mkdir(parents=True)
        self.archive.mkdir()

        for name, value in (
            ("ROOT", self.root),
            ("ARCHIVE", self.archive),
        ):
            patcher = patch.object(manager, name, value)
            patcher.start()
            self.addCleanup(patcher.stop)

        self.used = self.root / "images/used.webp"
        self.unused = self.root / "images/unused.webp"

        Image.new("RGB", (100, 100), "blue").save(self.used)
        Image.new("RGB", (100, 100), "red").save(self.unused)

        (self.root / "index.html").write_text(
            '<img src="images/used.webp">',
            encoding="utf-8"
        )

    def test_image_audit(self):
        used, unused = manager.audit()

        self.assertIn(self.used, used)
        self.assertIn(self.unused, unused)
        self.assertNotIn(self.used, unused)

    def test_checksum(self):
        copy = self.archive / "copy.webp"
        copy.write_bytes(self.used.read_bytes())

        self.assertEqual(
            manager.checksum(self.used),
            manager.checksum(copy)
        )

    def test_optimization(self):
        with patch(
            "builtins.input",
            side_effect=[
                str(self.used),
                "optimized.webp"
            ]
        ), patch.object(manager, "apply_changes") as apply:

            manager.optimize_image()

        changes = apply.call_args.args[0]

        self.assertIn("images/optimized.webp", changes)

        with Image.open(
            BytesIO(changes["images/optimized.webp"])
        ) as image:
            self.assertEqual(image.format, "WEBP")

    def test_overwrite_blocked(self):
        with patch(
            "builtins.input",
            side_effect=[
                str(self.used),
                "used.webp"
            ]
        ):
            with self.assertRaises(ValueError):
                manager.optimize_image()

    def test_archive(self):
        with patch(
            "builtins.input",
            side_effect=["1", "y"]
        ), patch.object(manager, "apply_changes") as apply:

            manager.archive_unused()

        archived = self.archive / "images/unused.webp"

        self.assertTrue(archived.exists())

        self.assertEqual(
            manager.checksum(self.unused),
            manager.checksum(archived)
        )

        apply.assert_called_once_with({
            "images/unused.webp": None
        })

    def test_archive_cancellation(self):
        with patch(
            "builtins.input",
            side_effect=["1", "n"]
        ), patch.object(manager, "apply_changes") as apply:

            manager.archive_unused()

        apply.assert_not_called()

        self.assertTrue(self.unused.exists())
        self.assertFalse(
            (self.archive / "images/unused.webp").exists()
        )

    def test_restore(self):
        archived = self.archive / "images/restored.webp"
        archived.parent.mkdir()
        archived.write_bytes(self.used.read_bytes())

        with patch(
            "builtins.input",
            return_value="1"
        ), patch.object(manager, "apply_changes") as apply:

            manager.restore_image()

        apply.assert_called_once_with({
            "images/restored.webp": archived.read_bytes()
        })

        self.assertTrue(archived.exists())

    def test_restore_overwrite_blocked(self):
        archived = self.archive / "images/used.webp"
        archived.parent.mkdir()
        archived.write_bytes(self.used.read_bytes())

        with patch(
            "builtins.input",
            return_value="1"
        ):
            with self.assertRaises(ValueError):
                manager.restore_image()


if __name__ == "__main__":
    unittest.main(verbosity=2)
