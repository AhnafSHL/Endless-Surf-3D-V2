import math
import random

from OpenGL.GL import *
from OpenGL.GLU import *
from OpenGL.GLUT import *


class CoinType:
    GOLD = "gold"
    PURPLE = "purple"
    BLACK = "black"


class Coin:
    def __init__(self, x: float, z: float, coin_type: str = CoinType.GOLD):
        self.x = x
        self.z = z
        self.type = coin_type

        self.spin = random.uniform(0, 360)
        self.jump_phase = random.uniform(0, math.pi * 2)

        if coin_type == CoinType.BLACK:
            # Black hazard stays closer to the water.
            self.base_y = 10.0
            self.radius = 18.0
            self.thickness = 4.0

            self.score_value = -25
            self.coin_value = 0

        elif coin_type == CoinType.PURPLE:
            self.base_y = 18.0
            self.radius = 15.0
            self.thickness = 4.0

            self.score_value = 35
            self.coin_value = 3

        else:
            self.base_y = 18.0
            self.radius = 15.0
            self.thickness = 4.0

            self.score_value = 10
            self.coin_value = 1

    def update(self, dt: float, forward_speed: float):
        self.z -= forward_speed * dt
        self.spin = (self.spin + 180 * dt) % 360
        self.jump_phase += 4.0 * dt

    def draw(self):
        if self.type == CoinType.BLACK:
            jump_height = abs(
                math.sin(self.jump_phase)
            ) * 5.0
        else:
            jump_height = abs(
                math.sin(self.jump_phase)
            ) * 14.0

        y = self.base_y + jump_height

        self._draw_water_splash(y)
        self._draw_coin_body(y)

    def _draw_water_splash(self, coin_y: float):
        # Draws a small ring/shadow on the water below the bouncing coin
        splash_scale = 1.0 + abs(math.sin(self.jump_phase)) * 0.35

        glPushMatrix()
        glTranslatef(self.x, 3.2, self.z)
        glRotatef(90, 1, 0, 0)
        glScalef(splash_scale, splash_scale, 0.08)

        glEnable(GL_BLEND)
        glBlendFunc(GL_SRC_ALPHA, GL_ONE_MINUS_SRC_ALPHA)

        if self.type == CoinType.BLACK:
            glColor4f(0.02, 0.02, 0.03, 0.22)
        else:
            glColor4f(0.65, 0.95, 1.0, 0.23)

        glutSolidTorus(1.4, 12.0, 10, 24)

        glDisable(GL_BLEND)
        glPopMatrix()

    def _draw_coin_body(self, y: float):
        glPushMatrix()
        glTranslatef(self.x, y, self.z)
        glRotatef(self.spin, 0, 1, 0)

        if self.type == CoinType.BLACK:
            self._draw_black_ball()
        else:
            self._draw_glow()
            self._draw_coin_disc()
            self._draw_coin_mark()

        glPopMatrix()

    def _draw_glow(self):
        glEnable(GL_BLEND)
        glBlendFunc(GL_SRC_ALPHA, GL_ONE_MINUS_SRC_ALPHA)

        if self.type == CoinType.GOLD:
            glColor4f(1.0, 0.80, 0.18, 0.18)
        elif self.type == CoinType.PURPLE:
            glColor4f(0.75, 0.28, 1.0, 0.24)
        else:
            glColor4f(0.02, 0.02, 0.025, 0.28)

        glutSolidSphere(self.radius * 1.6, 18, 18)
        glDisable(GL_BLEND)

    def _draw_coin_disc(self):
        quadric = gluNewQuadric()

        if self.type == CoinType.GOLD:
            main_color = (1.0, 0.72, 0.06)
            rim_color = (1.0, 0.92, 0.28)
        elif self.type == CoinType.PURPLE:
            main_color = (0.58, 0.16, 0.88)
            rim_color = (0.92, 0.58, 1.0)
        else:
            main_color = (0.01, 0.01, 0.015)
            rim_color = (0.20, 0.20, 0.24)

        # Thin cylinder coin, facing the player
        glColor3f(*rim_color)
        gluCylinder(quadric, self.radius, self.radius, self.thickness, 32, 2)

        # Front face
        glPushMatrix()
        glColor3f(*main_color)
        gluDisk(quadric, 0, self.radius, 32, 2)
        glPopMatrix()

        # Back face
        glPushMatrix()
        glTranslatef(0, 0, self.thickness)
        glColor3f(*main_color)
        gluDisk(quadric, 0, self.radius, 32, 2)
        glPopMatrix()

        # Raised outer rim
        glPushMatrix()
        glTranslatef(0, 0, self.thickness / 2)
        glColor3f(*rim_color)
        glutSolidTorus(1.8, self.radius, 10, 32)
        glPopMatrix()

    def _draw_coin_mark(self):
        # Simple embossed symbol on the coin face
        glPushMatrix()
        glTranslatef(0, 0, self.thickness + 0.4)

        if self.type == CoinType.BLACK:
            glColor3f(0.55, 0.05, 0.05)
        else:
            glColor3f(1.0, 1.0, 0.75)

        glLineWidth(2.2)
        glBegin(GL_LINES)

        # vertical mark
        glVertex3f(0, -8, 0)
        glVertex3f(0, 8, 0)

        # small cross mark
        glVertex3f(-5, 3, 0)
        glVertex3f(5, 3, 0)

        glVertex3f(-5, -3, 0)
        glVertex3f(5, -3, 0)

        glEnd()
        glPopMatrix()

    def collides_with(self, player) -> bool:
        dx = self.x - player.x
        dz = self.z - player.z

        distance_sq = dx * dx + dz * dz

        if self.type == CoinType.BLACK:
            collision_radius = 36.0
        else:
            collision_radius = 30.0

        return distance_sq < collision_radius * collision_radius

    def is_behind_player(self, player) -> bool:
        return self.z < player.z - 180

    
    def _draw_black_ball(self):
        pulse = 0.5 + 0.5 * math.sin(self.jump_phase * 2.0)

        # Dark ball that can blend with water/night.
        glColor3f(0.012, 0.015, 0.020)
        glutSolidSphere(self.radius, 22, 22)

        # Weak grey highlight so it remains barely visible.
        glPushMatrix()
        glTranslatef(-5, 6, -8)
        glColor4f(0.18, 0.20, 0.23, 0.50)
        glutSolidSphere(self.radius * 0.28, 12, 12)
        glPopMatrix()

        # Subtle red danger pulse, not too obvious.
        glEnable(GL_BLEND)
        glBlendFunc(GL_SRC_ALPHA, GL_ONE_MINUS_SRC_ALPHA)

        glColor4f(
            0.55,
            0.03,
            0.04,
            0.15 + pulse * 0.10,
        )

        glutWireSphere(
            self.radius + 2.0 + pulse * 1.5,
            12,
            12,
        )

        glDisable(GL_BLEND)