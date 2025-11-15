# Tello Route Planner

Et Python-baseret GUI-program til at tegne, simulere og flyve ruter med DJI/Ryze Tello droner. Designet til brug i Coding Pirates og andre uddannelsesmiljøer.

![Python Version](https://img.shields.io/badge/python-3.8+-blue.svg)
![License](https://img.shields.io/badge/license-MIT-green.svg)
![Status](https://img.shields.io/badge/status-in%20development-yellow.svg)

## Oversigt

Tello Route Planner gør det nemt at:
- ✏️ Tegne flyveruter med musen
- 🗺️ Importere baggrundskort
- 📏 Skalere ruter til virkelige dimensioner (centimeter)
- 🤖 Generere Tello-flyvekommandoer automatisk
- 💾 Gemme og indlæse ruter som JSON
- 🎬 Simulere flyvning før afvikling
- 🚁 Flyve ruten med en fysisk Tello-drone
- 🔒 Sikkerhedstjek før flyvning

## Features

### Nuværende Status
- 📋 Kravspecifikation færdig
- 📐 Implementeringsplan færdig
- 🔨 Kodebase under udvikling

### Planlagte Features

**Fase 1 (Prioritet 1):**
- Grundlæggende GUI med Tkinter
- Rute-tegning med museklik
- Baggrundsbillede import
- JSON eksport af ruter

**Fase 2 (Prioritet 1-2):**
- Tello drone integration via UDP
- Automatisk kommando-generering
- Sikkerhedstjek (segment længder 20-500 cm)
- Grundlæggende simulering

**Fase 3 (Prioritet 2-3):**
- Snap-to-grid funktionalitet
- Live distance/vinkel visning
- Kommando preview panel
- Billede auto-skalering

**Fase 4 (Prioritet 4-5):**
- Speed kontrol pr. segment
- Rute-optimering
- JSON import
- Segment farver (validering)
- Retningspile på ruten

## Installation

### Forudsætninger

- Python 3.8 eller nyere
- pip (Python package installer)

### Trin-for-trin Installation

1. **Klon repository:**
```bash
git clone <repository-url>
cd tello-rute-planner
```

2. **Opret virtual environment (anbefalet):**
```bash
# Windows
python -m venv venv
venv\Scripts\activate

# macOS/Linux
python3 -m venv venv
source venv/bin/activate
```

3. **Installer dependencies:**
```bash
pip install -r requirements.txt
```

### Tello Drone Setup

1. Tænd Tello dronen
2. Forbind din computer til Tello WiFi-netværk (typisk "TELLO-XXXXXX")
3. Dronen er nu klar på IP: `192.168.10.1`

## Brug

### Start Programmet

```bash
python -m src.main
```

### Grundlæggende Workflow

1. **Tegn en rute:**
   - Klik med venstre museknap for at tilføje punkter
   - Punkter forbindes automatisk med linjer
   - Tryk `ESC` for at stoppe tegning
   - Tryk `H` for at lukke ruten (tilbage til start)

2. **Importér baggrundskort (valgfrit):**
   - Klik "Importér Billede"
   - Vælg PNG/JPG fil
   - Billedet vises som baggrund

3. **Angiv skalering:**
   - Indtast "cm per pixel" i inputfeltet
   - Eksempel: `0.5` = 1 pixel = 0.5 cm
   - Eksempel: `2.0` = 1 pixel = 2 cm

4. **Angiv flyvehøjde:**
   - Indtast ønsket højde i cm (20-500 cm)
   - Anbefalet: 80-100 cm

5. **Gem rute:**
   - Klik "Eksportér JSON"
   - Ruten gemmes i `/routes/` mappen

6. **Simuler flyvning:**
   - Klik "Simuler"
   - Se drone-markør flyve ruten på skærmen

7. **Flyv med Tello:**
   - Forbind til Tello WiFi
   - Klik "Flyv Rute"
   - Følg sikkerhedsinstruktioner

## Projektstruktur

```
tello-rute-planner/
│
├── src/                          # Kildekode
│   ├── main.py                   # Entry point
│   ├── ui/                       # GUI komponenter
│   │   ├── main_window.py
│   │   ├── canvas_widget.py
│   │   ├── toolbar.py
│   │   └── log_panel.py
│   ├── models/                   # Data modeller
│   │   ├── route.py
│   │   ├── point.py
│   │   └── segment.py
│   ├── services/                 # Forretningslogik
│   │   ├── route_calculator.py
│   │   ├── command_generator.py
│   │   ├── json_io.py
│   │   └── validator.py
│   ├── drone/                    # Drone kommunikation
│   │   ├── tello_client.py
│   │   └── flight_controller.py
│   └── simulation/               # Simulering
│       └── simulator.py
│
├── routes/                       # Gemte ruter (JSON)
├── assets/                       # Baggrundsbilleder
├── tests/                        # Unit tests
├── docs/                         # Dokumentation
│
├── requirements.txt              # Python dependencies
├── README.md                     # Dette dokument
├── Implementeringsplan.md        # Detaljeret implementeringsplan
└── Tello_Route_Planner_Kravspecifikation.md  # Kravspecifikation
```

## JSON Format

Ruter gemmes i følgende format:

```json
{
  "name": "Min Rute",
  "height_cm": 80,
  "scale_cm_per_pixel": 1.0,
  "background_image": "map.png",
  "points": [
    {"x": 100, "y": 200},
    {"x": 200, "y": 200},
    {"x": 200, "y": 300}
  ],
  "commands": [
    {"cmd": "takeoff"},
    {"cmd": "up", "value_cm": 80},
    {"cmd": "forward", "value_cm": 100},
    {"cmd": "cw", "angle_deg": 90},
    {"cmd": "forward", "value_cm": 100},
    {"cmd": "land"}
  ]
}
```

## Tello Kommandoer

Programmet genererer følgende Tello SDK kommandoer:

| Kommando | Beskrivelse | Eksempel |
|----------|-------------|----------|
| `command` | Aktivér SDK mode | `command` |
| `takeoff` | Start flyvning | `takeoff` |
| `land` | Land dronen | `land` |
| `up X` | Flyv X cm op | `up 80` |
| `down X` | Flyv X cm ned | `down 50` |
| `forward X` | Flyv X cm fremad | `forward 100` |
| `cw X` | Drej X grader med uret | `cw 90` |
| `ccw X` | Drej X grader mod uret | `ccw 45` |
| `speed X` | Sæt hastighed (10-100 cm/s) | `speed 50` |

**Begrænsninger:**
- Minimum distance pr. kommando: 20 cm
- Maximum distance pr. kommando: 500 cm
- Minimum/maximum højde: 20-500 cm

## Sikkerhed

### Før Flyvning

- ✅ Kontroller batteriniveau (min. 20%)
- ✅ Sørg for fri plads (min. 3x3 meter)
- ✅ Fjern forhindringer fra ruten
- ✅ Hold øje med dronen under hele flyvningen
- ✅ Test med simulering først
- ✅ Start med simple ruter (2-3 punkter)

### Under Flyvning

- 🚨 Lad være med at berøre dronen
- 🚨 Hold afstand (min. 1 meter)
- 🚨 Vær klar til nødlanding
- 🚨 Afbryd ved uventet opførsel

### Nødprocedure

Hvis dronen opfører sig uventet:
1. Tryk `ESC` i programmet (stopper kommandoer)
2. Brug Tello app til manuel kontrol
3. Land dronen manuelt

## Development

### Kør Tests

```bash
# Kør alle tests
python -m pytest tests/

# Kør specifikke tests
python -m pytest tests/test_validator.py

# Med coverage
python -m pytest --cov=src tests/
```

### Code Style

Projektet følger PEP 8 retningslinjer.

```bash
# Formatter kode
black src/

# Linting
pylint src/

# Type checking
mypy src/
```

### Bidrag

1. Fork projektet
2. Opret feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit dine ændringer (`git commit -m 'Add AmazingFeature'`)
4. Push til branch (`git push origin feature/AmazingFeature`)
5. Åbn en Pull Request

## Troubleshooting

### Problem: Kan ikke forbinde til Tello

**Løsning:**
1. Tjek at dronen er tændt (blinker gult/grønt)
2. Verificer WiFi forbindelse til Tello netværk
3. Test med: `ping 192.168.10.1`
4. Genstart dronen og prøv igen

### Problem: Dronen reagerer ikke på kommandoer

**Løsning:**
1. Tjek log panel for fejlmeddelelser
2. Verificer at `command` kommando returnerede "ok"
3. Kontroller batteri niveau
4. Genstart programmet og dronen

### Problem: Segmenter er for korte/lange

**Løsning:**
1. Juster skalering (cm per pixel)
2. Tegn nye punkter længere fra hinanden
3. Tjek validerings-farver (grøn = OK)

### Problem: Simulering kører ikke

**Løsning:**
1. Verificer at ruten har minimum 2 punkter
2. Tjek log panel for fejl
3. Genstart programmet

## Ressourcer

### Dokumentation

- [Implementeringsplan](Implementeringsplan.md) - Detaljeret teknisk plan
- [Kravspecifikation](Tello_Route_Planner_Kravspecifikation.md) - Funktionelle krav

### Tello SDK

- [Tello SDK 2.0 User Guide](https://dl-cdn.ryzerobotics.com/downloads/Tello/Tello%20SDK%202.0%20User%20Guide.pdf)
- [Tello EDU SDK](https://dl-cdn.ryzerobotics.com/downloads/Tello/Tello%20SDK%202.0%20User%20Guide.pdf)

### Python Libraries

- [Tkinter Documentation](https://docs.python.org/3/library/tkinter.html)
- [Pillow (PIL) Documentation](https://pillow.readthedocs.io/)

## Roadmap

- [x] Kravspecifikation
- [x] Implementeringsplan
- [x] Git repository setup
- [ ] Fase 1: Grundlæggende GUI (in progress)
- [ ] Fase 2: Tello integration
- [ ] Fase 3: UX forbedringer
- [ ] Fase 4: Avancerede features
- [ ] Release v1.0

## License

MIT License - se [LICENSE](LICENSE) fil for detaljer.

## Kontakt

**Projekt:** Tello Route Planner
**Formål:** Uddannelse / Coding Pirates
**Status:** Under udvikling

## Anerkendelser

- DJI/Ryze for Tello SDK
- Coding Pirates for inspiration
- Python & Tkinter communities

---

**Vigtigt:** Dette er uddannelsessoftware. Brug altid forsigtighed når du flyver droner. Følg lokale love og regler for drone-flyvning.
