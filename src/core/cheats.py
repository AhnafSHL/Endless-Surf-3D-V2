import time
from dataclasses import dataclass


@dataclass
class CheatTimer:
    active: bool = False
    ends_at: float = 0.0

    def activate(self, duration: float):
        self.active = True
        self.ends_at = time.time() + duration

    def update(self):
        if self.active and time.time() >= self.ends_at:
            self.active = False
            self.ends_at = 0.0

    def remaining(self) -> int:
        if not self.active:
            return 0
        return max(0, int(self.ends_at - time.time()))


class CheatManager:
    def __init__(self):
        self.k_mode = CheatTimer()
        self.l_mode = CheatTimer()
        self.star_power = CheatTimer()

    def update(self):
        self.k_mode.update()
        self.l_mode.update()
        self.star_power.update()

    def activate_k_mode(self):
        if self.l_mode.active or self.star_power.active:
            return
        self.k_mode.activate(25.0)

    def activate_l_mode(self):
        if self.k_mode.active or self.star_power.active:
            return
        self.l_mode.activate(20.0)

    def activate_star_power(self):
        if self.k_mode.active or self.l_mode.active:
            return
        self.star_power.activate(20.0)

    def is_invincible(self) -> bool:
        return self.l_mode.active or self.star_power.active

    def blocks_hazard_spawns(self) -> bool:
        return self.k_mode.active

    def speed_multiplier(self) -> float:
        if self.star_power.active:
            return 5.0
        if self.k_mode.active:
            return 3.0
        return 1.0
