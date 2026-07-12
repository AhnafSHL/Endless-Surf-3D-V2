import math
import random

from OpenGL.GL import *
from OpenGL.GLU import *
from OpenGL.GLUT import *


def begin_2d(width: int, height: int):
    glPushAttrib(GL_ENABLE_BIT | GL_COLOR_BUFFER_BIT | GL_LINE_BIT)

    glMatrixMode(GL_PROJECTION)
    glPushMatrix()
    glLoadIdentity()
    gluOrtho2D(0, width, 0, height)

    glMatrixMode(GL_MODELVIEW)
    glPushMatrix()
    glLoadIdentity()

    glDisable(GL_DEPTH_TEST)

    # Alpha values only work correctly while blending is enabled.
    glEnable(GL_BLEND)
    glBlendFunc(GL_SRC_ALPHA, GL_ONE_MINUS_SRC_ALPHA)


def end_2d():
    glMatrixMode(GL_MODELVIEW)
    glPopMatrix()

    glMatrixMode(GL_PROJECTION)
    glPopMatrix()

    glMatrixMode(GL_MODELVIEW)
    glPopAttrib()


def draw_text(x, y, text, color=(1.0, 1.0, 1.0), font=GLUT_BITMAP_HELVETICA_18):
    glColor3f(*color)
    glRasterPos2f(x, y)

    for ch in text:
        glutBitmapCharacter(font, ord(ch))


def text_width(text, font=GLUT_BITMAP_HELVETICA_18):
    return sum(glutBitmapWidth(font, ord(ch)) for ch in text)


def draw_centered_text(y, text, width, color=(1.0, 1.0, 1.0), font=GLUT_BITMAP_HELVETICA_18):
    x = (width - text_width(text, font)) / 2
    draw_text(x, y, text, color, font)


def draw_rect(x, y, w, h, color):
    glColor4f(*color)
    glBegin(GL_QUADS)
    glVertex2f(x, y)
    glVertex2f(x + w, y)
    glVertex2f(x + w, y + h)
    glVertex2f(x, y + h)
    glEnd()


def apply_night_color(color, night_mode: bool, factor: float = 0.85):
    if not night_mode:
        return color

    r, g, b = color

    # Soft moonlight: slightly dim, slightly blue.
    moon_blue = (0.10, 0.13, 0.20)

    return (
        min(1.0, r * factor + moon_blue[0]),
        min(1.0, g * factor + moon_blue[1]),
        min(1.0, b * factor + moon_blue[2]),
    )


def draw_ocean_surface(size: float, time_value: float, distance: float, night_mode: bool, level_id: int):
    half = size / 2

    if level_id == 1:
        base = (0.02, 0.48, 0.68)
        deep = (0.01, 0.24, 0.42)
        wave = (0.45, 0.95, 1.0)
    elif level_id == 2:
        base = (0.02, 0.32, 0.42)
        deep = (0.00, 0.16, 0.24)
        wave = (0.34, 0.85, 0.78)
    else:
        base = (0.025, 0.20, 0.32)
        deep = (0.005, 0.06, 0.12)
        wave = (0.55, 0.75, 0.95)

    if level_id == 1:
        base = apply_night_color(base, night_mode, 0.72)
        deep = apply_night_color(deep, night_mode, 0.66)
        wave = apply_night_color(wave, night_mode, 0.82)
    elif level_id == 2:
        base = apply_night_color(base, night_mode, 0.62)
        deep = apply_night_color(deep, night_mode, 0.56)
        wave = apply_night_color(wave, night_mode, 0.76)
    else:
        base = apply_night_color(base, night_mode, 0.55)
        deep = apply_night_color(deep, night_mode, 0.50)
        wave = apply_night_color(wave, night_mode, 0.72)

    # Ocean gradient plane
    glBegin(GL_QUADS)
    glColor3f(*deep)
    glVertex3f(-half, 0, -450)
    glVertex3f(half, 0, -450)

    glColor3f(*base)
    glVertex3f(half, 0, size)
    glVertex3f(-half, 0, size)
    glEnd()

    # Moving wave lines: this gives forward surfing illusion.
    flow_offset = (distance * 8.0) % 90

    glLineWidth(1.4)
    glColor3f(*wave)

    glBegin(GL_LINES)
    z = -420 - flow_offset
    while z < size:
        wave_offset = math.sin(time_value * 2.2 + z * 0.018) * 22
        glVertex3f(-half, 1.5, z)
        glVertex3f(half, 1.5, z + wave_offset)
        z += 90
    glEnd()

    # Fast foam streaks closer to the camera
    glLineWidth(2.2)
    glColor4f(wave[0], wave[1], wave[2], 0.45)

    glBegin(GL_LINES)
    z = -360 - ((distance * 16.0) % 130)
    while z < 1200:
        for x in (-360, -180, 40, 260):
            sway = math.sin(time_value * 3.0 + x + z * 0.02) * 18
            glVertex3f(x + sway, 2.2, z)
            glVertex3f(x + 70 + sway, 2.2, z + 24)
        z += 130
    glEnd()


def draw_player_wake(
    player,
    time_value: float,
    night_mode: bool,
    speed_ratio: float = 1.0,
):
    color = apply_night_color(
        (0.78, 0.96, 1.0),
        night_mode,
        0.82,
    )

    glEnable(GL_BLEND)
    glBlendFunc(GL_SRC_ALPHA, GL_ONE_MINUS_SRC_ALPHA)

    wake_length = int(8 + speed_ratio * 7)
    wake_spread_multiplier = 1.0 + speed_ratio * 0.45

    glLineWidth(2.8 + speed_ratio * 1.4)
    glColor4f(color[0], color[1], color[2], 0.70)

    glBegin(GL_LINES)

    for i in range(wake_length):
        z_back = player.z - 18 - i * (20 + speed_ratio * 5)
        spread = (10 + i * 6) * wake_spread_multiplier
        wave = math.sin(time_value * 8 + i) * 5

        glVertex3f(player.x - 5, 4.2, player.z - 5)
        glVertex3f(
            player.x - spread + wave,
            3.2,
            z_back,
        )

        glVertex3f(player.x + 5, 4.2, player.z - 5)
        glVertex3f(
            player.x + spread + wave,
            3.2,
            z_back,
        )

    glEnd()

    # Extra spray while accelerating.
    if player.accelerating:
        glPointSize(4.0)
        glBegin(GL_POINTS)

        for i in range(28):
            side = -1 if i % 2 == 0 else 1

            x = player.x + side * (12 + (i % 7) * 5)
            y = 7 + abs(math.sin(time_value * 8 + i)) * 18
            z = player.z - 15 - (i % 9) * 10

            glVertex3f(x, y, z)

        glEnd()

    glDisable(GL_BLEND)


def draw_lane_markers(lane_min_x: float, lane_max_x: float, time_value: float, distance: float, night_mode: bool):
    color = apply_night_color((1.0, 0.85, 0.25), night_mode, 0.55)
    flow_offset = (distance * 10.0) % 80

    glLineWidth(3)

    for x in (lane_min_x, lane_max_x):
        glColor3f(*color)
        glBegin(GL_LINES)

        z = -260 - flow_offset
        while z < 1500:
            bob = math.sin(time_value * 3 + z * 0.03) * 2
            glVertex3f(x, 5 + bob, z)
            glVertex3f(x, 5 + bob, z + 35)
            z += 80

        glEnd()


def draw_sun_or_moon(night_mode: bool, level_id: int):
    glPushMatrix()
    glTranslatef(430, 330, 850)

    if night_mode:
        glColor3f(0.72, 0.78, 0.95)
        glutSolidSphere(38, 24, 24)
    else:
        if level_id == 3:
            glColor3f(0.95, 0.58, 0.22)
        else:
            glColor3f(1.0, 0.78, 0.18)
        glutSolidSphere(45, 24, 24)

    glPopMatrix()


def draw_distant_mountains(night_mode: bool, level_id: int):
    if level_id == 1:
        # Realistic tropical island horizon instead of pyramid mountains.
        island = apply_night_color((0.08, 0.28, 0.18), night_mode, 0.45)
        beach = apply_night_color((0.75, 0.62, 0.34), night_mode, 0.45)

        glColor3f(*beach)
        glBegin(GL_QUADS)
        glVertex3f(-900, 2, 1380)
        glVertex3f(900, 2, 1380)
        glVertex3f(900, 2, 1500)
        glVertex3f(-900, 2, 1500)
        glEnd()

        glColor3f(*island)

        for x, y, z, sx, sy, sz in [
            (-520, 55, 1430, 3.8, 0.55, 1.0),
            (-120, 78, 1460, 4.6, 0.72, 1.0),
            (330, 60, 1420, 3.5, 0.52, 1.0),
        ]:
            glPushMatrix()
            glTranslatef(x, y, z)
            glScalef(sx, sy, sz)
            glutSolidSphere(70, 18, 18)
            glPopMatrix()

        # Small lighthouse silhouette
        tower = apply_night_color((0.88, 0.88, 0.78), night_mode, 0.55)
        roof = apply_night_color((0.65, 0.08, 0.06), night_mode, 0.50)

        glPushMatrix()
        glTranslatef(610, 40, 1360)

        glColor3f(*tower)
        glPushMatrix()
        glScalef(0.45, 1.9, 0.45)
        glutSolidCube(38)
        glPopMatrix()

        glTranslatef(0, 42, 0)
        glColor3f(*roof)
        glutSolidCone(18, 26, 16, 16)

        glPopMatrix()

    elif level_id == 2:
        # Dark reef horizon.
        rock = apply_night_color((0.08, 0.12, 0.12), night_mode, 0.48)

        glColor3f(*rock)

        for x, y, z, sx, sy, sz in [
            (-680, 55, 1380, 1.6, 1.0, 1.0),
            (-390, 70, 1450, 1.8, 1.2, 1.0),
            (120, 62, 1400, 1.7, 1.0, 1.0),
            (520, 78, 1470, 1.9, 1.25, 1.0),
        ]:
            glPushMatrix()
            glTranslatef(x, y, z)
            glScalef(sx, sy, sz)
            glutSolidSphere(62, 16, 16)
            glPopMatrix()

    else:
        # Storm level: distant sea cliffs, not pyramids.
        cliff = apply_night_color((0.08, 0.09, 0.12), night_mode, 0.52)
        foam = apply_night_color((0.65, 0.80, 0.88), night_mode, 0.65)

        glColor3f(*cliff)

        for x, height, width in [
            (-760, 150, 170),
            (-520, 220, 210),
            (-230, 175, 180),
            (160, 210, 230),
            (480, 160, 190),
        ]:
            glPushMatrix()
            glTranslatef(x, height / 2, 1420)
            glScalef(width / 50, height / 50, 1.2)
            glutSolidCube(50)
            glPopMatrix()

        glColor3f(*foam)
        glBegin(GL_LINES)
        for x in range(-850, 850, 120):
            glVertex3f(x, 8, 1320)
            glVertex3f(x + 70, 8, 1370)
        glEnd()


def draw_beach_strip(level_id: int, night_mode: bool):
    if level_id == 1:
        sand = (0.86, 0.72, 0.42)
    elif level_id == 2:
        sand = (0.35, 0.38, 0.30)
    else:
        sand = (0.25, 0.25, 0.26)

    sand = apply_night_color(sand, night_mode, 0.42)

    # Right-side beach
    glColor3f(*sand)
    glBegin(GL_QUADS)
    glVertex3f(620, 0.3, -450)
    glVertex3f(980, 0.3, -450)
    glVertex3f(980, 0.3, 1800)
    glVertex3f(620, 0.3, 1800)
    glEnd()

    # Left-side far reef/shore
    if level_id >= 2:
        reef = apply_night_color((0.12, 0.18, 0.16), night_mode, 0.45)
        glColor3f(*reef)
        glBegin(GL_QUADS)
        glVertex3f(-980, 0.25, -450)
        glVertex3f(-650, 0.25, -450)
        glVertex3f(-650, 0.25, 1800)
        glVertex3f(-980, 0.25, 1800)
        glEnd()


def draw_palm_tree(x: float, z: float, night_mode: bool):
    trunk = apply_night_color((0.45, 0.25, 0.10), night_mode, 0.48)
    leaf = apply_night_color((0.05, 0.55, 0.18), night_mode, 0.42)

    glPushMatrix()
    glTranslatef(x, 0, z)

    # trunk
    glColor3f(*trunk)
    glPushMatrix()
    glTranslatef(0, 35, 0)
    glRotatef(-90, 1, 0, 0)
    gluCylinder(gluNewQuadric(), 8, 5, 85, 10, 10)
    glPopMatrix()

    # leaves
    glColor3f(*leaf)
    glTranslatef(0, 120, 0)

    for angle in range(0, 360, 45):
        glPushMatrix()
        glRotatef(angle, 0, 1, 0)
        glBegin(GL_TRIANGLES)
        glVertex3f(0, 0, 0)
        glVertex3f(75, -10, 18)
        glVertex3f(25, 8, -18)
        glEnd()
        glPopMatrix()

    glPopMatrix()


def draw_beach_hut(x: float, z: float, night_mode: bool):
    body = apply_night_color((0.55, 0.30, 0.15), night_mode, 0.46)
    roof = apply_night_color((0.70, 0.48, 0.20), night_mode, 0.44)

    glPushMatrix()
    glTranslatef(x, 22, z)

    glColor3f(*body)
    glPushMatrix()
    glScalef(1.6, 0.9, 1.2)
    glutSolidCube(42)
    glPopMatrix()

    glColor3f(*roof)
    glTranslatef(0, 35, 0)
    glBegin(GL_TRIANGLES)
    glVertex3f(-45, 0, -30)
    glVertex3f(45, 0, -30)
    glVertex3f(0, 38, -30)

    glVertex3f(-45, 0, 30)
    glVertex3f(45, 0, 30)
    glVertex3f(0, 38, 30)
    glEnd()

    glPopMatrix()


def draw_rock_cluster(x: float, z: float, night_mode: bool):
    color = apply_night_color((0.18, 0.19, 0.19), night_mode, 0.50)

    glColor3f(*color)

    for i in range(3):
        glPushMatrix()
        glTranslatef(x + i * 24, 12, z + i * 16)
        glScalef(1.3, 0.7, 1.0)
        glutSolidSphere(20 - i * 3, 12, 12)
        glPopMatrix()


def draw_sea_cave(x: float, z: float, night_mode: bool):
    outer = apply_night_color((0.12, 0.14, 0.16), night_mode, 0.48)
    inner = apply_night_color((0.01, 0.02, 0.03), night_mode, 0.55)

    glPushMatrix()
    glTranslatef(x, 0, z)

    glColor3f(*outer)
    glPushMatrix()
    glTranslatef(0, 55, 0)
    glScalef(2.2, 1.5, 1.0)
    glutSolidSphere(55, 16, 16)
    glPopMatrix()

    glColor3f(*inner)
    glPushMatrix()
    glTranslatef(0, 45, -5)
    glScalef(1.2, 1.0, 0.35)
    glutSolidSphere(38, 16, 16)
    glPopMatrix()

    glPopMatrix()


def draw_storm_cloud(x: float, z: float, time_value: float, night_mode: bool):
    color = apply_night_color((0.18, 0.20, 0.25), night_mode, 0.72)

    glPushMatrix()
    glTranslatef(x, 320 + math.sin(time_value + z) * 8, z)

    glColor3f(*color)
    for i in range(4):
        glPushMatrix()
        glTranslatef(i * 35, math.sin(time_value + i) * 5, 0)
        glutSolidSphere(35 + i * 3, 16, 16)
        glPopMatrix()

    glPopMatrix()


def draw_level_environment(
    level_id: int,
    night_mode: bool,
    time_value: float,
    distance: float,
):
    draw_beach_strip(level_id, night_mode)

    scroll = (distance * 9.0) % 620

    z_positions = [
        -250 - scroll,
        370 - scroll,
        990 - scroll,
        1610 - scroll,
        2230 - scroll,
    ]

    if level_id == 1:
        for i, z in enumerate(z_positions):
            draw_palm_tree(
                755 + (i % 2) * 75,
                z,
                night_mode,
            )

            if i % 2 == 0:
                draw_beach_hut(
                    850,
                    z + 150,
                    night_mode,
                )

                draw_beach_umbrella(
                    700,
                    z + 290,
                    night_mode,
                )

            if i % 3 == 0:
                draw_lifeguard_tower(
                    885,
                    z + 380,
                    night_mode,
                )

            if i % 2 == 1:
                draw_sailboat(
                    -650,
                    z + 300,
                    night_mode,
                )

    elif level_id == 2:
        for i, z in enumerate(z_positions):
            draw_rock_cluster(
                -850,
                z,
                night_mode,
            )

            draw_rock_cluster(
                735,
                z + 150,
                night_mode,
            )

            draw_coral_cluster(
                610,
                z + 250,
                night_mode,
            )

            if i % 2 == 0:
                draw_sea_cave(
                    -770,
                    z + 260,
                    night_mode,
                )

            if i % 3 == 0:
                draw_shipwreck(
                    780,
                    z + 430,
                    night_mode,
                )

    else:
        for i, z in enumerate(z_positions):
            draw_rock_cluster(
                730,
                z,
                night_mode,
            )

            draw_sea_cave(
                -780,
                z + 170,
                night_mode,
            )

            draw_shipwreck(
                720,
                z + 320,
                night_mode,
            )

            draw_storm_cloud(
                -380 + i * 120,
                z + 420,
                time_value,
                night_mode,
            )

            if i % 2 == 0:
                draw_sailboat(
                    -650,
                    z + 460,
                    night_mode,
                )

def _weather_name(weather_mode):
    return getattr(weather_mode, "name", str(weather_mode))


def draw_fluffy_cloud(
    x: float,
    y: float,
    z: float,
    scale: float,
    night_mode: bool,
    storm: bool = False,
):
    if storm:
        upper_color = (0.30, 0.33, 0.40)
        lower_color = (0.12, 0.15, 0.21)
    elif night_mode:
        upper_color = (0.46, 0.54, 0.72)
        lower_color = (0.24, 0.30, 0.46)
    else:
        upper_color = (0.94, 0.97, 1.0)
        lower_color = (0.67, 0.78, 0.88)

    glPushMatrix()
    glTranslatef(x, y, z)
    glScalef(scale, scale, scale)

    lower_parts = [
        (-48, -7, 0, 25),
        (-18, -12, 0, 32),
        (18, -10, 0, 35),
        (52, -6, 0, 26),
    ]

    glColor3f(*lower_color)

    for px, py, pz, radius in lower_parts:
        glPushMatrix()
        glTranslatef(px, py, pz)
        glScalef(1.4, 0.65, 0.70)
        glutSolidSphere(radius, 18, 18)
        glPopMatrix()

    upper_parts = [
        (-40, 4, 0, 27),
        (-12, 18, 0, 38),
        (24, 13, 0, 34),
        (52, 3, 0, 25),
        (4, 0, 4, 35),
    ]

    glColor3f(*upper_color)

    for px, py, pz, radius in upper_parts:
        glPushMatrix()
        glTranslatef(px, py, pz)
        glScalef(1.15, 0.82, 0.82)
        glutSolidSphere(radius, 18, 18)
        glPopMatrix()

    glPopMatrix()


def draw_bird(x, y, z, scale, wing_phase):
    flap = math.sin(wing_phase) * 7.0

    glPushMatrix()
    glTranslatef(x, y, z)
    glScalef(scale, scale, scale)

    glColor3f(0.08, 0.09, 0.11)
    glLineWidth(2.2)

    glBegin(GL_LINE_STRIP)
    glVertex3f(-18, flap, 0)
    glVertex3f(0, 0, 0)
    glVertex3f(18, flap, 0)
    glEnd()

    glPopMatrix()


def draw_bird_group(
    level_id: int,
    weather_mode,
    night_mode: bool,
    time_value: float,
):
    weather = _weather_name(weather_mode)

    if night_mode:
        return

    if weather == "STORM":
        return

    if level_id != 1:
        return

    drift = (time_value * 18.0) % 950

    draw_bird(
        -420 + drift,
        255,
        810,
        0.8,
        time_value * 4.0,
    )

    draw_bird(
        -520 + drift,
        292,
        940,
        0.65,
        time_value * 4.0 + 1.2,
    )

    draw_bird(
        -610 + drift,
        235,
        880,
        0.55,
        time_value * 4.0 + 2.0,
    )


def draw_sky_details(
    level_id: int,
    weather_mode,
    night_mode: bool,
    time_value: float,
    distance: float,
):
    weather = _weather_name(weather_mode)

    rainy_weather = weather in ("RAIN", "STORM")
    severe_storm = weather == "STORM"

    if level_id == 1:
        draw_fluffy_cloud(
            -360 + math.sin(time_value * 0.2) * 25,
            300,
            900,
            1.0,
            night_mode,
            storm=rainy_weather,
        )

        draw_fluffy_cloud(
            190 + math.sin(time_value * 0.16) * 30,
            340,
            1200,
            0.85,
            night_mode,
            storm=rainy_weather,
        )

        draw_fluffy_cloud(
            520 + math.sin(time_value * 0.13) * 20,
            285,
            1050,
            0.72,
            night_mode,
            storm=rainy_weather,
        )

    elif level_id == 2:
        draw_fluffy_cloud(
            -420,
            270,
            900,
            1.15,
            night_mode,
            storm=rainy_weather,
        )

        draw_fluffy_cloud(
            250,
            300,
            1180,
            0.95,
            night_mode,
            storm=rainy_weather,
        )

    else:
        draw_fluffy_cloud(
            -520,
            310,
            850,
            1.45,
            night_mode,
            storm=True,
        )

        draw_fluffy_cloud(
            -120,
            345,
            1030,
            1.55,
            night_mode,
            storm=True,
        )

        draw_fluffy_cloud(
            350,
            320,
            940,
            1.40,
            night_mode,
            storm=True,
        )

    if rainy_weather:
        draw_fluffy_cloud(
            0,
            350,
            760,
            1.35,
            night_mode,
            storm=True,
        )

    if severe_storm:
        draw_fluffy_cloud(
            -260,
            365,
            700,
            1.70,
            night_mode,
            storm=True,
        )

        draw_fluffy_cloud(
            250,
            350,
            790,
            1.60,
            night_mode,
            storm=True,
        )


def draw_weather_effects(weather_mode, level_id: int, night_mode: bool, time_value: float, distance: float):
    weather = _weather_name(weather_mode)

    if weather == "CLEAR":
        return

    if weather == "RAIN":
        rain_count = 55 + level_id * 15
        rain_color = apply_night_color((0.65, 0.85, 1.0), night_mode, 0.75)
        slant = 18 + level_id * 3
        speed = 36.0

    elif weather == "STORM":
        rain_count = 90 + level_id * 35
        rain_color = apply_night_color((0.75, 0.85, 1.0), night_mode, 0.85)
        slant = 34 + level_id * 6
        speed = 58.0

    else:
        return

    glEnable(GL_BLEND)
    glBlendFunc(GL_SRC_ALPHA, GL_ONE_MINUS_SRC_ALPHA)

    glLineWidth(1.2)
    glColor4f(rain_color[0], rain_color[1], rain_color[2], 0.55)

    glBegin(GL_LINES)

    for i in range(rain_count):
        x = -520 + (i * 73) % 1040
        z = -300 + (i * 137 + distance * speed) % 1450
        y = 260 - (i * 41 + time_value * 260) % 230

        glVertex3f(x, y, z)
        glVertex3f(x - slant, y - 58, z + 18)

    glEnd()

    if weather == "STORM":
        # Wind streaks close to water.
        glLineWidth(2.2)
        glColor4f(0.85, 0.90, 1.0, 0.35)

        glBegin(GL_LINES)
        for i in range(24):
            x = -450 + (i * 97 + distance * 22) % 900
            z = -220 + (i * 151 + distance * 32) % 1100
            y = 28 + math.sin(time_value * 4 + i) * 8

            glVertex3f(x, y, z)
            glVertex3f(x + 90, y + 4, z + 35)
        glEnd()

    glDisable(GL_BLEND)


def draw_weather_overlay_2d(
    width: int,
    height: int,
    weather_mode,
    night_mode: bool,
    intensity: float,
):
    # No full-screen dark rectangle.
    # Rain and storms are represented through clouds, rain,
    # water movement, wind, and player instability.
    return


def draw_beach_umbrella(
    x: float,
    z: float,
    night_mode: bool,
):
    pole = apply_night_color(
        (0.78, 0.72, 0.60),
        night_mode,
        0.82,
    )

    fabric = apply_night_color(
        (0.95, 0.22, 0.18),
        night_mode,
        0.80,
    )

    glPushMatrix()
    glTranslatef(x, 0, z)

    glColor3f(*pole)

    glPushMatrix()
    glTranslatef(0, 28, 0)
    glRotatef(-90, 1, 0, 0)
    gluCylinder(
        gluNewQuadric(),
        2.2,
        2.2,
        55,
        10,
        4,
    )
    glPopMatrix()

    glColor3f(*fabric)
    glTranslatef(0, 82, 0)
    glRotatef(-90, 1, 0, 0)
    glutSolidCone(38, 15, 20, 8)

    glPopMatrix()


def draw_lifeguard_tower(
    x: float,
    z: float,
    night_mode: bool,
):
    wood = apply_night_color(
        (0.68, 0.42, 0.20),
        night_mode,
        0.80,
    )

    cabin = apply_night_color(
        (0.90, 0.38, 0.18),
        night_mode,
        0.78,
    )

    glPushMatrix()
    glTranslatef(x, 0, z)

    glColor3f(*wood)

    for leg_x in (-18, 18):
        for leg_z in (-14, 14):
            glPushMatrix()
            glTranslatef(leg_x, 35, leg_z)
            glScalef(0.16, 1.4, 0.16)
            glutSolidCube(50)
            glPopMatrix()

    glColor3f(*cabin)
    glPushMatrix()
    glTranslatef(0, 82, 0)
    glScalef(1.5, 0.8, 1.2)
    glutSolidCube(40)
    glPopMatrix()

    glPopMatrix()


def draw_sailboat(
    x: float,
    z: float,
    night_mode: bool,
):
    hull = apply_night_color(
        (0.78, 0.12, 0.10),
        night_mode,
        0.82,
    )

    sail = apply_night_color(
        (0.92, 0.94, 0.90),
        night_mode,
        0.88,
    )

    glPushMatrix()
    glTranslatef(x, 8, z)

    glColor3f(*hull)
    glScalef(1.8, 0.40, 0.7)
    glutSolidSphere(24, 16, 16)
    glScalef(1 / 1.8, 1 / 0.40, 1 / 0.7)

    glColor3f(*sail)

    glBegin(GL_TRIANGLES)
    glVertex3f(0, 5, 0)
    glVertex3f(0, 90, 0)
    glVertex3f(58, 5, 0)
    glEnd()

    glPopMatrix()


def draw_coral_cluster(
    x: float,
    z: float,
    night_mode: bool,
):
    colors = [
        (0.80, 0.22, 0.30),
        (0.72, 0.35, 0.85),
        (0.95, 0.52, 0.18),
    ]

    for i in range(5):
        color = apply_night_color(
            colors[i % len(colors)],
            night_mode,
            0.75,
        )

        glColor3f(*color)

        glPushMatrix()
        glTranslatef(
            x + i * 11,
            3,
            z + (i % 2) * 8,
        )

        glRotatef(-90, 1, 0, 0)

        gluCylinder(
            gluNewQuadric(),
            4.0,
            2.0,
            22 + i * 5,
            8,
            5,
        )

        glPopMatrix()


def draw_shipwreck(
    x: float,
    z: float,
    night_mode: bool,
):
    wood = apply_night_color(
        (0.20, 0.11, 0.06),
        night_mode,
        0.72,
    )

    glPushMatrix()
    glTranslatef(x, 10, z)
    glRotatef(18, 0, 0, 1)

    glColor3f(*wood)

    glPushMatrix()
    glScalef(2.8, 0.55, 1.0)
    glutSolidCube(42)
    glPopMatrix()

    glPushMatrix()
    glTranslatef(0, 58, 0)
    glScalef(0.12, 2.4, 0.12)
    glutSolidCube(45)
    glPopMatrix()

    glPopMatrix()