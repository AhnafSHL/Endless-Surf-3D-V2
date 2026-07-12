import math
import random
import time

from OpenGL.GLUT import *

from src.config import GameConfig
from src.core.cheats import CheatManager
from src.core.input import InputState
from src.core.renderer import Renderer
from src.core.state import (
    RuntimeState,
    GameScreen,
    CameraMode,
    WeatherMode,
)
from src.core.weather import (
    campaign_weather,
    endless_weather_for_bucket,
)
from src.entities.coin import Coin, CoinType
from src.entities.monster import SeaMonster
from src.entities.obstacle import (
    Obstacle,
    ObstacleType,
)
from src.entities.player import Player
from src.levels import LEVELS


class Game:
    def __init__(self):
        self.config = GameConfig()
        self.state = RuntimeState()

        self.input_state = InputState()
        self.cheats = CheatManager()

        self.player = self._create_player()

        self.coins = []
        self.obstacles = []
        self.monsters = []

        self.coin_spawn_timer = 0.0
        self.obstacle_spawn_timer = 0.0

        self.monster_spawn_timer = 25.0

        self.collision_cooldown = 0.0
        self.collision_cooldown_duration = 1.25

        self.current_speed_multiplier = 1.0

        self.storm_phase = 0.0
        self.gust_timer = 0.0
        self.gust_target = 0.0
        self.current_gust = 0.0

        self.last_endless_weather_bucket = 0

        self.renderer = Renderer(self.config)

        self.last_time = time.perf_counter()
        self.start_time = time.perf_counter()

    def _create_player(self):
        return Player(
            lane_min_x=self.config.lane_min_x,
            lane_max_x=self.config.lane_max_x,
        )

    def run(self):
        glutInit()

        glutInitDisplayMode(
            GLUT_DOUBLE
            | GLUT_RGBA
            | GLUT_DEPTH
        )

        glutInitWindowSize(
            self.config.width,
            self.config.height,
        )

        glutInitWindowPosition(
            80,
            60,
        )

        glutCreateWindow(
            self.config.window_title.encode(
                "utf-8"
            )
        )

        self.renderer.setup_opengl()

        glutDisplayFunc(self.display)
        glutIdleFunc(self.idle)
        glutReshapeFunc(self.reshape)

        glutKeyboardFunc(
            self.keyboard_down
        )

        glutKeyboardUpFunc(
            self.keyboard_up
        )

        glutSpecialFunc(
            self.special_key_down
        )

        glutSpecialUpFunc(
            self.special_key_up
        )

        glutMainLoop()

    def display(self):
        current_time = (
            time.perf_counter()
            - self.start_time
        )

        self.renderer.render(
            self.state,
            self.cheats,
            self.player,
            self.coins,
            self.obstacles,
            self.monsters,
            current_time,
        )

        glutSwapBuffers()

    def idle(self):
        now = time.perf_counter()

        dt = min(
            0.05,
            now - self.last_time,
        )

        self.last_time = now

        self.update(dt)
        glutPostRedisplay()

    def update(self, dt: float):
        self.cheats.update()
        self.player.update_effects(dt)

        if self.state.screen == GameScreen.DYING:
            self.player.update_drowning(dt)

            if self.player.drowning_finished():
                self.state.screen = (
                    GameScreen.GAME_OVER
                )

            return

        if self.state.screen != GameScreen.PLAYING:
            return

        self._apply_weather_rules()

        storm_push = self._storm_board_push(
            dt
        )

        storm_intensity = 0.0

        if self.state.weather == WeatherMode.STORM:
            storm_intensity = (
                self.state.weather_intensity
            )

        self.player.update(
            dt,
            self.input_state,
            storm_push,
            storm_intensity,
        )

        forward_speed = (
            self._update_forward_speed(dt)
        )

        self.state.speed = forward_speed

        self.state.distance += (
            forward_speed
            * dt
            * 0.08
        )

        self._spawn_coins(dt)

        self._update_coins(
            dt,
            forward_speed,
        )

        self.collision_cooldown = max(
            0.0,
            self.collision_cooldown - dt,
        )

        self._handle_k_mode_hazards()

        self._spawn_obstacles(dt)

        self._update_obstacles(
            dt,
            forward_speed,
        )

        self._spawn_monster(dt)

        self._update_monsters(
            dt,
            forward_speed,
        )

        if not self.state.endless_mode:
            self._check_level_complete()

    def _apply_weather_rules(self):
        if self.state.endless_mode:
            bucket = (
                self.state.score // 100
            )

            if (
                bucket
                > self.last_endless_weather_bucket
            ):
                self.last_endless_weather_bucket = (
                    bucket
                )

                snapshot = (
                    endless_weather_for_bucket(
                        bucket
                    )
                )

                self._apply_weather_snapshot(
                    snapshot
                )

            return

        level = LEVELS[
            self.state.current_level
        ]

        snapshot = campaign_weather(
            self.state.current_level,
            self.state.score,
            level.target_score,
        )

        self._apply_weather_snapshot(
            snapshot
        )

    def _apply_weather_snapshot(
        self,
        snapshot,
    ):
        self.state.weather = snapshot.weather
        self.state.night_mode = snapshot.night
        self.state.weather_intensity = (
            snapshot.intensity
        )
        self.state.weather_label = (
            snapshot.label
        )

    def _storm_board_push(
        self,
        dt: float,
    ) -> float:
        self.storm_phase += dt

        if self.state.weather != WeatherMode.STORM:
            self.gust_target = 0.0

            self.current_gust += (
                0.0 - self.current_gust
            ) * min(1.0, dt * 5.0)

            return 0.0

        self.gust_timer -= dt

        if self.gust_timer <= 0:
            self.gust_timer = random.uniform(
                0.28,
                0.75,
            )

            direction = random.choice(
                [-1.0, 1.0]
            )

            if self.state.endless_mode:
                strength = 220.0

            elif self.state.current_level == 1:
                strength = 165.0

            elif self.state.current_level == 2:
                strength = 220.0

            else:
                strength = 285.0

            self.gust_target = (
                direction
                * random.uniform(0.65, 1.0)
                * strength
            )

        self.current_gust += (
            self.gust_target
            - self.current_gust
        ) * min(1.0, dt * 4.8)

        quick_wobble = (
            math.sin(
                self.storm_phase * 11.0
            )
            * 44.0
            * self.state.weather_intensity
        )

        return (
            self.current_gust
            * self.state.weather_intensity
            + quick_wobble
        )

    def _update_forward_speed(
        self,
        dt: float,
    ) -> float:
        if self.input_state.accelerate:
            target_multiplier = 2.55
        else:
            target_multiplier = 1.0

        response = min(
            1.0,
            dt * 6.0,
        )

        self.current_speed_multiplier += (
            target_multiplier
            - self.current_speed_multiplier
        ) * response

        if self.state.endless_mode:
            base_speed = 195.0
        else:
            base_speed = LEVELS[
                self.state.current_level
            ].base_speed

        speed = (
            base_speed
            * self.current_speed_multiplier
            * self.cheats.speed_multiplier()
        )

        return min(
            speed,
            self.config.max_speed,
        )

    def _difficulty_level(self):
        if self.state.endless_mode:
            return 3

        return self.state.current_level

    # ---------------------------------------------------------
    # Coin system
    # ---------------------------------------------------------

    def _coin_spawn_settings(self):
        level_id = self._difficulty_level()

        if level_id == 1:
            return {
                "interval": 1.65,
                "max_active": 12,
            }

        if level_id == 2:
            return {
                "interval": 1.75,
                "max_active": 11,
            }

        return {
            "interval": 2.15,
            "max_active": 9,
        }

    def _spawn_coins(self, dt: float):
        settings = (
            self._coin_spawn_settings()
        )

        if (
            len(self.coins)
            >= settings["max_active"]
        ):
            return

        self.coin_spawn_timer += dt

        if (
            self.coin_spawn_timer
            < settings["interval"]
        ):
            return

        self.coin_spawn_timer = 0.0

        level_id = self._difficulty_level()

        if level_id == 1:
            pattern = random.choices(
                [
                    "single",
                    "pair",
                    "wide_pair",
                    "black_gate",
                ],
                weights=[
                    0.50,
                    0.24,
                    0.16,
                    0.10,
                ],
            )[0]

        elif level_id == 2:
            pattern = random.choices(
                [
                    "single",
                    "wide_pair",
                    "risky_line",
                    "black_gate",
                ],
                weights=[
                    0.40,
                    0.20,
                    0.20,
                    0.20,
                ],
            )[0]

        else:
            pattern = random.choices(
                [
                    "single",
                    "wide_pair",
                    "risky_line",
                    "black_gate",
                ],
                weights=[
                    0.28,
                    0.16,
                    0.21,
                    0.35,
                ],
            )[0]

        if pattern == "single":
            self._spawn_single_coin()

        elif pattern == "pair":
            z = random.uniform(
                900,
                1250,
            )

            first_x = random.choice(
                [-150, 150]
            )

            self.coins.append(
                Coin(
                    first_x,
                    z,
                    self._random_coin_type(),
                )
            )

            self.coins.append(
                Coin(
                    -first_x
                    + random.uniform(-30, 30),
                    z + 190,
                    self._random_coin_type(),
                )
            )

        elif pattern == "wide_pair":
            z = random.uniform(
                930,
                1350,
            )

            left_x = random.uniform(
                self.config.lane_min_x + 35,
                -100,
            )

            right_x = random.uniform(
                100,
                self.config.lane_max_x - 35,
            )

            self.coins.append(
                Coin(
                    left_x,
                    z,
                    self._random_coin_type(),
                )
            )

            self.coins.append(
                Coin(
                    right_x,
                    z + 230,
                    self._random_coin_type(),
                )
            )

        elif pattern == "risky_line":
            base_z = random.uniform(
                950,
                1400,
            )

            x_positions = [
                -205,
                0,
                205,
            ]

            random.shuffle(x_positions)

            z_gap = (
                280
                if level_id == 3
                else 230
            )

            for index, x_position in enumerate(
                x_positions
            ):
                self.coins.append(
                    Coin(
                        x_position
                        + random.uniform(
                            -25,
                            25,
                        ),
                        base_z
                        + index * z_gap,
                        self._random_coin_type(),
                    )
                )

        elif pattern == "black_gate":
            base_z = random.uniform(
                900,
                1250,
            )

            lane_positions = [
                -185,
                0,
                185,
            ]

            safe_lane = random.choice(
                lane_positions
            )

            for lane_x in lane_positions:
                if lane_x == safe_lane:
                    continue

                self.coins.append(
                    Coin(
                        lane_x
                        + random.uniform(
                            -12,
                            12,
                        ),
                        base_z
                        + random.uniform(
                            -15,
                            15,
                        ),
                        CoinType.BLACK,
                    )
                )

            reward_type = (
                CoinType.PURPLE
                if random.random() < 0.04
                else CoinType.GOLD
            )

            self.coins.append(
                Coin(
                    safe_lane,
                    base_z + 210,
                    reward_type,
                )
            )

    def _spawn_single_coin(self):
        level_id = self._difficulty_level()

        if level_id == 1:
            weights = [
                0.42,
                0.16,
                0.42,
            ]

        elif level_id == 2:
            weights = [
                0.44,
                0.12,
                0.44,
            ]

        else:
            weights = [
                0.47,
                0.06,
                0.47,
            ]

        lane = random.choices(
            [
                "left",
                "center",
                "right",
            ],
            weights=weights,
        )[0]

        if lane == "left":
            x = random.uniform(
                self.config.lane_min_x + 35,
                -90,
            )

        elif lane == "right":
            x = random.uniform(
                90,
                self.config.lane_max_x - 35,
            )

        else:
            x = random.uniform(
                -50,
                50,
            )

        z = random.uniform(
            1050 if level_id == 3 else 900,
            1550 if level_id == 3 else 1350,
        )

        self.coins.append(
            Coin(
                x,
                z,
                self._random_coin_type(),
            )
        )

    def _random_coin_type(self):
        level_id = self._difficulty_level()
        roll = random.random()

        if level_id == 1:
            if roll < 0.70:
                return CoinType.GOLD

            if roll < 0.96:
                return CoinType.BLACK

            return CoinType.PURPLE

        if level_id == 2:
            if roll < 0.55:
                return CoinType.GOLD

            if roll < 0.96:
                return CoinType.BLACK

            return CoinType.PURPLE

        if roll < 0.34:
            return CoinType.GOLD

        if roll < 0.96:
            return CoinType.BLACK

        return CoinType.PURPLE

    def _update_coins(
        self,
        dt: float,
        forward_speed: float,
    ):
        for coin in list(self.coins):
            coin.update(
                dt,
                forward_speed,
            )

            if coin.collides_with(
                self.player
            ):
                self._collect_coin(coin)

                if coin in self.coins:
                    self.coins.remove(coin)

            elif coin.is_behind_player(
                self.player
            ):
                self.coins.remove(coin)

    def _collect_coin(self, coin: Coin):
        self.state.score = max(
            0,
            self.state.score
            + coin.score_value,
        )

        self.state.coins = max(
            0,
            self.state.coins
            + coin.coin_value,
        )

    # ---------------------------------------------------------
    # Obstacle system
    # ---------------------------------------------------------

    def _obstacle_types_for_level(
        self,
        level_id: int,
    ):
        if level_id == 1:
            return [
                ObstacleType.LOG,
                ObstacleType.ROCK,
                ObstacleType.BUOY,
                ObstacleType.CRATE,
            ]

        if level_id == 2:
            return [
                ObstacleType.CORAL,
                ObstacleType.BARREL,
                ObstacleType.FISHING_NET,
                ObstacleType.REEF_SPIKE,
            ]

        return [
            ObstacleType.SEA_MINE,
            ObstacleType.WRECKAGE,
            ObstacleType.BROKEN_MAST,
            ObstacleType.WHIRLPOOL,
            ObstacleType.ROCK,
        ]

    def _spawn_obstacles(self, dt: float):
        if self.cheats.blocks_hazard_spawns():
            return

        level_id = self._difficulty_level()

        self.obstacle_spawn_timer += dt

        # Roughly three times the earlier frequency.
        if level_id == 1:
            spawn_interval = 0.93
            maximum_obstacles = 13
            double_chance = 0.28

        elif level_id == 2:
            spawn_interval = 0.78
            maximum_obstacles = 16
            double_chance = 0.40

        else:
            spawn_interval = 0.63
            maximum_obstacles = 19
            double_chance = 0.52

        if (
            len(self.obstacles)
            >= maximum_obstacles
        ):
            return

        if (
            self.obstacle_spawn_timer
            < spawn_interval
        ):
            return

        self.obstacle_spawn_timer = 0.0

        lane_positions = [
            -185,
            0,
            185,
        ]

        obstacle_types = (
            self._obstacle_types_for_level(
                level_id
            )
        )

        base_z = random.uniform(
            920,
            1380,
        )

        if random.random() < double_chance:
            safe_lane = random.choice(
                lane_positions
            )

            for lane_x in lane_positions:
                if lane_x == safe_lane:
                    continue

                self.obstacles.append(
                    Obstacle(
                        lane_x
                        + random.uniform(
                            -18,
                            18,
                        ),
                        base_z
                        + random.uniform(
                            -15,
                            15,
                        ),
                        random.choice(
                            obstacle_types
                        ),
                    )
                )

        else:
            lane_x = random.choice(
                lane_positions
            )

            self.obstacles.append(
                Obstacle(
                    lane_x
                    + random.uniform(
                        -30,
                        30,
                    ),
                    base_z,
                    random.choice(
                        obstacle_types
                    ),
                )
            )

    def _update_obstacles(
        self,
        dt: float,
        forward_speed: float,
    ):
        for obstacle in list(
            self.obstacles
        ):
            obstacle.update(
                dt,
                forward_speed,
            )

            if obstacle.collides_with(
                self.player
            ):
                self._handle_obstacle_collision(
                    obstacle
                )

            elif obstacle.is_behind_player(
                self.player
            ):
                self.obstacles.remove(
                    obstacle
                )

    def _handle_obstacle_collision(
        self,
        obstacle,
    ):
        if obstacle not in self.obstacles:
            return

        if self.cheats.is_invincible():
            self.obstacles.remove(
                obstacle
            )
            return

        if self.collision_cooldown > 0:
            self.obstacles.remove(
                obstacle
            )
            return

        self.state.lives -= 1

        self.collision_cooldown = (
            self.collision_cooldown_duration
        )

        self.player.trigger_hit_blink()

        if obstacle.x < self.player.x:
            self.player.velocity_x -= 155.0
        else:
            self.player.velocity_x += 155.0

        self.obstacles.remove(
            obstacle
        )

        if self.state.lives <= 0:
            self.state.lives = 0

            self._begin_death(
                "Hazard collision"
            )

    # ---------------------------------------------------------
    # Monster system
    # ---------------------------------------------------------

    def _schedule_next_monster(self):
        level_id = self._difficulty_level()

        if level_id == 2:
            self.monster_spawn_timer = (
                random.uniform(
                    18.0,
                    30.0,
                )
            )

        else:
            self.monster_spawn_timer = (
                random.uniform(
                    10.0,
                    20.0,
                )
            )

    def _spawn_monster(self, dt: float):
        level_id = self._difficulty_level()

        # Monsters begin from Level 2.
        if level_id < 2:
            return

        if self.cheats.blocks_hazard_spawns():
            return

        if self.monsters:
            return

        self.monster_spawn_timer -= dt

        if self.monster_spawn_timer > 0:
            return

        monster_x = (
            self.player.x
            + random.uniform(
                -170,
                170,
            )
        )

        monster_x = max(
            self.config.lane_min_x,
            min(
                self.config.lane_max_x,
                monster_x,
            ),
        )

        self.monsters.append(
            SeaMonster(
                monster_x,
                random.uniform(
                    900,
                    1180,
                ),
                level_id,
            )
        )

        self._schedule_next_monster()

    def _update_monsters(
        self,
        dt: float,
        forward_speed: float,
    ):
        for monster in list(
            self.monsters
        ):
            monster.update(
                dt,
                forward_speed,
                self.player,
            )

            if monster.collides_with(
                self.player
            ):
                self._handle_monster_collision(
                    monster
                )

            elif monster.is_behind_player(
                self.player
            ):
                self.monsters.remove(
                    monster
                )

    def _handle_monster_collision(
        self,
        monster,
    ):
        if monster not in self.monsters:
            return

        if self.cheats.is_invincible():
            self.monsters.remove(
                monster
            )
            return

        # Monster removes all lives instantly.
        self.state.lives = 0

        self._begin_death(
            "Sea monster attack"
        )

    def _handle_k_mode_hazards(self):
        if not self.cheats.k_mode.active:
            return

        for obstacle in self.obstacles:
            self.coins.append(
                Coin(
                    obstacle.x,
                    obstacle.z,
                    CoinType.GOLD,
                )
            )

        for monster in self.monsters:
            self.coins.append(
                Coin(
                    monster.x,
                    monster.z,
                    CoinType.GOLD,
                )
            )

        self.obstacles.clear()
        self.monsters.clear()

    # ---------------------------------------------------------
    # Death, level and reset system
    # ---------------------------------------------------------

    def _begin_death(
        self,
        reason: str,
    ):
        if self.state.screen == GameScreen.DYING:
            return

        self.state.death_reason = reason
        self.state.screen = GameScreen.DYING
        self.state.speed = 0.0

        self.input_state.reset()
        self.player.start_drowning()

        self.coins.clear()
        self.obstacles.clear()

    def _check_level_complete(self):
        level = LEVELS[
            self.state.current_level
        ]

        if (
            self.state.score
            >= level.target_score
        ):
            self.state.score = (
                level.target_score
            )

            self.state.screen = (
                GameScreen.LEVEL_COMPLETE
            )

            self.input_state.reset()

            self.coins.clear()
            self.obstacles.clear()
            self.monsters.clear()

    def _go_to_next_level(self):
        if self.state.current_level < 3:
            self._start_campaign_level(
                self.state.current_level + 1
            )

        else:
            self._start_endless_mode()

    def _reset_runtime_objects(self):
        self.coins.clear()
        self.obstacles.clear()
        self.monsters.clear()

        self.coin_spawn_timer = 0.0
        self.obstacle_spawn_timer = 0.0

        self.collision_cooldown = 0.0

        self.current_speed_multiplier = 1.0

        self.storm_phase = 0.0
        self.gust_timer = 0.0
        self.gust_target = 0.0
        self.current_gust = 0.0

        self.player = self._create_player()

    def _start_campaign_level(
        self,
        level_id: int,
    ):
        camera_mode = (
            self.state.camera_mode
        )

        self.state = RuntimeState(
            screen=GameScreen.PLAYING,
            camera_mode=camera_mode,
            current_level=level_id,
        )

        self.input_state.reset()
        self.cheats = CheatManager()

        self._reset_runtime_objects()
        self._schedule_next_monster()
        self._apply_weather_rules()

    def _start_endless_mode(self):
        camera_mode = (
            self.state.camera_mode
        )

        self.state = RuntimeState(
            screen=GameScreen.PLAYING,
            camera_mode=camera_mode,
            current_level=4,
            endless_unlocked=True,
            endless_mode=True,
        )

        self.input_state.reset()
        self.cheats = CheatManager()

        self._reset_runtime_objects()

        self.last_endless_weather_bucket = 0

        snapshot = (
            endless_weather_for_bucket(0)
        )

        self._apply_weather_snapshot(
            snapshot
        )

        self._schedule_next_monster()

    def _cycle_endless_weather(self):
        if not self.state.endless_mode:
            return

        if self.state.weather == WeatherMode.CLEAR:
            self.state.weather = WeatherMode.RAIN

        elif self.state.weather == WeatherMode.RAIN:
            self.state.weather = WeatherMode.STORM

        else:
            self.state.weather = WeatherMode.CLEAR

        self._update_endless_weather_label()

    def _toggle_endless_day_night(self):
        if not self.state.endless_mode:
            return

        self.state.night_mode = (
            not self.state.night_mode
        )

        self._update_endless_weather_label()

    def _update_endless_weather_label(self):
        time_name = (
            "Night"
            if self.state.night_mode
            else "Day"
        )

        if self.state.weather == WeatherMode.CLEAR:
            condition = "Clear"
            self.state.weather_intensity = 0.0

        elif self.state.weather == WeatherMode.RAIN:
            condition = "Rain"
            self.state.weather_intensity = 0.40

        else:
            condition = "Rain + Storm"
            self.state.weather_intensity = 0.72

        self.state.weather_label = (
            f"{time_name} {condition}"
        )

    def reset_game(self):
        self.state = RuntimeState()

        self.input_state = InputState()
        self.cheats = CheatManager()

        self._reset_runtime_objects()

        self.last_endless_weather_bucket = 0

        self.last_time = time.perf_counter()
        self.start_time = time.perf_counter()

    # ---------------------------------------------------------
    # Input
    # ---------------------------------------------------------

    def reshape(
        self,
        width: int,
        height: int,
    ):
        self.renderer.resize(
            width,
            height,
        )

    def keyboard_down(
        self,
        key,
        x,
        y,
    ):
        key = key.decode(
            "utf-8"
        ).lower()

        if key == "\x1b":
            glutLeaveMainLoop()
            return

        if key in ("\r", " "):
            if self.state.screen == GameScreen.MENU:
                self._start_campaign_level(1)

            elif (
                self.state.screen
                == GameScreen.LEVEL_COMPLETE
            ):
                self._go_to_next_level()

        elif key == "a":
            self.input_state.left = True

        elif key == "d":
            self.input_state.right = True

        elif key == "w":
            self.input_state.accelerate = True

        elif key == "p":
            if (
                self.state.screen
                == GameScreen.PLAYING
            ):
                self.state.screen = (
                    GameScreen.PAUSED
                )

            elif (
                self.state.screen
                == GameScreen.PAUSED
            ):
                self.state.screen = (
                    GameScreen.PLAYING
                )

        elif key == "c":
            self.cycle_camera()

        elif key == "n":
            self._toggle_endless_day_night()

        elif key == "t":
            self._cycle_endless_weather()

        elif key == "k":
            self.cheats.activate_k_mode()

        elif key == "l":
            self.cheats.activate_l_mode()

        elif key == "r":
            self.reset_game()

        # Development shortcuts
        elif key in ("1", "2", "3"):
            self._start_campaign_level(
                int(key)
            )

        elif key == "4":
            self._start_endless_mode()

    def keyboard_up(
        self,
        key,
        x,
        y,
    ):
        key = key.decode(
            "utf-8"
        ).lower()

        if key == "a":
            self.input_state.left = False

        elif key == "d":
            self.input_state.right = False

        elif key == "w":
            self.input_state.accelerate = False

    def special_key_down(
        self,
        key,
        x,
        y,
    ):
        if key == GLUT_KEY_LEFT:
            self.input_state.left = True

        elif key == GLUT_KEY_RIGHT:
            self.input_state.right = True

        elif key == GLUT_KEY_UP:
            self.input_state.accelerate = True

    def special_key_up(
        self,
        key,
        x,
        y,
    ):
        if key == GLUT_KEY_LEFT:
            self.input_state.left = False

        elif key == GLUT_KEY_RIGHT:
            self.input_state.right = False

        elif key == GLUT_KEY_UP:
            self.input_state.accelerate = False

    def cycle_camera(self):
        if (
            self.state.camera_mode
            == CameraMode.THIRD_PERSON
        ):
            self.state.camera_mode = (
                CameraMode.FIRST_PERSON
            )

        elif (
            self.state.camera_mode
            == CameraMode.FIRST_PERSON
        ):
            self.state.camera_mode = (
                CameraMode.CINEMATIC
            )

        else:
            self.state.camera_mode = (
                CameraMode.THIRD_PERSON
            )