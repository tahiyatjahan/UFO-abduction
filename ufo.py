from OpenGL.GL import *
from OpenGL.GLUT import *
from OpenGL.GLU import *
import math
import random
import time

# Camera-related variables
camera_pos = (0, 500, 500)
fovY = 120  # Field of view
GRID_LENGTH = 600  # Half-length of map
rand_var = 423

# Game constants
WINDOW_W = 1000
WINDOW_H = 800
MAX_COWS = 30
INITIAL_COWS = 8
SPAWN_INTERVAL_MS = 3500
UPDATE_INTERVAL_MS = 16
UFO_SPEED = 200.0
UFO_Z_SPEED = 196.0
UFO_MIN_Z = 60.0
UFO_MAX_Z = 420.0
BEAM_RADIUS = 110.0
BEAM_HEIGHT = 260.0
BEAM_CONE_BASE = 90.0
COW_RADIUS = 16.0
SIDE_VIEW = 0
TOP_VIEW = 1

# Game state
game_over = False
camera_mode = SIDE_VIEW
ufo_pos = [0.0, 0.0, 240.0]  # x, y, z
# Side camera orbit controls (used only in side/horizon view)
side_cam_yaw = -42.0
side_cam_pitch = 15.0
side_cam_distance = 640.0
keys_down = {
    b"w": False,
    b"a": False,
    b"s": False,
    b"d": False,
    b"q": False,
    b"e": False,
}
cows = []
last_spawn_time = 0.0
last_frame_time = 0.0
ufo_vel = [0.0, 0.0, 0.0]  # x, y, z units per second


def clamp(value, low, high):
    return max(low, min(high, value))


def random_cow_position():
    margin = 35
    return [
        random.uniform(-GRID_LENGTH + margin, GRID_LENGTH - margin),
        random.uniform(-GRID_LENGTH + margin, GRID_LENGTH - margin),
    ]


def cow_speed_from_count(count):
    # Higher population => faster cows
    return 0.35 + (count / MAX_COWS) * 2.2


def add_cow():
    x, y = random_cow_position()
    theta = random.uniform(0, 2 * math.pi)
    cows.append(
        {
            "x": x,
            "y": y,
            "dir_x": math.cos(theta),
            "dir_y": math.sin(theta),
        }
    )


def reset_game():
    global game_over, camera_mode, ufo_pos, cows, keys_down
    global side_cam_yaw, side_cam_pitch, last_spawn_time, last_frame_time, ufo_vel
    game_over = False
    camera_mode = SIDE_VIEW
    ufo_pos = [0.0, 0.0, 240.0]
    side_cam_yaw = -42.0
    side_cam_pitch = 15.0
    keys_down = {k: False for k in keys_down}
    cows = []
    for _ in range(INITIAL_COWS):
        add_cow()
    now = time.time()
    last_spawn_time = now
    last_frame_time = now
    ufo_vel = [0.0, 0.0, 0.0]


def draw_text(x, y, text, font=GLUT_BITMAP_HELVETICA_18):
    glColor3f(1, 1, 1)
    glMatrixMode(GL_PROJECTION)
    glPushMatrix()
    glLoadIdentity()
    gluOrtho2D(0, WINDOW_W, 0, WINDOW_H)

    glMatrixMode(GL_MODELVIEW)
    glPushMatrix()
    glLoadIdentity()

    glRasterPos2f(x, y)
    for ch in text:
        glutBitmapCharacter(font, ord(ch))

    glPopMatrix()
    glMatrixMode(GL_PROJECTION)
    glPopMatrix()
    glMatrixMode(GL_MODELVIEW)


def draw_grid():
    glBegin(GL_QUADS)
    glColor3f(0.20, 0.55, 0.20)
    glVertex3f(-GRID_LENGTH, -GRID_LENGTH, 0)
    glVertex3f(GRID_LENGTH, -GRID_LENGTH, 0)
    glVertex3f(GRID_LENGTH, GRID_LENGTH, 0)
    glVertex3f(-GRID_LENGTH, GRID_LENGTH, 0)
    glEnd()

    # Small raised border around the map
    border_h = 10.0
    border_t = 10.0
    glColor3f(0.45, 0.35, 0.20)

    # Bottom border (y = -GRID_LENGTH)
    glBegin(GL_QUADS)
    glVertex3f(-GRID_LENGTH - border_t, -GRID_LENGTH - border_t, 0)
    glVertex3f(GRID_LENGTH + border_t, -GRID_LENGTH - border_t, 0)
    glVertex3f(GRID_LENGTH + border_t, -GRID_LENGTH + border_t, 0)
    glVertex3f(-GRID_LENGTH - border_t, -GRID_LENGTH + border_t, 0)
    glEnd()
    glBegin(GL_QUADS)
    glVertex3f(-GRID_LENGTH - border_t, -GRID_LENGTH - border_t, border_h)
    glVertex3f(GRID_LENGTH + border_t, -GRID_LENGTH - border_t, border_h)
    glVertex3f(GRID_LENGTH + border_t, -GRID_LENGTH + border_t, border_h)
    glVertex3f(-GRID_LENGTH - border_t, -GRID_LENGTH + border_t, border_h)
    glEnd()

    # Top border (y = GRID_LENGTH)
    glBegin(GL_QUADS)
    glVertex3f(-GRID_LENGTH - border_t, GRID_LENGTH - border_t, 0)
    glVertex3f(GRID_LENGTH + border_t, GRID_LENGTH - border_t, 0)
    glVertex3f(GRID_LENGTH + border_t, GRID_LENGTH + border_t, 0)
    glVertex3f(-GRID_LENGTH - border_t, GRID_LENGTH + border_t, 0)
    glEnd()
    glBegin(GL_QUADS)
    glVertex3f(-GRID_LENGTH - border_t, GRID_LENGTH - border_t, border_h)
    glVertex3f(GRID_LENGTH + border_t, GRID_LENGTH - border_t, border_h)
    glVertex3f(GRID_LENGTH + border_t, GRID_LENGTH + border_t, border_h)
    glVertex3f(-GRID_LENGTH - border_t, GRID_LENGTH + border_t, border_h)
    glEnd()

    # Left border (x = -GRID_LENGTH)
    glBegin(GL_QUADS)
    glVertex3f(-GRID_LENGTH - border_t, -GRID_LENGTH + border_t, 0)
    glVertex3f(-GRID_LENGTH + border_t, -GRID_LENGTH + border_t, 0)
    glVertex3f(-GRID_LENGTH + border_t, GRID_LENGTH - border_t, 0)
    glVertex3f(-GRID_LENGTH - border_t, GRID_LENGTH - border_t, 0)
    glEnd()
    glBegin(GL_QUADS)
    glVertex3f(-GRID_LENGTH - border_t, -GRID_LENGTH + border_t, border_h)
    glVertex3f(-GRID_LENGTH + border_t, -GRID_LENGTH + border_t, border_h)
    glVertex3f(-GRID_LENGTH + border_t, GRID_LENGTH - border_t, border_h)
    glVertex3f(-GRID_LENGTH - border_t, GRID_LENGTH - border_t, border_h)
    glEnd()

    # Right border (x = GRID_LENGTH)
    glBegin(GL_QUADS)
    glVertex3f(GRID_LENGTH - border_t, -GRID_LENGTH + border_t, 0)
    glVertex3f(GRID_LENGTH + border_t, -GRID_LENGTH + border_t, 0)
    glVertex3f(GRID_LENGTH + border_t, GRID_LENGTH - border_t, 0)
    glVertex3f(GRID_LENGTH - border_t, GRID_LENGTH - border_t, 0)
    glEnd()
    glBegin(GL_QUADS)
    glVertex3f(GRID_LENGTH - border_t, -GRID_LENGTH + border_t, border_h)
    glVertex3f(GRID_LENGTH + border_t, -GRID_LENGTH + border_t, border_h)
    glVertex3f(GRID_LENGTH + border_t, GRID_LENGTH - border_t, border_h)
    glVertex3f(GRID_LENGTH - border_t, GRID_LENGTH - border_t, border_h)
    glEnd()

    # Boundary line
    glColor3f(0.9, 0.9, 0.9)
    glBegin(GL_LINE_LOOP)
    glVertex3f(-GRID_LENGTH, -GRID_LENGTH, 0.4)
    glVertex3f(GRID_LENGTH, -GRID_LENGTH, 0.4)
    glVertex3f(GRID_LENGTH, GRID_LENGTH, 0.4)
    glVertex3f(-GRID_LENGTH, GRID_LENGTH, 0.4)
    glEnd()


def draw_ufo():
    x, y, z = ufo_pos
    glPushMatrix()
    glTranslatef(x, y, z)

    glColor3f(0.7, 0.7, 0.8)
    glScalef(1.6, 1.6, 0.45)
    gluSphere(gluNewQuadric(), 28, 16, 16)
    glPopMatrix()

    glPushMatrix()
    glTranslatef(x, y, z + 18)
    glColor3f(0.35, 0.75, 1.0)
    gluSphere(gluNewQuadric(), 18, 14, 14)
    glPopMatrix()

    # Tractor beam visualization depends on camera
    if camera_mode == SIDE_VIEW:
        glPushMatrix()
        glTranslatef(x, y, max(5.0, z - BEAM_HEIGHT))
        glColor3f(0.3, 0.9, 1.0)
        quad = gluNewQuadric()
        gluCylinder(quad, BEAM_CONE_BASE, 7, min(BEAM_HEIGHT, z - 5.0), 20, 2)
        glPopMatrix()
    else:
        glPushMatrix()
        glTranslatef(x, y, 1.2)
        glColor3f(0.3, 0.9, 1.0)
        glBegin(GL_POINTS)
        for i in range(48):
            ang = 2 * math.pi * i / 48.0
            glVertex3f(
                BEAM_RADIUS * math.cos(ang),
                BEAM_RADIUS * math.sin(ang),
                0,
            )
        glEnd()
        glPopMatrix()


def draw_cow(cow):
    glPushMatrix()
    glTranslatef(cow["x"], cow["y"], COW_RADIUS)
    glColor3f(0.95, 0.95, 0.95)
    glutSolidCube(COW_RADIUS * 1.4)

    glTranslatef(0, 0, COW_RADIUS * 0.9)
    glColor3f(0.2, 0.2, 0.2)
    gluSphere(gluNewQuadric(), COW_RADIUS * 0.45, 10, 10)
    glPopMatrix()


def update_cows():
    if game_over:
        return

    beam_x, beam_y, _ = ufo_pos
    base_speed = cow_speed_from_count(len(cows))

    for cow in cows:
        to_cow_x = cow["x"] - beam_x
        to_cow_y = cow["y"] - beam_y
        dist = math.sqrt(to_cow_x * to_cow_x + to_cow_y * to_cow_y) + 1e-6

        # Flee force from beam center
        flee_strength = 1.6 if dist < BEAM_RADIUS * 1.2 else 0.45
        flee_x = (to_cow_x / dist) * flee_strength
        flee_y = (to_cow_y / dist) * flee_strength

        # Random jitter to keep trajectories varied
        cow["dir_x"] += random.uniform(-0.12, 0.12) + flee_x * 0.08
        cow["dir_y"] += random.uniform(-0.12, 0.12) + flee_y * 0.08

        mag = math.sqrt(cow["dir_x"] * cow["dir_x"] + cow["dir_y"] * cow["dir_y"]) + 1e-6
        cow["dir_x"] /= mag
        cow["dir_y"] /= mag

        cow["x"] += cow["dir_x"] * base_speed
        cow["y"] += cow["dir_y"] * base_speed

        # Stay inside map by bouncing direction
        bounced = False
        if cow["x"] < -GRID_LENGTH + 20 or cow["x"] > GRID_LENGTH - 20:
            cow["dir_x"] *= -1
            bounced = True
        if cow["y"] < -GRID_LENGTH + 20 or cow["y"] > GRID_LENGTH - 20:
            cow["dir_y"] *= -1
            bounced = True
        if bounced:
            cow["x"] = clamp(cow["x"], -GRID_LENGTH + 20, GRID_LENGTH - 20)
            cow["y"] = clamp(cow["y"], -GRID_LENGTH + 20, GRID_LENGTH - 20)


def update_ufo_smooth(dt):
    # Integrate velocity and apply drag for smooth motion between key-repeat events.
    x_pos, y_pos, z_pos = ufo_pos
    x_pos += ufo_vel[0] * dt
    y_pos += ufo_vel[1] * dt
    z_pos += ufo_vel[2] * dt

    ufo_pos[0] = clamp(x_pos, -GRID_LENGTH + 20, GRID_LENGTH - 20)
    ufo_pos[1] = clamp(y_pos, -GRID_LENGTH + 20, GRID_LENGTH - 20)
    ufo_pos[2] = clamp(z_pos, UFO_MIN_Z, UFO_MAX_Z)

    # Friction keeps motion responsive but smooth.
    drag = max(0.0, 1.0 - 8.0 * dt)
    ufo_vel[0] *= drag
    ufo_vel[1] *= drag
    ufo_vel[2] *= drag


def keyboardListener(key, x, y):
    global camera_mode
    k = key.lower()

    # Restart always works, including game over state
    if k == b"r":
        reset_game()
        return

    # All other controls disabled on game over
    if game_over:
        return

    if k == b"c":
        camera_mode = TOP_VIEW if camera_mode == SIDE_VIEW else SIDE_VIEW
    elif k in (b"w", b"a", b"s", b"d", b"q", b"e"):
        accel = UFO_SPEED * 55.0
        z_accel = UFO_Z_SPEED * 50.0

        if camera_mode == SIDE_VIEW:
            yaw_rad = math.radians(side_cam_yaw)
            forward_x = -math.cos(yaw_rad)
            forward_y = -math.sin(yaw_rad)
            right_x = forward_y
            right_y = -forward_x

            if k == b"w":
                ufo_vel[0] += forward_x * accel
                ufo_vel[1] += forward_y * accel
            elif k == b"s":
                ufo_vel[0] -= forward_x * accel
                ufo_vel[1] -= forward_y * accel
            elif k == b"a":
                ufo_vel[0] -= right_x * accel
                ufo_vel[1] -= right_y * accel
            elif k == b"d":
                ufo_vel[0] += right_x * accel
                ufo_vel[1] += right_y * accel
        else:
            if k == b"w":
                ufo_vel[1] += accel
            elif k == b"s":
                ufo_vel[1] -= accel
            elif k == b"a":
                ufo_vel[0] -= accel
            elif k == b"d":
                ufo_vel[0] += accel

        if k == b"q":
            ufo_vel[2] += z_accel
        elif k == b"e":
            ufo_vel[2] -= z_accel

        # Prevent runaway speed
        vel_mag = math.sqrt(ufo_vel[0] * ufo_vel[0] + ufo_vel[1] * ufo_vel[1])
        max_xy_speed = UFO_SPEED * 2.2
        if vel_mag > max_xy_speed:
            scale = max_xy_speed / vel_mag
            ufo_vel[0] *= scale
            ufo_vel[1] *= scale
        ufo_vel[2] = clamp(ufo_vel[2], -UFO_Z_SPEED * 2.0, UFO_Z_SPEED * 2.0)


def keyboardUpListener(key, x, y):
    k = key.lower()
    if k in keys_down:
        keys_down[k] = False


def specialKeyListener(key, x, y):
    global side_cam_yaw, side_cam_pitch

    # Disable controls in game-over state and in top view
    if game_over or camera_mode != SIDE_VIEW:
        return

    yaw_step = 3.0
    pitch_step = 2.0
    if key == GLUT_KEY_LEFT:
        side_cam_yaw -= yaw_step
    elif key == GLUT_KEY_RIGHT:
        side_cam_yaw += yaw_step
    elif key == GLUT_KEY_UP:
        side_cam_pitch += pitch_step
    elif key == GLUT_KEY_DOWN:
        side_cam_pitch -= pitch_step

    side_cam_pitch = clamp(side_cam_pitch, -12.0, 55.0)


def mouseListener(button, state, x, y):
    # Mouse not used for required features
    return


def setupCamera():
    glMatrixMode(GL_PROJECTION)
    glLoadIdentity()
    gluPerspective(fovY, WINDOW_W / WINDOW_H, 1.0, 2000)
    glMatrixMode(GL_MODELVIEW)
    glLoadIdentity()

    ux, uy, uz = ufo_pos
    if camera_mode == TOP_VIEW:
        # UFO POV from above
        gluLookAt(
            ux,
            uy,
            uz + 300,
            ux,
            uy,
            0,
            0,
            1,
            0,
        )
    else:
        # Side/horizon view
        yaw_rad = math.radians(side_cam_yaw)
        pitch_rad = math.radians(side_cam_pitch)
        cam_x = ux + side_cam_distance * math.cos(yaw_rad) * math.cos(pitch_rad)
        cam_y = uy + side_cam_distance * math.sin(yaw_rad) * math.cos(pitch_rad)
        cam_z = uz + side_cam_distance * math.sin(pitch_rad)
        gluLookAt(
            cam_x,
            cam_y,
            cam_z,
            ux,
            uy,
            uz - 20,
            0,
            0,
            1,
        )


def idle():
    global game_over, last_spawn_time, last_frame_time
    now = time.time()
    dt = now - last_frame_time if last_frame_time > 0 else 0.016
    dt = clamp(dt, 0.0, 0.05)
    last_frame_time = now

    if not game_over:
        update_ufo_smooth(dt)
        update_cows()
        if now - last_spawn_time >= SPAWN_INTERVAL_MS / 1000.0:
            add_cow()
            last_spawn_time = now
            if len(cows) >= MAX_COWS:
                game_over = True
    glutPostRedisplay()


def showScreen():
    glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT)
    glLoadIdentity()
    glViewport(0, 0, WINDOW_W, WINDOW_H)
    setupCamera()

    draw_grid()
    draw_ufo()
    for cow in cows:
        draw_cow(cow)

    # HUD text
    mode_text = "TOP UFO VIEW" if camera_mode == TOP_VIEW else "SIDE VIEW"
    draw_text(10, 770, f"Mode: {mode_text} (Press C to switch)")
    draw_text(10, 740, f"Cows in field: {len(cows)} / {MAX_COWS}")
    draw_text(10, 710, "Controls: C switch view | R restart")
    draw_text(10, 680, "Top view: W forward, A left, S down, D right, Q/E up/down")
    draw_text(10, 650, "Side view: WASD move, Q/E up/down, Arrows rotate camera")
    draw_text(10, 620, f"Seed tag: {rand_var}")

    if game_over:
        draw_text(350, 420, "GAME OVER")
        draw_text(260, 390, "Too many cows in field. Press R to restart.")

    glutSwapBuffers()


def main():
    random.seed(rand_var)
    reset_game()

    glutInit()
    glutInitDisplayMode(GLUT_DOUBLE | GLUT_RGB | GLUT_DEPTH)
    glutInitWindowSize(WINDOW_W, WINDOW_H)
    glutInitWindowPosition(0, 0)
    glutCreateWindow(b"UFO Abduction Simulator")

    glutDisplayFunc(showScreen)
    glutKeyboardFunc(keyboardListener)
    glutSpecialFunc(specialKeyListener)
    glutMouseFunc(mouseListener)
    glutIdleFunc(idle)

    glutMainLoop()


if __name__ == "__main__":
    main()
