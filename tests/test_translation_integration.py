import sys
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import manage


class TranslationTests(unittest.TestCase):

    def setUp(self):
        terminal = patch("sys.stdin.isatty", return_value=True)
        terminal.start()
        self.addCleanup(terminal.stop)

        self.translations = {
            "en": "Sunday Worship",
            "fr": "Culte du dimanche",
            "sw": "Ibada ya Jumapili"
        }

    def test_manual_translation(self):
        with patch("builtins.input", side_effect=[
            "1", "Sunday Worship",
            "Culte du dimanche",
            "Ibada ya Jumapili"
        ]):
            result = manage.language_fields(("title",))

        self.assertEqual(
            result["en"]["title"], "Sunday Worship"
        )

    def test_automatic_translation(self):
        with patch(
            "translation.translate_all",
            return_value=self.translations
        ):
            with patch("builtins.input", side_effect=[
                "2", "Sunday Worship", "", "", "", "y"
            ]):
                result = manage.language_fields(("title",))

        for lang, text in self.translations.items():
            self.assertEqual(result[lang]["title"], text)

    def test_manual_correction(self):
        with patch(
            "translation.translate_all",
            return_value=self.translations
        ):
            with patch("builtins.input", side_effect=[
                "2", "Sunday Worship",
                "", "Culte dominical", "", "y"
            ]):
                result = manage.language_fields(("title",))

        self.assertEqual(
            result["fr"]["title"], "Culte dominical"
        )

    def test_translation_rejection(self):
        with patch(
            "translation.translate_all",
            return_value=self.translations
        ):
            with patch("builtins.input", side_effect=[
                "2", "Sunday Worship", "", "", "", "n"
            ]):
                with self.assertRaises(ValueError):
                    manage.language_fields(("title",))

    def test_translation_failure_fallback(self):
        with patch(
            "translation.translate_all",
            side_effect=RuntimeError("Engine unavailable")
        ):
            with patch("builtins.input", side_effect=[
                "2", "Sunday Worship", "",
                "Culte du dimanche",
                "Ibada ya Jumapili"
            ]):
                result = manage.language_fields(("title",))

        for lang, text in self.translations.items():
            self.assertEqual(result[lang]["title"], text)

    def test_cancel_translation(self):
        with patch("builtins.input", side_effect=[
            "2", "/cancel"
        ]):
            with self.assertRaises(ValueError):
                manage.language_fields(("title",))


if __name__ == "__main__":
    unittest.main(verbosity=2)
