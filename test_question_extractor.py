import unittest

from academic.question_extractor import extract_questions


class QuestionExtractorTests(unittest.TestCase):

    def test_extracts_multiple_questions(self):
        text = (
            "[PAGE 1]\n"
            "1. Define encryption.\n"
            "2. Explain authentication.\n"
            "[PAGE 2]\n"
            "3. Define network security."
        )

        results = extract_questions(text)

        self.assertEqual(len(results), 3)

    def test_preserves_multiline_questions(self):
        text = (
            "[PAGE 1]\n"
            "1. Explain computer security.\n"
            "Give two examples."
        )

        results = extract_questions(text)

        self.assertIn("Give two examples.", results[0]["question_text"])

    def test_preserves_source_page(self):
        text = "[PAGE 3]\n1. Define cybersecurity."

        results = extract_questions(text)

        self.assertEqual(results[0]["source_page"], 3)

    def test_returns_empty_list_without_questions(self):
        text = "[PAGE 1]\nThese are lecture notes."

        self.assertEqual(extract_questions(text), [])

    def test_rejects_non_string_input(self):
        with self.assertRaises(ValueError):
            extract_questions(None)


if __name__ == "__main__":
    unittest.main()
