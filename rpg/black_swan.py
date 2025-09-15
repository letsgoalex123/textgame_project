from colorama import Fore, Style
import random

from basis import (
    Welt,
    Ort,
    Charakter,
    Objekt,
    QuizNPC,
    ObjektFactory,   
    Kaffee, KaffeeZustand
)


#   Balance-Objekte

class BalanceObjekt(Objekt):
    """Objekt, das die Balance des Charakters beeinflusst (+1 = Weißer Schwan, -1 = Schwarzer Schwan)."""

    def __init__(self, name: str, beschreibung: str, effekt: int = 0):
        assert isinstance(name, str) and name, "Name muss ein nicht-leerer String sein."
        assert isinstance(beschreibung, str) and beschreibung, "Beschreibung muss ein nicht-leerer String sein."
        assert isinstance(effekt, int), "Effekt muss ein Integer sein."
        super().__init__(name, beschreibung)
        self.effekt = effekt

    def benutzen(self, charakter: Charakter = None) -> str:
        assert charakter is not None, "Ein BalanceObjekt benötigt einen Charakter zum Benutzen."
        assert hasattr(charakter, "balance"), "Charakter muss eine Balance-Eigenschaft haben."
        balance_vorher = charakter.balance
        charakter.balance += self.effekt
        balance_nachher = charakter.balance
        assert balance_nachher == balance_vorher + self.effekt, "Balanceänderung fehlgeschlagen."
        seite = "Weißer Schwan" if self.effekt > 0 else "Schwarzer Schwan"
        return f"Du benutzt {self.name}. Du fühlst dich dem {seite} näher. (Balance: {charakter.balance})"

    def to_dict(self):
        data = super().to_dict()
        data["effekt"] = self.effekt
        return data


#   Black Swan Welt

class BlackSwanWelt(Welt):
    """Die spezielle Black Swan Spielwelt."""

    def initialisieren(self):
        # Orte anlegen
        studio = Ort("studio", Fore.CYAN + "Ballettstudio" + Style.RESET_ALL,
                     "Ein Raum voller Spiegel, Ballettstangen und im Hintergrund hört man ein Klavier spielen.")
        backstage = Ort("backstage", Fore.MAGENTA + "Hinterbühne" + Style.RESET_ALL,
                        "Dunkles Licht, Kostüme hängen an Stangen, ein Wispern liegt in der Luft.")
        buehne = Ort("buehne", Fore.YELLOW + "Bühne" + Style.RESET_ALL,
                     "Die große Bühne mit schweren roten Vorhängen, bereit für die letzte Aufführung.")
        wohnung = Ort("wohnung", Fore.WHITE + "Wohnung" + Style.RESET_ALL,
                      "Ein kleiner, erdrückender Raum mit abblätternder Tapete und einem rissigen Spiegel.")
        flur = Ort("flur", Fore.BLUE + "Flur" + Style.RESET_ALL,
                   "Schmal und endlos, gesäumt von Spiegeln, die verzerrte Bilder zurückwerfen.")
        garderobe = Ort("garderobe", Fore.GREEN + "Garderobe" + Style.RESET_ALL,
                        "Ein enger Raum voller Make-up, Federn und Kostüme.")
        traumwelt = Ort("traumwelt", Fore.RED + "Traumwelt" + Style.RESET_ALL,
                        "Ein surrealer Ort, an dem Realität und Illusion verschwimmen.")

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
        welt = cls()
        welt.initialisieren()

        # Spieler wiederherstellen
        spieler_daten = daten.get("spieler", {})
        welt.spieler._name = spieler_daten.get("name", "Tänzerin")
        welt.spieler.balance = spieler_daten.get("balance", 0)

        # Inventar wird rekonstruiert 
        welt.spieler.inventar = [
            ObjektFactory.from_dict(obj)
            for obj in spieler_daten.get("inventar", [])
        ]

        # Aktueller Ort
        ort_id = daten.get("aktueller_ort")
        for ort in welt.orte:
            if ort.id == ort_id:
                welt.aktueller_ort = ort
                break

        # Objekte in Orten
        for ort_daten in daten.get("orte", []):
            for ort in welt.orte:
                if ort.id == ort_daten["id"]:
                    ort.objekte = [
                        ObjektFactory.from_dict(obj)
                        for obj in ort_daten.get("objekte", [])
                    ]

        return welt


class Rivalin(QuizNPC):
    def __init__(self):
        fragen = [
            {"frage": "Welche Farbe symbolisiert den Weißen Schwan?", "antwort": "weiß"},
            {"frage": "Wofür steht der Schwarze Schwan im Ballett?", "antwort": "verführung"},
            {"frage": "Wie nennt man den großen Auftritt im Ballett?", "antwort": "premiere"},
            {"frage": "Wer ist der Komponist des Balletts 'Schwanensee'?", "antwort": "tschaikowski"},
            {"frage": "Wie nennt man die Schuhe, auf denen Tänzerinnen auf Zehenspitzen tanzen?", "antwort": "spitzenschuhe"},
            {"frage": "Was symbolisieren Federn im Stück 'Schwanensee'?", "antwort": "verwandlung"},
            {"frage": "Wie nennt man den Probenprozess vor einer Aufführung?", "antwort": "generalprobe"},
            {"frage": "Welches Tier ist das zentrale Symbol im Ballett 'Schwanensee'?", "antwort": "schwan"},
            {"frage": "Was trägt der Schwarze Schwan traditionell für ein Kostüm?", "antwort": "schwarz"},
            {"frage": "Wie heißt die Rivalin von Odette (Weißer Schwan)?", "antwort": "odile"}
        ]
        super().__init__(name="Rivalin", fragen=fragen)

    def hinweis(self, antwort: str) -> str:
        """Gibt einen Hinweis zurück: erster + letzter Buchstabe, Rest mit '_'."""
        if len(antwort) <= 2:
            return antwort
        return antwort[0] + "_" * (len(antwort) - 2) + antwort[-1]

    def bestrafen(self, spieler):
        """Wenn der Spieler die Frage falsch beantwortet, sinkt die Balance."""
        assert isinstance(spieler, Charakter), "Bestrafung nur für Charaktere möglich."
        spieler.balance = getattr(spieler, "balance", 0) - 1
        print(" Die Rivalin lacht höhnisch – deine Balance sinkt! (-1 Balance)")

