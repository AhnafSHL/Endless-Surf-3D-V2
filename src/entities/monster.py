import math
import random

from OpenGL.GL import *
from OpenGL.GLU import *
from OpenGL.GLUT import *


class SeaMonster:
    def __init__(
        self,
        x: float,
        z: float,
        level_id: int,
    ):
        self.x = x
        self.z = z
        self.level_id = level_id

        self.y = -70.0
        self.age = 0.0

        self.emerge_duration = 2.2
        self.mouth_phase = random.uniform(
            0.0,
            math.pi * 2,
        )

        self.collision_radius = (
            68.0 + level_id * 6.0
        )

        self.tracking_strength = (
            0.32 + level_id * 0.10
        )

    def update(
        self,
        dt: float,
        forward_speed: float,
        player,
    ):
        self.age += dt
        self.mouth_phase += dt * 7.0

        emerge_progress = min(
            1.0,
            self.age / self.emerge_duration,
        )

        self.y = (
            -70.0
            + emerge_progress * 82.0
        )

        # Monster slowly tracks the player.
        tracking = min(
            1.0,
            dt * self.tracking_strength,
        )

        self.x += (
            player.x - self.x
        ) * tracking

        attack_multiplier = (
            1.05 + self.level_id * 0.08
        )

        self.z -= (
            forward_speed
            * attack_multiplier
            * dt
        )

    def draw(self):
        glPushMatrix()

        glTranslatef(
            self.x,
            self.y,
            self.z,
        )

        self._draw_body()
        self._draw_head()
        self._draw_fin()
        self._draw_mouth()
        self._draw_eyes()

        glPopMatrix()

    def _draw_body(self):
        if self.level_id == 2:
            body_color = (
                0.06,
                0.22,
                0.20,
            )
        else:
            body_color = (
                0.07,
                0.09,
                0.14,
            )

        glColor3f(*body_color)

        glPushMatrix()
        glScalef(1.35, 0.82, 2.10)
        glutSolidSphere(42, 22, 22)
        glPopMatrix()

    def _draw_head(self):
        glColor3f(
            0.08,
            0.16,
            0.17,
        )

        glPushMatrix()

        glTranslatef(
            0,
            12,
            -48,
        )

        glScalef(
            1.2,
            0.95,
            1.15,
        )

        glutSolidSphere(
            38,
            20,
            20,
        )

        glPopMatrix()

    def _draw_fin(self):
        glColor3f(
            0.045,
            0.10,
            0.12,
        )

        glBegin(GL_TRIANGLES)

        glVertex3f(
            0,
            30,
            10,
        )

        glVertex3f(
            -8,
            92,
            25,
        )

        glVertex3f(
            12,
            28,
            55,
        )

        glEnd()

    def _draw_mouth(self):
        mouth_open = (
            8.0
            + abs(
                math.sin(self.mouth_phase)
            ) * 12.0
        )

        glPushMatrix()

        glTranslatef(
            0,
            3,
            -82,
        )

        glScalef(
            1.0,
            mouth_open / 20.0,
            0.45,
        )

        glColor3f(
            0.20,
            0.01,
            0.015,
        )

        glutSolidTorus(
            5,
            24,
            12,
            24,
        )

        glPopMatrix()

        # Teeth
        glColor3f(
            1.0,
            0.94,
            0.78,
        )

        for index in range(-3, 4):
            x_position = index * 7

            glBegin(GL_TRIANGLES)

            glVertex3f(
                x_position - 3,
                13,
                -100,
            )

            glVertex3f(
                x_position + 3,
                13,
                -100,
            )

            glVertex3f(
                x_position,
                1,
                -100,
            )

            glEnd()

    def _draw_eyes(self):
        for eye_x in (-17, 17):
            glColor3f(
                0.92,
                0.06,
                0.04,
            )

            glPushMatrix()

            glTranslatef(
                eye_x,
                24,
                -76,
            )

            glutSolidSphere(
                5,
                12,
                12,
            )

            glPopMatrix()

            glColor3f(
                0.02,
                0.01,
                0.01,
            )

            glPushMatrix()

            glTranslatef(
                eye_x,
                24,
                -80,
            )

            glutSolidSphere(
                2,
                8,
                8,
            )

            glPopMatrix()

    def collides_with(self, player) -> bool:
        if self.age < 1.1:
            return False

        dx = self.x - player.x
        dz = self.z - player.z

        distance_squared = (
            dx * dx
            + dz * dz
        )

        return distance_squared < (
            self.collision_radius
            * self.collision_radius
        )

    def is_behind_player(self, player) -> bool:
        return self.z < player.z - 260