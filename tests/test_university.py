import unittest

from rpg.university import Professor, UniversityWelt


class TestUniversityWelt(unittest.TestCase):
    # Testet: Initialisierung erstellt einen Studenten als Spieler
    def test_initialisierung(self):
        welt = UniversityWelt()
        welt.initialisieren()
        self.assertEqual(welt.spieler.name, "Student")

    # Testet: Siegbedingung, wenn Spieler Lehrbuch + Diplom hat und Balance >= 2
    def test_siegbedingung_bestanden(self):
        welt = UniversityWelt()
        welt.initialisieren()
        hoersaal = [o for o in welt.orte if o.id == "hoersaal"][0]
        welt.aktueller_ort = hoersaal
        welt.spieler.balance = 2

        # Lehrbuch und Diplom wird ins Inventar gelegt
        for ort in welt.orte:
            for obj in ort.objekte:
                if obj.name in ["Lehrbuch", "Diplom"]:
                    welt.spieler.inventar.append(obj)

        result = welt.check_siegbedingung()
        self.assertTrue(result)


class TestProfessor(unittest.TestCase):
    # Testet: Professor stellt Fragen und belohnt bei richtiger Antwort
    def test_frage_und_belohnung(self):
        prof = Professor()
        frage = prof.get_frage()
        self.assertIn("antwort", frage)

        from rpg.basis import Charakter

        student = Charakter("Student")

        before = student.balance
        prof.belohnen(student)
        self.assertEqual(student.balance, before + 1)


if __name__ == "__main__":
    unittest.main()
