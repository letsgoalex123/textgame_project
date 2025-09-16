import io
import unittest
from unittest.mock import patch

from rpg import main


class TestMain(unittest.TestCase):
    # Testet: Black Swan Spiel starten und direkt mit "ende" beenden
    @patch("builtins.input", side_effect=["1", "ende"])
    @patch("sys.stdout", new_callable=io.StringIO)
    def test_start_black_swan_and_quit(self, mock_stdout, mock_input):
        main.starten()
        output = mock_stdout.getvalue()
        self.assertIn("Black Swan", output)

    # Testet: University Spiel starten und direkt mit "ende" beenden
    @patch("builtins.input", side_effect=["2", "ende"])
    @patch("sys.stdout", new_callable=io.StringIO)
    def test_start_university_and_quit(self, mock_stdout, mock_input):
        main.starten()
        output = mock_stdout.getvalue()
        self.assertIn("Universität", output)

    # Testet: Hinweis-Funktion (erste Buchstaben sichtbar, Länge gleich)
    def test_get_hint(self):
        hint = main.get_hint("antwort")
        self.assertTrue(hint.startswith("a"))
        self.assertEqual(len(hint), len("antwort"))


if __name__ == "__main__":
    unittest.main()
