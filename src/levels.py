from dataclasses import dataclass


@dataclass(frozen=True)
class LevelConfig:
    level_id: int
    name: str
    target_score: int
    base_speed: float
    obstacle_rate: float
    monster_rate: float
    plant_rate: float
    weather_enabled: bool
    description: str


LEVELS = {
    1: LevelConfig(
        level_id=1,
        name="Sunny Beach Run",
        target_score=100,
        base_speed=120.0,
        obstacle_rate=1.0,
        monster_rate=0.0,
        plant_rate=0.0,
        weather_enabled=False,
        description="Classic surfing with improved visuals and coin visibility.",
    ),
    2: LevelConfig(
        level_id=2,
        name="Dark Reef Passage",
        target_score=220,
        base_speed=145.0,
        obstacle_rate=1.2,
        monster_rate=0.8,
        plant_rate=0.7,
        weather_enabled=False,
        description="Sea monsters and deadly water plants enter the ocean.",
    ),
    3: LevelConfig(
        level_id=3,
        name="Storm Breaker",
        target_score=380,
        base_speed=170.0,
        obstacle_rate=1.5,
        monster_rate=1.2,
        plant_rate=1.0,
        weather_enabled=True,
        description="Full challenge: weather, obstacles, monsters, and deadly plants.",
    ),
}
