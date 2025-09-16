import unittest

from rpg.basis import (Charakter, Kaffee, KaffeeZustand, Ort, Verbrauchsobjekt,
                       Werkzeug)


class TestOrt(unittest.TestCase):
    # Testet, ob ein Ort ohne Objekte korrekt "keine" anzeigt
    def test_untersuchen_ohne_objekte(self):
        ort = Ort("id1", "Testort", "Beschreibung")
        result = ort.untersuchen()
        self.assertIn("keine", result)

    # Testet, ob ein Ort mit Objekten diese im Text anzeigt
    def test_untersuchen_mit_objekten(self):
        ort = Ort("id1", "Testort", "Beschreibung")
        obj = Verbrauchsobjekt("Apfel", "Ein leckerer Apfel")
        ort.objekte.append(obj)
        result = ort.untersuchen()
        self.assertIn("Apfel", result)


class TestCharakter(unittest.TestCase):
    # Testet, ob ein Charakter ohne Inventar "nichts" trägt
    def test_untersuchen_ohne_inventar(self):
        c = Charakter("Held")
        result = c.untersuchen()
        self.assertIn("nichts", result)

    # Testet, ob ein Charakter mit Inventar dessen Inhalt anzeigt
    def test_untersuchen_mit_inventar(self):
        c = Charakter("Held")
        c.inventar.append(Verbrauchsobjekt("Buch", "Ein altes Buch"))
        result = c.untersuchen()
        self.assertIn("Buch", result)


class TestWerkzeug(unittest.TestCase):
    # Testet, ob die Haltbarkeit eines Werkzeugs beim Benutzen sinkt
    def test_benutzen_verringert_haltbarkeit(self):
        w = Werkzeug("Hammer", "Ein Werkzeug", haltbarkeit=2)
        text = w.benutzen()
        self.assertIn("Haltbarkeit übrig", text)
        self.assertEqual(w.haltbarkeit, 1)


class TestKaffee(unittest.TestCase):
    # Testet, ob frischer Kaffee die Balance erhöht
    def test_frischt_balance(self):
        c = Charakter("Held")
        kaffee = Kaffee(KaffeeZustand.FRISCH)
        text = kaffee.benutzen(c)
        self.assertIn("Energie", text)
        self.assertEqual(c.balance, 1)

    # Testet, ob verschütteter Kaffee die Balance senkt und aus Inventar entfernt wird
    def test_verschüttet_balance(self):
        c = Charakter("Held")
        kaffee = Kaffee(KaffeeZustand.VERSCHUETTET)
        c.inventar.append(kaffee)
        text = kaffee.benutzen(c)
        self.assertIn("verschüttest", text)
        self.assertEqual(c.balance, -1)
        self.assertNotIn(kaffee, c.inventar)


if __name__ == "__main__":
    unittest.main()
