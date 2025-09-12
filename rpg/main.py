from black_swan import BlackSwanWelt
import random

def starten():
    welt = BlackSwanWelt()
    welt.initialisieren() 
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
                # Spieler bewegen
                welt.aktueller_ort = welt.aktueller_ort.nachbarn[richtung]
                print(welt.aktueller_ort.untersuchen())

                # Siegbedingung: Bühne betreten
                if "Bühne" in welt.aktueller_ort.name:
                    balance = welt.spieler.balance
                    if balance >= 2:
                        print("\n✨ Du bist der Weiße Schwan! ✨")
                        print("Deine Aufführung ist makellos, rein und zerbrechlich. Du hast gewonnen!")
                        break
                    elif balance <= -2:
                        print("\n🌑 Du bist der Schwarze Schwan! 🌑")
                        print("Du gibst dich ganz der Dunkelheit hin. Dein Tanz triumphiert – aber verzehrt dich. Sieg!")
                        break
                    else:
                        print("\n🌀 Wahnsinn 🌀")
                        print("Dein Inneres zerreißt im Moment der Aufführung. Realität und Illusion verschwimmen.")
                        print("Du hast verloren.")
                        break
                     
                # Spiel: Rivalin kann hier ein Objekt wegschnappen und man muss es sich wieder zurück gewinnen
                if welt.aktueller_ort.objekte and random.random() < 0.5:  # 50% Chance
                    zielobjekt = random.choice(welt.aktueller_ort.objekte)
                    print(f"\n⚡ Die Rivalin war schneller und hat {zielobjekt.name} genommen!")
                    welt.aktueller_ort.objekte.remove(zielobjekt)

                    # Quiz-Kampf um das Objekt
                    gewonnen = welt.rivalin.quiz(welt.spieler)
                    if gewonnen:
                        welt.spieler.inventar.append(zielobjekt)
                        print(f"Du hast {zielobjekt.name} zurückgewonnen!")
                    else:
                        print(f"Die Rivalin behält {zielobjekt.name}. "
                              f"(Balance: {welt.spieler.balance}, LP: {welt.spieler.lebenspunkte})")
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




