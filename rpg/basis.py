"""
Basis-Module für das Adventure-Spiel.

Enthält:
- Welt: abstrakte Spielwelt.
- Ort: Orte innerhalb der Welt.
- Charakter: generische Spielfigur oder NPC.
- Objekt: abstraktes Item + Spezialisierungen (Werkzeug, Kaffee, etc.).
- ObjektFactory: zur Rekonstruktion von Objekten aus Dictionaries.
- QuizNPC: NPC mit Fragen und Antworten.
"""

import json
import random
from abc import ABC, abstractmethod
from enum import Enum
from typing import Dict, List

# WELT


class Welt(ABC):
    """Abstrakte Basisklasse für eine Spielwelt."""

    def __init__(self):
        """Initialisiert eine leere Welt ohne Spieler und Orte."""
        self.orte: List["Ort"] = []
        self.spieler = None
        self.aktueller_ort = None

    @abstractmethod
    def initialisieren(self):
        """
        Muss von Subklassen überschrieben werden.

        Erzeugt Orte, Objekte und Spieler und verbindet sie.
        """
        pass

    def bewegen(self, richtung: str) -> str:
        """
        Bewegt den Spieler in die gewünschte Richtung, falls möglich.

        Args:
            richtung (str): Richtung, z. B. "norden".

        Returns:
            str: Beschreibung des neuen Ortes oder Fehlermeldung.
        """
        assert isinstance(richtung, str), "Richtung muss ein String sein."
        assert self.aktueller_ort is not None, "Kein aktueller Ort gesetzt."
        if richtung in self.aktueller_ort.nachbarn:
            self.aktueller_ort = self.aktueller_ort.nachbarn[richtung]
            return self.aktueller_ort.untersuchen()
        return "Dorthin kannst du nicht gehen."

    def speichern(self, datei: str):
        """
        Speichert den Zustand der Welt als JSON-Datei.

        Args:
            datei (str): Dateiname (muss auf `.json` enden).
        """
        assert isinstance(datei, str) and datei.endswith(
            ".json"
        ), "Dateiname muss eine JSON-Datei sein."
        with open(datei, "w", encoding="utf-8") as f:
            json.dump(self.to_dict(), f, ensure_ascii=False, indent=2)

    @classmethod
    def laden(cls, datei: str):
        """
        Lädt den Zustand der Welt aus JSON.

        Hinweis:
            Die eigentliche Rekonstruktion passiert in `from_dict` der Subklassen.

        Args:
            datei (str): Pfad zur JSON-Datei.

        Returns:
            dict: Geladene Daten.
        """
        assert isinstance(datei, str), "Dateiname muss ein String sein."
        with open(datei, "r", encoding="utf-8") as f:
            return json.load(f)

    def to_dict(self):
        """
        Serialisiert die Welt in ein Dictionary.

        Returns:
            dict: Weltzustand (aktueller Ort, Spieler, Objekte).
        """
        return {
            "aktueller_ort": self.aktueller_ort.id if self.aktueller_ort else None,
            "spieler": self.spieler.to_dict() if self.spieler else None,
            "orte": [
                {"id": ort.id, "objekte": [obj.to_dict() for obj in ort.objekte]}
                for ort in self.orte
            ],
        }


# ORTE


class Ort:
    """Ein generischer Ort in der Spielwelt."""

    def __init__(self, ort_id: str, name: str, beschreibung: str):
        """
        Erstellt einen Ort.

        Args:
            ort_id (str): Eindeutige ID.
            name (str): Anzeigename.
            beschreibung (str): Textbeschreibung.
        """
        assert (
            isinstance(ort_id, str) and ort_id
        ), "Ort-ID muss ein nicht-leerer String sein."
        assert (
            isinstance(name, str) and name
        ), "Ortsname muss ein nicht-leerer String sein."
        assert isinstance(beschreibung, str), "Beschreibung muss ein String sein."
        self.id = ort_id
        self.name = name
        self.beschreibung = beschreibung
        self.nachbarn: Dict[str, "Ort"] = {}
        self.objekte: List["Objekt"] = []

    def untersuchen(self) -> str:
        """
        Liefert eine textuelle Beschreibung des Ortes.

        Returns:
            str: Beschreibung inkl. Ausgängen und Objekten.
        """
        ausgaenge = ", ".join(self.nachbarn.keys()) or "keine"
        objekte = ", ".join(o.name for o in self.objekte) or "keine"
        return f"{self.name}: {self.beschreibung}\nAusgänge: {ausgaenge}\nObjekte: {objekte}"


# CHARAKTERE


class Charakter:
    """Ein generischer Charakter (Spieler oder NPC)."""

    def __init__(self, name="Held"):
        """
        Erstellt einen Charakter.

        Args:
            name (str): Name des Charakters.
        """
        assert (
            isinstance(name, str) and name
        ), "Charaktername muss ein nicht-leerer String sein."
        self._name = name
        self.inventar: List["Objekt"] = []
        self.balance = 0

    @property
    def name(self):
        """Name des Charakters (read-only)."""
        return self._name

    def untersuchen(self) -> str:
        """
        Gibt eine Übersicht über Inventar und Balance zurück.

        Returns:
            str: Beschreibung des Charakters.
        """
        inv = (
            ", ".join(obj.name for obj in self.inventar) if self.inventar else "nichts"
        )
        return f"{self.name} (Balance: {self.balance}) trägt: {inv}"

    def to_dict(self):
        """
        Serialisiert den Charakter.

        Returns:
            dict: Charakter-Daten (Name, Balance, Inventar).
        """
        return {
            "name": self._name,
            "balance": self.balance,
            "inventar": [obj.to_dict() for obj in self.inventar],
        }


# OBJEKTE


class Objekt(ABC):
    """Abstrakte Basisklasse für alle Objekte im Spiel."""

    def __init__(self, name: str, beschreibung: str):
        """
        Erstellt ein generisches Objekt.

        Args:
            name (str): Name des Objekts.
            beschreibung (str): Beschreibung des Objekts.
        """
        assert (
            isinstance(name, str) and name
        ), "Objektname muss ein nicht-leerer String sein."
        assert isinstance(beschreibung, str), "Beschreibung muss ein String sein."
        self.name = name
        self.beschreibung = beschreibung

    def __str__(self):
        """String-Darstellung (Name)."""
        return self.name

    def untersuchen(self) -> str:
        """
        Liefert die Beschreibung des Objekts.

        Returns:
            str: Name + Beschreibung.
        """
        return f"{self.name}: {self.beschreibung}"

    @abstractmethod
    def benutzen(self, charakter: Charakter = None) -> str:
        """
        Abstrakte Methode: definiert die Wirkung des Objekts.

        Args:
            charakter (Charakter): Der Spielercharakter.

        Returns:
            str: Textausgabe zur Wirkung.
        """
        pass

    def to_dict(self):
        """
        Serialisiert das Objekt.

        Returns:
            dict: Basis-Daten.
        """
        return {
            "klasse": self.__class__.__name__,
            "name": self.name,
            "beschreibung": self.beschreibung,
        }


class Verbrauchsobjekt(Objekt):
    """Ein Objekt, das beim Benutzen verschwindet."""

    def benutzen(self, charakter=None) -> str:
        """
        Entfernt das Objekt aus dem Inventar.

        Args:
            charakter (Charakter): Der Spielercharakter.

        Returns:
            str: Nachricht über Verbrauch.
        """
        if charakter:
            assert hasattr(charakter, "inventar"), "Charakter muss ein Inventar haben."
            if self in charakter.inventar:
                charakter.inventar.remove(self)
        return f"Du verbrauchst {self.name}. Es verschwindet."


class Werkzeug(Objekt):
    """Ein Objekt mit begrenzter Haltbarkeit."""

    def __init__(self, name, beschreibung, haltbarkeit=3):
        """
        Erstellt ein Werkzeug.

        Args:
            name (str): Name.
            beschreibung (str): Beschreibung.
            haltbarkeit (int): Anzahl Nutzungen.
        """
        assert (
            isinstance(haltbarkeit, int) and haltbarkeit >= 0
        ), "Haltbarkeit muss >= 0 sein."
        super().__init__(name, beschreibung)
        self.haltbarkeit = haltbarkeit

    def benutzen(self, charakter=None) -> str:
        """
        Benutzt das Werkzeug.

        Verringert die Haltbarkeit, bis es kaputtgeht.

        Returns:
            str: Nachricht über die Nutzung.
        """
        if self.haltbarkeit > 0:
            self.haltbarkeit -= 1
            assert self.haltbarkeit >= 0, "Haltbarkeit darf nicht negativ sein."
            return f"Du benutzt {self.name}. Haltbarkeit übrig: {self.haltbarkeit}"
        else:
            return f"{self.name} ist kaputt gegangen."

    def to_dict(self):
        """
        Serialisiert das Werkzeug inkl. Haltbarkeit.

        Returns:
            dict: Werkzeug-Daten.
        """
        data = super().to_dict()
        data["haltbarkeit"] = self.haltbarkeit
        return data


# OBJEKTE MIT ZUSTÄNDEN


class KaffeeZustand(Enum):
    """Mögliche Zustände eines Kaffees."""

    FRISCH = "frisch"
    LAUWARM = "lauwarm"
    VERSCHUETTET = "verschüttet"


class Kaffee(Objekt):
    """Ein Kaffee, der Energie oder Chaos bringt! Je nach Zustand!."""

    def __init__(self, zustand=KaffeeZustand.FRISCH):
        """
        Erstellt einen Kaffee.

        Args:
            zustand (KaffeeZustand): Startzustand.
        """
        super().__init__("Kaffee", "Eine dampfende Tasse Kaffee.")
        assert isinstance(zustand, KaffeeZustand), "Ungültiger Kaffee-Zustand."
        self.zustand = zustand

    def benutzen(self, charakter=None) -> str:
        """
        Benutzt den Kaffee.

        - Frisch: Balance +1, wird lauwarm.
        - Lauwarm: wird verschüttet.
        - Verschüttet: Balance -1, verschwindet.

        Args:
            charakter (Charakter): Spielercharakter.

        Returns:
            str: Nachricht zur Wirkung.
        """
        assert isinstance(self.zustand, KaffeeZustand), "Ungültiger Kaffee-Zustand."

        if self.zustand == KaffeeZustand.FRISCH:
            if charakter:
                charakter.balance += 1
            self.zustand = KaffeeZustand.LAUWARM
            return "Du trinkst frischen Kaffee! Energie durchströmt dich! (Balance +1)"

        elif self.zustand == KaffeeZustand.LAUWARM:
            self.zustand = KaffeeZustand.VERSCHUETTET
            return "Der Kaffee ist lauwarm und schmeckt nicht mehr besonders."

        else:  # verschüttet
            if charakter:
                charakter.balance -= 1
                if self in charakter.inventar:
                    charakter.inventar.remove(self)
            return "Oh nein, du verschüttest den Kaffee! (Balance -1) Der Becher ist jetzt leer."

    def to_dict(self):
        """
        Serialisiert den Kaffee inkl. Zustand.

        Returns:
            dict: Kaffee-Daten.
        """
        data = super().to_dict()
        data["zustand"] = self.zustand.value
        return data


# OBJEKT-FACTORY


class ObjektFactory:
    """Hilfsklasse zum Erzeugen von Objekten aus Dictionaries."""

    @staticmethod
    def from_dict(data: dict) -> Objekt:
        """
        Rekonstruiert ein Objekt aus Dictionary-Daten.

        Args:
            data (dict): Objekt-Daten.

        Returns:
            Objekt: Erzeugtes Objekt.
        """
        assert isinstance(data, dict), "Objekt-Daten müssen ein Dictionary sein."
        assert "klasse" in data, "Dictionary muss einen Schlüssel 'klasse' enthalten."
        klasse = data.get("klasse")

        if klasse == "Werkzeug":
            return Werkzeug(
                data["name"],
                data["beschreibung"],
                haltbarkeit=data.get("haltbarkeit", 3),
            )

        elif klasse == "Kaffee":
            zustand = KaffeeZustand(data.get("zustand", "frisch"))
            return Kaffee(zustand)

        elif klasse == "Verbrauchsobjekt":
            return Verbrauchsobjekt(data["name"], data["beschreibung"])

        elif klasse == "BalanceObjekt":
            from blackswan import BalanceObjekt as BlackBalance

            from university import BalanceObjekt as UniBalance

            try:
                return BlackBalance(
                    data["name"], data["beschreibung"], effekt=data.get("effekt", 0)
                )
            except Exception:
                return UniBalance(
                    data["name"], data["beschreibung"], effekt=data.get("effekt", 0)
                )

        else:
            return Verbrauchsobjekt(data["name"], data["beschreibung"])


# QUIZ-NPC Klasse


class QuizNPC(Charakter):
    """Ein NPC, der Quizfragen stellt. Kann von Professor, Rivalin etc. geerbt werden."""

    def __init__(self, name: str, fragen: List[Dict[str, str]]):
        """
        Erstellt einen Quiz-NPC.

        Args:
            name (str): Name des NPCs.
            fragen (List[Dict]): Liste mit {'frage', 'antwort'}.
        """
        assert isinstance(name, str) and name, "QuizNPC muss einen Namen haben."
        assert isinstance(fragen, list) and all(
            "frage" in f and "antwort" in f for f in fragen
        ), "Fragen müssen eine Liste von Dicts mit 'frage' und 'antwort' sein."
        super().__init__(name=name)
        self.fragen = fragen

    def get_frage(self) -> dict:
        """
        Wählt zufällig eine Frage aus.

        Returns:
            dict: Frage mit Antwort.
        """
        assert self.fragen, "Es sind keine Fragen vorhanden."
        return random.choice(self.fragen)

    def check_antwort(self, frage: dict, antwort: str) -> bool:
        """
        Prüft, ob die Antwort korrekt ist.

        Args:
            frage (dict): Frage mit Lösung.
            antwort (str): Spieler-Antwort.

        Returns:
            bool: True bei korrekter Antwort.
        """
        assert (
            "antwort" in frage
        ), "Frage-Dict muss einen Schlüssel 'antwort' enthalten."
        return antwort.strip().lower() == frage["antwort"].lower()
