"""
Black Swan Spielwelt.

Enthält:
- BalanceObjekt: beeinflusst die Balance des Spielers (Weißer vs. Schwarzer Schwan).
- BlackSwanWelt: zentrale Welt mit Orten, Objekten und Spiellogik.
- Rivalin: Quiz-NPC, der Fragen stellt und die Balance verändert.
"""

import random

from colorama import Fore, Style

from rpg.basis import (Charakter, Kaffee, KaffeeZustand, Objekt, ObjektFactory,
                       Ort, QuizNPC, Welt)


class BalanceObjekt(Objekt):
    """
    Objekt, das die Balance des Charakters beeinflusst.

    Attribute:
        effekt (int): +1 = Weißer Schwan, -1 = Schwarzer Schwan.
    """

    def __init__(self, name: str, beschreibung: str, effekt: int = 0):
        """
        Erstellt ein BalanceObjekt.

        Args:
            name (str): Name des Objekts.
            beschreibung (str): Beschreibung des Objekts.
            effekt (int): Einfluss auf die Balance (+1 oder -1).
        """
        assert isinstance(name, str) and name, "Name muss ein nicht-leerer String sein."
        assert (
            isinstance(beschreibung, str) and beschreibung
        ), "Beschreibung muss ein nicht-leerer String sein."
        assert isinstance(effekt, int), "Effekt muss ein Integer sein."
        super().__init__(name, beschreibung)
        self.effekt = effekt

    def benutzen(self, charakter: Charakter = None) -> str:
        """
        Benutzt das Objekt und verändert die Balance des Charakters.

        Args:
            charakter (Charakter): Der Spielercharakter.

        Returns:
            str: Nachricht über die Wirkung.
        """
        assert (
            charakter is not None
        ), "Ein BalanceObjekt benötigt einen Charakter zum Benutzen."
        assert hasattr(
            charakter, "balance"
        ), "Charakter muss eine Balance-Eigenschaft haben."
        balance_vorher = charakter.balance
        charakter.balance += self.effekt
        balance_nachher = charakter.balance
        assert (
            balance_nachher == balance_vorher + self.effekt
        ), "Balanceänderung fehlgeschlagen."
        seite = "Weißer Schwan" if self.effekt > 0 else "Schwarzer Schwan"
        return f"Du benutzt {self.name}. Du fühlst dich dem {seite} näher. (Balance: {charakter.balance})"

    def to_dict(self):
        """
        Wandelt das Objekt in ein Dictionary für die Serialisierung um.

        Returns:
            dict: Objekt-Daten.
        """
        data = super().to_dict()
        data["effekt"] = self.effekt
        return data


class BlackSwanWelt(Welt):
    """
    Die spezielle Black Swan Spielwelt.

    Enthält Orte, Balance-Objekte, den Spieler und die Rivalin.
    """

    def initialisieren(self):
        """
        Initialisiert die Spielwelt mit Orten, Objekten, Spieler und Rivalin.
        """
        # Orte anlegen
        studio = Ort(
            "studio",
            Fore.CYAN + "Ballettstudio" + Style.RESET_ALL,
            "Ein Raum voller Spiegel, Ballettstangen und im Hintergrund hört man ein Klavier spielen.",
        )
        backstage = Ort(
            "backstage",
            Fore.MAGENTA + "Hinterbühne" + Style.RESET_ALL,
            "Dunkles Licht, Kostüme hängen an Stangen, ein Wispern liegt in der Luft.",
        )
        buehne = Ort(
            "buehne",
            Fore.YELLOW + "Bühne" + Style.RESET_ALL,
            "Die große Bühne mit schweren roten Vorhängen, bereit für die letzte Aufführung.",
        )
        wohnung = Ort(
            "wohnung",
            Fore.WHITE + "Wohnung" + Style.RESET_ALL,
            "Ein kleiner, erdrückender Raum mit abblätternder Tapete und einem rissigen Spiegel.",
        )
        flur = Ort(
            "flur",
            Fore.BLUE + "Flur" + Style.RESET_ALL,
            "Schmal und endlos, gesäumt von Spiegeln, die verzerrte Bilder zurückwerfen.",
        )
        garderobe = Ort(
            "garderobe",
            Fore.GREEN + "Garderobe" + Style.RESET_ALL,
            "Ein enger Raum voller Make-up, Federn und Kostüme.",
        )
        traumwelt = Ort(
            "traumwelt",
            Fore.RED + "Traumwelt" + Style.RESET_ALL,
            "Ein surrealer Ort, an dem Realität und Illusion verschwimmen.",
        )

        # Räume werden verbunden
        studio.nachbarn = {"osten": backstage, "sueden": flur}
        backstage.nachbarn = {"westen": studio, "osten": buehne, "sueden": garderobe}
        buehne.nachbarn = {"westen": backstage}
        wohnung.nachbarn = {"norden": flur}
        flur.nachbarn = {"norden": studio, "sueden": wohnung}
        garderobe.nachbarn = {"norden": backstage, "osten": traumwelt}
        traumwelt.nachbarn = {"westen": garderobe}

        # Balance-Objekte
        schuhe = BalanceObjekt(
            "Schuhe", "Abgetragene Ballettschuhe, schwer von Bedeutung.", effekt=-1
        )
        feder = BalanceObjekt(
            "Feder", "Eine einzelne schwarze Feder, weich und beunruhigend.", effekt=-1
        )
        maske = BalanceObjekt(
            "Maske", "Eine rissige Maske, die mehr verbirgt als sie zeigt.", effekt=-1
        )

        notenblatt = BalanceObjekt(
            "Notenblatt", "Noten für eine zarte, fragile Melodie.", effekt=+1
        )
        rose = BalanceObjekt(
            "Rose", "Eine weiße Rose, rein, aber bereits am Welken.", effekt=+1
        )
        kleid = BalanceObjekt(
            "Weißes Kleid", "Ein schimmerndes Kostüm, Symbol der Unschuld.", effekt=+1
        )

        # Kaffee als besonderes Objekt
        kaffee = Kaffee(KaffeeZustand.FRISCH)

        # Zufällige Verteilung
        objekte = [schuhe, feder, maske, notenblatt, rose, kleid, kaffee]
        orte = [garderobe, backstage, wohnung, studio, flur, traumwelt]
        random.shuffle(objekte)
        random.shuffle(orte)
        for ort, obj in zip(orte, objekte):
            ort.objekte.append(obj)

        # Spieler
        self.spieler = Charakter(name="Tänzerin")
        self.spieler.balance = 0
        self.aktueller_ort = wohnung

        # Orte werden gespeichert
        self.orte = [studio, backstage, buehne, wohnung, flur, garderobe, traumwelt]

        # Rivalin wird hinzugefügt
        self.rivalin = Rivalin()

    @classmethod
    def from_dict(cls, daten: dict):
        """
        Rekonstruiert eine gespeicherte Black Swan Welt.

        Args:
            daten (dict): Gespeicherte Welt-Daten.

        Returns:
            BlackSwanWelt: Rekonstruierte Spielwelt.
        """
        welt = cls()
        welt.initialisieren()

        # Spielerwiederherstellung
        spieler_daten = daten.get("spieler", {})
        welt.spieler._name = spieler_daten.get("name", "Tänzerin")
        welt.spieler.balance = spieler_daten.get("balance", 0)

        # Rekonstruktion des Inventars
        welt.spieler.inventar = [
            ObjektFactory.from_dict(obj) for obj in spieler_daten.get("inventar", [])
        ]

        # Aktueller Ort
        ort_id = daten.get("aktueller_ort")
        for ort in welt.orte:
            if ort.id == ort_id:
                welt.aktueller_ort = ort
                break

        # Rekonstruktion von Objekten in Orten
        for ort_daten in daten.get("orte", []):
            for ort in welt.orte:
                if ort.id == ort_daten["id"]:
                    ort.objekte = [
                        ObjektFactory.from_dict(obj)
                        for obj in ort_daten.get("objekte", [])
                    ]

        return welt


class Rivalin(QuizNPC):
    """
    Die Rivalin in der Black Swan Welt.

    Stellt Quizfragen und beeinflusst die Balance.
    """

    def __init__(self):
        """
        Initialisiert die Rivalin mit einem Set an Quizfragen.
        """
        fragen = [
            {
                "frage": "Welche Farbe symbolisiert den Weißen Schwan?",
                "antwort": "weiß",
            },
            {
                "frage": "Wofür steht der Schwarze Schwan im Ballett?",
                "antwort": "verführung",
            },
            {
                "frage": "Wie nennt man den großen Auftritt im Ballett?",
                "antwort": "premiere",
            },
            {
                "frage": "Wer ist der Komponist des Balletts 'Schwanensee'?",
                "antwort": "tschaikowski",
            },
            {
                "frage": "Wie nennt man die Schuhe, auf denen Tänzerinnen auf Zehenspitzen tanzen?",
                "antwort": "spitzenschuhe",
            },
            {
                "frage": "Was symbolisieren Federn im Stück 'Schwanensee'?",
                "antwort": "verwandlung",
            },
            {
                "frage": "Wie nennt man den Probenprozess vor einer Aufführung?",
                "antwort": "generalprobe",
            },
            {
                "frage": "Welches Tier ist das zentrale Symbol im Ballett 'Schwanensee'?",
                "antwort": "schwan",
            },
            {
                "frage": "Was trägt der Schwarze Schwan traditionell für ein Kostüm?",
                "antwort": "schwarz",
            },
            {
                "frage": "Wie heißt die Rivalin von Odette (Weißer Schwan)?",
                "antwort": "odile",
            },
        ]
        super().__init__(name="Rivalin", fragen=fragen)

    def hinweis(self, antwort: str) -> str:
        """
        Gibt einen Hinweis zur Antwort zurück.

        Args:
            antwort (str): Die richtige Antwort.

        Returns:
            str: Antwort mit erstem und letztem Buchstaben, Rest durch '_'.
        """
        if len(antwort) <= 2:
            return antwort
        return antwort[0] + "_" * (len(antwort) - 2) + antwort[-1]

    def bestrafen(self, spieler):
        """
        Bestraft den Spieler bei falscher Antwort.

        Verringert die Balance um 1.

        Args:
            spieler (Charakter): Der Spielercharakter.
        """
        assert isinstance(spieler, Charakter), "Bestrafung nur für Charaktere möglich."
        spieler.balance = getattr(spieler, "balance", 0) - 1
        print(" Die Rivalin lacht höhnisch! Deine Balance sinkt! (-1 Balance)")
