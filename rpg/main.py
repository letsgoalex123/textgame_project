from black_swan import BlackSwanWelt
from university import UniversityWelt
import random
from colorama import Fore, Style
import sys, time
import json
import os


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


# Hilfsfunktion für Hinweis
def get_hint(antwort: str) -> str:
    """Gibt einen Hinweis zurück: die ersten Buchstaben und einige Platzhalter."""
    if len(antwort) <= 2:
        return antwort  
    reveal = max(1, len(antwort) // 3)  
    return antwort[:reveal] + "_" * (len(antwort) - reveal)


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

    assert welt.aktueller_ort is not None, "Die Welt muss einen Startort haben."
    print(welt.aktueller_ort.untersuchen())

    while True:
        befehl = input("> ").strip().lower()

        if not befehl:
            print("Bitte gib einen Befehl ein.")
            continue

        if befehl == "ende":
            print("Spiel beendet. Auf Wiedersehen!")
            break

        elif befehl == "ansehen":
            print(welt.aktueller_ort.untersuchen())

        elif befehl.startswith("gehe "):
            teile = befehl.split(" ", 1)
            if len(teile) < 2:
                print("Bitte gib eine Richtung an (z. B. 'gehe norden').")
                continue
            richtung = teile[1]

            if richtung in welt.aktueller_ort.nachbarn:
                zielort = welt.aktueller_ort.nachbarn[richtung]

                #  Black Swan Bühne → Schicksalsentscheidung
                if isinstance(welt, BlackSwanWelt) and zielort.id == "buehne":
                    confirm = input(
                        Fore.RED + "\n Bist du dir sicher, dass du die Bühne betreten willst? "
                        "Dort entscheidet sich dein Schicksal! (ja/nein)\n> " + Style.RESET_ALL
                    ).strip().lower()
                    if confirm != "ja":
                        print("Du entscheidest dich, noch nicht die Bühne zu betreten.")
                        continue

                    welt.aktueller_ort = zielort
                    print(zielort.untersuchen())
                    balance = getattr(welt.spieler, "balance", 0)
                    if balance > 0:
                        print(Fore.WHITE + "\n Du tanzt als Weißer Schwan – anmutig, rein und strahlend. " + Style.RESET_ALL)
                    elif balance < 0:
                        print(Fore.BLACK + "\n Du wirst der Schwarze Schwan – voller Leidenschaft und Dunkelheit." + Style.RESET_ALL)
                    else:
                        print(Fore.RED + "\n Dein Geist zerbricht im Wahnsinn – Applaus und Abgrund verschmelzen. " + Style.RESET_ALL)
                    break  # Spielende!

                #  University Hörsaal → Abschlussentscheidung
                if isinstance(welt, UniversityWelt) and zielort.id == "hoersaal":
                    confirm = input(
                        Fore.RED + "\n Im Hörsaal entscheidet sich, ob du bestehst. "
                        "Willst du wirklich hinein? (ja/nein)\n> " + Style.RESET_ALL
                    ).strip().lower()
                    if confirm != "ja":
                        print("Du drehst wieder um und sammelst noch mehr Wissen.")
                        continue

                    welt.aktueller_ort = zielort
                    print(zielort.untersuchen())

                    # Entscheidung sofort hier
                    balance = getattr(welt.spieler, "balance", 0)
                    inventar_namen = [obj.name for obj in welt.spieler.inventar]

                    if "Lehrbuch" in inventar_namen and "Diplom" in inventar_namen:
                        if balance >= 2:
                            print("\n Du überzeugst den Professor mit deinem Wissen – Jahrgangsbester Abschluss! ")
                        elif balance <= -2:
                            print("\n Du schummelst dich irgendwie durch – bestanden, aber ohne Glanz.")
                        else:
                            print("\n Der Professor merkt, dass du nicht genug weißt – du fällst durch.")
                    else:
                        print("\n Dir fehlen wichtige Unterlagen – du kannst nicht bestehen.")
                    break  

                # Normaler Ortswechsel
                welt.aktueller_ort = zielort
                print(welt.aktueller_ort.untersuchen())

                # Rivalin (nur in Black Swan)
                if hasattr(welt, "rivalin"):
                    if welt.aktueller_ort.objekte and random.random() < 0.3:  
                        zielobjekt = random.choice(welt.aktueller_ort.objekte)
                        welt.aktueller_ort.objekte.remove(zielobjekt)
                        print(f"\n⚡ Die Rivalin war schneller und hat {zielobjekt.name} genommen!")

                        frage = welt.rivalin.get_frage()
                        print(f"\n{welt.rivalin.name} fragt: {frage['frage']}")

                        while True:
                            eingabe = input("> ").strip().lower()

                            if eingabe == "help":
                                print(" Hinweis:", get_hint(frage["antwort"]))
                                continue  

                            if welt.rivalin.check_antwort(frage, eingabe):
                                print(f"Richtig! {welt.rivalin.name} ist beeindruckt.")
                                welt.spieler.inventar.append(zielobjekt)
                                print(f"Du hast {zielobjekt.name} zurückgewonnen!")
                                break
                            else:
                                print(f"Falsch! {welt.rivalin.name} ist enttäuscht.")
                                welt.rivalin.bestrafen(welt.spieler)
                                print(f"(Balance: {welt.spieler.balance})")
                                break

                # Professor (nur in Uni-Welt, außer im Wohnheim)
                if hasattr(welt, "professor") and welt.aktueller_ort.id != "wohnheim":
                    if random.random() < 0.4:
                        frage = welt.professor.get_frage()
                        print(f"\n {welt.professor.name} taucht plötzlich auf und fragt: {frage['frage']}")

                        while True:
                            eingabe = input("> ").strip().lower()

                            if eingabe == "help":
                                print("Hinweis:", get_hint(frage["antwort"]))
                                continue  

                            if welt.professor.check_antwort(frage, eingabe):
                                welt.professor.belohnen(welt.spieler)
                                break
                            else:
                                welt.professor.bestrafen(welt.spieler)
                                print(f"(Balance: {welt.spieler.balance})")
                                break

            else:
                print("Dorthin kannst du nicht gehen.")

        elif befehl.startswith("nimm "):
            teile = befehl.split(" ", 1)
            objektname = teile[1] if len(teile) > 1 else None
            if not objektname:
                print("Bitte gib ein Objekt an (z. B. 'nimm Buch').")
                continue

            gefunden = next((obj for obj in welt.aktueller_ort.objekte if obj.name.lower() == objektname), None)
            if gefunden:
                welt.aktueller_ort.objekte.remove(gefunden)
                welt.spieler.inventar.append(gefunden)
                print(f"Du hast {gefunden.name} aufgenommen.")
            else:
                print("Dieses Objekt ist hier nicht vorhanden.")

        elif befehl.startswith("lege "):
            teile = befehl.split(" ", 1)
            objektname = teile[1] if len(teile) > 1 else None
            if not objektname:
                print("Bitte gib ein Objekt an (z. B. 'lege Buch').")
                continue

            gefunden = next((obj for obj in welt.spieler.inventar if obj.name.lower() == objektname), None)
            if gefunden:
                welt.spieler.inventar.remove(gefunden)
                welt.aktueller_ort.objekte.append(gefunden)
                print(f"Du hast {gefunden.name} abgelegt.")
            else:
                print("Dieses Objekt hast du nicht dabei.")

        elif befehl.startswith("benutze "):
            teile = befehl.split(" ", 1)
            objektname = teile[1] if len(teile) > 1 else None
            if not objektname:
                print("Bitte gib ein Objekt an (z. B. 'benutze Buch').")
                continue

            gefunden = next((obj for obj in welt.spieler.inventar if obj.name.lower() == objektname), None)
            if gefunden:
                print(gefunden.benutzen(welt.spieler))
            else:
                print("Dieses Objekt hast du nicht.")

        elif befehl == "inventar":
            welt.spieler.inventar.sort(key=lambda obj: obj.name.lower())
            print(welt.spieler.untersuchen())

        elif befehl.startswith("speichern "):
            teile = befehl.split(" ", 1)
            datei = teile[1] if len(teile) > 1 else None
            if not datei:
                print("Bitte gib einen Dateinamen an.")
                continue
            welt.speichern(datei)
            print(f"Spiel gespeichert in {datei}.")

        elif befehl.startswith("laden "):
            teile = befehl.split(" ", 1)
            datei = teile[1] if len(teile) > 1 else None
            if not datei:
                print("Bitte gib einen Dateinamen an.")
                continue

            if not os.path.exists(datei):
                print(f"Datei {datei} existiert nicht.")
                continue

            with open(datei, "r", encoding="utf-8") as f:
                daten = json.load(f)

            if isinstance(welt, BlackSwanWelt):
                welt = BlackSwanWelt.from_dict(daten)
            else:
                welt = UniversityWelt.from_dict(daten)

            assert welt.aktueller_ort is not None, "Geladene Welt hat keinen gültigen Ort."
            print(f"Spiel aus {datei} geladen.")
            print(welt.aktueller_ort.untersuchen())

        else:
            print("Unbekannter Befehl :(")


if __name__ == "__main__":
    starten()



















