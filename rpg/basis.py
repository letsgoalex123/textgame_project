from abc import ABC, abstractmethod
from enum import Enum
import json 



#   WELT


class Welt(ABC):
    """Abstrakte Basisklasse für eine Spielwelt."""

    def __init__(self):
        self.orte = []
        self.spieler = None
        self.aktueller_ort = None

    @abstractmethod
    def initialisieren(self):
        """Wird von Subklassen überschrieben, um Orte, Objekte und Spieler zu erzeugen."""
        pass

    def bewegen(self, richtung: str) -> str:
        """Bewegt den Spieler in die gewünschte Richtung, falls möglich."""
        if richtung in self.aktueller_ort.nachbarn:
            self.aktueller_ort = self.aktueller_ort.nachbarn[richtung]
            return self.aktueller_ort.untersuchen()
        return "Dorthin kannst du nicht gehen."

    def speichern(self, datei: str):
        """Speichert den Zustand der Welt als JSON."""
        with open(datei, "w", encoding="utf-8") as f:
            json.dump(self.to_dict(), f, ensure_ascii=False, indent=2)

    @classmethod
    def laden(cls, datei: str):
        """Lädt den Zustand der Welt aus JSON."""
        with open(datei, "r", encoding="utf-8") as f:
            daten = json.load(f)
        # Hier könnte man mit from_dict arbeiten
        raise NotImplementedError("from_dict muss in Subklassen implementiert werden.")

    def to_dict(self):
        """Serialisierung der Welt in ein Dictionary."""
        return {
            "aktueller_ort": self.aktueller_ort.name if self.aktueller_ort else None,
            "spieler": self.spieler.to_dict() if self.spieler else None
        }



#   ORTE


class Ort:
    """Ein generischer Ort in der Spielwelt."""

    def __init__(self, name: str, beschreibung: str):
        self.name = name
        self.beschreibung = beschreibung
        self.nachbarn: dict[str, "Ort"] = {}
        self.objekte: list[Objekt] = []

    def untersuchen(self) -> str:
        ausgaenge = ", ".join(self.nachbarn.keys()) or "keine"
        objekte = ", ".join(o.name for o in self.objekte) or "keine"
        return f"{self.name}: {self.beschreibung}\nAusgänge: {ausgaenge}\nObjekte: {objekte}"



#   CHARAKTERE


class Charakter:
    """Ein generischer Charakter (Spieler oder NPC)."""

    def __init__(self, name="Held", lebenspunkte=10):
        self._name = name
        self._lebenspunkte = lebenspunkte
        self.inventar: list[Objekt] = []

    @property
    def name(self):
        return self._name

    @property
    def lebenspunkte(self):
        return self._lebenspunkte

    def untersuchen(self) -> str:
        inv = ", ".join(obj.name for obj in self.inventar) if self.inventar else "nichts"
        return f"{self.name} (LP: {self.lebenspunkte}) trägt: {inv}"

    def to_dict(self):
        return {
            "name": self._name,
            "lebenspunkte": self._lebenspunkte,
            "inventar": [obj.to_dict() for obj in self.inventar]
        }



#   OBJEKTE


class Objekt(ABC):
    """Basisklasse für alle Objekte im Spiel."""

    def __init__(self, name: str, beschreibung: str):
        self.name = name
        self.beschreibung = beschreibung

    def __str__(self):
        return self.name

    def untersuchen(self) -> str:
        return f"{self.name}: {self.beschreibung}"

    @abstractmethod
    def benutzen(self, charakter: Charakter = None) -> str:
        """Wird von Unterklassen implementiert."""
        pass

    def to_dict(self):
        return {"name": self.name, "beschreibung": self.beschreibung}


class Verbrauchsobjekt(Objekt):
    """Ein Objekt, das beim Benutzen verschwindet."""

    def benutzen(self, charakter=None) -> str:
        if charakter and self in charakter.inventar:
            charakter.inventar.remove(self)
        return f"Du verbrauchst {self.name}. Es verschwindet."


class Werkzeug(Objekt):
    """Ein Objekt mit begrenzter Haltbarkeit."""

    def __init__(self, name, beschreibung, haltbarkeit=3):
        super().__init__(name, beschreibung)
        self.haltbarkeit = haltbarkeit

    def benutzen(self, charakter=None) -> str:
        if self.haltbarkeit > 0:
            self.haltbarkeit -= 1
            return f"Du benutzt {self.name}. Haltbarkeit übrig: {self.haltbarkeit}"
        else:
            return f"{self.name} ist kaputt gegangen."

    def to_dict(self):
        data = super().to_dict()
        data["haltbarkeit"] = self.haltbarkeit
        return data



# Objekt mit Zuständen


class StreichholzZustand(Enum):
    NEU = "neu"
    BRENNEND = "brennend"
    ABGEBRANNT = "abgebrannt"


class Streichholz(Objekt):
    """Beispiel für ein Objekt mit Zuständen."""

    def __init__(self):
        super().__init__("Streichholz", "Ein kleines Holzstäbchen.")
        self.zustand = StreichholzZustand.NEU

    def benutzen(self, charakter=None) -> str:
        if self.zustand == StreichholzZustand.NEU:
            self.zustand = StreichholzZustand.BRENNEND
            return "Das Streichholz entzündet sich!"
        elif self.zustand == StreichholzZustand.BRENNEND:
            self.zustand = StreichholzZustand.ABGEBRANNT
            return "Das Streichholz brennt so langsam ab."
        else:
            return "Das Streichholz brennt nicht mehr und kann nicht mehr genutzt werden."

    def to_dict(self):
        data = super().to_dict()
        data["zustand"] = self.zustand.value
        return data


