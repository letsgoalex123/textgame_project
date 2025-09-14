from colorama import Fore, Style
import random

from basis import (
    Welt,
    Ort,
    Charakter,
    Objekt
)



#   Balance-Objekte


class BalanceObjekt(Objekt):
    """Objekt, das die Balance des Charakters beeinflusst (+1 = Weißer Schwan, -1 = Schwarzer Schwan)."""

    def __init__(self, name: str, beschreibung: str, effekt: int = 0):
        super().__init__(name, beschreibung)
        self.effekt = effekt

    def benutzen(self, charakter: Charakter = None) -> str:
        if charakter:
            
            if not hasattr(charakter, "balance"):
                charakter.balance = 0
            charakter.balance += self.effekt
            seite = "Weißer Schwan" if self.effekt > 0 else "Schwarzer Schwan"
            return f"Du benutzt {self.name}. Du fühlst dich dem {seite} näher. (Balance: {charakter.balance})"
        return super().benutzen()



#   Black Swan Welt


class BlackSwanWelt(Welt):
    """Die spezielle Black Swan Spielwelt."""

    def initialisieren(self):
        # Orte anlegen
        studio = Ort(
            Fore.CYAN + "Ballettstudio" + Style.RESET_ALL,
            "Ein Raum voller Spiegel, Ballettstangen und im Hintergrund hört man ein Klavier spielen."
        )
        backstage = Ort(
            Fore.MAGENTA + "Hinterbühne" + Style.RESET_ALL,
            "Dunkles Licht, Kostüme hängen an Stangen, ein Wispern liegt in der Luft."
        )
        buehne = Ort(
            Fore.YELLOW + "Bühne" + Style.RESET_ALL,
            "Die große Bühne mit schweren roten Vorhängen, bereit für die letzte Aufführung."
        )
        wohnung = Ort(
            Fore.WHITE + "Wohnung" + Style.RESET_ALL,
            "Ein kleiner, erdrückender Raum mit abblätternder Tapete und einem rissigen Spiegel."
        )
        flur = Ort(
            Fore.BLUE + "Flur" + Style.RESET_ALL,
            "Schmal und endlos, gesäumt von Spiegeln, die verzerrte Bilder zurückwerfen."
        )
        garderobe = Ort(
            Fore.GREEN + "Garderobe" + Style.RESET_ALL,
            "Ein enger Raum voller Make-up, Federn und Kostüme."
        )
        traumwelt = Ort(
            Fore.RED + "Traumwelt" + Style.RESET_ALL,
            "Ein surrealer Ort, an dem Realität und Illusion verschwimmen."
        )

        # Räume verbinden
        studio.nachbarn = {"osten": backstage, "sueden": flur}
        backstage.nachbarn = {"westen": studio, "osten": buehne, "sueden": garderobe}
        buehne.nachbarn = {"westen": backstage}
        wohnung.nachbarn = {"norden": flur}
        flur.nachbarn = {"norden": studio, "sueden": wohnung}
        garderobe.nachbarn = {"norden": backstage, "osten": traumwelt}
        traumwelt.nachbarn = {"westen": garderobe}

        # Balance-Objekte
        schuhe = BalanceObjekt("Schuhe", "Abgetragene Ballettschuhe, schwer von Bedeutung.", effekt=-1)
        feder = BalanceObjekt("Feder", "Eine einzelne schwarze Feder, weich und beunruhigend.", effekt=-1)
        maske = BalanceObjekt("Maske", "Eine rissige Maske, die mehr verbirgt als sie zeigt.", effekt=-1)

        notenblatt = BalanceObjekt("Notenblatt", "Noten für eine zarte, fragile Melodie.", effekt=+1)
        rose = BalanceObjekt("Rose", "Eine weiße Rose, rein, aber bereits am Welken.", effekt=+1)
        kleid = BalanceObjekt("Weißes Kleid", "Ein schimmerndes Kostüm, Symbol der Unschuld.", effekt=+1)

        # Zufällige Verteilung der Objekte auf Orte
        objekte = [schuhe, feder, maske, notenblatt, rose, kleid]
        orte = [garderobe, backstage, wohnung, studio, flur, traumwelt]
        random.shuffle(objekte)
        random.shuffle(orte)
        for ort, obj in zip(orte, objekte):
            ort.objekte.append(obj)

        # Spieler
        self.spieler = Charakter(name="Tänzerin")
        self.spieler.balance = 0  # zusätzliche Eigenschaft
        self.aktueller_ort = wohnung

        # Speichern aller Orte
        self.orte = [studio, backstage, buehne, wohnung, flur, garderobe, traumwelt]

        # Rivalin wird in die Welt eingefügt
        self.rivalin = Rivalin()

    @classmethod
    def from_dict(cls, daten: dict):
        """Rekonstruiert eine gespeicherte Black Swan Welt."""
        welt = cls()
        welt.initialisieren()

        # Spieler wiederherstellen
        spieler_daten = daten.get("spieler", {})
        welt.spieler._name = spieler_daten.get("name", "Tänzerin")
        welt.spieler._lebenspunkte = spieler_daten.get("lebenspunkte", 10)
        welt.spieler.balance = spieler_daten.get("balance", 0)

        # Inventar rekonstruieren
        welt.spieler.inventar = [BalanceObjekt(obj["name"], obj["beschreibung"])
                                 for obj in spieler_daten.get("inventar", [])]

        # Aktueller Ort
        ort_name = daten.get("aktueller_ort")
        for ort in welt.orte:
            if ort.name == ort_name:
                welt.aktueller_ort = ort
                break

        return welt

class Rivalin(Charakter):
    def __init__(self):
        super().__init__(name="Rivalin", lebenspunkte=5)
        self.fragen = [
            {"frage": "Welche Farbe symbolisiert den Weißen Schwan?", "antwort": "weiß"},
            {"frage": "Wofür steht der Schwarze Schwan im Ballett?", "antwort": "verführung"},
            {"frage": "Wie nennt man den großen Auftritt im Ballett?", "antwort": "premiere"}
        ]

    def quiz(self, spieler):
        frage = random.choice(self.fragen)
        print(f"\nDie Rivalin stellt dir eine Frage: {frage['frage']}")
        eingabe = input("> ").strip().lower()
        if eingabe == frage["antwort"]:
            print("Richtig! Du setzt dich gegen die Rivalin durch und gewinnst das Objekt zurück.")
            return True
        else:
            print("Falsch! Die Rivalin lacht höhnisch und behält das Objekt.")
            # Strafe: Spieler verliert Balance und LP
            spieler._lebenspunkte -= 1
            spieler.balance = getattr(spieler, "balance", 0) - 1
            return False
