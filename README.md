# Textgame Projekt 

Ein textbasiertes Adventure-Spiel mit zwei Welten:

- **Black Swan**: Tauche in die Welt des Balletts ein, sammele Objekte, bestehe Quizfragen der Rivalin und entscheide dein Schicksal auf der Bühne.
- **Universität**: Bestehe Prüfungen, sammle wichtige Objekte, beantworte Fragen des Professors und finde heraus, ob du Jahrgangsbester wirst – oder durchfällst.

---

## Installation & Start

1. Repository klonen:
   ```bash
   git clone <REPO-URL>
   cd textgame_projekt

### Abhängigkeiten installieren:
    ```bash
    pip install colorama

### Spiel starten
    ```bash
    pip -m rpg.main

### Tests ausführen: 
   ```bash
   python -m unittest

### Steuerung

- `gehe norden` – in eine Richtung laufen  
- `ansehen` – aktuellen Ort untersuchen  
- `nimm <objekt>` – ein Objekt aufnehmen  
- `lege <objekt>` – ein Objekt ablegen  
- `benutze <objekt>` – ein Objekt benutzen  
- `inventar` – zeigt dein Inventar  
- `speichern datei.json` – Spiel speichern  
- `laden datei.json` – Spielstand laden  
- `ende` – Spiel beenden  
