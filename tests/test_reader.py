import unittest
from unittest.mock import patch, Mock
from streamlit.testing.v1 import AppTest
from reader.search import extract, rank, SAMPLE
from reader.client import ask


class ReaderTests(unittest.TestCase):
    def test_text(self):
        chunks = extract(SAMPLE.encode(), False)
        self.assertEqual(rank(chunks, "borrow books")[0][0], 2)
        self.assertFalse(rank(chunks, "zebra"))

    def test_ui(self):
        from pathlib import Path
        ui = AppTest.from_file(str(Path(__file__).resolve().parents[1] / "app.py")).run(timeout=30)
        self.assertFalse(ui.exception)
        self.assertIn("six books", ui.text[0].value)
        ui.text_input[0].set_value("zebra")
        ui.button[0].click().run()
        self.assertTrue(ui.info)

    @patch("reader.client.requests.post")
    def test_api(self, post):
        post.side_effect = [Mock(**{"json.return_value": obj}) for obj in
                            [{"id": 2}, {"processing_status": "completed"}, {"answer": {}}]]
        self.assertIn("answer", ask("http://localhost:8000", b"pdf", "Question"))
        self.assertEqual(post.call_args.kwargs["json"]["document_id"], 2)

    def test_presets(self):
        from pathlib import Path
        ui = AppTest.from_file(str(Path(__file__).resolve().parents[1] / "app.py")).run(timeout=30)
        for topic, expected in [("Opening hours", "9 am"), ("Study rooms", "two hours")]:
            ui.get("segmented_control")[0].set_value(topic).run()
            self.assertIn(expected, ui.text[0].value)

    def test_bounds(self):
        self.assertRaises(ValueError, extract, b"a" * (10 * 1024**2 + 1), False)
        self.assertRaises(ValueError, extract, b"word\n\n" * 3001, False)
        self.assertEqual(len(extract(b"word " * 141, False)), 2)
