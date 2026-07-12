import math

from OpenGL.GL import *
from OpenGL.GLU import *
from OpenGL.GLUT import *


class Player:
    def __init__(
        self,
        lane_min_x: float,
        lane_max_x: float,
    ):
        self.x = 0.0
        self.y = 8.0
        self.z = -140.0

        self.velocity_x = 0.0
        self.max_speed_x = 280.0
        self.acceleration = 950.0
        self.friction = 720.0

        self.tilt = 0.0

        self.lane_min_x = lane_min_x
        self.lane_max_x = lane_max_x

        self.storm_time = 0.0
        self.storm_roll = 0.0
        self.vertical_jiggle = 0.0

        self.forward_lean = 0.0
        self.accelerating = False

        self.blink_timer = 0.0
        self.blink_elapsed = 0.0

        self.is_drowning = False
        self.drown_progress = 0.0
        self.drown_duration = 2.8
        self.sink_depth = 0.0
        self.drown_rotation = 0.0

    def update_effects(self, dt: float):
        if self.blink_timer > 0:
            self.blink_timer = max(
                0.0,
                self.blink_timer - dt,
            )

            self.blink_elapsed += dt

    def update(
        self,
        dt: float,
        input_state,
        weather_push: float = 0.0,
        storm_intensity: float = 0.0,
    ):
        if self.is_drowning:
            return

        self.storm_time += dt
        self.accelerating = input_state.accelerate

        if storm_intensity > 0:
            self.velocity_x += weather_push * dt

            # Strong storm shaking using your modified values.
            self.storm_roll = (
                math.sin(self.storm_time * 12.0) * 40.5
                + math.sin(self.storm_time * 6.5) * 30.0
            ) * storm_intensity

            self.vertical_jiggle = (
                abs(math.sin(self.storm_time * 15.0))
                * 10.5
                * storm_intensity
            )

        else:
            self.storm_roll += (
                0.0 - self.storm_roll
            ) * min(1.0, dt * 7.0)

            self.vertical_jiggle += (
                0.0 - self.vertical_jiggle
            ) * min(1.0, dt * 8.0)

        # Camera orientation means positive X looks left.
        if input_state.left and not input_state.right:
            self.velocity_x += self.acceleration * dt

        elif input_state.right and not input_state.left:
            self.velocity_x -= self.acceleration * dt

        else:
            self._apply_friction(dt)

        self.velocity_x = max(
            -self.max_speed_x,
            min(
                self.max_speed_x,
                self.velocity_x,
            ),
        )

        self.x += self.velocity_x * dt

        self.x = max(
            self.lane_min_x,
            min(
                self.lane_max_x,
                self.x,
            ),
        )

        if (
            self.x <= self.lane_min_x
            and self.velocity_x < 0
        ):
            self.velocity_x = 0.0

        elif (
            self.x >= self.lane_max_x
            and self.velocity_x > 0
        ):
            self.velocity_x = 0.0

        target_lean = 18.0 if self.accelerating else 0.0

        self.forward_lean += (
            target_lean - self.forward_lean
        ) * min(1.0, dt * 5.5)

        raw_tilt = (
            self.velocity_x * 0.08
            + self.storm_roll
        )

        # Prevent complete sideways rotation.
        self.tilt = max(
            -55.0,
            min(55.0, raw_tilt),
        )

    def _apply_friction(self, dt: float):
        if self.velocity_x > 0:
            self.velocity_x = max(
                0.0,
                self.velocity_x - self.friction * dt,
            )

        elif self.velocity_x < 0:
            self.velocity_x = min(
                0.0,
                self.velocity_x + self.friction * dt,
            )

    def trigger_hit_blink(
        self,
        duration: float = 1.25,
    ):
        self.blink_timer = duration
        self.blink_elapsed = 0.0

    def should_draw(self) -> bool:
        if self.blink_timer <= 0:
            return True

        # Switch visibility roughly every 0.09 seconds.
        blink_frame = int(
            self.blink_elapsed / 0.09
        )

        return blink_frame % 2 == 0

    def start_drowning(self):
        self.is_drowning = True
        self.drown_progress = 0.0
        self.sink_depth = 0.0
        self.drown_rotation = 0.0

        self.velocity_x = 0.0
        self.blink_timer = 0.0
        self.accelerating = False

    def update_drowning(self, dt: float):
        if not self.is_drowning:
            return

        self.drown_progress += (
            dt / self.drown_duration
        )

        self.drown_progress = min(
            1.0,
            self.drown_progress,
        )

        eased = self.drown_progress ** 1.55

        self.sink_depth = eased * 115.0
        self.drown_rotation = eased * 105.0

        self.vertical_jiggle = (
            math.sin(
                self.drown_progress
                * math.pi
                * 5.0
            )
            * 3.0
            * (1.0 - self.drown_progress)
        )

    def drowning_finished(self) -> bool:
        return (
            self.is_drowning
            and self.drown_progress >= 1.0
        )

    def draw(self):
        glPushMatrix()

        glTranslatef(
            self.x,
            self.y
            + self.vertical_jiggle
            - self.sink_depth,
            self.z,
        )

        glRotatef(
            self.tilt,
            0,
            0,
            1,
        )

        glRotatef(
            -self.forward_lean
            + self.drown_rotation,
            1,
            0,
            0,
        )

        glRotatef(
            math.sin(self.storm_time * 9.0)
            * self.storm_roll
            * 0.18,
            0,
            1,
            0,
        )

        self._draw_surfboard()
        self._draw_rider()

        glPopMatrix()

    def _draw_surfboard(self):
        glPushMatrix()

        glColor3f(
            1.0,
            0.20,
            0.40,
        )

        glScalef(
            0.75,
            0.12,
            2.8,
        )

        glutSolidCube(32)

        glPopMatrix()

        glPushMatrix()

        glTranslatef(
            0,
            2.5,
            8,
        )

        glColor3f(
            1.0,
            0.85,
            0.25,
        )

        glScalef(
            0.16,
            0.04,
            1.6,
        )

        glutSolidCube(28)

        glPopMatrix()

    def _draw_rider(self):
        quadric = gluNewQuadric()

        glPushMatrix()
        glTranslatef(0, 8, -5)
        glScalef(0.85, 0.85, 0.85)

        # Legs
        glColor3f(
            0.05,
            0.15,
            0.95,
        )

        glPushMatrix()
        glTranslatef(-7, 0, 0)
        glRotatef(-90, 1, 0, 0)
        gluCylinder(
            quadric,
            3.5,
            3.5,
            28,
            10,
            10,
        )
        glPopMatrix()

        glPushMatrix()
        glTranslatef(7, 0, 0)
        glRotatef(-90, 1, 0, 0)
        gluCylinder(
            quadric,
            3.5,
            3.5,
            28,
            10,
            10,
        )
        glPopMatrix()

        # Torso
        glColor3f(
            0.20,
            0.90,
            0.55,
        )

        glPushMatrix()
        glTranslatef(0, 22, 0)
        glScalef(0.8, 1.2, 0.45)
        glutSolidCube(24)
        glPopMatrix()

        # Head
        glColor3f(
            1.0,
            0.78,
            0.58,
        )

        glPushMatrix()
        glTranslatef(0, 42, 0)
        glutSolidSphere(8, 16, 16)
        glPopMatrix()

        # Arms
        glColor3f(
            1.0,
            0.78,
            0.58,
        )

        glPushMatrix()
        glTranslatef(-17, 25, 0)
        glRotatef(-60, 0, 0, 1)
        glRotatef(-90, 1, 0, 0)
        gluCylinder(
            quadric,
            2.5,
            2.5,
            18,
            8,
            8,
        )
        glPopMatrix()

        glPushMatrix()
        glTranslatef(17, 25, 0)
        glRotatef(60, 0, 0, 1)
        glRotatef(-90, 1, 0, 0)
        gluCylinder(
            quadric,
            2.5,
            2.5,
            18,
            8,
            8,
        )
        glPopMatrix()

        glPopMatrix()