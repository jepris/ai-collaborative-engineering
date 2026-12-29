"""Run from test-sementara/jarvis-mvp: python -m unittest tests.test_gemini -v"""
import io
import json
import unittest
import urllib.error
from unittest.mock import patch

from jarvis.commands import handle_command

KEY = {"GEMINI_API_KEY": "kunci-palsu"}


def reply(data):
    return io.BytesIO(json.dumps(data).encode())


@patch("jarvis.gemini.urllib.request.urlopen")
class GeminiTest(unittest.TestCase):
    @patch.dict("os.environ", KEY)
    def test_unknown_command_goes_to_gemini(self, urlopen):
        urlopen.return_value = reply({"candidates": [{"content": {"parts": [
            {"text": "berpikir", "thought": True}, {"text": "Jakarta, Master."}]}}]})
        self.assertEqual(handle_command("Apa ibu kota Indonesia?"), "Jakarta, Master.")
        request = urlopen.call_args.args[0]
        self.assertIn(b"Apa ibu kota Indonesia?", request.data)
        self.assertNotIn("kunci-palsu", request.full_url)

    @patch.dict("os.environ", KEY)
    def test_fixed_and_empty_commands_stay_local(self, urlopen):
        handle_command("Siapa gua?")
        handle_command("  ")
        urlopen.assert_not_called()

    @patch.dict("os.environ", {"GEMINI_API_KEY": ""})
    def test_without_key_stays_local(self, urlopen):
        self.assertIn("belum dikenali", handle_command("Apa ibu kota Indonesia?"))
        urlopen.assert_not_called()

    @patch.dict("os.environ", KEY)
    def test_failures_become_messages(self, urlopen):
        for code, expected in ((429, "batas pemakaian"), (403, "GEMINI_API_KEY"), (404, "Kode 404")):
            with self.subTest(code):
                urlopen.side_effect = urllib.error.HTTPError("url", code, "x", {}, None)
                self.assertIn(expected, handle_command("cuaca"))
        urlopen.side_effect = TimeoutError()
        self.assertIn("tidak bisa dihubungi", handle_command("cuaca"))
        urlopen.side_effect = None
        urlopen.return_value = reply({"promptFeedback": {"blockReason": "SAFETY"}})
        self.assertIn("tidak memberi jawaban", handle_command("cuaca"))


if __name__ == "__main__":
    unittest.main()
