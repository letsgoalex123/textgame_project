from colorama import Fore, Style, init
init(autoreset=True)


class SpielWelt:
    def __init__(self):
        # Orte der Black Swan Welt
        studio = Ort(
            Fore.CYAN + "Ballettstudio" + Style.RESET_ALL,
            "Ein Raum voller Spiegel"
        )
        backstage = Ort(
            Fore.MAGENTA + "Hinterbühne" + Style.RESET_ALL,
            "Dunkles Licht"
        )
        buehne = Ort(
            Fore.YELLOW + "Bühne" + Style.RESET_ALL,
            "Die große Bühne mit schweren roten Vorhängen"
        )
        wohnung = Ort(
            Fore.WHITE + "Wohnung" + Style.RESET_ALL,
            "Ein kleiner, erdrückender Raum "
        )
        flur = Ort(
            Fore.BLUE + "Flur" + Style.RESET_ALL,
            "Schmal und endlos"
        )
        garderobe = Ort(
            Fore.GREEN + "Garderobe" + Style.RESET_ALL,
            "Ein enger Raum voller Make-up, Federn und Kostüme."
        )
        traumwelt = Ort(
            Fore.RED + "Traumwelt" + Style.RESET_ALL,
            "Ein surrealer Ort"
        )

        # Räume verbinden
        studio.nachbarn = {"osten": backstage, "sueden": flur}
        backstage.nachbarn = {"westen": studio, "osten": buehne, "sueden": garderobe}
        buehne.nachbarn = {"westen": backstage}
        wohnung.nachbarn = {"norden": flur}
        flur.nachbarn = {"norden": studio, "sueden": wohnung}
        garderobe.nachbarn = {"norden": backstage, "osten": traumwelt}
        traumwelt.nachbarn = {"westen": garderobe}

        # Beispielobjekte hinzufügen (Kostümteile & Symbole mit Balance-Effekt)
        schuhe = BalanceObjekt("Schuhe", effekt=-1)
        feder = BalanceObjekt("Feder",  effekt=-1)
        maske = BalanceObjekt("Maske",  effekt=-1)

        notenblatt = BalanceObjekt("Notenblatt", effekt=+1)
        rose = BalanceObjekt("Rose",  effekt=+1)
        kleid = BalanceObjekt("Weißes Kleid", effekt=+1)

        garderobe.objekte.append(schuhe)
        backstage.objekte.append(feder)
        wohnung.objekte.append(maske)
        studio.objekte.append(notenblatt)
        flur.objekte.append(rose)
        traumwelt.objekte.append(kleid)

        # Startpunkt
        self.spieler = Charakter(name="Tänzerin")
        self.aktueller_ort = wohnung


class Ort:
    def __init__(self, name, beschreibung):
        self.name = name
        self.beschreibung = beschreibung
        self.nachbarn = {}
        self.objekte = []

    def untersuchen(self):
        ausgaenge = ", ".join(self.nachbarn.keys()) or "keine"
        objekte = ", ".join(o.name for o in self.objekte) or "keine"
        return f"{self.name}: {self.beschreibung}\nAusgänge: {ausgaenge}\nObjekte: {objekte}"


class Charakter:
    def __init__(self, name="Held", lebenspunkte=10):
        self.name = name
        self.lebenspunkte = lebenspunkte
        self.inventar = []
        self.balance = 0 

    def untersuchen(self):
        inv = ", ".join(obj.name for obj in self.inventar) if self.inventar else "nichts"
        return f"{self.name} (LP: {self.lebenspunkte}, Balance: {self.balance}) trägt: {inv}"


# Basis-Klasse für Objekte
class Objekt:
    def __init__(self, name, beschreibung):
        self.name = name
        self.beschreibung = beschreibung

    def untersuchen(self):
        return f"{self.name}: {self.beschreibung}"

    def benutzen(self):
        return f"Du hältst {self.name} in der Hand. Seine Bedeutung bleibt unklar."


#  Klasse für Balance-Objekte
class BalanceObjekt(Objekt):
    def __init__(self, name, beschreibung, effekt=0):
        super().__init__(name, beschreibung)
        self.effekt = effekt  # +1 = Weißer Schwan, -1 = Schwarzer Schwan

    def benutzen(self, charakter=None):
        if charakter:
            charakter.balance += self.effekt
            seite = "Weißer Schwan" if self.effekt > 0 else "Schwarzer Schwan"
            return f"Du benutzt {self.name}. Du fühlst dich dem {seite} näher."
        return super().benutzen()


class Verbrauchsobjekt(Objekt):
    def benutzen(self):
        return f"Du verbrauchst {self.name}. Es verschwindet."


class Werkzeug(Objekt):
    def __init__(self, name, beschreibung, haltbarkeit=3):
        super().__init__(name, beschreibung)
        self.haltbarkeit = haltbarkeit

    def benutzen(self):
        if self.haltbarkeit > 0:
            self.haltbarkeit -= 1
            return f"Du benutzt {self.name}. Haltbarkeit übrig: {self.haltbarkeit}"
        else:
            return f"{self.name} ist zerbrochen."

