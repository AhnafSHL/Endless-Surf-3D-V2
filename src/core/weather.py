from dataclasses import dataclass

from src.core.state import WeatherMode


@dataclass(frozen=True)
class WeatherSnapshot:
    weather: WeatherMode
    night: bool
    intensity: float
    label: str


def campaign_weather(
    level_id: int,
    score: int,
    target_score: int,
) -> WeatherSnapshot:
    if target_score <= 0:
        progress = 0.0
    else:
        progress = max(0.0, min(1.0, score / target_score))

    # Level 1:
    # Always daylight.
    # 0-29% sunny, 30-79% rain, 80%+ storm.
    if level_id == 1:
        if progress < 0.30:
            return WeatherSnapshot(
                weather=WeatherMode.CLEAR,
                night=False,
                intensity=0.0,
                label="Sunny",
            )

        if progress < 0.80:
            return WeatherSnapshot(
                weather=WeatherMode.RAIN,
                night=False,
                intensity=0.32,
                label="Day Rain",
            )

        return WeatherSnapshot(
            weather=WeatherMode.STORM,
            night=False,
            intensity=0.48,
            label="Day Rain + Storm",
        )

    # Level 2:
    # 0-19% daylight
    # 20-49% night
    # 50-69% night + rain
    # 70%+ night + rain + storm
    if level_id == 2:
        if progress < 0.20:
            return WeatherSnapshot(
                weather=WeatherMode.CLEAR,
                night=False,
                intensity=0.0,
                label="Evening Light",
            )

        if progress < 0.50:
            return WeatherSnapshot(
                weather=WeatherMode.CLEAR,
                night=True,
                intensity=0.0,
                label="Reef Night",
            )

        if progress < 0.70:
            return WeatherSnapshot(
                weather=WeatherMode.RAIN,
                night=True,
                intensity=0.40,
                label="Night Rain",
            )

        return WeatherSnapshot(
            weather=WeatherMode.STORM,
            night=True,
            intensity=0.62,
            label="Night Rain + Storm",
        )

    # Level 3:
    # Always night and always raining.
    # Storm starts at 50%.
    # Severe storm starts at 80%.
    if progress < 0.50:
        return WeatherSnapshot(
            weather=WeatherMode.RAIN,
            night=True,
            intensity=0.48,
            label="Night Rain",
        )

    if progress < 0.80:
        return WeatherSnapshot(
            weather=WeatherMode.STORM,
            night=True,
            intensity=0.72,
            label="Night Rain + Storm",
        )

    return WeatherSnapshot(
        weather=WeatherMode.STORM,
        night=True,
        intensity=0.95,
        label="Severe Night Storm",
    )


def endless_weather_for_bucket(bucket: int) -> WeatherSnapshot:
    cycle = [
        WeatherSnapshot(
            WeatherMode.CLEAR,
            False,
            0.0,
            "Sunny",
        ),
        WeatherSnapshot(
            WeatherMode.RAIN,
            False,
            0.35,
            "Day Rain",
        ),
        WeatherSnapshot(
            WeatherMode.RAIN,
            True,
            0.42,
            "Night Rain",
        ),
        WeatherSnapshot(
            WeatherMode.STORM,
            True,
            0.72,
            "Night Rain + Storm",
        ),
    ]

    return cycle[bucket % len(cycle)]