import math

from OpenGL.GL import *
from OpenGL.GLU import *

from src.config import GameConfig
from src.core.state import (
    RuntimeState,
    CameraMode,
    GameScreen,
    WeatherMode,
)
from src.levels import LEVELS
from src.utils.draw_utils import (
    begin_2d,
    end_2d,
    draw_centered_text,
    draw_rect,
    draw_text,
    draw_ocean_surface,
    draw_lane_markers,
    draw_sun_or_moon,
    draw_distant_mountains,
    draw_player_wake,
    draw_level_environment,
    draw_sky_details,
    draw_weather_effects,
    draw_bird_group,
)


class Renderer:
    def __init__(
        self,
        config: GameConfig,
    ):
        self.config = config

    def setup_opengl(self):
        glEnable(GL_DEPTH_TEST)
        glEnable(GL_BLEND)

        glBlendFunc(
            GL_SRC_ALPHA,
            GL_ONE_MINUS_SRC_ALPHA,
        )

        glClearColor(
            0.03,
            0.08,
            0.13,
            1.0,
        )

    def resize(
        self,
        width: int,
        height: int,
    ):
        self.config.width = max(
            1,
            width,
        )

        self.config.height = max(
            1,
            height,
        )

        glViewport(
            0,
            0,
            self.config.width,
            self.config.height,
        )

    def render(
        self,
        state: RuntimeState,
        cheats,
        player,
        coins,
        obstacles,
        monsters,
        time_value: float,
    ):
        self._clear_scene(state)
        self._setup_camera(
            state,
            player,
        )

        draw_distant_mountains(
            state.night_mode,
            state.current_level,
        )

        draw_sun_or_moon(
            state.night_mode,
            state.current_level,
        )

        draw_sky_details(
            state.current_level,
            state.weather,
            state.night_mode,
            time_value,
            state.distance,
        )

        draw_bird_group(
            state.current_level,
            state.weather,
            state.night_mode,
            time_value,
        )

        draw_level_environment(
            state.current_level,
            state.night_mode,
            time_value,
            state.distance,
        )

        draw_ocean_surface(
            self.config.ocean_size,
            time_value,
            state.distance,
            state.night_mode,
            state.current_level,
        )

        draw_lane_markers(
            self.config.lane_min_x,
            self.config.lane_max_x,
            time_value,
            state.distance,
            state.night_mode,
        )

        draw_weather_effects(
            state.weather,
            state.current_level,
            state.night_mode,
            time_value,
            state.distance,
        )

        drawable_screens = (
            GameScreen.PLAYING,
            GameScreen.PAUSED,
            GameScreen.LEVEL_COMPLETE,
            GameScreen.DYING,
            GameScreen.GAME_OVER,
        )

        if state.screen in drawable_screens:
            if state.screen != GameScreen.DYING:
                speed_ratio = max(
                    1.0,
                    state.speed / 120.0,
                )

                draw_player_wake(
                    player,
                    time_value,
                    state.night_mode,
                    speed_ratio,
                )

            for obstacle in obstacles:
                obstacle.draw()

            for coin in coins:
                coin.draw()

            for monster in monsters:
                monster.draw()

            if player.should_draw():
                player.draw()

        self._draw_overlay(
            state,
            cheats,
        )

    def _clear_scene(
        self,
        state: RuntimeState,
    ):
        if state.night_mode:
            if state.current_level == 1:
                glClearColor(
                    0.08,
                    0.13,
                    0.23,
                    1.0,
                )

            elif state.current_level == 2:
                glClearColor(
                    0.05,
                    0.09,
                    0.14,
                    1.0,
                )

            else:
                glClearColor(
                    0.035,
                    0.045,
                    0.075,
                    1.0,
                )

        else:
            if state.current_level == 1:
                glClearColor(
                    0.10,
                    0.32,
                    0.48,
                    1.0,
                )

            elif state.current_level == 2:
                glClearColor(
                    0.06,
                    0.20,
                    0.26,
                    1.0,
                )

            else:
                glClearColor(
                    0.08,
                    0.12,
                    0.18,
                    1.0,
                )

        glClear(
            GL_COLOR_BUFFER_BIT
            | GL_DEPTH_BUFFER_BIT
        )

    def _setup_camera(
        self,
        state: RuntimeState,
        player,
    ):
        aspect = (
            self.config.width
            / float(self.config.height)
        )

        glMatrixMode(GL_PROJECTION)
        glLoadIdentity()

        gluPerspective(
            self.config.camera_fov,
            aspect,
            self.config.camera_near,
            self.config.camera_far,
        )

        glMatrixMode(GL_MODELVIEW)
        glLoadIdentity()

        px = player.x
        py = player.y
        pz = player.z

        if (
            state.camera_mode
            == CameraMode.THIRD_PERSON
        ):
            gluLookAt(
                px,
                py + 185,
                pz - 430,

                px,
                py + 30,
                pz + 420,

                0,
                1,
                0,
            )

        elif (
            state.camera_mode
            == CameraMode.FIRST_PERSON
        ):
            gluLookAt(
                px,
                py + 55,
                pz + 10,

                px,
                py + 35,
                pz + 600,

                0,
                1,
                0,
            )

        else:
            gluLookAt(
                px + 380,
                py + 260,
                pz - 520,

                px,
                py + 30,
                pz + 420,

                0,
                1,
                0,
            )

    # ---------------------------------------------------------
    # HUD
    # ---------------------------------------------------------

    def _draw_overlay(
        self,
        state: RuntimeState,
        cheats,
    ):
        width = self.config.width
        height = self.config.height

        begin_2d(
            width,
            height,
        )

        theme = self._theme_color(
            state.current_level
        )

        panel_x = 20
        panel_y = height - 122
        panel_w = width - 40
        panel_h = 96

        draw_rect(
            panel_x,
            panel_y,
            panel_w,
            panel_h,
            (
                0.012,
                0.028,
                0.052,
                0.90,
            ),
        )

        draw_rect(
            panel_x,
            panel_y + panel_h - 5,
            panel_w,
            5,
            (
                theme[0],
                theme[1],
                theme[2],
                0.95,
            ),
        )

        if state.endless_mode:
            level_name = "ENDLESS OCEAN"
            score_text = str(
                state.score
            )

        else:
            level = LEVELS[
                state.current_level
            ]

            level_name = (
                f"L{state.current_level} "
                f"{level.name}"
            )

            score_text = (
                f"{state.score}/"
                f"{level.target_score}"
            )

        top_y = panel_y + 58

        # Level badge
        self._draw_level_icon(
            panel_x + 27,
            top_y + 2,
            state.current_level,
            theme,
        )

        draw_text(
            panel_x + 50,
            top_y - 5,
            level_name,
            theme,
        )

        # Weather icon
        weather_x = panel_x + 235

        self._draw_weather_icon(
            weather_x,
            top_y + 2,
            state.weather,
            state.night_mode,
        )

        draw_text(
            weather_x + 26,
            top_y - 5,
            state.weather_label,
            (
                0.88,
                0.93,
                1.0,
            ),
        )

        # Score
        score_x = panel_x + 425

        self._draw_star_icon(
            score_x,
            top_y + 2,
            10,
            (
                1.0,
                0.82,
                0.15,
                1.0,
            ),
        )

        draw_text(
            score_x + 18,
            top_y - 5,
            score_text,
            (
                1.0,
                0.88,
                0.28,
            ),
        )

        # Coins
        coin_x = panel_x + 585

        self._draw_coin_icon(
            coin_x,
            top_y + 2,
        )

        draw_text(
            coin_x + 19,
            top_y - 5,
            str(state.coins),
            (
                0.45,
                1.0,
                0.82,
            ),
        )

        # Lives
        life_x = panel_x + 695

        self._draw_heart_icon(
            life_x,
            top_y + 2,
            10,
            (
                1.0,
                0.25,
                0.32,
                1.0,
            ),
        )

        draw_text(
            life_x + 20,
            top_y - 5,
            str(state.lives),
            (
                1.0,
                0.46,
                0.50,
            ),
        )

        # Speed
        speed_x = panel_x + 805

        self._draw_speed_icon(
            speed_x,
            top_y + 2,
        )

        draw_text(
            speed_x + 26,
            top_y - 5,
            str(int(state.speed)),
            (
                0.55,
                0.84,
                1.0,
            ),
        )

        # Distance
        distance_x = panel_x + 965

        self._draw_flag_icon(
            distance_x,
            top_y + 2,
        )

        draw_text(
            distance_x + 23,
            top_y - 5,
            f"{int(state.distance)}m",
            (
                0.84,
                0.91,
                1.0,
            ),
        )

        if not state.endless_mode:
            level = LEVELS[
                state.current_level
            ]

            self._draw_progress_bar(
                panel_x + 425,
                panel_y + 18,
                220,
                9,
                state.score,
                level.target_score,
            )

            draw_text(
                panel_x + 30,
                panel_y + 14,
                "A/D: Steer   W/Up: Boost   C: Camera   P: Pause",
                (
                    0.65,
                    0.75,
                    0.88,
                ),
            )

        else:
            draw_text(
                panel_x + 30,
                panel_y + 14,
                "A/D: Steer   W/Up: Boost   T: Weather   N: Day/Night",
                (
                    0.65,
                    0.75,
                    0.88,
                ),
            )

        cheat_text = self._cheat_status_text(
            cheats
        )

        if cheat_text:
            draw_text(
                panel_x + panel_w - 300,
                panel_y + 14,
                cheat_text,
                (
                    1.0,
                    0.72,
                    0.22,
                ),
            )

        if state.screen == GameScreen.MENU:
            self._draw_menu(
                width,
                height,
            )

        elif state.screen == GameScreen.PAUSED:
            self._draw_pause(
                width,
                height,
            )

        elif (
            state.screen
            == GameScreen.LEVEL_COMPLETE
        ):
            self._draw_level_complete(
                width,
                height,
                state,
            )

        elif state.screen == GameScreen.DYING:
            self._draw_dying(
                width,
                height,
                state,
            )

        elif state.screen == GameScreen.GAME_OVER:
            self._draw_game_over(
                width,
                height,
                state,
            )

        end_2d()

    def _theme_color(
        self,
        level_id: int,
    ):
        if level_id == 1:
            return (
                0.20,
                0.88,
                1.0,
            )

        if level_id == 2:
            return (
                0.32,
                0.95,
                0.70,
            )

        if level_id == 3:
            return (
                1.0,
                0.48,
                0.25,
            )

        return (
            0.80,
            0.55,
            1.0,
        )

    # ---------------------------------------------------------
    # HUD icon drawing
    # ---------------------------------------------------------

    def _draw_circle(
        self,
        center_x,
        center_y,
        radius,
        color,
        segments=28,
    ):
        glColor4f(*color)

        glBegin(GL_POLYGON)

        for index in range(segments):
            angle = (
                index
                / segments
                * math.pi
                * 2
            )

            glVertex2f(
                center_x
                + math.cos(angle)
                * radius,
                center_y
                + math.sin(angle)
                * radius,
            )

        glEnd()

    def _draw_level_icon(
        self,
        x,
        y,
        level_id,
        theme,
    ):
        self._draw_circle(
            x,
            y,
            13,
            (
                theme[0],
                theme[1],
                theme[2],
                0.32,
            ),
        )

        draw_text(
            x - 5,
            y - 6,
            str(level_id),
            (
                1.0,
                1.0,
                1.0,
            ),
        )

    def _draw_star_icon(
        self,
        x,
        y,
        radius,
        color,
    ):
        glColor4f(*color)

        glBegin(GL_POLYGON)

        for index in range(10):
            angle = (
                -math.pi / 2
                + index
                * math.pi / 5
            )

            point_radius = (
                radius
                if index % 2 == 0
                else radius * 0.45
            )

            glVertex2f(
                x
                + math.cos(angle)
                * point_radius,
                y
                + math.sin(angle)
                * point_radius,
            )

        glEnd()

    def _draw_coin_icon(
        self,
        x,
        y,
    ):
        self._draw_circle(
            x,
            y,
            11,
            (
                1.0,
                0.72,
                0.05,
                1.0,
            ),
        )

        self._draw_circle(
            x,
            y,
            7,
            (
                1.0,
                0.90,
                0.28,
                1.0,
            ),
        )

        glColor3f(
            0.75,
            0.44,
            0.02,
        )

        glLineWidth(2.0)

        glBegin(GL_LINES)

        glVertex2f(x, y - 5)
        glVertex2f(x, y + 5)

        glVertex2f(x - 3, y + 2)
        glVertex2f(x + 3, y + 2)

        glEnd()

    def _draw_heart_icon(
        self,
        x,
        y,
        size,
        color,
    ):
        glColor4f(*color)

        glBegin(GL_POLYGON)

        for index in range(100):
            t = (
                index
                / 100
                * math.pi
                * 2
            )

            heart_x = (
                16
                * math.sin(t) ** 3
            )

            heart_y = (
                13 * math.cos(t)
                - 5 * math.cos(2 * t)
                - 2 * math.cos(3 * t)
                - math.cos(4 * t)
            )

            glVertex2f(
                x + heart_x * size / 18,
                y + heart_y * size / 18,
            )

        glEnd()

    def _draw_speed_icon(
        self,
        x,
        y,
    ):
        glColor3f(
            0.40,
            0.82,
            1.0,
        )

        for offset in (0, 8, 16):
            glBegin(GL_TRIANGLES)

            glVertex2f(
                x + offset - 3,
                y - 8,
            )

            glVertex2f(
                x + offset + 6,
                y,
            )

            glVertex2f(
                x + offset - 3,
                y + 8,
            )

            glEnd()

    def _draw_flag_icon(
        self,
        x,
        y,
    ):
        glColor3f(
            0.88,
            0.94,
            1.0,
        )

        glLineWidth(2.5)

        glBegin(GL_LINES)

        glVertex2f(
            x - 6,
            y - 10,
        )

        glVertex2f(
            x - 6,
            y + 11,
        )

        glEnd()

        glColor3f(
            0.30,
            0.86,
            1.0,
        )

        glBegin(GL_TRIANGLES)

        glVertex2f(
            x - 5,
            y + 10,
        )

        glVertex2f(
            x + 10,
            y + 5,
        )

        glVertex2f(
            x - 5,
            y,
        )

        glEnd()

    def _draw_weather_icon(
        self,
        x,
        y,
        weather,
        night_mode,
    ):
        if night_mode:
            self._draw_circle(
                x - 4,
                y + 3,
                9,
                (
                    0.82,
                    0.88,
                    1.0,
                    1.0,
                ),
            )

            self._draw_circle(
                x,
                y + 6,
                8,
                (
                    0.015,
                    0.035,
                    0.065,
                    1.0,
                ),
            )

        else:
            self._draw_circle(
                x - 4,
                y + 4,
                8,
                (
                    1.0,
                    0.78,
                    0.15,
                    1.0,
                ),
            )

        if weather in (
            WeatherMode.RAIN,
            WeatherMode.STORM,
        ):
            cloud_color = (
                0.35,
                0.39,
                0.48,
                1.0,
            )

            self._draw_circle(
                x + 5,
                y + 2,
                7,
                cloud_color,
            )

            self._draw_circle(
                x + 13,
                y + 2,
                9,
                cloud_color,
            )

            self._draw_circle(
                x + 21,
                y + 1,
                7,
                cloud_color,
            )

            glColor3f(
                0.45,
                0.80,
                1.0,
            )

            glLineWidth(1.5)

            glBegin(GL_LINES)

            for rain_x in (
                x + 7,
                x + 14,
                x + 21,
            ):
                glVertex2f(
                    rain_x,
                    y - 5,
                )

                glVertex2f(
                    rain_x - 3,
                    y - 11,
                )

            glEnd()

    # ---------------------------------------------------------
    # UI screens
    # ---------------------------------------------------------

    def _draw_progress_bar(
        self,
        x,
        y,
        width,
        height,
        score,
        target,
    ):
        if target <= 0:
            return

        ratio = max(
            0.0,
            min(
                1.0,
                score / target,
            ),
        )

        draw_rect(
            x,
            y,
            width,
            height,
            (
                1.0,
                1.0,
                1.0,
                0.18,
            ),
        )

        draw_rect(
            x,
            y,
            width * ratio,
            height,
            (
                0.20,
                1.0,
                0.75,
                0.82,
            ),
        )

    def _draw_menu(
        self,
        width,
        height,
    ):
        panel_w = 680
        panel_h = 310

        x = (
            width - panel_w
        ) / 2

        y = (
            height - panel_h
        ) / 2

        draw_rect(
            x,
            y,
            panel_w,
            panel_h,
            (
                0.01,
                0.025,
                0.05,
                0.88,
            ),
        )

        draw_centered_text(
            y + 245,
            "ENDLESS SURF 3D V2",
            width,
            (
                0.45,
                0.95,
                1.0,
            ),
        )

        draw_centered_text(
            y + 195,
            "Collect rewards, avoid hazards and survive sea monsters.",
            width,
            (
                0.92,
                0.96,
                1.0,
            ),
        )

        draw_centered_text(
            y + 140,
            "Press ENTER to start Level 1",
            width,
            (
                1.0,
                0.85,
                0.35,
            ),
        )

        draw_centered_text(
            y + 93,
            "A/D or Arrows: Steer    W/Up: Boost",
            width,
            (
                0.72,
                0.84,
                0.96,
            ),
        )

        draw_centered_text(
            y + 53,
            "C: Camera    P: Pause    K/L: Cheats    ESC: Quit",
            width,
            (
                0.62,
                0.74,
                0.88,
            ),
        )

    def _draw_pause(
        self,
        width,
        height,
    ):
        draw_rect(
            0,
            0,
            width,
            height,
            (
                0.0,
                0.0,
                0.0,
                0.38,
            ),
        )

        draw_centered_text(
            height / 2 + 25,
            "PAUSED",
            width,
            (
                1.0,
                1.0,
                1.0,
            ),
        )

        draw_centered_text(
            height / 2 - 20,
            "Press P to resume",
            width,
            (
                1.0,
                0.85,
                0.35,
            ),
        )

    def _draw_level_complete(
        self,
        width,
        height,
        state,
    ):
        draw_rect(
            0,
            0,
            width,
            height,
            (
                0.0,
                0.0,
                0.0,
                0.42,
            ),
        )

        level = LEVELS.get(
            state.current_level
        )

        subtitle = (
            level.name
            if level
            else "Completed"
        )

        draw_centered_text(
            height / 2 + 75,
            f"LEVEL {state.current_level} COMPLETE",
            width,
            (
                0.45,
                1.0,
                0.85,
            ),
        )

        draw_centered_text(
            height / 2 + 25,
            subtitle,
            width,
            (
                1.0,
                0.90,
                0.35,
            ),
        )

        if state.current_level < 3:
            message = (
                "Press ENTER to continue to the next level"
            )
        else:
            message = (
                "Press ENTER to unlock Endless Mode"
            )

        draw_centered_text(
            height / 2 - 35,
            message,
            width,
            (
                1.0,
                1.0,
                1.0,
            ),
        )

    def _draw_dying(
        self,
        width,
        height,
        state,
    ):
        draw_rect(
            0,
            0,
            width,
            height,
            (
                0.03,
                0.08,
                0.12,
                0.16,
            ),
        )

        draw_centered_text(
            height / 2 + 120,
            "YOU ARE SINKING",
            width,
            (
                1.0,
                0.38,
                0.30,
            ),
        )

        draw_centered_text(
            height / 2 + 80,
            state.death_reason,
            width,
            (
                0.86,
                0.92,
                1.0,
            ),
        )

    def _draw_game_over(
        self,
        width,
        height,
        state,
    ):
        draw_rect(
            0,
            0,
            width,
            height,
            (
                0.04,
                0.01,
                0.015,
                0.58,
            ),
        )

        panel_w = 600
        panel_h = 280

        panel_x = (
            width - panel_w
        ) / 2

        panel_y = (
            height - panel_h
        ) / 2

        draw_rect(
            panel_x,
            panel_y,
            panel_w,
            panel_h,
            (
                0.025,
                0.018,
                0.035,
                0.94,
            ),
        )

        draw_rect(
            panel_x,
            panel_y + panel_h - 6,
            panel_w,
            6,
            (
                1.0,
                0.25,
                0.20,
                0.95,
            ),
        )

        draw_centered_text(
            panel_y + 210,
            "SURFER LOST AT SEA",
            width,
            (
                1.0,
                0.30,
                0.25,
            ),
        )

        draw_centered_text(
            panel_y + 158,
            state.death_reason,
            width,
            (
                0.84,
                0.90,
                1.0,
            ),
        )

        draw_centered_text(
            panel_y + 112,
            f"Final Score: {state.score}",
            width,
            (
                1.0,
                0.88,
                0.32,
            ),
        )

        draw_centered_text(
            panel_y + 76,
            f"Distance: {int(state.distance)}m",
            width,
            (
                0.72,
                0.88,
                1.0,
            ),
        )

        draw_centered_text(
            panel_y + 32,
            "Press R to return to the main menu",
            width,
            (
                0.90,
                0.94,
                1.0,
            ),
        )

    def _cheat_status_text(
        self,
        cheats,
    ):
        active = []

        if cheats.k_mode.active:
            active.append(
                f"K {cheats.k_mode.remaining()}s"
            )

        if cheats.l_mode.active:
            active.append(
                f"L {cheats.l_mode.remaining()}s"
            )

        if cheats.star_power.active:
            active.append(
                f"STAR {cheats.star_power.remaining()}s"
            )

        return " | ".join(active)