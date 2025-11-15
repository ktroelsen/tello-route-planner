# Implementeringsplan: Tello Route Planner

## Oversigt

Tello Route Planner er et Python-baseret GUI-program, der gør det muligt at tegne flyveruter med musen, skalere dem til virkelige dimensioner, og enten simulere dem eller flyve dem med en Tello-drone. Programmet er designet til at være intuitivt nok til brug af børn og unge i Coding Pirates.

**Teknologier:**
- Python 3.8+
- Tkinter (GUI)
- Socket/UDP (Tello kommunikation)
- JSON (data persistering)
- PIL/Pillow (billede-håndtering)

## Nuværende Tilstand

I projektmappen findes:
- `Tello_Route_Planner_Kravspecifikation.md` - detaljeret kravspecifikation
- `tello_flight.py` - fungerende eksempel på Tello UDP-kommunikation

Eksisterende kode fra `tello_flight.py` viser:
- UDP socket setup (`socket.AF_INET`, `socket.SOCK_DGRAM`)
- Kommunikation med Tello på `192.168.10.1:8889`
- Send/modtag kommando-mønster med timeout-håndtering
- Sekvens: `command` → `takeoff` → flyvning → `land`

## Ønsket Sluttilstand

Et fuldt funktionelt program med:
- ✅ Tegning af ruter på canvas med museklik
- ✅ Import af baggrundsbilleder
- ✅ Skalering fra pixels til centimeter
- ✅ Automatisk generering af Tello-kommandoer
- ✅ JSON eksport/import af ruter
- ✅ Simulering af flyvning
- ✅ Flyvning med fysisk Tello-drone
- ✅ Sikkerhedstjek før flyvning
- ✅ Logging af kommandoer og status

**Verifikation:**
- Programmet kan starte uden fejl
- En bruger kan tegne en rute, gemme den som JSON, og genindlæse den
- Programmet kan generere gyldige Tello-kommandoer
- Simulering viser dronens bevægelse langs ruten
- Programmet kan forbinde til Tello og flyve en simpel rute

## Hvad Vi IKKE Gør

- Avanceret 3D-visualisering
- Real-time video streaming fra dronen
- Automatisk ruteplanlægning (AI/pathfinding)
- Multi-drone support
- GPS-baseret navigation
- Web-baseret interface
- Mobile app

## Implementeringstilgang

Programmet bygges iterativt i 4 faser baseret på prioriteter fra kravspecifikationen:

1. **Fase 1 (Prioritet 1):** Grundlæggende GUI, tegning, og JSON-eksport
2. **Fase 2 (Prioritet 1-2):** Tello-integration, sikkerhedstjek, og basic simulering
3. **Fase 3 (Prioritet 2-3):** Forbedret UX, snap-to-grid, kommando-preview
4. **Fase 4 (Prioritet 4-5):** Avancerede features (speed, optimering, JSON import)

## Folderstruktur

```
tello-rute-planner/
│
├── src/                          # Kildekode
│   ├── __init__.py
│   ├── main.py                   # Entry point
│   ├── ui/                       # UI komponenter
│   │   ├── __init__.py
│   │   ├── main_window.py        # Hovedvindue setup
│   │   ├── canvas_widget.py      # Canvas til tegning
│   │   ├── toolbar.py            # Knapper og inputfelter
│   │   └── log_panel.py          # Log/status panel
│   │
│   ├── models/                   # Data modeller
│   │   ├── __init__.py
│   │   ├── route.py              # Route klasse (punkter, segmenter)
│   │   ├── point.py              # Point klasse
│   │   └── segment.py            # Segment klasse (vinkel, distance)
│   │
│   ├── services/                 # Forretningslogik
│   │   ├── __init__.py
│   │   ├── route_calculator.py   # Vinkel/distance beregninger
│   │   ├── command_generator.py  # Tello kommando-generering
│   │   ├── json_io.py            # JSON læs/skriv
│   │   └── validator.py          # Rute-validering
│   │
│   ├── drone/                    # Drone kommunikation
│   │   ├── __init__.py
│   │   ├── tello_client.py       # UDP kommunikation (baseret på tello_flight.py)
│   │   └── flight_controller.py  # High-level flyve-logik
│   │
│   └── simulation/               # Simulering
│       ├── __init__.py
│       └── simulator.py          # Animation af rute
│
├── routes/                       # Gemte ruter (JSON)
│   └── example_route.json
│
├── assets/                       # Baggrundsbilleder, ikoner
│   └── maps/
│
├── tests/                        # Unit tests
│   ├── __init__.py
│   ├── test_route_calculator.py
│   ├── test_command_generator.py
│   └── test_validator.py
│
├── docs/                         # Dokumentation
│   └── brugermanual.md
│
├── requirements.txt              # Python dependencies
├── README.md
├── Tello_Route_Planner_Kravspecifikation.md
├── Implementeringsplan.md        # Dette dokument
└── tello_flight.py               # Original eksempel (reference)
```

---

## Fase 1: Grundlæggende GUI og Rute-tegning

### Oversigt
Etablere den grundlæggende applikationsstruktur med Tkinter GUI, rute-tegning med musen, baggrundsbillede-import, og JSON-eksport.

### Ændringer Påkrævet

#### 1. Setup og Dependencies

**Fil:** `requirements.txt`
```txt
Pillow>=10.0.0
```

**Fil:** `src/main.py`
```python
import tkinter as tk
from ui.main_window import MainWindow

def main():
    root = tk.Tk()
    app = MainWindow(root)
    root.mainloop()

if __name__ == "__main__":
    main()
```

#### 2. Hovedvindue Setup

**Fil:** `src/ui/main_window.py`

Oprette hovedvindue med:
- Canvas (600x600 pixels som default)
- Toolbar til venstre eller højre
- Log panel i bunden
- Menu bar (File, Edit, Help)

```python
class MainWindow:
    def __init__(self, root):
        self.root = root
        self.root.title("Tello Route Planner")
        self.root.geometry("900x700")

        # Layout: toolbar + canvas + log
        self.setup_toolbar()    # Knapper og inputs
        self.setup_canvas()     # Tegneområde
        self.setup_log_panel()  # Status/log

        # Data model
        self.route = Route()
        self.scale_cm_per_pixel = 1.0
        self.flight_height_cm = 80
```

#### 3. Canvas Widget med Tegnefunktionalitet

**Fil:** `src/ui/canvas_widget.py`

Implementere:
- Canvas widget med baggrundsbillede-support
- Mouse event handlers (venstre klik → tilføj punkt)
- Tegning af punkter som små cirkler
- Tegning af linjer mellem punkter
- Markering af startpunkt (anderledes farve/størrelse)

```python
class CanvasWidget:
    def __init__(self, parent, route_model, on_point_added):
        self.canvas = tk.Canvas(parent, width=600, height=600, bg="white")
        self.route = route_model
        self.on_point_added = on_point_added
        self.bg_image = None
        self.bg_image_id = None

        # Event bindings
        self.canvas.bind("<Button-1>", self.on_left_click)
        self.canvas.bind("<Key-Escape>", self.on_escape)
        self.canvas.bind("<Key-h>", self.on_close_route)

    def on_left_click(self, event):
        """Tilføj nyt punkt til rute"""
        x, y = event.x, event.y
        self.route.add_point(x, y)
        self.redraw_route()
        self.on_point_added()

    def redraw_route(self):
        """Gentegn alle punkter og linjer"""
        self.canvas.delete("route")  # Fjern eksisterende rute-elementer

        points = self.route.get_points()
        for i, point in enumerate(points):
            # Tegn punkt
            radius = 5
            color = "green" if i == 0 else "blue"
            self.canvas.create_oval(
                point.x - radius, point.y - radius,
                point.x + radius, point.y + radius,
                fill=color, tags="route"
            )

            # Tegn linje til forrige punkt
            if i > 0:
                prev = points[i-1]
                self.canvas.create_line(
                    prev.x, prev.y, point.x, point.y,
                    fill="blue", width=2, tags="route"
                )

    def load_background_image(self, image_path):
        """Indlæs baggrundsbillede"""
        from PIL import Image, ImageTk
        img = Image.open(image_path)
        # Optional: resize til canvas størrelse
        self.bg_image = ImageTk.PhotoImage(img)
        self.bg_image_id = self.canvas.create_image(0, 0, anchor="nw", image=self.bg_image)
        self.canvas.tag_lower(self.bg_image_id)  # Bag ruten
```

#### 4. Route Data Model

**Fil:** `src/models/route.py`

```python
from typing import List
from .point import Point
from .segment import Segment

class Route:
    def __init__(self):
        self.points: List[Point] = []
        self.name: str = "Unnamed Route"
        self.height_cm: int = 80
        self.scale_cm_per_pixel: float = 1.0
        self.background_image_path: str = ""

    def add_point(self, x: float, y: float):
        """Tilføj nyt punkt til ruten"""
        point = Point(x, y)
        self.points.append(point)

    def clear(self):
        """Ryd alle punkter"""
        self.points.clear()

    def close_route(self):
        """Luk ruten ved at forbinde sidste punkt til første"""
        if len(self.points) >= 2:
            first_point = self.points[0]
            self.add_point(first_point.x, first_point.y)

    def get_points(self) -> List[Point]:
        return self.points

    def get_segments(self) -> List[Segment]:
        """Beregn segmenter mellem punkter"""
        segments = []
        for i in range(len(self.points) - 1):
            p1, p2 = self.points[i], self.points[i+1]
            seg = Segment(p1, p2)
            segments.append(seg)
        return segments
```

**Fil:** `src/models/point.py`

```python
class Point:
    def __init__(self, x: float, y: float):
        self.x = x
        self.y = y

    def to_dict(self):
        return {"x": self.x, "y": self.y}

    @staticmethod
    def from_dict(data):
        return Point(data["x"], data["y"])
```

**Fil:** `src/models/segment.py`

```python
import math

class Segment:
    def __init__(self, p1, p2):
        self.p1 = p1
        self.p2 = p2
        self.dx = p2.x - p1.x
        self.dy = p2.y - p1.y

    def distance_pixels(self) -> float:
        """Beregn distance i pixels (Pythagoras)"""
        return math.sqrt(self.dx**2 + self.dy**2)

    def distance_cm(self, scale_cm_per_pixel: float) -> int:
        """Beregn distance i cm og afrund til heltal"""
        return round(self.distance_pixels() * scale_cm_per_pixel)

    def angle_rad(self) -> float:
        """Beregn vinkel i radianer (math koordinatsystem: -dy)"""
        dy_math = -self.dy  # Vend Y-akse
        return math.atan2(dy_math, self.dx)

    def angle_deg(self) -> float:
        """Beregn vinkel i grader"""
        return math.degrees(self.angle_rad())
```

#### 5. Toolbar med Kontroller

**Fil:** `src/ui/toolbar.py`

```python
import tkinter as tk
from tkinter import filedialog, messagebox

class Toolbar:
    def __init__(self, parent, callbacks):
        self.frame = tk.Frame(parent, width=200, bg="lightgray")
        self.callbacks = callbacks

        # Knapper
        tk.Button(self.frame, text="Ryd Rute", command=self.callbacks['clear_route']).pack(pady=5)
        tk.Button(self.frame, text="Importér Billede", command=self.callbacks['import_image']).pack(pady=5)
        tk.Button(self.frame, text="Eksportér JSON", command=self.callbacks['export_json']).pack(pady=5)

        # Skalering input
        tk.Label(self.frame, text="Skalering (cm/pixel):").pack(pady=5)
        self.scale_entry = tk.Entry(self.frame)
        self.scale_entry.insert(0, "1.0")
        self.scale_entry.pack()

        # Højde input
        tk.Label(self.frame, text="Flyvehøjde (cm):").pack(pady=5)
        self.height_entry = tk.Entry(self.frame)
        self.height_entry.insert(0, "80")
        self.height_entry.pack()

    def get_scale(self) -> float:
        try:
            return float(self.scale_entry.get())
        except ValueError:
            return 1.0

    def get_height(self) -> int:
        try:
            return int(self.height_entry.get())
        except ValueError:
            return 80
```

#### 6. JSON Eksport

**Fil:** `src/services/json_io.py`

```python
import json
from pathlib import Path
from models.route import Route

class JSONHandler:
    @staticmethod
    def export_route(route: Route, filepath: str):
        """Eksporter rute til JSON fil"""
        data = {
            "name": route.name,
            "height_cm": route.height_cm,
            "scale_cm_per_pixel": route.scale_cm_per_pixel,
            "background_image": route.background_image_path,
            "points": [p.to_dict() for p in route.points],
            "commands": []  # Fyldes i Fase 2
        }

        Path(filepath).parent.mkdir(parents=True, exist_ok=True)
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False)

    @staticmethod
    def import_route(filepath: str) -> Route:
        """Indlæs rute fra JSON fil"""
        with open(filepath, 'r', encoding='utf-8') as f:
            data = json.load(f)

        route = Route()
        route.name = data.get("name", "Unnamed")
        route.height_cm = data.get("height_cm", 80)
        route.scale_cm_per_pixel = data.get("scale_cm_per_pixel", 1.0)
        route.background_image_path = data.get("background_image", "")

        # Gendan punkter
        from models.point import Point
        route.points = [Point.from_dict(p) for p in data.get("points", [])]

        return route
```

#### 7. Log Panel

**Fil:** `src/ui/log_panel.py`

```python
import tkinter as tk
from datetime import datetime

class LogPanel:
    def __init__(self, parent):
        self.frame = tk.Frame(parent, height=150)
        self.text = tk.Text(self.frame, height=10, state='disabled')
        scrollbar = tk.Scrollbar(self.frame, command=self.text.yview)
        self.text.configure(yscrollcommand=scrollbar.set)

        self.text.pack(side='left', fill='both', expand=True)
        scrollbar.pack(side='right', fill='y')

    def log(self, message: str, level: str = "INFO"):
        """Tilføj log-besked med timestamp"""
        timestamp = datetime.now().strftime("%H:%M:%S")
        formatted = f"[{timestamp}] {level}: {message}\n"

        self.text.configure(state='normal')
        self.text.insert('end', formatted)
        self.text.configure(state='disabled')
        self.text.see('end')  # Auto-scroll
```

### Succeskritier

#### Automatisk Verifikation:
- [ ] Projektet kan importeres uden fejl: `python -m src.main`
- [ ] Alle moduler har `__init__.py` filer
- [ ] Requirements kan installeres: `pip install -r requirements.txt`

#### Manuel Verifikation:
- [ ] Programmet starter og viser hovedvindue
- [ ] Venstre klik på canvas tilføjer punkter
- [ ] Punkter forbindes med linjer
- [ ] Startpunkt er markeret anderledes (grøn)
- [ ] "Ryd Rute" knap fjerner alle punkter
- [ ] "Importér Billede" viser fil-dialog og indlæser billede
- [ ] "Eksportér JSON" gemmer rute i `/routes/` mappen
- [ ] JSON fil indeholder points array med korrekte koordinater
- [ ] Log panel viser beskeder

**Implementation Note:** Efter denne fase skal programmet kunne bruges til at tegne og gemme simple ruter. Pause her for manuel test før Fase 2.

---

## Fase 2: Tello Integration og Kommando-generering

### Oversigt
Implementere forbindelse til Tello-dronen, generering af flyvekommandoer baseret på ruten, sikkerhedstjek, og grundlæggende simulering.

### Ændringer Påkrævet

#### 1. Tello UDP Client

**Fil:** `src/drone/tello_client.py`

Baseret på `tello_flight.py`, men som genbrugelig klasse:

```python
import socket
import time
from typing import Optional

class TelloClient:
    """UDP kommunikation med Tello drone"""

    TELLO_IP = "192.168.10.1"
    TELLO_PORT = 8889
    LOCAL_PORT = 9000
    TIMEOUT = 5.0

    def __init__(self, logger=None):
        self.socket: Optional[socket.socket] = None
        self.logger = logger
        self.is_connected = False

    def connect(self) -> bool:
        """Opret UDP socket og send 'command' til Tello"""
        try:
            self.socket = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
            self.socket.bind(("", self.LOCAL_PORT))
            self.socket.settimeout(self.TIMEOUT)

            # Test forbindelse
            response = self.send_command("command")
            self.is_connected = (response == "ok")

            if self.is_connected:
                self.log("Forbundet til Tello")
                # Disable video stream (sparer båndbredde)
                self.send_command("streamoff")

            return self.is_connected

        except Exception as e:
            self.log(f"Fejl ved forbindelse: {e}", "ERROR")
            return False

    def send_command(self, command: str, delay: float = 3.0) -> str:
        """Send kommando og vent på svar"""
        if not self.socket:
            return "error: not connected"

        self.log(f">> {command}")

        try:
            self.socket.sendto(
                command.encode("utf-8"),
                (self.TELLO_IP, self.TELLO_PORT)
            )

            response, _ = self.socket.recvfrom(1024)
            response_str = response.decode("utf-8").strip()
            self.log(f"<< {response_str}")

            time.sleep(delay)  # Vent mellem kommandoer
            return response_str

        except socket.timeout:
            self.log("!! Timeout - ingen svar", "WARNING")
            return "error: timeout"
        except Exception as e:
            self.log(f"!! Fejl: {e}", "ERROR")
            return f"error: {e}"

    def disconnect(self):
        """Luk socket"""
        if self.socket:
            self.socket.close()
            self.socket = None
            self.is_connected = False
            self.log("Forbindelse lukket")

    def log(self, message: str, level: str = "INFO"):
        """Log til logger hvis tilgængelig"""
        if self.logger:
            self.logger.log(message, level)
        else:
            print(f"[{level}] {message}")
```

#### 2. Kommando Generator

**Fil:** `src/services/command_generator.py`

Konverter rute-segmenter til Tello-kommandoer:

```python
import math
from typing import List, Dict
from models.route import Route

class CommandGenerator:
    """Generere Tello flyvekommandoer fra rute"""

    def __init__(self):
        self.current_angle = 0.0  # Dronens aktuelle retning

    def generate_commands(self, route: Route) -> List[Dict]:
        """
        Generer komplet kommandoliste fra rute

        Returns:
            Liste af kommando-dicts: {"cmd": "forward", "value_cm": 100}
        """
        commands = []

        # Start sekvens
        commands.append({"cmd": "takeoff"})
        commands.append({"cmd": "up", "value_cm": route.height_cm})

        # Flyvning langs rute
        segments = route.get_segments()
        self.current_angle = 0.0

        for segment in segments:
            # Beregn rotation
            target_angle = segment.angle_deg()
            rotation_needed = self._calculate_rotation(target_angle)

            if abs(rotation_needed) > 1:  # Ignorer små rotationer
                if rotation_needed > 0:
                    commands.append({"cmd": "cw", "angle_deg": round(abs(rotation_needed))})
                else:
                    commands.append({"cmd": "ccw", "angle_deg": round(abs(rotation_needed))})

                self.current_angle = target_angle

            # Flyt fremad
            distance_cm = segment.distance_cm(route.scale_cm_per_pixel)
            commands.append({"cmd": "forward", "value_cm": distance_cm})

        # Landing
        commands.append({"cmd": "land"})

        return commands

    def _calculate_rotation(self, target_angle: float) -> float:
        """
        Beregn rotation fra current_angle til target_angle

        Returns:
            Positiv = cw (med uret), Negativ = ccw (mod uret)
        """
        diff = target_angle - self.current_angle

        # Normaliser til [-180, 180]
        while diff > 180:
            diff -= 360
        while diff < -180:
            diff += 360

        return diff

    @staticmethod
    def commands_to_tello_strings(commands: List[Dict]) -> List[str]:
        """
        Konverter kommando-dicts til Tello command strings

        Example:
            {"cmd": "forward", "value_cm": 100} → "forward 100"
        """
        result = []
        for cmd in commands:
            if cmd["cmd"] in ["takeoff", "land"]:
                result.append(cmd["cmd"])
            elif "value_cm" in cmd:
                result.append(f"{cmd['cmd']} {cmd['value_cm']}")
            elif "angle_deg" in cmd:
                result.append(f"{cmd['cmd']} {cmd['angle_deg']}")
            else:
                result.append(cmd["cmd"])
        return result
```

#### 3. Validator for Rutevalidering

**Fil:** `src/services/validator.py`

```python
from typing import List, Tuple
from models.route import Route

class RouteValidator:
    """Valider ruter før flyvning"""

    MIN_DISTANCE_CM = 20   # Tello minimum
    MAX_DISTANCE_CM = 500  # Tello maximum
    MIN_POINTS = 2

    @staticmethod
    def validate_route(route: Route) -> Tuple[bool, List[str]]:
        """
        Valider rute

        Returns:
            (is_valid, error_messages)
        """
        errors = []

        # Tjek antal punkter
        if len(route.points) < RouteValidator.MIN_POINTS:
            errors.append(f"Ruten skal have minimum {RouteValidator.MIN_POINTS} punkter")

        # Tjek segmenter
        segments = route.get_segments()
        if not segments:
            errors.append("Ruten har ingen segmenter")
            return (False, errors)

        for i, seg in enumerate(segments):
            dist_cm = seg.distance_cm(route.scale_cm_per_pixel)

            if dist_cm < RouteValidator.MIN_DISTANCE_CM:
                errors.append(
                    f"Segment {i+1}: {dist_cm} cm er for kort (min {RouteValidator.MIN_DISTANCE_CM} cm)"
                )

            if dist_cm > RouteValidator.MAX_DISTANCE_CM:
                errors.append(
                    f"Segment {i+1}: {dist_cm} cm er for langt (max {RouteValidator.MAX_DISTANCE_CM} cm)"
                )

        # Tjek skalering
        if route.scale_cm_per_pixel <= 0:
            errors.append("Skaleringen skal være positiv")

        # Tjek højde
        if route.height_cm < 20 or route.height_cm > 500:
            errors.append(f"Højde skal være mellem 20-500 cm (er: {route.height_cm} cm)")

        is_valid = len(errors) == 0
        return (is_valid, errors)
```

#### 4. Flight Controller

**Fil:** `src/drone/flight_controller.py`

High-level interface til flyvning:

```python
from typing import List
from .tello_client import TelloClient
from services.command_generator import CommandGenerator
from services.validator import RouteValidator
from models.route import Route

class FlightController:
    """Koordinerer flyvning med Tello"""

    def __init__(self, logger=None):
        self.client = TelloClient(logger)
        self.generator = CommandGenerator()
        self.logger = logger

    def fly_route(self, route: Route) -> bool:
        """
        Flyv en rute med sikkerhedstjek

        Returns:
            True hvis succesfuld, False ved fejl
        """
        # Sikkerhedstjek
        is_valid, errors = RouteValidator.validate_route(route)
        if not is_valid:
            for error in errors:
                self.log(error, "ERROR")
            return False

        # Forbind
        if not self.client.connect():
            self.log("Kunne ikke forbinde til Tello", "ERROR")
            return False

        # Tjek batteri
        battery = self.client.send_command("battery?", delay=1)
        self.log(f"Batteri: {battery}%")

        # Generer kommandoer
        commands = self.generator.generate_commands(route)
        command_strings = CommandGenerator.commands_to_tello_strings(commands)

        self.log(f"Flyver rute med {len(command_strings)} kommandoer")

        # Udfør flyvning
        try:
            for i, cmd_str in enumerate(command_strings):
                response = self.client.send_command(cmd_str, delay=self._get_delay(cmd_str))

                if response != "ok" and not response.isdigit():
                    self.log(f"Kommando fejlede: {cmd_str} → {response}", "ERROR")
                    # Prøv nødlanding
                    self.client.send_command("land", delay=5)
                    return False

            self.log("Flyvning gennemført!", "SUCCESS")
            return True

        finally:
            self.client.disconnect()

    def _get_delay(self, command: str) -> float:
        """Bestem ventetid baseret på kommando"""
        if "takeoff" in command:
            return 7.0
        elif "land" in command:
            return 5.0
        elif "flip" in command:
            return 5.0
        else:
            return 3.0

    def log(self, message: str, level: str = "INFO"):
        if self.logger:
            self.logger.log(message, level)
```

#### 5. Simulering

**Fil:** `src/simulation/simulator.py`

Simpel animation af dronen langs ruten:

```python
import tkinter as tk
import math
from typing import List
from models.route import Route
from services.command_generator import CommandGenerator

class RouteSimulator:
    """Simuler drone-flyvning på canvas"""

    def __init__(self, canvas: tk.Canvas, route: Route, logger=None):
        self.canvas = canvas
        self.route = route
        self.logger = logger
        self.drone_marker = None
        self.is_running = False
        self.current_step = 0

    def start_simulation(self):
        """Start animation"""
        if self.is_running:
            return

        # Generer kommandoer
        generator = CommandGenerator()
        self.commands = generator.generate_commands(self.route)

        # Opret drone-markør (lille trekant)
        if len(self.route.points) > 0:
            start = self.route.points[0]
            self.drone_marker = self._create_drone_marker(start.x, start.y)

        self.is_running = True
        self.current_step = 0
        self._animate_step()

    def _create_drone_marker(self, x, y):
        """Opret trekant som drone-markør"""
        size = 10
        points = [
            x, y - size,      # Top
            x - size, y + size,  # Bottom left
            x + size, y + size   # Bottom right
        ]
        return self.canvas.create_polygon(
            points, fill="red", outline="black", tags="drone"
        )

    def _animate_step(self):
        """Animér ét segment"""
        if not self.is_running or self.current_step >= len(self.route.points) - 1:
            self.stop_simulation()
            return

        # Hent nuværende og næste punkt
        p1 = self.route.points[self.current_step]
        p2 = self.route.points[self.current_step + 1]

        # Animér bevægelse
        self._move_drone_to(p2.x, p2.y, steps=20)

        self.current_step += 1
        self.canvas.after(1000, self._animate_step)  # Næste efter 1 sek

    def _move_drone_to(self, target_x, target_y, steps=20):
        """Flyt drone-markør til target i steps"""
        if not self.drone_marker:
            return

        # Beregn delta per step
        coords = self.canvas.coords(self.drone_marker)
        current_x = (coords[0] + coords[2] + coords[4]) / 3
        current_y = (coords[1] + coords[3] + coords[5]) / 3

        dx = (target_x - current_x) / steps
        dy = (target_y - current_y) / steps

        # Flyt gradvist
        for i in range(steps):
            self.canvas.move(self.drone_marker, dx, dy)
            self.canvas.update()
            self.canvas.after(50)  # 50ms mellem steps

    def stop_simulation(self):
        """Stop animation"""
        self.is_running = False
        if self.logger:
            self.logger.log("Simulering afsluttet")
```

#### 6. Integration i Main Window

**Opdater:** `src/ui/main_window.py`

Tilføj knapper for "Flyv Rute" og "Simuler":

```python
# I toolbar callbacks
self.callbacks = {
    'clear_route': self.clear_route,
    'import_image': self.import_image,
    'export_json': self.export_json,
    'fly_route': self.fly_route,        # NY
    'simulate_route': self.simulate_route  # NY
}

def fly_route(self):
    """Flyv ruten med Tello"""
    # Opdater route med skalering og højde
    self.route.scale_cm_per_pixel = self.toolbar.get_scale()
    self.route.height_cm = self.toolbar.get_height()

    # Start flyvning
    controller = FlightController(logger=self.log_panel)
    success = controller.fly_route(self.route)

    if success:
        self.log_panel.log("Flyvning gennemført!", "SUCCESS")
    else:
        self.log_panel.log("Flyvning fejlede", "ERROR")

def simulate_route(self):
    """Simuler ruten"""
    self.route.scale_cm_per_pixel = self.toolbar.get_scale()
    self.route.height_cm = self.toolbar.get_height()

    simulator = RouteSimulator(self.canvas_widget.canvas, self.route, self.log_panel)
    simulator.start_simulation()
```

#### 7. Opdater JSON med Kommandoer

**Opdater:** `src/services/json_io.py`

```python
# I export_route metoden, tilføj kommandoer:
from services.command_generator import CommandGenerator

def export_route(route: Route, filepath: str):
    generator = CommandGenerator()
    commands = generator.generate_commands(route)

    data = {
        "name": route.name,
        "height_cm": route.height_cm,
        "scale_cm_per_pixel": route.scale_cm_per_pixel,
        "background_image": route.background_image_path,
        "points": [p.to_dict() for p in route.points],
        "commands": commands  # NU INKLUDERET
    }
    # ... rest of method
```

### Succeskritier

#### Automatisk Verifikation:
- [ ] Validator kan køres: `python -m pytest tests/test_validator.py`
- [ ] CommandGenerator kan køres: `python -m pytest tests/test_command_generator.py`
- [ ] Ingen import-fejl ved start

#### Manuel Verifikation:
- [ ] "Simuler" knap starter animation på canvas
- [ ] Drone-markør bevæger sig langs ruten
- [ ] "Flyv Rute" knap forsøger at forbinde til Tello (fejler OK hvis ingen drone)
- [ ] Sikkerhedstjek viser fejlbesked hvis segment er < 20 cm
- [ ] Sikkerhedstjek viser fejlbesked hvis segment er > 500 cm
- [ ] Log panel viser alle kommandoer under flyvning
- [ ] Eksporteret JSON indeholder `commands` array
- [ ] Fysisk test med Tello: Dronen letter, flyver rute, lander

**Implementation Note:** Efter denne fase skal programmet kunne flyve simple ruter med en fysisk Tello. Test med en meget simpel rute (2-3 punkter) først.

---

## Fase 3: UX Forbedringer

### Oversigt
Forbedre brugeroplevelsen med snap-to-grid, live distance-visning, kommando-preview, og billede-skalering.

### Ændringer Påkrævet

#### 1. Snap-to-Grid

**Opdater:** `src/ui/canvas_widget.py`

```python
class CanvasWidget:
    def __init__(self, parent, route_model, on_point_added):
        # ... existing code ...
        self.grid_size = 10  # pixels
        self.snap_enabled = True

    def toggle_snap(self):
        """Toggle snap-to-grid on/off"""
        self.snap_enabled = not self.snap_enabled

    def _snap_to_grid(self, x, y):
        """Snap koordinater til grid"""
        if not self.snap_enabled:
            return (x, y)

        snapped_x = round(x / self.grid_size) * self.grid_size
        snapped_y = round(y / self.grid_size) * self.grid_size
        return (snapped_x, snapped_y)

    def on_left_click(self, event):
        """Tilføj nyt punkt med snap"""
        x, y = self._snap_to_grid(event.x, event.y)
        self.route.add_point(x, y)
        self.redraw_route()
        self.on_point_added()

    def draw_grid(self):
        """Tegn grid-linjer på canvas"""
        self.canvas.delete("grid")

        width = self.canvas.winfo_width()
        height = self.canvas.winfo_height()

        # Vertikale linjer
        for x in range(0, width, self.grid_size):
            self.canvas.create_line(
                x, 0, x, height,
                fill="lightgray", tags="grid"
            )

        # Horisontale linjer
        for y in range(0, height, self.grid_size):
            self.canvas.create_line(
                0, y, width, y,
                fill="lightgray", tags="grid"
            )

        self.canvas.tag_lower("grid")
```

#### 2. Live Distance og Vinkel-visning

**Opdater:** `src/ui/canvas_widget.py`

```python
def __init__(self, parent, route_model, on_point_added):
    # ... existing code ...
    self.preview_line = None
    self.info_text = None

    # Bind mouse move
    self.canvas.bind("<Motion>", self.on_mouse_move)

def on_mouse_move(self, event):
    """Vis preview af næste segment"""
    if len(self.route.points) == 0:
        return

    last_point = self.route.points[-1]
    mouse_x, mouse_y = event.x, event.y

    # Slet gammel preview
    self.canvas.delete("preview")

    # Tegn preview-linje
    self.preview_line = self.canvas.create_line(
        last_point.x, last_point.y, mouse_x, mouse_y,
        fill="gray", dash=(4, 4), tags="preview"
    )

    # Beregn distance og vinkel
    dx = mouse_x - last_point.x
    dy = mouse_y - last_point.y
    dist_pixels = math.sqrt(dx**2 + dy**2)
    dist_cm = dist_pixels * self.route.scale_cm_per_pixel

    angle_rad = math.atan2(-dy, dx)  # Vend Y
    angle_deg = math.degrees(angle_rad)

    # Vis info
    info = f"{dist_pixels:.0f} px | {dist_cm:.0f} cm | {angle_deg:.0f}°"
    self.info_text = self.canvas.create_text(
        mouse_x + 10, mouse_y - 10,
        text=info, anchor="nw", tags="preview"
    )
```

#### 3. Kommando Preview Panel

**Ny fil:** `src/ui/command_preview.py`

```python
import tkinter as tk
from typing import List
from services.command_generator import CommandGenerator

class CommandPreview:
    """Panel der viser genererede kommandoer"""

    def __init__(self, parent):
        self.frame = tk.Frame(parent)

        tk.Label(self.frame, text="Genererede Kommandoer:").pack()

        self.listbox = tk.Listbox(self.frame, height=15)
        scrollbar = tk.Scrollbar(self.frame, command=self.listbox.yview)
        self.listbox.configure(yscrollcommand=scrollbar.set)

        self.listbox.pack(side='left', fill='both', expand=True)
        scrollbar.pack(side='right', fill='y')

    def update_commands(self, route):
        """Opdater kommando-liste baseret på rute"""
        self.listbox.delete(0, tk.END)

        if len(route.points) < 2:
            return

        generator = CommandGenerator()
        commands = generator.generate_commands(route)
        command_strings = CommandGenerator.commands_to_tello_strings(commands)

        for i, cmd in enumerate(command_strings, 1):
            self.listbox.insert(tk.END, f"{i}. {cmd}")
```

**Integration i MainWindow:**

```python
# Tilføj preview panel
self.command_preview = CommandPreview(right_panel)

# Opdater når rute ændres
def on_point_added(self):
    self.command_preview.update_commands(self.route)
```

#### 4. Billede Auto-skalering

**Opdater:** `src/ui/canvas_widget.py`

```python
def load_background_image(self, image_path, fit_mode="fit"):
    """
    Indlæs og skaler baggrundsbillede

    fit_mode:
        - "fit": Skaler til at passe i canvas
        - "fill": Fyld canvas (crop)
        - "stretch": Stræk til canvas størrelse
        - "original": Ingen skalering
    """
    from PIL import Image, ImageTk

    img = Image.open(image_path)
    canvas_width = self.canvas.winfo_width()
    canvas_height = self.canvas.winfo_height()

    if fit_mode == "fit":
        img.thumbnail((canvas_width, canvas_height), Image.Resampling.LANCZOS)
    elif fit_mode == "fill":
        # Beregn aspect ratio
        img_ratio = img.width / img.height
        canvas_ratio = canvas_width / canvas_height

        if img_ratio > canvas_ratio:
            new_height = canvas_height
            new_width = int(new_height * img_ratio)
        else:
            new_width = canvas_width
            new_height = int(new_width / img_ratio)

        img = img.resize((new_width, new_height), Image.Resampling.LANCZOS)
    elif fit_mode == "stretch":
        img = img.resize((canvas_width, canvas_height), Image.Resampling.LANCZOS)

    self.bg_image = ImageTk.PhotoImage(img)

    if self.bg_image_id:
        self.canvas.delete(self.bg_image_id)

    self.bg_image_id = self.canvas.create_image(
        0, 0, anchor="nw", image=self.bg_image
    )
    self.canvas.tag_lower(self.bg_image_id)
```

### Succeskritier

#### Automatisk Verifikation:
- [ ] Program starter uden fejl
- [ ] PIL/Pillow er installeret korrekt

#### Manuel Verifikation:
- [ ] Grid vises på canvas
- [ ] Punkter snapper til grid når snap er aktiveret
- [ ] Mouse movement viser preview-linje og info (distance, vinkel)
- [ ] Kommando-preview opdateres automatisk ved nye punkter
- [ ] Baggrundsbillede skaleres korrekt med "fit" mode
- [ ] UI er responsivt og flydende

**Implementation Note:** Denne fase gør programmet mere brugervenligt. Test med rigtige brugere (børn) for feedback.

---

## Fase 4: Avancerede Features

### Oversigt
Implementer speed-kontrol pr. segment, rute-optimering, JSON-import, og visuelle forbedringer.

### Ændringer Påkrævet

#### 1. Speed pr. Segment

**Opdater:** `src/models/segment.py`

```python
class Segment:
    def __init__(self, p1, p2, speed_cm_s=None):
        self.p1 = p1
        self.p2 = p2
        self.dx = p2.x - p1.x
        self.dy = p2.y - p1.y
        self.speed_cm_s = speed_cm_s  # None = brug default
```

**Opdater:** `src/services/command_generator.py`

```python
# Før forward kommando
if segment.speed_cm_s:
    commands.append({"cmd": "speed", "value": segment.speed_cm_s})

commands.append({"cmd": "forward", "value_cm": distance_cm})
```

#### 2. Rute-optimering

**Ny fil:** `src/services/route_optimizer.py`

```python
from typing import List
from models.route import Route

class RouteOptimizer:
    """Optimer ruter for bedre flyvning"""

    @staticmethod
    def optimize(route: Route, min_segment_cm=30, angle_threshold=5) -> Route:
        """
        Optimer rute ved at:
        - Fjerne meget små segmenter
        - Merge segmenter i samme retning
        - Fjerne 0° rotationer
        """
        optimized = Route()
        optimized.name = route.name + " (optimeret)"
        optimized.height_cm = route.height_cm
        optimized.scale_cm_per_pixel = route.scale_cm_per_pixel

        if len(route.points) < 2:
            return optimized

        # Start med første punkt
        optimized.add_point(route.points[0].x, route.points[0].y)

        # Merge punkter
        for i in range(1, len(route.points)):
            current = route.points[i]
            last = optimized.points[-1]

            # Beregn distance
            dx = current.x - last.x
            dy = current.y - last.y
            dist_pixels = math.sqrt(dx**2 + dy**2)
            dist_cm = dist_pixels * route.scale_cm_per_pixel

            # Hvis segmentet er for kort, spring over
            if dist_cm < min_segment_cm:
                continue

            # Tjek om retning er næsten ens med forrige segment
            if len(optimized.points) >= 2:
                prev_seg_angle = # ... beregn
                curr_seg_angle = # ... beregn

                if abs(curr_seg_angle - prev_seg_angle) < angle_threshold:
                    # Erstat sidste punkt (merge segmenter)
                    optimized.points[-1] = current
                    continue

            optimized.add_point(current.x, current.y)

        return optimized
```

#### 3. JSON Import

**Opdater:** `src/ui/main_window.py`

```python
def import_route(self):
    """Indlæs rute fra JSON fil"""
    filepath = filedialog.askopenfilename(
        title="Vælg rute",
        filetypes=[("JSON filer", "*.json")],
        initialdir="./routes"
    )

    if not filepath:
        return

    try:
        self.route = JSONHandler.import_route(filepath)

        # Opdater UI
        self.toolbar.scale_entry.delete(0, tk.END)
        self.toolbar.scale_entry.insert(0, str(self.route.scale_cm_per_pixel))

        self.toolbar.height_entry.delete(0, tk.END)
        self.toolbar.height_entry.insert(0, str(self.route.height_cm))

        # Indlæs baggrund hvis angivet
        if self.route.background_image_path:
            self.canvas_widget.load_background_image(self.route.background_image_path)

        # Gentegn rute
        self.canvas_widget.redraw_route()

        self.log_panel.log(f"Indlæst rute: {self.route.name}")

    except Exception as e:
        messagebox.showerror("Fejl", f"Kunne ikke indlæse rute: {e}")
```

#### 4. Segment Farver (Validering)

**Opdater:** `src/ui/canvas_widget.py`

```python
def redraw_route(self):
    """Gentegn med farver baseret på validering"""
    self.canvas.delete("route")

    points = self.route.get_points()
    segments = self.route.get_segments()

    for i, seg in enumerate(segments):
        dist_cm = seg.distance_cm(self.route.scale_cm_per_pixel)

        # Bestem farve
        if dist_cm < 20:
            color = "red"  # For kort
        elif dist_cm > 500:
            color = "orange"  # For langt
        else:
            color = "green"  # OK

        # Tegn linje
        p1, p2 = seg.p1, seg.p2
        self.canvas.create_line(
            p1.x, p1.y, p2.x, p2.y,
            fill=color, width=3, tags="route"
        )

    # Tegn punkter
    for i, point in enumerate(points):
        radius = 5
        fill = "darkgreen" if i == 0 else "blue"
        self.canvas.create_oval(
            point.x - radius, point.y - radius,
            point.x + radius, point.y + radius,
            fill=fill, outline="black", tags="route"
        )
```

#### 5. Retningspile på Segmenter

**Opdater:** `src/ui/canvas_widget.py`

```python
def _draw_arrow(self, x1, y1, x2, y2):
    """Tegn pil i midten af segment"""
    # Midtpunkt
    mid_x = (x1 + x2) / 2
    mid_y = (y1 + y2) / 2

    # Retning
    dx = x2 - x1
    dy = y2 - y1
    length = math.sqrt(dx**2 + dy**2)

    if length < 10:
        return

    # Normaliser
    dx /= length
    dy /= length

    # Pilhoved
    arrow_size = 8
    angle = math.radians(30)

    # Beregn pilhoved-punkter
    left_x = mid_x - arrow_size * (dx * math.cos(angle) + dy * math.sin(angle))
    left_y = mid_y - arrow_size * (dy * math.cos(angle) - dx * math.sin(angle))

    right_x = mid_x - arrow_size * (dx * math.cos(angle) - dy * math.sin(angle))
    right_y = mid_y - arrow_size * (dy * math.cos(angle) + dx * math.sin(angle))

    # Tegn pil
    self.canvas.create_line(mid_x, mid_y, left_x, left_y, fill="black", width=2, tags="route")
    self.canvas.create_line(mid_x, mid_y, right_x, right_y, fill="black", width=2, tags="route")
```

### Succeskritier

#### Automatisk Verifikation:
- [ ] RouteOptimizer kan importeres
- [ ] Unit tests for optimizer passerer

#### Manuel Verifikation:
- [ ] JSON import genskaber rute korrekt på canvas
- [ ] Segmenter viser farver baseret på validering (grøn/rød/orange)
- [ ] Retningspile vises på alle segmenter
- [ ] Rute-optimering kan køres og reducerer antal punkter
- [ ] Speed kommandoer inkluderes i genererede kommandoer
- [ ] Alle features fungerer sammen uden konflikter

**Implementation Note:** Dette er den fulde funktionalitet. Test grundigt før release.

---

## Testing Strategi

### Unit Tests

**Fil:** `tests/test_route_calculator.py`

```python
import unittest
import math
from models.segment import Segment
from models.point import Point

class TestSegment(unittest.TestCase):
    def test_distance_pixels(self):
        p1 = Point(0, 0)
        p2 = Point(30, 40)
        seg = Segment(p1, p2)

        self.assertAlmostEqual(seg.distance_pixels(), 50.0)

    def test_distance_cm(self):
        p1 = Point(0, 0)
        p2 = Point(100, 0)
        seg = Segment(p1, p2)

        # 100 pixels * 0.5 cm/pixel = 50 cm
        self.assertEqual(seg.distance_cm(0.5), 50)

    def test_angle_horizontal(self):
        p1 = Point(0, 0)
        p2 = Point(100, 0)
        seg = Segment(p1, p2)

        self.assertAlmostEqual(seg.angle_deg(), 0.0)

    def test_angle_vertical_up(self):
        p1 = Point(0, 100)
        p2 = Point(0, 0)  # Canvas Y er inverteret
        seg = Segment(p1, p2)

        self.assertAlmostEqual(seg.angle_deg(), 90.0)
```

**Fil:** `tests/test_validator.py`

```python
import unittest
from models.route import Route
from services.validator import RouteValidator

class TestValidator(unittest.TestCase):
    def test_valid_route(self):
        route = Route()
        route.scale_cm_per_pixel = 1.0
        route.add_point(0, 0)
        route.add_point(100, 0)  # 100 cm - valid

        is_valid, errors = RouteValidator.validate_route(route)

        self.assertTrue(is_valid)
        self.assertEqual(len(errors), 0)

    def test_too_short_segment(self):
        route = Route()
        route.scale_cm_per_pixel = 1.0
        route.add_point(0, 0)
        route.add_point(10, 0)  # 10 cm - for kort

        is_valid, errors = RouteValidator.validate_route(route)

        self.assertFalse(is_valid)
        self.assertGreater(len(errors), 0)
```

**Fil:** `tests/test_command_generator.py`

```python
import unittest
from models.route import Route
from services.command_generator import CommandGenerator

class TestCommandGenerator(unittest.TestCase):
    def test_simple_forward(self):
        route = Route()
        route.scale_cm_per_pixel = 1.0
        route.height_cm = 80
        route.add_point(0, 0)
        route.add_point(100, 0)

        gen = CommandGenerator()
        commands = gen.generate_commands(route)

        # Skal indeholde: takeoff, up, forward, land
        cmd_types = [c["cmd"] for c in commands]
        self.assertIn("takeoff", cmd_types)
        self.assertIn("up", cmd_types)
        self.assertIn("forward", cmd_types)
        self.assertIn("land", cmd_types)

    def test_rotation(self):
        route = Route()
        route.scale_cm_per_pixel = 1.0
        route.add_point(0, 0)
        route.add_point(100, 0)  # Fremad
        route.add_point(100, 100)  # Drej 90° ccw (op)

        gen = CommandGenerator()
        commands = gen.generate_commands(route)

        # Skal indeholde rotation
        cmd_types = [c["cmd"] for c in commands]
        self.assertTrue("cw" in cmd_types or "ccw" in cmd_types)
```

### Integration Tests

**Manual test procedure:**

1. **Tegning:**
   - Start program
   - Klik 5 punkter på canvas
   - Verificer linjer forbinder punkterne
   - Tryk ESC og verificer ruten bevares

2. **Baggrund:**
   - Import et billede (PNG/JPG)
   - Verificer det vises som baggrund
   - Verificer ruten tegnes ovenpå

3. **Skalering:**
   - Indtast "0.5" i skalering
   - Tegn 200 pixel segment
   - Verificer preview viser "100 cm"

4. **JSON:**
   - Eksporter rute
   - Luk program
   - Start igen og importer samme rute
   - Verificer rute er identisk

5. **Validering:**
   - Tegn meget kort segment (< 20 cm)
   - Verificer rød farve
   - Verificer fejlbesked ved forsøg på flyvning

6. **Simulering:**
   - Tegn rute med 4-5 punkter
   - Klik "Simuler"
   - Verificer drone-markør følger ruten

7. **Fysisk flyvning:**
   - Tænd Tello drone
   - Forbind computer til Tello WiFi
   - Tegn meget simpel rute (2 punkter, 100 cm)
   - Klik "Flyv Rute"
   - Verificer drone letter, flyver, og lander

### Manuel Test Checklist

- [ ] Program starter på forskellige platforme (Windows, Mac, Linux)
- [ ] Alle knapper reagerer korrekt
- [ ] Fejlmeddelelser er forståelige
- [ ] Performance er acceptabel med store ruter (50+ punkter)
- [ ] Ingen crashes ved ugyldige inputs
- [ ] Log panel viser relevante beskeder
- [ ] Grid kan slås til/fra
- [ ] Snap fungerer korrekt
- [ ] Kommando-preview opdateres i real-time

---

## Performance Overvejelser

### Mulige Optimeringer

1. **Canvas Rendering:**
   - Brug `canvas.itemconfig()` i stedet for slet/gentegn ved små ændringer
   - Implementer dirty-rectangle rendering for store ruter

2. **Kommando-generering:**
   - Cache kommandoer indtil rute ændres
   - Lazy evaluation af segmenter

3. **Simulering:**
   - Reducer animation steps for lange ruter
   - Implementer "skip" funktion

4. **Baggrundsbilleder:**
   - Resize billeder til canvas størrelse ved indlæsning
   - Cache resized versioner

### Memory Management

- Begræns antal undo-steps til 20
- Ryd canvas objekter korrekt ved ryd/import
- Frigør PIL billeder når ikke i brug

---

## Migrations Noter

Ingen database migrations da programmet bruger JSON-filer.

**Bagudkompatibilitet:**

Hvis JSON-format ændres:
1. Gem version nummer i JSON
2. Implementer migration-funktion i `json_io.py`

```python
def migrate_json(data):
    """Migrer gamle JSON formater"""
    version = data.get("version", 1)

    if version == 1:
        # Tilføj manglende felter
        data["version"] = 2
        data["created_at"] = "unknown"

    return data
```

---

## Referencer

- **Kravspecifikation:** `Tello_Route_Planner_Kravspecifikation.md`
- **Tello SDK Dokumentation:** https://dl-cdn.ryzerobotics.com/downloads/Tello/Tello%20SDK%202.0%20User%20Guide.pdf
- **Original kode eksempel:** `tello_flight.py`
- **Tkinter dokumentation:** https://docs.python.org/3/library/tkinter.html
- **PIL/Pillow docs:** https://pillow.readthedocs.io/

---

## Appendix: Eksempel JSON

**Fil:** `routes/example_square.json`

```json
{
  "name": "Firkantet rute",
  "height_cm": 80,
  "scale_cm_per_pixel": 0.5,
  "background_image": "assets/maps/coding_pirates_room.png",
  "points": [
    {"x": 100, "y": 100},
    {"x": 300, "y": 100},
    {"x": 300, "y": 300},
    {"x": 100, "y": 300},
    {"x": 100, "y": 100}
  ],
  "commands": [
    {"cmd": "takeoff"},
    {"cmd": "up", "value_cm": 80},
    {"cmd": "forward", "value_cm": 100},
    {"cmd": "cw", "angle_deg": 90},
    {"cmd": "forward", "value_cm": 100},
    {"cmd": "cw", "angle_deg": 90},
    {"cmd": "forward", "value_cm": 100},
    {"cmd": "cw", "angle_deg": 90},
    {"cmd": "forward", "value_cm": 100},
    {"cmd": "land"}
  ]
}
```

---

## Quick Start Guide (Efter Implementation)

```bash
# 1. Installer dependencies
pip install -r requirements.txt

# 2. Kør programmet
python -m src.main

# 3. Første flyvning:
# - Tegn en simpel rute (2-3 punkter)
# - Sæt skalering til 1.0
# - Klik "Simuler" først
# - Tænd Tello og forbind
# - Klik "Flyv Rute"
```

---

**Dokument Version:** 1.0
**Dato:** 2025-11-15
**Forfatter:** Claude Code Implementation Plan Generator
