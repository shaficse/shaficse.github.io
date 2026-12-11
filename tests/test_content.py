"""Regressions for the silent translation fallback and mixed publication statuses."""

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from build import validate_content
from render import validate_locales


class ContentChecks(unittest.TestCase):
    def test_translation_must_exist_and_have_text(self):
        for localized in ({"en": "Text"}, {"en": "Text", "ja": "  "}):
            with self.subTest(localized=localized), self.assertRaisesRegex(ValueError, "translation"):
                validate_locales({"talks": [{"title": localized}]})

    def test_unrecognized_publication_type_cannot_silently_disappear(self):
        data = {"papers": [{"id": "sample", "type": "unknown"}], "projects": [], "experience": []}
        with self.assertRaisesRegex(ValueError, "publication type"):
            validate_content(data)

    def test_duplicate_paper_id_cannot_overwrite_a_case_study(self):
        data = {"papers": [{"id": "sample"}, {"id": "sample"}], "projects": [], "experience": []}
        with self.assertRaisesRegex(ValueError, "Duplicate ID"):
            validate_content(data)


if __name__ == "__main__":
    unittest.main()
