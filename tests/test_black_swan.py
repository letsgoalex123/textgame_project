import unittest
from rpg.black_swan import BlackSwanWelt, Rivalin


class TestBlackSwanWelt(unittest.TestCase):
    # Testet, ob die Welt korrekt initialisiert wird (Startort und Spieler gesetzt)
    def test_initialisierung(self):
        welt = BlackSwanWelt()
        welt.initialisieren()
        self.assertIsNotNone(welt.aktueller_ort)
        self.assertEqual(welt.spieler.name, "Tänzerin")

    # Testet, ob ein BalanceObjekt die Balance des Spielers verändert
    def test_balance_objekt_wirkt(self):
        welt = BlackSwanWelt()
        welt.initialisieren()
        obj = welt.orte[0].objekte[0]
        vorher = welt.spieler.balance
        obj.benutzen(welt.spieler)
        self.assertNotEqual(welt.spieler.balance, vorher)


class TestRivalin(unittest.TestCase):
    # Testet, ob Rivalin eine Frage liefert und der Hinweis korrekt erzeugt wird
    def test_frage_und_hinweis(self):
        r = Rivalin()
        frage = r.get_frage()
        self.assertIn("frage", frage)
        hint = r.hinweis(frage["antwort"])
        self.assertTrue(hint.startswith(frage["antwort"][0]))


if __name__ == "__main__":
    unittest.main()

