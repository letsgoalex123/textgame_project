from rpg.basis import SpielWelt

def starten():
    welt = SpielWelt()
    print("Willkommen zum Black Swan Abenteuer!")
    print("Befehle: 'ansehen', 'gehe <richtung>', 'nimm <objekt>', 'lege <objekt>', 'benutze <objekt>', 'inventar', 'ende'")
    print(welt.aktueller_ort.untersuchen())

    while True:
        befehl = input("> ").strip().lower()

        if befehl == "ende":
            print("Auf Wiedersehen, Tänzerin...")
            break

        elif befehl == "ansehen":
            print(welt.aktueller_ort.untersuchen())

        elif befehl.startswith("gehe "):
            richtung = befehl.split(" ", 1)[1]
            if richtung in welt.aktueller_ort.nachbarn:
                welt.aktueller_ort = welt.aktueller_ort.nachbarn[richtung]
                print(welt.aktueller_ort.untersuchen())
            else:
                print("Dorthin kannst du nicht gehen.")

        elif befehl.startswith("nimm "):
            objektname = befehl.split(" ", 1)[1]
            gefunden = None
            for obj in welt.aktueller_ort.objekte:
                if obj.name.lower() == objektname:
                    gefunden = obj
                    break
            if gefunden:
                welt.aktueller_ort.objekte.remove(gefunden)
                welt.spieler.inventar.append(gefunden)
                print(f"Du hast {gefunden.name} aufgenommen.")
            else:
                print("Dieses Objekt ist hier nicht vorhanden.")

        elif befehl.startswith("lege "):
            objektname = befehl.split(" ", 1)[1]
            gefunden = None
            for obj in welt.spieler.inventar:
                if obj.name.lower() == objektname:
                    gefunden = obj
                    break
            if gefunden:
                welt.spieler.inventar.remove(gefunden)
                welt.aktueller_ort.objekte.append(gefunden)
                print(f"Du hast {gefunden.name} abgelegt.")
            else:
                print("Dieses Objekt hast du nicht dabei.")

        elif befehl.startswith("benutze "):
            objektname = befehl.split(" ", 1)[1]
            gefunden = None
            for obj in welt.spieler.inventar:
                if obj.name.lower() == objektname:
                    gefunden = obj
                    break
            if gefunden:
                if hasattr(gefunden, "benutzen"):
                    print(gefunden.benutzen(welt.spieler))
                else:
                    print(gefunden.benutzen())
            else:
                print("Dieses Objekt hast du nicht.")

        elif befehl == "inventar":
            print(welt.spieler.untersuchen())

        else:
            print("Unbekannter Befehl :(")


if __name__ == "__main__":
    starten()


