# Kravspecifikation for Tello Route Planner (Python GUI)

Dette dokument beskriver kravene til et Python-baseret GUI-program, der gør det muligt at:

- Tegne ruter med musen
- Indlæse baggrundskort
- Skalere kort til virkelige centimeter
- Konvertere ruten til Tello-flyvekommandoer
- Gemme ruter som JSON
- Simulere ruter
- Flyve ruten på en Tello-drone

Programmet skal kunne bruges af børn og unge i Coding Pirates.

GUI bygges i Tkinter, dronestyring via Tello SDK (UDP).

## 1. Overordnet funktionalitet

Programmet skal kunne:

- Give en tegneflade til ruter
- Lade brugeren importere et baggrundsbillede
- Lade brugeren definere skalering (pixel → cm)
- Generere Tello-kommandoer
- Gemme og indlæse rute-filer (JSON)
- Simulere flyvningen
- Flyve ruten med en fysisk Tello-drone
- Logge kommandoer og svar

## 2. Brugergrænseflade

Programmet skal bestå af:

### Ét hovedvindue med:

- En canvas (rute-tegning + baggrund)
- En sidebar eller værktøjslinje med:
  - Knapper (Ryd, Importér billede, Eksportér JSON, Flyv rute, Simuler)
  - Inputfelter for skalering og standardhøjde
- Et logpanel med status og flyvekommandoer

## 3. Rute-editor / tegnefunktioner

### 3.1 Tegning af punkter og linjer

**Prioritet: 1**

- Venstre klik på canvas: Opret nyt punkt
- Punkter forbindes i den rækkefølge, de er tegnet
- Segmenter vises som lige linjer
- Startpunkt markeres tydeligt

### 3.2 Tastaturstyring

- **ESC**: Stop tegning (men behold ruten)
- **H**: Luk ruten ved at tegne en linje tilbage til startpunktet

### 3.3 "Ryd rute"-knap

**Prioritet: 1**

- Fjerner alle punkter og linjer
- Fjerner genererede kommandoer i UI

### 3.4 Snap-to-grid

**Prioritet: 2**

- Punktkoordinater afrundes til nærmeste grid
- Fast gridstørrelse eller konfigurerbar

### 3.5 Live-distance og vinkelvisning

**Prioritet: 2**

Når musen bevæger sig efter at et punkt er valgt:

- Vis distance i pixel
- Vis distance i cm (via skalering)
- Vis vinkel i grader
- Vis som overlay eller i infopanel

### 3.6 Flyveretning-visning (pile på linjer)

**Prioritet: 5**

- Små pile på linjestykker viser bevægelsesretningen

## 4. Baggrundsbillede

### 4.1 Importér billede

**Prioritet: 1**

- Brugeren vælger en fil (png/jpg)
- Billedet vises som canvas-baggrund
- Ruten tegnes ovenpå

### 4.2 Skalering / resizing af billede

**Prioritet: 3**

- Baggrundskort kan autoskaleres til canvas
- Valgfri "fit to width/height"-logik

## 5. Skalering (pixel → centimeter)

### 5.1 Skaleringstal

Brugeren indtaster ét tal:

- "Centimeter per pixel"

**Eksempel:**
- 1 pixel = 0.5 cm

### 5.2 Brug af skalering

- Pixelafstand beregnes via Pythagoras
- Konverteres til centimeter
- Afrundes til heltal

**Rutevalidering:**

- Afstand < 20 cm → fejl (Tello min)
- Afstand > 500 cm → fejl (Tello max)

## 6. Flyvekommando-generering

### 6.1 Segmentberegning

For hvert punktpar (P1 → P2):

1. Beregn dx, dy i canvas
2. Vend Y-akse: `dy_math = -dy_canvas`
3. Beregn vinkel: `theta = atan2(dy_math, dx)`
4. Beregn rotationsbehov

**Omsæt til Tello-rotation:**

- `cw <angle>` hvis positiv vinkel
- `ccw <angle>` hvis negativ
- Flyt frem: `forward <distance_cm>`

### 6.2 Højde

Global højde angives af bruger, fx 80 cm (`up 80`).

### 6.3 Hastighed pr segment

**Prioritet: 4**

- Et segment kan have en specifik "speed"-værdi
- Default speed bruges hvis ikke angivet

### 6.4 Ruteoptimering

**Prioritet: 5**

- Afrund vinkler
- Fjern mikrosementer
- Fjern "0° drejninger"
- Merge meget små segmenter

## 7. JSON-format

JSON skal indeholde:

```json
{
  "name": "Route name",
  "height_cm": 80,
  "scale_cm_per_pixel": 1.5,
  "background_image": "map.png",
  "points": [
    {"x": 120, "y": 200},
    {"x": 180, "y": 250},
    {"x": 260, "y": 250}
  ],
  "commands": [
    {"cmd": "takeoff"},
    {"cmd": "up", "value_cm": 80},
    {"cmd": "cw", "angle_deg": 30},
    {"cmd": "forward", "value_cm": 120},
    {"cmd": "land"}
  ]
}
```

## 8. JSON-funktioner

### 8.1 Eksporter JSON

**Prioritet: 1**

- Knap "Eksporter rute som JSON"
- Fil gemmes i `/routes/`
- Rutenavn kan være brugerdefineret eller autogenereret

### 8.2 Indlæs rute fra JSON

**Prioritet: 5**

- Genskab punkter på canvas
- Genberegn linjer og flyveretninger

## 9. Simulering & preview

### 9.1 Rute-simulation

**Prioritet: 2**

- En lille dronemarkør bevæger sig langs ruten
- Hastighed kan være fast eller simuleret ud fra speed
- Viser rotationer og flyt

### 9.2 Preview af kommandoliste

**Prioritet: 3**

- UI-panel der viser alle genererede Tello-kommandoer
- Opdateres automatisk ved ændringer i ruten

## 10. Flyvning med fysisk Tello-drone

### 10.1 Forbindelse

- UDP til `192.168.10.1:8889`
- Send `command`
- Send `rc 0 0 0 0` (frigør joystick mode)

### 10.2 Sikkerhedskontrol før flyvning

**Prioritet: 2**

Programmet skal verificere:

- Ruten er ikke tom
- Minimum 2 punkter
- Alle segmenter lovlige mht. afstand
- Tello svarer "ok" på command

**Fejl** → vis besked og stop flyvning.

### 10.3 Flyvning

**Sekvens:**

1. `takeoff`
2. `up <height>`
3. For hvert segment:
   - rotation (`cw`/`ccw`)
   - `forward <cm>`
4. `land`

### 10.4 Logging

Logpanelet viser:

- Kommandoer sendt
- Tello-svar ("ok", "error")
- Fejlmeddelelser
- Timestamps

## 11. Visuelle forbedringer

### 11.1 Segmentfarver (valgfrit)

**Prioritet: 5**

- Grøn = valid segment
- Rød = for kort/for lang
- Blå = rotationsveksler

### 11.2 Retningspile

**Prioritet: 5**

- Små pile rendes på hvert segment

## 12. Race Mode (ekstra)

**Prioritet: 5**

- Simuleret race baseret på rutetid
- Highscoreliste
- Kun simulation, ikke fysisk drone

## 13. Moduler og struktur (guide til udvikleren)

Programmet bør opdeles i følgende Python-moduler:

### `ui_main.py`
- Tkinter GUI
- Canvas
- Event handlers
- Sidebar og knapper

### `route_model.py`
- Punkter
- Segmentberegning
- Vinkler
- Command generation

### `json_io.py`
- Læs/Gem JSON
- Validering

### `tello_client.py`
- UDP-socket
- `send_command()`
- Håndtering af svar

### `simulator.py`
- Animation af rute
- Flyveretning, markør-bevægelser

## 14. Krav-opdeling efter prioritet

| Prioritet | Funktion(er) |
|-----------|--------------|
| 1 | Ryd-knap, baggrundsbillede import, tegning, JSON eksport |
| 2 | Preview, sikkerhedstjek, live-distance, simulation |
| 3 | Snap-to-grid, preview af kommandoer, skalering af baggrund |
| 4 | Speed pr segment |
| 5 | Indlæs ruter, flyveretning, farver, ruteoptimering, race mode |

## 15. Version 1 anbefaling

Claude Code bør implementere følgende først:

- Tegning
- Baggrundsbillede
- Skalering
- JSON eksport
- Flyvning
- Sikkerhedstjek
- Simpel simulation

Herefter udvides med prioritet 3–5 funktioner.
