# Endless Surf 3D V2

A 3D endless surfing game developed with Python, PyOpenGL, and GLUT.

The player rides a surfboard through changing ocean environments, collects coins, avoids hazards, survives storms, and faces sea monsters.

## Project Status

This project is currently under development. New gameplay systems, environmental props, animations, and balancing improvements are being added regularly.

## Features

- Three campaign levels
- Endless gameplay mode after completing Level 3
- Level-based weather progression
- Day and night environments
- Rain and storm effects
- Storm navigation difficulty
- Gold, purple, and black coins
- Logs, rocks, buoys, crates, coral, mines, wreckage, and other obstacles
- Sea-monster attacks
- Player collision blinking
- Player sinking and game-over animation
- Multiple camera views
- Surfboard acceleration
- Cheat modes and power-ups
- Score, coin, life, speed, weather, and distance HUD

## Requirements

The current version is intended to be run on Windows.

You need:

- Python 3
- Git, only when cloning the repository
- A graphics system that supports OpenGL

## Installation Method 1: Clone with Git

Open PowerShell, Command Prompt, Git Bash, or the VS Code terminal.

### 1. Clone the repository

```powershell
git clone https://github.com/AhnafSHL/Endless-Surf-3D-V2.git
```

### 2. Enter the project folder

```powershell
cd Endless-Surf-3D-V2
```

### 3. Create a virtual environment

```powershell
python -m venv .venv
```

### 4. Activate the virtual environment

Using PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
```

Using Command Prompt:

```cmd
.venv\Scripts\activate.bat
```

After activation, the terminal should begin with:

```text
(.venv)
```

### 5. Install the dependencies

```powershell
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

### 6. Run the game

```powershell
python -m src.main
```

---

## Installation Method 2: Download ZIP

1. Open this repository on GitHub.
2. Click **Code**.
3. Click **Download ZIP**.
4. Extract the ZIP file.
5. Open the extracted `Endless-Surf-3D-V2` folder in VS Code.
6. Open a new terminal.
7. Run:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
python -m src.main
```

## Controls

| Key | Action |
|---|---|
| `Enter` or `Space` | Start or continue |
| `A` or Left Arrow | Move left |
| `D` or Right Arrow | Move right |
| `W` or Up Arrow | Accelerate |
| `C` | Change camera |
| `P` | Pause or resume |
| `K` | Activate K Mode |
| `L` | Activate L Mode |
| `R` | Restart or return to menu |
| `Esc` | Quit |

## Campaign Weather

### Level 1

- Always daylight
- Rain begins at 30% score progress
- Storm begins at 80%
- Rain is visual only
- Storm makes the surfboard harder to control

### Level 2

- Night begins at 20%
- Night and rain begin at 50%
- Night, rain, and storm begin at 70%

### Level 3

- Always night
- Always raining
- Storm begins at 50%
- The storm becomes more severe at 80%

### Endless Mode

- Weather changes automatically every 100 score
- The player can manually change weather
- The player can manually toggle day and night

## Coin Types

| Coin | Effect |
|---|---|
| Gold | Increases score and coin count |
| Purple | Rare bonus coin |
| Black | Reduces score |

Black coins become more frequent as the levels increase.

## Cheat Modes

### K Mode

- Converts existing hazards into coins
- Prevents new hazards from spawning temporarily
- Gives a temporary speed boost

### L Mode

- Makes the player temporarily invincible
- Makes hazards harmless

## Troubleshooting

### `python` is not recognized

Install Python and make sure **Add Python to PATH** is selected during installation.

You can also try:

```powershell
py -m venv .venv
py -m pip install -r requirements.txt
py -m src.main
```

### PowerShell blocks virtual-environment activation

Run this once in the current terminal:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
```

Then activate again:

```powershell
.\.venv\Scripts\Activate.ps1
```

### `ModuleNotFoundError: No module named 'OpenGL'`

Activate the virtual environment and reinstall the dependencies:

```powershell
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

### The game must be started from the project folder

Use:

```powershell
python -m src.main
```

Do not run:

```powershell
python src/main.py
```

## Screenshots

Gameplay screenshots will be added here later.

## Repository Structure

```text
Endless-Surf-3D-V2/
├── screenshots/
├── src/
│   ├── core/
│   ├── entities/
│   ├── ui/
│   ├── utils/
│   ├── game.py
│   ├── levels.py
│   └── main.py
├── .gitignore
├── README.md
└── requirements.txt
```

## Developer

Developed by Ahnaf Shafique.

GitHub: [AhnafSHL](https://github.com/AhnafSHL)