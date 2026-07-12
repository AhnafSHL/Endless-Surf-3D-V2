from dataclasses import dataclass
from enum import Enum, auto


class GameScreen(Enum):
    MENU = auto()
    PLAYING = auto()
    PAUSED = auto()
    LEVEL_COMPLETE = auto()
    DYING = auto()
    GAME_OVER = auto()
    ENDLESS_SETUP = auto()


class CameraMode(Enum):
    THIRD_PERSON = auto()
    FIRST_PERSON = auto()
    CINEMATIC = auto()


class WeatherMode(Enum):
    CLEAR = auto()
    RAIN = auto()
    WINDY = auto()
    STORM = auto()


@dataclass
class RuntimeState:
    screen: GameScreen = GameScreen.MENU
    camera_mode: CameraMode = CameraMode.THIRD_PERSON

    weather: WeatherMode = WeatherMode.CLEAR
    weather_intensity: float = 0.0
    weather_label: str = "Sunny"

    current_level: int = 1

    score: int = 0
    coins: int = 0
    lives: int = 3

    distance: float = 0.0
    speed: float = 0.0

    night_mode: bool = False

    endless_unlocked: bool = False
    endless_mode: bool = False

    death_reason: str = ""