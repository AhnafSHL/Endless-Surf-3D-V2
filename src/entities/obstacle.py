import math
import random

from OpenGL.GL import *
from OpenGL.GLU import *
from OpenGL.GLUT import *


class ObstacleType:
    LOG = "log"
    ROCK = "rock"
    BUOY = "buoy"
    CRATE = "crate"

    CORAL = "coral"
    BARREL = "barrel"
    FISHING_NET = "fishing_net"
    REEF_SPIKE = "reef_spike"

    SEA_MINE = "sea_mine"
    WRECKAGE = "wreckage"
    BROKEN_MAST = "broken_mast"
    WHIRLPOOL = "whirlpool"


class Obstacle:
    def __init__(
        self,
        x: float,
        z: float,
        obstacle_type: str,
    ):
        self.x = x
        self.z = z
        self.type = obstacle_type

        self.base_y = 8.0
        self.bob_phase = random.uniform(
            0.0,
            math.pi * 2,
        )

        self.rotation = random.uniform(
            -18.0,
            18.0,
        )

        collision_sizes = {
            ObstacleType.LOG: 44.0,
            ObstacleType.ROCK: 38.0,
            ObstacleType.BUOY: 31.0,
            ObstacleType.CRATE: 36.0,

            ObstacleType.CORAL: 38.0,
            ObstacleType.BARREL: 36.0,
            ObstacleType.FISHING_NET: 50.0,
            ObstacleType.REEF_SPIKE: 38.0,

            ObstacleType.SEA_MINE: 43.0,
            ObstacleType.WRECKAGE: 47.0,
            ObstacleType.BROKEN_MAST: 50.0,
            ObstacleType.WHIRLPOOL: 58.0,
        }

        self.collision_radius = collision_sizes.get(
            self.type,
            38.0,
        )

    def update(
        self,
        dt: float,
        forward_speed: float,
    ):
        self.z -= forward_speed * dt
        self.bob_phase += dt * 2.7

        if self.type == ObstacleType.WHIRLPOOL:
            self.rotation += dt * 120.0

    def draw(self):
        bob = (
            math.sin(self.bob_phase)
            * 2.5
        )

        glPushMatrix()

        glTranslatef(
            self.x,
            self.base_y + bob,
            self.z,
        )

        glRotatef(
            self.rotation,
            0,
            1,
            0,
        )

        if self.type == ObstacleType.LOG:
            self._draw_log()

        elif self.type == ObstacleType.ROCK:
            self._draw_rock()

        elif self.type == ObstacleType.BUOY:
            self._draw_buoy()

        elif self.type == ObstacleType.CRATE:
            self._draw_crate()

        elif self.type == ObstacleType.CORAL:
            self._draw_coral()

        elif self.type == ObstacleType.BARREL:
            self._draw_barrel()

        elif self.type == ObstacleType.FISHING_NET:
            self._draw_fishing_net()

        elif self.type == ObstacleType.REEF_SPIKE:
            self._draw_reef_spike()

        elif self.type == ObstacleType.SEA_MINE:
            self._draw_sea_mine()

        elif self.type == ObstacleType.WRECKAGE:
            self._draw_wreckage()

        elif self.type == ObstacleType.BROKEN_MAST:
            self._draw_broken_mast()

        elif self.type == ObstacleType.WHIRLPOOL:
            self._draw_whirlpool()

        glPopMatrix()

    def _draw_log(self):
        quadric = gluNewQuadric()

        glPushMatrix()
        glRotatef(90, 0, 1, 0)
        glTranslatef(0, 0, -42)

        glColor3f(
            0.34,
            0.15,
            0.055,
        )

        gluCylinder(
            quadric,
            13,
            15,
            84,
            16,
            5,
        )

        glColor3f(
            0.52,
            0.28,
            0.11,
        )

        gluDisk(
            quadric,
            0,
            13,
            16,
            2,
        )

        glTranslatef(0, 0, 84)

        gluDisk(
            quadric,
            0,
            15,
            16,
            2,
        )

        glPopMatrix()

    def _draw_rock(self):
        colors = [
            (0.20, 0.22, 0.24),
            (0.27, 0.29, 0.30),
            (0.16, 0.18, 0.20),
        ]

        parts = [
            (0, 5, 0, 27),
            (-17, 2, 9, 18),
            (19, 1, 7, 20),
        ]

        for index, part in enumerate(parts):
            px, py, pz, size = part

            glPushMatrix()
            glTranslatef(px, py, pz)
            glScalef(1.2, 0.75, 1.0)

            glColor3f(*colors[index])

            glutSolidSphere(
                size,
                14,
                14,
            )

            glPopMatrix()

    def _draw_buoy(self):
        quadric = gluNewQuadric()

        glColor3f(
            0.95,
            0.18,
            0.10,
        )

        glPushMatrix()
        glScalef(1.0, 1.25, 1.0)
        glutSolidSphere(18, 16, 16)
        glPopMatrix()

        glColor3f(
            0.95,
            0.92,
            0.76,
        )

        glPushMatrix()
        glTranslatef(0, 20, 0)
        glRotatef(-90, 1, 0, 0)

        gluCylinder(
            quadric,
            3,
            3,
            35,
            10,
            4,
        )

        glPopMatrix()

        glColor3f(
            1.0,
            0.76,
            0.08,
        )

        glPushMatrix()
        glTranslatef(0, 58, 0)
        glutSolidSphere(6, 12, 12)
        glPopMatrix()

    def _draw_crate(self):
        glColor3f(
            0.48,
            0.26,
            0.10,
        )

        glPushMatrix()
        glTranslatef(0, 14, 0)
        glutSolidCube(38)
        glPopMatrix()

        glColor3f(
            0.20,
            0.09,
            0.025,
        )

        glLineWidth(3.0)

        glBegin(GL_LINES)

        glVertex3f(-19, 0, -20)
        glVertex3f(19, 38, -20)

        glVertex3f(19, 0, -20)
        glVertex3f(-19, 38, -20)

        glVertex3f(-19, 0, 20)
        glVertex3f(19, 38, 20)

        glVertex3f(19, 0, 20)
        glVertex3f(-19, 38, 20)

        glEnd()

    def _draw_coral(self):
        quadric = gluNewQuadric()

        colors = [
            (0.85, 0.18, 0.28),
            (0.75, 0.30, 0.90),
            (0.95, 0.48, 0.15),
        ]

        for index in range(6):
            glColor3f(
                *colors[index % len(colors)]
            )

            glPushMatrix()

            glTranslatef(
                -28 + index * 11,
                0,
                (index % 2) * 8,
            )

            glRotatef(
                -90,
                1,
                0,
                0,
            )

            gluCylinder(
                quadric,
                5,
                2,
                28 + index * 4,
                8,
                5,
            )

            glPopMatrix()

    def _draw_barrel(self):
        quadric = gluNewQuadric()

        glPushMatrix()
        glRotatef(90, 0, 1, 0)
        glTranslatef(0, 0, -25)

        glColor3f(
            0.34,
            0.18,
            0.07,
        )

        gluCylinder(
            quadric,
            18,
            18,
            50,
            18,
            5,
        )

        glColor3f(
            0.12,
            0.13,
            0.14,
        )

        for z_position in (5, 25, 45):
            glPushMatrix()
            glTranslatef(0, 0, z_position)

            glutSolidTorus(
                2,
                18,
                8,
                18,
            )

            glPopMatrix()

        glPopMatrix()

    def _draw_fishing_net(self):
        quadric = gluNewQuadric()

        glColor3f(
            0.30,
            0.20,
            0.10,
        )

        for pole_x in (-38, 38):
            glPushMatrix()
            glTranslatef(pole_x, 0, 0)
            glRotatef(-90, 1, 0, 0)

            gluCylinder(
                quadric,
                4,
                3,
                65,
                10,
                4,
            )

            glPopMatrix()

        glColor3f(
            0.62,
            0.68,
            0.63,
        )

        glLineWidth(1.5)

        glBegin(GL_LINES)

        for horizontal_y in range(10, 61, 10):
            glVertex3f(-38, horizontal_y, 0)
            glVertex3f(38, horizontal_y, 0)

        for vertical_x in range(-30, 31, 10):
            glVertex3f(vertical_x, 8, 0)
            glVertex3f(vertical_x, 62, 0)

        glEnd()

    def _draw_reef_spike(self):
        glColor3f(
            0.16,
            0.24,
            0.20,
        )

        for index in range(5):
            glPushMatrix()

            glTranslatef(
                -28 + index * 14,
                0,
                (index % 2) * 8,
            )

            glRotatef(
                -90,
                1,
                0,
                0,
            )

            glutSolidCone(
                11,
                38 + index * 5,
                12,
                8,
            )

            glPopMatrix()

    def _draw_sea_mine(self):
        glColor3f(
            0.035,
            0.04,
            0.045,
        )

        glutSolidSphere(
            22,
            18,
            18,
        )

        glColor3f(
            0.16,
            0.18,
            0.19,
        )

        spike_directions = [
            (1, 0, 0),
            (-1, 0, 0),
            (0, 1, 0),
            (0, -1, 0),
            (0, 0, 1),
            (0, 0, -1),
        ]

        for dx, dy, dz in spike_directions:
            glBegin(GL_LINES)

            glVertex3f(
                dx * 18,
                dy * 18,
                dz * 18,
            )

            glVertex3f(
                dx * 38,
                dy * 38,
                dz * 38,
            )

            glEnd()

    def _draw_wreckage(self):
        plank_data = [
            (-18, 4, 0, -18),
            (5, 10, 8, 15),
            (20, 2, -8, 35),
        ]

        glColor3f(
            0.20,
            0.10,
            0.045,
        )

        for px, py, pz, angle in plank_data:
            glPushMatrix()
            glTranslatef(px, py, pz)
            glRotatef(angle, 0, 1, 0)
            glScalef(2.8, 0.25, 0.55)
            glutSolidCube(30)
            glPopMatrix()

    def _draw_broken_mast(self):
        quadric = gluNewQuadric()

        glPushMatrix()
        glRotatef(35, 0, 0, 1)
        glRotatef(-90, 1, 0, 0)

        glColor3f(
            0.28,
            0.13,
            0.05,
        )

        gluCylinder(
            quadric,
            6,
            4,
            85,
            10,
            5,
        )

        glPopMatrix()

        glColor3f(
            0.56,
            0.52,
            0.42,
        )

        glBegin(GL_TRIANGLES)

        glVertex3f(5, 40, 0)
        glVertex3f(55, 22, 0)
        glVertex3f(15, 78, 0)

        glEnd()

    def _draw_whirlpool(self):
        glEnable(GL_BLEND)

        glBlendFunc(
            GL_SRC_ALPHA,
            GL_ONE_MINUS_SRC_ALPHA,
        )

        for index in range(5):
            glPushMatrix()

            glRotatef(
                self.rotation + index * 25,
                0,
                1,
                0,
            )

            glColor4f(
                0.58,
                0.88,
                1.0,
                0.58 - index * 0.08,
            )

            glutSolidTorus(
                2.5,
                18 + index * 8,
                10,
                28,
            )

            glPopMatrix()

        glDisable(GL_BLEND)

    def collides_with(self, player) -> bool:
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
        return self.z < player.z - 190