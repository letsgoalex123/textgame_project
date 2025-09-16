"""
University-Welt des Adventure Games.

Der Spieler sammelt Objekte, beantwortet Professorfragen und erreicht
im Hörsaal das Finale, wo sich entscheidet, ob er besteht.
"""

import random

from colorama import Fore, Style

from rpg.basis import (Charakter, Kaffee, KaffeeZustand, Objekt, ObjektFactory,
                       Ort, QuizNPC, Welt)


class BalanceObjekt(Objekt):
    """
    Ein Objekt, das die Balance beeinflusst.

    +1 = fleißig (hilft beim Bestehen), -1 = chaotisch (erschwert das Bestehen).
    """

    def __init__(self, name: str, beschreibung: str, effekt: int = 0):
        """
        Initialisiert ein Balance-Objekt.

        Args:
            name (str): Name des Objekts.
            beschreibung (str): Textbeschreibung des Objekts.
            effekt (int): Einfluss auf die Balance (+1 oder -1).
        """
        assert (
            isinstance(name, str) and name
        ), "Name des BalanceObjekts muss ein nicht-leerer String sein."
        assert (
            isinstance(beschreibung, str) and beschreibung
        ), "Beschreibung muss ein nicht-leerer String sein."
        assert isinstance(effekt, int), "Effekt muss ein Integer sein."
        super().__init__(name, beschreibung)
        self.effekt = effekt

    def benutzen(self, charakter: Charakter = None) -> str:
        """
        Verwendet das Objekt und verändert die Balance des Spielers.

        Args:
            charakter (Charakter): Der Spielercharakter.

        Returns:
            str: Rückmeldung über die Auswirkung.
        """
        assert (
            charakter is not None
        ), "Ein BalanceObjekt kann nur mit einem Charakter benutzt werden."
        charakter.balance += self.effekt
        seite = "Jahrgangsbester" if self.effekt > 0 else "Partykind"
        return f"Du benutzt {self.name}. Du fühlst dich eher wie ein {seite}. (Balance: {charakter.balance})"

    def to_dict(self):
        """Serialisiert das Objekt in ein Dictionary."""
        data = super().to_dict()
        data["effekt"] = self.effekt
        return data


class UniversityWelt(Welt):
    """
    Die Welt der Universität.

    Der Spieler bewegt sich zwischen Hörsaal, Bibliothek, Mensa,
    Labor und Wohnheim. Ziel ist es, im Hörsaal zu bestehen.
    """

    def initialisieren(self):
        """Erzeugt alle Orte, Objekte, den Spieler und den Professor."""
        # Orte mit IDs
        hoersaal = Ort(
            "hoersaal",
            Fore.YELLOW + "Hörsaal" + Style.RESET_ALL,
            "Der große Hörsaal mit langen Reihen, in dem die Prüfungen geschrieben werden.",
        )
        bibliothek = Ort(
            "bibliothek",
            Fore.CYAN + "Bibliothek" + Style.RESET_ALL,
            "Ein stiller Ort voller Bücher, Wissen.",
        )
        mensa = Ort(
            "mensa",
            Fore.GREEN + "Mensa" + Style.RESET_ALL,
            "Hier riecht es nach Mittagessen, Studierende sitzen an vielen Tischen.",
        )
        labor = Ort(
            "labor",
            Fore.MAGENTA + "Labor" + Style.RESET_ALL,
            "Ein heller Raum voller Geräte, Kabel und flackernder Monitore.",
        )
        wohnheim = Ort(
            "wohnheim",
            Fore.WHITE + "Wohnheim" + Style.RESET_ALL,
            "Dein Zimmer im Studentenwohnheim, klein und unaufgeräumt.",
        )

        # Nachbarn sind hier verbunden
        hoersaal.nachbarn = {"westen": bibliothek, "sueden": mensa}
        bibliothek.nachbarn = {"osten": hoersaal, "sueden": labor}
        mensa.nachbarn = {"norden": hoersaal, "westen": labor}
        labor.nachbarn = {"norden": bibliothek, "osten": mensa, "sueden": wohnheim}
        wohnheim.nachbarn = {"norden": labor}

        # Objekte
        lehrbuch = BalanceObjekt(
            "Lehrbuch", "Ein dickes Buch voller wichtiger Inhalte.", effekt=+1
        )
        diplom = BalanceObjekt(
            "Diplom", "Das Diplom – dein Beweis für den Abschluss!", effekt=0
        )
        laptop = BalanceObjekt(
            "Laptop", "Hilft beim Lernen, wenn er funktioniert.", effekt=+1
        )
        spickzettel = BalanceObjekt(
            "Spickzettel", "Ein heimlicher Zettel mit Antworten.", effekt=-1
        )

        # Kaffee ist immer fest in der Mensa
        kaffee = Kaffee(KaffeeZustand.FRISCH)
        mensa.objekte.append(kaffee)

        # Zufällige Verteilung der restlichen Objekte
        objekte = [lehrbuch, diplom, laptop, spickzettel]
        orte = [hoersaal, bibliothek, labor, wohnheim]
        random.shuffle(objekte)
        random.shuffle(orte)

        for ort, obj in zip(orte, objekte):
            ort.objekte.append(obj)

        # Spieler
        self.spieler = Charakter(name="Student")
        self.spieler.balance = 0
        self.aktueller_ort = wohnheim

        # Orte werden hier gespeichert
        self.orte = [hoersaal, bibliothek, mensa, labor, wohnheim]

        # Professor wird hinzugefügt
        self.professor = Professor()

    def check_siegbedingung(self):
        """
        Prüft, ob der Spieler das Spiel gewonnen oder verloren hat.

        Rückgabe:
            bool: True, wenn das Spiel zu Ende ist, sonst False.
        """
        assert self.spieler is not None, "Kein Spieler in der Welt vorhanden."
        assert self.aktueller_ort is not None, "Kein aktueller Ort gesetzt."

        if self.aktueller_ort.id == "hoersaal":
            inventar_namen = [obj.name for obj in self.spieler.inventar]
            if "Lehrbuch" in inventar_namen and "Diplom" in inventar_namen:
                balance = self.spieler.balance
                if balance >= 2:
                    print(
                        "\n Du überzeugst den Professor mit deinem Wissen und schaffst den besten Abschluss! "
                    )
                    return True
                elif balance <= -2:
                    print(
                        "\n Du schummelst dich irgendwie durch! Bestanden, aber ohne Glanz."
                    )
                    return True
                else:
                    print(
                        "\n Der Professor merkt, dass du nicht genug weißt! Du fällst durch :("
                    )
                    return True
        return False

    @classmethod
    def from_dict(cls, daten: dict):
        """
        Rekonstruiert eine gespeicherte University-Welt aus einem Dictionary.

        Args:
            daten (dict): Gespeicherte Daten.

        Returns:
            UniversityWelt: Die rekonstruierte Welt.
        """
        assert isinstance(
            daten, dict
        ), "Die geladenen Daten müssen ein Dictionary sein."
        welt = cls()
        welt.initialisieren()

        # Spieler wiederherstellen
        spieler_daten = daten.get("spieler", {})
        assert isinstance(
            spieler_daten, dict
        ), "Spieler-Daten fehlen oder sind fehlerhaft."
        welt.spieler._name = spieler_daten.get("name", "Student")
        welt.spieler.balance = spieler_daten.get("balance", 0)

        # Inventar rekonstruieren
        welt.spieler.inventar = [
            ObjektFactory.from_dict(obj) for obj in spieler_daten.get("inventar", [])
        ]

        # Aktueller Ort (über ID)
        ort_id = daten.get("aktueller_ort")
        for ort in welt.orte:
            if ort.id == ort_id:
                welt.aktueller_ort = ort
                break
        assert welt.aktueller_ort is not None, f"Kein Ort mit ID {ort_id} gefunden."

        # Objekte in Orten rekonstruieren
        for ort_daten in daten.get("orte", []):
            for ort in welt.orte:
                if ort.id == ort_daten["id"]:
                    ort.objekte = [
                        ObjektFactory.from_dict(obj)
                        for obj in ort_daten.get("objekte", [])
                    ]

        return welt


class Professor(QuizNPC):
    """
    Professor-NPC, der Fragen stellt und die Balance des Spielers beeinflusst.

    Richtig beantwortet → Balance +1.
    Falsch beantwortet → Balance -1.
    """

    def __init__(self):
        """Initialisiert den Professor mit einer Fragenliste."""
        fragen = [
            {
                "frage": "Wie viele ECTS-Punkte hat ein typisches Bachelorstudium in Europa?",
                "antwort": "180",
            },
            {
                "frage": "Welches Wort beschreibt die Abschlussarbeit an der Uni?",
                "antwort": "thesis",
            },
            {
                "frage": "Wie nennt man die Prüfungsphase am Semesterende?",
                "antwort": "klausurenphase",
            },
        ]
        super().__init__(name="Professor", fragen=fragen)

    def bestrafen(self, spieler):
        """
        Strafe bei falscher Antwort.

        Args:
            spieler (Charakter): Der Spielercharakter.
        """
        assert isinstance(spieler, Charakter), "Nur Charaktere können bestraft werden."
        spieler.balance -= 1
        print(" Der Professor schüttelt streng den Kopf. (Balance -1)")

    def belohnen(self, spieler):
        """
        Belohnung bei richtiger Antwort.

        Args:
            spieler (Charakter): Der Spielercharakter.
        """
        spieler.balance += 1
        print(" Der Professor nickt anerkennend. (Balance +1)")
