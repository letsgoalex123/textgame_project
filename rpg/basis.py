from abc import ABC, abstractmethod
from enum import Enum
import json
import random
from typing import List, Dict


#   WELT

class Welt(ABC):
    """Abstrakte Basisklasse für eine Spielwelt."""

    def __init__(self):
        self.orte: List["Ort"] = []
        self.spieler = None
        self.aktueller_ort = None

    @abstractmethod
    def initialisieren(self):
        """Wird von Subklassen überschrieben, um Orte, Objekte und Spieler zu erzeugen."""
        pass

    def bewegen(self, richtung: str) -> str:
        """Bewegt den Spieler in die gewünschte Richtung, falls möglich."""
        assert isinstance(richtung, str), "Richtung muss ein String sein."
        assert self.aktueller_ort is not None, "Kein aktueller Ort gesetzt."
        if richtung in self.aktueller_ort.nachbarn:
            self.aktueller_ort = self.aktueller_ort.nachbarn[richtung]
            return self.aktueller_ort.untersuchen()
        return "Dorthin kannst du nicht gehen."

    def speichern(self, datei: str):
        """Speichert den Zustand der Welt als JSON."""
        assert isinstance(datei, str) and datei.endswith(".json"), "Dateiname muss eine JSON-Datei sein."
        with open(datei, "w", encoding="utf-8") as f:
            json.dump(self.to_dict(), f, ensure_ascii=False, indent=2)

    @classmethod
    def laden(cls, datei: str):
        """Lädt den Zustand der Welt aus JSON und gibt die Daten zurück.
           Die eigentliche Rekonstruktion passiert in from_dict der Subklassen."""
        assert isinstance(datei, str), "Dateiname muss ein String sein."
        with open(datei, "r", encoding="utf-8") as f:
            return json.load(f)

    def to_dict(self):
        """Serialisierung der Welt in ein Dictionary."""
        return {
            "aktueller_ort": self.aktueller_ort.id if self.aktueller_ort else None,
            "spieler": self.spieler.to_dict() if self.spieler else None,
            "orte": [
                {
                    "id": ort.id,
                    "objekte": [obj.to_dict() for obj in ort.objekte]
                }
                for ort in self.orte
            ]
        }


#   ORTE

class Ort:
    """Ein generischer Ort in der Spielwelt."""

    def __init__(self, ort_id: str, name: str, beschreibung: str):
        assert isinstance(ort_id, str) and ort_id, "Ort-ID muss ein nicht-leerer String sein."
        assert isinstance(name, str) and name, "Ortsname muss ein nicht-leerer String sein."
        assert isinstance(beschreibung, str), "Beschreibung muss ein String sein."
        self.id = ort_id
        self.name = name
        self.beschreibung = beschreibung
        self.nachbarn: Dict[str, "Ort"] = {}
        self.objekte: List["Objekt"] = []

    def untersuchen(self) -> str:
        ausgaenge = ", ".join(self.nachbarn.keys()) or "keine"
        objekte = ", ".join(o.name for o in self.objekte) or "keine"
        return f"{self.name}: {self.beschreibung}\nAusgänge: {ausgaenge}\nObjekte: {objekte}"


#   CHARAKTERE

class Charakter:
    """Ein generischer Charakter (Spieler oder NPC)."""

    def __init__(self, name="Held"):
        assert isinstance(name, str) and name, "Charaktername muss ein nicht-leerer String sein."
        self._name = name
        self.inventar: List["Objekt"] = []
        self.balance = 0 

    @property
    def name(self):
        return self._name

    def untersuchen(self) -> str:
        inv = ", ".join(obj.name for obj in self.inventar) if self.inventar else "nichts"
        return f"{self.name} (Balance: {self.balance}) trägt: {inv}"

    def to_dict(self):
        return {
            "name": self._name,
            "balance": self.balance,
            "inventar": [obj.to_dict() for obj in self.inventar]
        }


#   OBJEKTE

class Objekt(ABC):
    """Basisklasse für alle Objekte im Spiel."""

    def __init__(self, name: str, beschreibung: str):
        assert isinstance(name, str) and name, "Objektname muss ein nicht-leerer String sein."
        assert isinstance(beschreibung, str), "Beschreibung muss ein String sein."
        self.name = name
        self.beschreibung = beschreibung

    def __str__(self):
        return self.name

    def untersuchen(self) -> str:
        return f"{self.name}: {self.beschreibung}"

    @abstractmethod
    def benutzen(self, charakter: Charakter = None) -> str:
        pass

    def to_dict(self):
        return {
            "klasse": self.__class__.__name__,
            "name": self.name,
            "beschreibung": self.beschreibung
        }


class Verbrauchsobjekt(Objekt):
    """Ein Objekt, das beim Benutzen verschwindet."""

    def benutzen(self, charakter=None) -> str:
        if charakter:
            assert hasattr(charakter, "inventar"), "Charakter muss ein Inventar haben."
            if self in charakter.inventar:
                charakter.inventar.remove(self)
        return f"Du verbrauchst {self.name}. Es verschwindet."


class Werkzeug(Objekt):
    """Ein Objekt mit begrenzter Haltbarkeit."""

    def __init__(self, name, beschreibung, haltbarkeit=3):
        assert isinstance(haltbarkeit, int) and haltbarkeit >= 0, "Haltbarkeit muss >= 0 sein."
        super().__init__(name, beschreibung)
        self.haltbarkeit = haltbarkeit

    def benutzen(self, charakter=None) -> str:
        if self.haltbarkeit > 0:
            self.haltbarkeit -= 1
            assert self.haltbarkeit >= 0, "Haltbarkeit darf nicht negativ sein."
            return f"Du benutzt {self.name}. Haltbarkeit übrig: {self.haltbarkeit}"
        else:
            return f"{self.name} ist kaputt gegangen."

    def to_dict(self):
        data = super().to_dict()
        data["haltbarkeit"] = self.haltbarkeit
        return data


#   OBJEKTE MIT ZUSTÄNDEN

class KaffeeZustand(Enum):
    FRISCH = "frisch"
    LAUWARM = "lauwarm"
    VERSCHUETTET = "verschüttet"


class Kaffee(Objekt):
    """Ein Kaffee, der Energie oder Chaos bringt – je nach Zustand."""

    def __init__(self, zustand=KaffeeZustand.FRISCH):
        super().__init__("Kaffee", "Eine dampfende Tasse Kaffee.")
        assert isinstance(zustand, KaffeeZustand), "Ungültiger Kaffee-Zustand."
        self.zustand = zustand

    def benutzen(self, charakter=None) -> str:
        assert isinstance(self.zustand, KaffeeZustand), "Ungültiger Kaffee-Zustand."

        if self.zustand == KaffeeZustand.FRISCH:
            if charakter:
                charakter.balance += 1
            self.zustand = KaffeeZustand.LAUWARM
            return "Du trinkst frischen Kaffee – Energie durchströmt dich! (Balance +1)"

        elif self.zustand == KaffeeZustand.LAUWARM:
            self.zustand = KaffeeZustand.VERSCHUETTET
            return "Der Kaffee ist lauwarm – schmeckt nicht mehr besonders."

        else:  # verschüttet
            if charakter:
                charakter.balance -= 1
                if self in charakter.inventar:
                    charakter.inventar.remove(self)
            return "Oh nein, du verschüttest den Kaffee! (Balance -1) Der Becher ist jetzt leer."

    def to_dict(self):
        data = super().to_dict()
        data["zustand"] = self.zustand.value
        return data


#   OBJEKT-FACTORY

class ObjektFactory:
    """Hilfsklasse zum Erzeugen von Objekten aus Dictionaries."""

    @staticmethod
    def from_dict(data: dict) -> Objekt:
        assert isinstance(data, dict), "Objekt-Daten müssen ein Dictionary sein."
        assert "klasse" in data, "Dictionary muss einen Schlüssel 'klasse' enthalten."
        klasse = data.get("klasse")

        if klasse == "Werkzeug":
            return Werkzeug(data["name"], data["beschreibung"], haltbarkeit=data.get("haltbarkeit", 3))

        elif klasse == "Kaffee":
            zustand = KaffeeZustand(data.get("zustand", "frisch"))
            return Kaffee(zustand)

        elif klasse == "Verbrauchsobjekt":
            return Verbrauchsobjekt(data["name"], data["beschreibung"])

        elif klasse == "BalanceObjekt":
            from blackswan import BalanceObjekt as BlackBalance
            from university import BalanceObjekt as UniBalance
            try:
                return BlackBalance(data["name"], data["beschreibung"], effekt=data.get("effekt", 0))
            except Exception:
                return UniBalance(data["name"], data["beschreibung"], effekt=data.get("effekt", 0))

        else:
            return Verbrauchsobjekt(data["name"], data["beschreibung"])


#   QUIZ-NPC Klasse

class QuizNPC(Charakter):
    """Ein NPC, der Quizfragen stellt. Kann von Professor, Rivalin etc. geerbt werden."""

    def __init__(self, name: str, fragen: List[Dict[str, str]]):
        assert isinstance(name, str) and name, "QuizNPC muss einen Namen haben."
        assert isinstance(fragen, list) and all("frage" in f and "antwort" in f for f in fragen), \
            "Fragen müssen eine Liste von Dicts mit 'frage' und 'antwort' sein."
        super().__init__(name=name)
        self.fragen = fragen

    def get_frage(self) -> dict:
        """Liefert eine zufällige Frage zurück."""
        assert self.fragen, "Es sind keine Fragen vorhanden."
        return random.choice(self.fragen)

    def check_antwort(self, frage: dict, antwort: str) -> bool:
        """Prüft, ob die gegebene Antwort korrekt ist (nur Logik, kein I/O)."""
        assert "antwort" in frage, "Frage-Dict muss einen Schlüssel 'antwort' enthalten."
        return antwort.strip().lower() == frage["antwort"].lower()


