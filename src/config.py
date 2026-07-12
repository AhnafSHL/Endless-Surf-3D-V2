from dataclasses import dataclass


@dataclass
class GameConfig:
    window_title: str = "Endless Surf 3D V2"
    width: int = 1200
    height: int = 800

    ocean_size: float = 1800.0
    lane_min_x: float = -260.0
    lane_max_x: float = 260.0

    base_speed: float = 120.0
    max_speed: float = 520.0

    camera_fov: float = 60.0
    camera_near: float = 1.0
    camera_far: float = 5000.0
