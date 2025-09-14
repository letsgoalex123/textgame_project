from black_swan import BlackSwanWelt
from university import UniversityWelt
import random
from colorama import Fore, Style
import sys, time
import json


# Hilfsfunktion für dramatischen Textfluss
def slow_print(text, delay=0.04):
    for char in text:
        sys.stdout.write(char)
        sys.stdout.flush()
        time.sleep(delay)
    print()


# Intro-Bildschirm
def intro():
    print(Fore.MAGENTA + "=" * 60)
    print(Fore.CYAN + Style.BRIGHT + "     Willkommen zu deinem Adventure Framework!")
    print(Fore.MAGENTA + "=" * 60 + Style.RESET_ALL)
    print()
    print("Wähle dein Abenteuer:")
    print("1) Black Swan (Ballett & Wahnsinn)")
    print("2) Universität (Highscore oder Exmatrikulation)")
    print()


def starten():
    intro()
    wahl = input("> ").strip()

    if wahl == "1":
        welt = BlackSwanWelt()
        welt.initialisieren()
        print(Fore.MAGENTA + "\n--- Du betrittst die Welt von Black Swan ---\n" + Style.RESET_ALL)
    elif wahl == "2":
        welt = UniversityWelt()
        welt.initialisieren()
        print(Fore.GREEN + "\n--- Willkommen an der Universität ---\n" + Style.RESET_ALL)
    else:
        print("Ungültige Auswahl, Spiel wird beendet.")
        return

    print(welt.aktueller_ort.untersuchen())

    while True:
        befehl = input("> ").strip().lower()

        if befehl == "ende":
            print("Spiel beendet. Auf Wiedersehen!")
            break

        elif befehl == "ansehen":
            print(welt.aktueller_ort.untersuchen())

        elif befehl.startswith("gehe "):
            richtung = befehl.split(" ", 1)[1]

            if richtung in welt.aktueller_ort.nachbarn:
                welt.aktueller_ort = welt.aktueller_ort.nachbarn[richtung]
                print(welt.aktueller_ort.untersuchen())

                # Siegbedingungen prüfen
                if hasattr(welt, "check_siegbedingung"):
                    if welt.check_siegbedingung():
                        break

                # Rivalin (nur in Black Swan Welt)
                if hasattr(welt, "rivalin"):
                    if welt.aktueller_ort.objekte and random.random() < 0.5:
                        zielobjekt = random.choice(welt.aktueller_ort.objekte)
                        print(f"\n⚡ Die Rivalin war schneller und hat {zielobjekt.name} genommen!")
                        welt.aktueller_ort.objekte.remove(zielobjekt)

                        gewonnen = welt.rivalin.quiz(welt.spieler)
                        if gewonnen:
                            welt.spieler.inventar.append(zielobjekt)
                            print(f"Du hast {zielobjekt.name} zurückgewonnen!")
                        else:
                            print(f"Die Rivalin behält {zielobjekt.name}. "
                                  f"(Balance: {welt.spieler.balance}, LP: {welt.spieler._lebenspunkte})")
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

        elif befehl.startswith("speichern "):
            datei = befehl.split(" ", 1)[1]
            welt.speichern(datei)
            print(f"Spiel gespeichert in {datei}.")

        elif befehl.startswith("laden "):
            datei = befehl.split(" ", 1)[1]
            with open(datei, "r", encoding="utf-8") as f:
                daten = json.load(f)
            if isinstance(welt, BlackSwanWelt):
                welt = BlackSwanWelt.from_dict(daten)
            else:
                welt = UniversityWelt.from_dict(daten)
            print(f"Spiel aus {datei} geladen.")
            print(welt.aktueller_ort.untersuchen())

        else:
            print("Unbekannter Befehl :(")


if __name__ == "__main__":
    starten()






