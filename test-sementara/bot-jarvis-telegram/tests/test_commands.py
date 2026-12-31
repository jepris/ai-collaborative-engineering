"""Run from test-sementara/bot-jarvis-telegram: python -m unittest tests.test_commands -v"""
import unittest
from unittest.mock import patch

from commands import handle_command


@patch.dict("os.environ", {"GEMINI_API_KEY": ""})  # keep these tests off the network
class HandleCommandTest(unittest.TestCase):
    def check(self, expected, *phrases):
        for phrase in phrases:
            with self.subTest(phrase):
                self.assertIn(expected, handle_command(phrase))

    def test_who_am_i(self):
        self.check("Anda adalah", "Siapa gua?", "siapa gue", "Siapa gwa", "Siapa guwa?", "Siapa saya?",
                   "aku siapa", "Halo Jarvis, siapa gua?")

    def test_greeting(self):
        self.check("siap membantu", "Halo Jarvis", "Hallo, Jarfis!", "Hello Jervis", "Hai Jarvis")

    def test_who_are_you(self):
        self.check("Saya Jarvis", "Siapa kamu?", "Kamu siapa?", "siapa jarvis", "Jarvis, siapa kamu?")

    def test_unknown(self):
        self.check("belum dikenali", "", "Jarvis, jam berapa?", "siapa presiden Indonesia", "siapa sayang", "halo dunia")


if __name__ == "__main__":
    unittest.main()
