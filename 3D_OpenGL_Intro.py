from OpenGL.GL import *
from OpenGL.GLUT import *
from OpenGL.GLU import *
import math  # radians/sin/cos for camera & movement (not part of OpenGL API)
import random

check_commit=True
# -------------------- GLOBAL VARIABLES --------------------
# (ALL SHARED STATE GOES HERE)
# Camera-related variables

camera_pos = (0,500,500)

fovY = 72  # Narrower FOV so the field does not look huge/warped
GRID_LENGTH = 460  # Half-size of map in world units
rand_var = 423

# UFO STATE
ufo_pos = [0.0, 0.0, 220.0]  # x, y, z
ufo_vel = [0.0, 0.0, 0.0]
ufo_speed = 120.0
ufo_z_speed = 90.0
ufo_min_z = 60.0
ufo_max_z = 420.0

# CAMERA STATE
TOP_VIEW = 1
SIDE_VIEW = 2
camera_mode = SIDE_VIEW
side_cam_yaw = -42.0
side_cam_pitch = 15.0
side_cam_distance = 380.0  # Closer camera so the UFO reads larger vs the field

# COW STATE
cows = []  # list of dictionaries containing cow attributes
MAX_COWS = 6
COW_RESPAWN_MS = 900
COW_BOUNDARY = GRID_LENGTH - 50
last_spawn_time = 0
cow_seed = rand_var
cow_target_count = 3

# GAME STATE
score = 0
high_score = 0
MAX_UFO_HEALTH = 100
ufo_health = MAX_UFO_HEALTH
game_over = False
game_over_reason = "None"
last_abducted_msg = "None"
cheat_mode = False
menu_open = False
game_paused = False

# DAY / NIGHT SYSTEM STATE
cycle_timer = 0.0
time_of_day = "Day"
sky_color = [0.4, 0.7, 1.0]  # Start with Day sky blue
scene_brightness = 1.0       # Standard lighting brightness multiplier

# ACHIEVEMENT STATE
achievements = [
    {"id": "first_ult", "title": "Power Overwhelming", "desc": "Activate your ultimate ability.", "unlocked": False},
    {"id": "cheat_off", "title": "Honest Player", "desc": "Turn off cheat mode.", "unlocked": False},
    {"id": "score_100", "title": "Century Club", "desc": "Reach a score of 100.", "unlocked": False},
    {"id": "recovery", "title": "Back from the Brink", "desc": "Recover from <10% health to >50%.", "unlocked": False},
    {"id": "cows_50", "title": "Cow Catcher", "desc": "Abduct 50 cows.", "unlocked": False},
    {"id": "cows_100", "title": "Bovine Menace", "desc": "Abduct 100 cows.", "unlocked": False},
    {"id": "double_disable", "title": "Clumsy Pilot", "desc": "Get beam disabled twice in a row.", "unlocked": False},
    {"id": "cow_invasion", "title": "Cow Overpopulation", "desc": "Lose the game by letting 30 cows spawn.", "unlocked": False},
    {"id": "max_alt", "title": "To Infinity...", "desc": "Reach maximum flight altitude.", "unlocked": False},
    {"id": "max_speed", "title": "Need for Speed", "desc": "Reach maximum UFO speed.", "unlocked": False}
]
total_cows_abducted = 0
consecutive_beam_disables = 0
health_dropped_low = False

# BEAM STATE
beam_on = False
beam_radius = 0
beam_disabled_timer = 0.0
ULTIMATE_DURATION = 20.0
ULTIMATE_START_SCORE = 5
ULTIMATE_SCORE_GROWTH = 2.2
ULTIMATE_MIN_JUMP = 60
ULTIMATE_MAX_AMOUNT = 1.0
ULTIMATE_RECHARGE_RATE = 0.20  # amount/sec, full in ~5 sec
ULTIMATE_DRAIN_RATE = 1.0 / ULTIMATE_DURATION  # amount/sec, empty in 20 sec
ultimate_next_score = ULTIMATE_START_SCORE
ultimate_active = False
ultimate_amount = 0.0
ultimate_timer = 0.0
ultimate_recharging = False

# COW SPEED MODIFIER SYSTEM
cow_speed_modifier = 1.0
cow_speed_timer = 0.0

# HEALTH / ULTIMATE (Kabbo)
# ufo_health = 100
# ultimate_charge = 0

RESTART_BUTTON_X1 = 850
RESTART_BUTTON_Y1 = 750
RESTART_BUTTON_X2 = 985
RESTART_BUTTON_Y2 = 785

PAUSE_BUTTON_X1 = 700
PAUSE_BUTTON_Y1 = 750
PAUSE_BUTTON_X2 = 835
PAUSE_BUTTON_Y2 = 785

MENU_BUTTON_X1 = 550
MENU_BUTTON_Y1 = 750
MENU_BUTTON_X2 = 685
MENU_BUTTON_Y2 = 785




def draw_text(x, y, text, font=GLUT_BITMAP_HELVETICA_18):
    glColor3f(1,1,1)
    glMatrixMode(GL_PROJECTION)
    glPushMatrix()
    glLoadIdentity()
    
    # Set up an orthographic projection that matches window coordinates
    gluOrtho2D(0, 1000, 0, 800)  # left, right, bottom, top

    
    glMatrixMode(GL_MODELVIEW)
    glPushMatrix()
    glLoadIdentity()
    
    # Draw text at (x, y) in screen coordinates
    glRasterPos2f(x, y)
    for ch in text:
        glutBitmapCharacter(font, ord(ch))
    
    # Restore original projection and modelview matrices
    glPopMatrix()
    glMatrixMode(GL_PROJECTION)
    glPopMatrix()
    glMatrixMode(GL_MODELVIEW)


def draw_shapes():

    glPushMatrix()  # Save the current matrix state
    glColor3f(1, 0, 0)
    glTranslatef(0, 0, 0)  
    glutSolidCube(60) # Take cube size as the parameter
    glTranslatef(0, 0, 100) 
    glColor3f(0, 1, 0)
    glutSolidCube(60) 

    glColor3f(1, 1, 0)
    glScalef(2, 2, 2)
    gluCylinder(gluNewQuadric(), 40, 5, 150, 10, 10)  # parameters are: quadric, base radius, top radius, height, slices, stacks
    glTranslatef(100, 0, 100) 
    glRotatef(90, 0, 1, 0)  # parameters are: angle, x, y, z
    gluCylinder(gluNewQuadric(), 40, 5, 150, 10, 10)

    glColor3f(0, 1, 1)
    glTranslatef(300, 0, 100) 
    gluSphere(gluNewQuadric(), 80, 10, 10)  # parameters are: quadric, radius, slices, stacks

    glPopMatrix()  # Restore the previous matrix state


def keyboardListener(key, x, y):
    """
    Handles keyboard inputs for player movement, gun rotation, camera updates, and cheat mode toggles.
    """
    #global camera_mode, ultimate_at, cheat_mode, ultimate_active, beam_on, ultimate_timer
    global camera_mode, cheat_mode, ultimate_active, beam_on, menu_open, game_paused
    k = key.lower()

    # Restart always works
    if k == b'r':
        reset_game(), ultimate_active, beam_on, ultimate_timer
        return

    # ESC toggles pause/play
    if k == b'\x1b':
        toggle_pause()
        return

    # While paused, ignore everything else
    if game_paused:
        return

    if k == b'c':
        camera_mode = TOP_VIEW if camera_mode == SIDE_VIEW else SIDE_VIEW
        return
    
    if k == b'x':
        if ultimate_active:
            ultimate_active = False
            beam_on = False
        elif ultimate_amount > 0.0:
            ultimate_active = True
            beam_on = True
            unlock_achievement("first_ult") # <-- Achievement trigger
        return

    if k == b'l':
        was_cheat = cheat_mode
        cheat_mode = not cheat_mode
        if was_cheat and not cheat_mode:
            unlock_achievement("cheat_off") # <-- Achievement trigger
        return

    if game_over:
        return

    accel = ufo_speed * 55.0
    z_accel = ufo_z_speed * 50.0

    if camera_mode == SIDE_VIEW:
        yaw_rad = math.radians(side_cam_yaw)
        forward_x = -math.cos(yaw_rad)
        forward_y = -math.sin(yaw_rad)
        right_x = forward_y
        right_y = -forward_x

        if k == b'w':
            ufo_vel[0] += forward_x * accel
            ufo_vel[1] += forward_y * accel
        elif k == b's':
            ufo_vel[0] -= forward_x * accel
            ufo_vel[1] -= forward_y * accel
        elif k == b'a':
            ufo_vel[0] -= right_x * accel
            ufo_vel[1] -= right_y * accel
        elif k == b'd':
            ufo_vel[0] += right_x * accel
            ufo_vel[1] += right_y * accel
    else:
        if k == b'w':
            ufo_vel[1] += accel
        elif k == b's':
            ufo_vel[1] -= accel
        elif k == b'a':
            ufo_vel[0] -= accel
        elif k == b'd':
            ufo_vel[0] += accel

    if k == b'q':
        ufo_vel[2] += z_accel
    elif k == b'e':
        ufo_vel[2] -= z_accel



    speed_xy = (ufo_vel[0] * ufo_vel[0] + ufo_vel[1] * ufo_vel[1]) ** 0.5
    max_xy = ufo_speed * 2.2
    if speed_xy > max_xy:
        scale = max_xy / speed_xy
        ufo_vel[0] *= scale
        ufo_vel[1] *= scale
    ufo_vel[2] = max(-ufo_z_speed * 2.0, min(ufo_vel[2], ufo_z_speed * 2.0))


def specialKeyListener(key, x, y):
    """
    Handles special key inputs (arrow keys) for adjusting the camera angle and height.
    """
    global side_cam_yaw, side_cam_pitch

    if game_paused:
        return

    if camera_mode != SIDE_VIEW:
        return

    if key == GLUT_KEY_LEFT:
        side_cam_yaw -= 3.0
    elif key == GLUT_KEY_RIGHT:
        side_cam_yaw += 3.0
    elif key == GLUT_KEY_UP:
        side_cam_pitch += 2.0
    elif key == GLUT_KEY_DOWN:
        side_cam_pitch -= 2.0

    side_cam_pitch = max(-12.0, min(side_cam_pitch, 55.0))


def mouseListener(button, state, x, y):
    """
    Handles mouse inputs for firing bullets (left click) and toggling camera mode (right click).
    """
    global beam_on, menu_open, game_paused

    if state != GLUT_DOWN:
        return

    screen_x = x * (1000.0 / 800.0)
    screen_y = 800.0 - (y * (800.0 / 640.0))

    if button == GLUT_LEFT_BUTTON:
        if PAUSE_BUTTON_X1 <= screen_x <= PAUSE_BUTTON_X2 and PAUSE_BUTTON_Y1 <= screen_y <= PAUSE_BUTTON_Y2:
            toggle_pause()
            return

        if RESTART_BUTTON_X1 <= screen_x <= RESTART_BUTTON_X2 and RESTART_BUTTON_Y1 <= screen_y <= RESTART_BUTTON_Y2:
            reset_game()
            return

    if button == GLUT_RIGHT_BUTTON:
        if game_paused or menu_open:
            return
        if (not game_over) and beam_disabled_timer <= 0:
            beam_on = not beam_on


def setupCamera():
    """
    Configures the camera's projection and view settings.
    Uses a perspective projection and positions the camera to look at the target.
    """
    glMatrixMode(GL_PROJECTION)  # Switch to projection matrix mode
    glLoadIdentity()  # Reset the projection matrix
    # Set up a perspective projection (field of view, aspect ratio, near clip, far clip)
    gluPerspective(fovY, 1.25, 0.1, 1500) # Think why aspect ration is 1.25?
    glMatrixMode(GL_MODELVIEW)  # Switch to model-view matrix mode
    glLoadIdentity()  # Reset the model-view matrix

    ux, uy, uz = ufo_pos
    if camera_mode == TOP_VIEW:
        gluLookAt(
            ux, uy, uz + 220,
            ux, uy, 0,
            0, 1, 0
        )
    else:
        yaw_rad = math.radians(side_cam_yaw)
        pitch_rad = math.radians(side_cam_pitch)
        cam_x = ux + side_cam_distance * math.cos(yaw_rad) * math.cos(pitch_rad)
        cam_y = uy + side_cam_distance * math.sin(yaw_rad) * math.cos(pitch_rad)
        cam_z = uz + side_cam_distance * math.sin(pitch_rad)
        gluLookAt(
            cam_x, cam_y, cam_z,
            ux, uy, uz - 20,
            0, 0, 1
        )


# =========================================================
#                KAZI TAHIYAT JAHAN NAMIRA
# =========================================================


# ---------------- UFO MOVEMENT SYSTEM --------------------
# Functions:
# - keyboardListener(): WASD movement
# - Q/E: altitude control
# - boundary check (UFO cannot leave map)

def move_ufo(dt):
    global beam_on, beam_disabled_timer, cheat_mode

    if game_over:
        ufo_vel[0], ufo_vel[1], ufo_vel[2] = 0.0, 0.0, 0.0
        return

    if cheat_mode:
        if beam_disabled_timer > 0:
            ufo_vel[0], ufo_vel[1] = 0.0, 0.0
        else:
            target_cow = None
            min_dist = float('inf')
            
            for cow in cows:
                if cow["type"] != "obstacle":
                    dx = cow["pos"][0] - ufo_pos[0]
                    dy = cow["pos"][1] - ufo_pos[1]
                    dist_sq = dx*dx + dy*dy
                    if dist_sq < min_dist:
                        min_dist = dist_sq
                        target_cow = cow
                        
            if target_cow:
                beam_on = True
                dx = target_cow["pos"][0] - ufo_pos[0]
                dy = target_cow["pos"][1] - ufo_pos[1]
                dist = (dx*dx + dy*dy) ** 0.5
                if dist > 0.001:
                    follow_speed = ufo_speed * 1.8
                    ufo_vel[0] = (dx / dist) * follow_speed
                    ufo_vel[1] = (dy / dist) * follow_speed

    # Smooth movement update from current velocity
    ufo_pos[0] += ufo_vel[0] * dt
    ufo_pos[1] += ufo_vel[1] * dt
    ufo_pos[2] += ufo_vel[2] * dt

    # Boundary check: UFO cannot leave map
    ufo_pos[0] = max(-GRID_LENGTH + 20, min(ufo_pos[0], GRID_LENGTH - 20))
    ufo_pos[1] = max(-GRID_LENGTH + 20, min(ufo_pos[1], GRID_LENGTH - 20))
    ufo_pos[2] = max(ufo_min_z, min(ufo_pos[2], ufo_max_z))

    # Drag for smoother stop
    drag = max(0.0, 1.0 - 10.0 * dt)
    ufo_vel[0] *= drag
    ufo_vel[1] *= drag
    ufo_vel[2] *= drag

# ---------------- CAMERA SWITCH SYSTEM --------------------
# Controls:
# - C key toggles camera mode
# - Mode 1: top-down (UFO view + beam visible)
# - Mode 2: side/horizon view

def update_camera():
    # Camera mode is toggled in keyboardListener via 'C'
    # Arrow rotation is handled in specialKeyListener for side view.
    return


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

    # Boundary accent (template uses GL_QUADS / GL_POINTS only; not GL_LINE_LOOP)
    edge_w = 4.0
    z_edge = 0.4
    glColor3f(0.9, 0.9, 0.9)
    L = GRID_LENGTH
    # Bottom
    glBegin(GL_QUADS)
    glVertex3f(-L, -L, z_edge)
    glVertex3f(L, -L, z_edge)
    glVertex3f(L, -L + edge_w, z_edge)
    glVertex3f(-L, -L + edge_w, z_edge)
    glEnd()
    # Top
    glBegin(GL_QUADS)
    glVertex3f(-L, L - edge_w, z_edge)
    glVertex3f(L, L - edge_w, z_edge)
    glVertex3f(L, L, z_edge)
    glVertex3f(-L, L, z_edge)
    glEnd()
    # Left
    glBegin(GL_QUADS)
    glVertex3f(-L, -L + edge_w, z_edge)
    glVertex3f(-L + edge_w, -L + edge_w, z_edge)
    glVertex3f(-L + edge_w, L - edge_w, z_edge)
    glVertex3f(-L, L - edge_w, z_edge)
    glEnd()
    # Right
    glBegin(GL_QUADS)
    glVertex3f(L - edge_w, -L + edge_w, z_edge)
    glVertex3f(L, -L + edge_w, z_edge)
    glVertex3f(L, L - edge_w, z_edge)
    glVertex3f(L - edge_w, L - edge_w, z_edge)
    glEnd()


def draw_ufo():
    x, y, z = ufo_pos
    glPushMatrix()
    glTranslatef(x, y, z)

    glColor3f(0.7, 0.7, 0.8)
    glScalef(1.4, 1.4, 0.42)
    gluSphere(gluNewQuadric(), 28, 16, 16)
    glPopMatrix()

    glPushMatrix()
    glTranslatef(x, y, z + 17)
    glColor3f(0.35, 0.75, 1.0)
    gluSphere(gluNewQuadric(), 16, 14, 14)
    glPopMatrix()


# ---------------- COW MOVEMENT SYSTEM ---------------------
# - Random movement
# - Avoid beam area (repulsion logic)
# - Stay inside map boundaries

# PUT CODE HERE:
COW_GAME_OVER_COUNT = 30

def next_seed():
    global cow_seed
    cow_seed = (1103515245 * cow_seed + 12345) % (2**31)
    return cow_seed


def rand_range(low, high):
    s = next_seed()
    return low + (s % (high - low + 1))


def _spawn_cow_in_section():
    # Build cow data here so respawn logic does not depend on external helpers.
    t = rand_range(0, 99)
    if t < 10:
        c_type = "health"
        color = (0.2, 0.9, 0.2)
        speed = float(rand_range(24, 34))
        health_val = 10
    elif t < 20:
        c_type = "slow_time"
        color = (0.2, 0.5, 0.9)
        speed = float(rand_range(24, 34))
        health_val = 1
    elif t < 30:
        c_type = "obstacle"
        color = (1.0, 0.0, 0.0)
        speed = float(rand_range(22, 30))
        health_val = -5
    elif t < 45:
        c_type = "fast"
        color = (0.8, 0.4, 0.1)
        speed = float(rand_range(48, 68))
        health_val = 1
    else:
        c_type = "normal"
        color = (1.0, 1.0, 1.0) if rand_range(0, 99) > 30 else (0.55, 0.27, 0.07)
        speed = float(rand_range(24, 36))
        health_val = 1

    dx = rand_range(-1, 1)
    dy = rand_range(-1, 1)
    if dx == 0 and dy == 0:
        dx = 1

    cows.append({
        "pos": [float(rand_range(-GRID_LENGTH + 120, GRID_LENGTH - 120)),
                float(rand_range(-GRID_LENGTH + 120, GRID_LENGTH - 120)),
                0.0],
        "color": color,
        "speed": speed,
        "type": c_type,
        "health_value": health_val,
        "angle": float(rand_range(0, 359)),
        "dir": 1.0,
        "dx": dx,
        "dy": dy,
        "target_x": float(rand_range(-GRID_LENGTH + 120, GRID_LENGTH - 120)),
        "target_y": float(rand_range(-GRID_LENGTH + 120, GRID_LENGTH - 120)),
        "escape_lock": 0.0
    })


def update_cows():
    global cow_speed_timer, cow_speed_modifier
    dt = 0.016
    
    if cow_speed_timer > 0:
        cow_speed_timer -= dt
        if cow_speed_timer <= 0:
            cow_speed_modifier = 1.0

    # More cows on field => globally faster movement.
    crowd_speed_boost = 1.0 + (len(cows) / float(COW_GAME_OVER_COUNT))

    for cow in cows:
        # Initialize missing state for older cows
        if "target_x" not in cow or "target_y" not in cow:
            cow["target_x"] = float(rand_range(-GRID_LENGTH + 120, GRID_LENGTH - 120))
            cow["target_y"] = float(rand_range(-GRID_LENGTH + 120, GRID_LENGTH - 120))
        if "escape_lock" not in cow:
            cow["escape_lock"] = 0.0
        if cow["escape_lock"] > 0.0:
            cow["escape_lock"] -= dt

        vx = cow["target_x"] - cow["pos"][0]
        vy = cow["target_y"] - cow["pos"][1]
        dist = (vx * vx + vy * vy) ** 0.5

        # Pick a fresh roaming point when target is reached or occasionally for variety.
        if cow["escape_lock"] <= 0.0 and (dist < 15.0 or rand_range(0, 1000) < 8):
            cow["target_x"] = float(rand_range(-GRID_LENGTH + 120, GRID_LENGTH - 120))
            cow["target_y"] = float(rand_range(-GRID_LENGTH + 120, GRID_LENGTH - 120))
            vx = cow["target_x"] - cow["pos"][0]
            vy = cow["target_y"] - cow["pos"][1]
            dist = (vx * vx + vy * vy) ** 0.5

        # If beam is active and cow is near it, run away in a randomized outward direction.
        if beam_on and cow["escape_lock"] <= 0.0:
            bx = cow["pos"][0] - ufo_pos[0]
            by = cow["pos"][1] - ufo_pos[1]
            beam_escape_radius = beam_radius + 90.0
            if (bx * bx + by * by) <= (beam_escape_radius * beam_escape_radius):
                if bx >= 0:
                    away_x = 1
                else:
                    away_x = -1
                if by >= 0:
                    away_y = 1
                else:
                    away_y = -1
                jitter_x = rand_range(-120, 120)
                jitter_y = rand_range(-120, 120)
                cow["target_x"] = cow["pos"][0] + away_x * float(rand_range(120, 240)) + float(jitter_x)
                cow["target_y"] = cow["pos"][1] + away_y * float(rand_range(120, 240)) + float(jitter_y)

                if cow["target_x"] > COW_BOUNDARY:
                    cow["target_x"] = COW_BOUNDARY
                elif cow["target_x"] < -COW_BOUNDARY:
                    cow["target_x"] = -COW_BOUNDARY
                if cow["target_y"] > COW_BOUNDARY:
                    cow["target_y"] = COW_BOUNDARY
                elif cow["target_y"] < -COW_BOUNDARY:
                    cow["target_y"] = -COW_BOUNDARY

                # Hold this escape target briefly to prevent shake/jitter near beam.
                cow["escape_lock"] = 0.35
                vx = cow["target_x"] - cow["pos"][0]
                vy = cow["target_y"] - cow["pos"][1]
                dist = (vx * vx + vy * vy) ** 0.5

        step = cow["speed"] * cow_speed_modifier * crowd_speed_boost * dt
        if dist > 0.001:
            cow["pos"][0] += (vx / dist) * step
            cow["pos"][1] += (vy / dist) * step

        # Approximate facing angle without trig
        if vx > 0 and abs(vy) <= abs(vx) * 0.5:
            cow["angle"] = 0.0
        elif vx < 0 and abs(vy) <= abs(vx) * 0.5:
            cow["angle"] = 180.0
        elif vy > 0 and abs(vx) <= abs(vy) * 0.5:
            cow["angle"] = 90.0
        elif vy < 0 and abs(vx) <= abs(vy) * 0.5:
            cow["angle"] = 270.0
        elif vx > 0 and vy > 0:
            cow["angle"] = 45.0
        elif vx < 0 and vy > 0:
            cow["angle"] = 135.0
        elif vx < 0 and vy < 0:
            cow["angle"] = 225.0
        elif vx > 0 and vy < 0:
            cow["angle"] = 315.0

        # keep cows inside boundary and send them back inward
        if cow["pos"][0] > COW_BOUNDARY:
            cow["pos"][0] = COW_BOUNDARY
            cow["target_x"] = float(rand_range(-GRID_LENGTH + 120, 0))
        elif cow["pos"][0] < -COW_BOUNDARY:
            cow["pos"][0] = -COW_BOUNDARY
            cow["target_x"] = float(rand_range(0, GRID_LENGTH - 120))
        if cow["pos"][1] > COW_BOUNDARY:
            cow["pos"][1] = COW_BOUNDARY
            cow["target_y"] = float(rand_range(-GRID_LENGTH + 120, 0))
        elif cow["pos"][1] < -COW_BOUNDARY:
            cow["pos"][1] = -COW_BOUNDARY
            cow["target_y"] = float(rand_range(0, GRID_LENGTH - 120))


# ---------------- COW RESPAWN SYSTEM ----------------------
# - Spawn cows continuously
# - If cows >= 30 → game over
# - Increase speed over time

# PUT CODE HERE:
def respawn_cows():
    global last_spawn_time, cow_target_count, game_over, beam_on, game_over_reason

    if game_over:
        return

    # If cows overrun the field, stop gameplay and show game-over state.
    if len(cows) >= COW_GAME_OVER_COUNT:
        game_over = True
        beam_on = False
        game_over_reason = f"Too many cows on map ({COW_GAME_OVER_COUNT})"
        return

    now = glutGet(GLUT_ELAPSED_TIME)
    # Slow down field fill so 30-cow game-over is reached later.
    dynamic_interval = COW_RESPAWN_MS + len(cows) * 35
    if dynamic_interval < 900:
        dynamic_interval = 900

    spawned_this_tick = 0
    # Keep adding cows continuously over time.
    while (now - last_spawn_time) >= dynamic_interval and len(cows) < COW_GAME_OVER_COUNT:
        _spawn_cow_in_section()
        last_spawn_time += dynamic_interval
        spawned_this_tick += 1

    # If a beam abducted many cows quickly, refill toward current progression target.
    if len(cows) < cow_target_count:
        refill_batch = cow_target_count - len(cows)
        if refill_batch > 2:
            refill_batch = 2
        for _ in range(refill_batch):
            _spawn_cow_in_section()

    # Progress target count gradually up to game-over threshold.
    if spawned_this_tick > 0 and cow_target_count < COW_GAME_OVER_COUNT:
        cow_target_count += 1
        if cow_target_count > COW_GAME_OVER_COUNT:
            cow_target_count = COW_GAME_OVER_COUNT


def initialize_cows_in_section():
    global cows, last_spawn_time, cow_target_count
    cows = []
    cow_target_count = 3
    last_spawn_time = glutGet(GLUT_ELAPSED_TIME)
    for _ in range(3):
        _spawn_cow_in_section()


# =========================================================
#                    SARJIL HASAN
# =========================================================

def draw_cow(x, y, z, color=(1.0, 1.0, 1.0), angle=0.0, is_obstacle=False):
    """Draws a smoother cow standing on the ground"""
    glPushMatrix()
    glTranslatef(x, y, z)
    glRotatef(angle, 0, 0, 1) # Face the direction of movement
    
    if is_obstacle:
        glScalef(1.4, 1.4, 1.4)  # Make the obstacle cow significantly larger
    
    # Cow Body (using a stretched sphere for a smoother shape)
    glColor3f(color[0], color[1], color[2])
    glPushMatrix()
    glTranslatef(0, 0, 12) # Elevate body above ground
    
    if is_obstacle:
        # Obstacle cow has a jagged/sharp body using cube and bigger size to be distinct
        glScalef(2.0, 1.5, 1.5)
        glutSolidCube(8)
    else:
        glScalef(1.8, 1.0, 1.0)
        gluSphere(gluNewQuadric(), 7, 16, 16)
    glPopMatrix()
    
    # Cow Head (Main head and snout)
    glPushMatrix()
    glTranslatef(10, 0, 17) # Head position
    glColor3f(color[0], color[1], color[2])
    
    if is_obstacle:
        glutSolidCube(6) # Main head
        
        # Add sharp, menacing black horns
        glColor3f(0.1, 0.1, 0.1)
        glPushMatrix()
        glTranslatef(-1, 3, 3) # Left horn
        glRotatef(-45, 1, 0, 0)
        gluCylinder(gluNewQuadric(), 1.0, 0.0, 6.0, 10, 10)
        glPopMatrix()
        
        glPushMatrix()
        glTranslatef(-1, -3, 3) # Right horn
        glRotatef(45, 1, 0, 0)
        gluCylinder(gluNewQuadric(), 1.0, 0.0, 6.0, 10, 10)
        glPopMatrix()
        
        # Snout
        glTranslatef(3.5, 0, -1)
        glColor3f(max(0, color[0]-0.2), max(0, color[1]-0.2), max(0, color[2]-0.2))
        glutSolidCube(4.5)
    else:
        gluSphere(gluNewQuadric(), 4.5, 16, 16) # Main head
        # Snout
        glTranslatef(3.5, 0, -1)
        glColor3f(max(0, color[0]-0.2), max(0, color[1]-0.2), max(0, color[2]-0.2)) # Slightly darker snout
        gluSphere(gluNewQuadric(), 3.5, 16, 16)
    glPopMatrix()

    # Cow Tail
    glColor3f(0.2, 0.2, 0.2)
    glPushMatrix()
    glTranslatef(-11, 0, 12)
    glRotatef(-130, 0, 1, 0) # Rotate to point backwards and downwards
    if is_obstacle:
        glutSolidCube(1.5)
    else:
        gluCylinder(gluNewQuadric(), 1.0, 0.2, 8, 10, 10)
    glPopMatrix()
    
    # Cow Legs (using cylinders for a smoother look)
    glColor3f(0.2, 0.2, 0.2) # Dark legs
    for lx in [-6, 6]:
        for ly in [-3.5, 3.5]:
            glPushMatrix()
            glTranslatef(lx, ly, 10)
            glRotatef(180, 1, 0, 0) # Point downwards towards the ground (Z=0)
            if is_obstacle:
               glutSolidCube(4)
            else:
               gluCylinder(gluNewQuadric(), 1.5, 0.8, 10, 10, 10)
            glPopMatrix()
            
    glPopMatrix()

# ---------------- TRACTOR BEAM SYSTEM ---------------------
# Controls:
# - Right click toggles beam
# - Beam size depends on UFO height
# - Abduction if cow inside beam

def update_beam(dt):
    global beam_on, beam_radius, score, beam_disabled_timer
    global ufo_health, game_over, last_abducted_msg
    global cow_speed_timer, cow_speed_modifier
    global ultimate_next_score, ultimate_timer, game_over_reason, ultimate_recharging, ultimate_amount
    global total_cows_abducted, consecutive_beam_disables, health_dropped_low


    # Start recharge when threshold is reached; advance next threshold once.
    if (not ultimate_active) and (score >= ultimate_next_score) and (not ultimate_recharging):
        if ultimate_amount < ULTIMATE_MAX_AMOUNT:
            ultimate_recharging = True

        grown_target = int(score * ULTIMATE_SCORE_GROWTH)
        jump_target = score + ULTIMATE_MIN_JUMP
        ultimate_next_score = max(grown_target, jump_target)
    
    # While paused, freeze beam logic but keep current visual state
    if game_paused:
        return

    if game_over:
        beam_on = False
        beam_radius = 0
        return
    
    if game_over:
        beam_on = False
        beam_radius = 0
        return

    if beam_disabled_timer > 0:
        beam_disabled_timer -= dt
        beam_on = False
        
    if not beam_on:
        beam_radius = 0
        return
        

    base_radius = max(10, ufo_pos[2] * 0.4)
    
    if ultimate_active:
        # Calculate max possible radius before hitting grid edge
        margin = 5.0
        max_rx = GRID_LENGTH - abs(ufo_pos[0]) - margin
        max_ry = GRID_LENGTH - abs(ufo_pos[1]) - margin
        max_allowed = min(max_rx, max_ry)
        
        # Massive beam (e.g. 200), but strictly bounded by grid edge
        beam_radius = min(200.0, max_allowed)
        # Ensure it always stays at least a bit larger than base_radius
        beam_radius = max(beam_radius, base_radius * 1.5)
    else:
        beam_radius = base_radius
    
    # Check abduction
    cows_to_remove = []
    
    for cow in cows:
        dx = cow["pos"][0] - ufo_pos[0]
        dy = cow["pos"][1] - ufo_pos[1]
        dist_sq = dx*dx + dy*dy
        
        # Abduct if under beam area
        if dist_sq <= beam_radius * beam_radius:
            cows_to_remove.append(cow)
            
            if cow["type"] == "obstacle":
                if ultimate_active:
                    score += 1
                    total_cows_abducted += 1
                    consecutive_beam_disables = 0
                    last_abducted_msg = "Obstacle Cow (Beam not disabled)"
                else:
                    beam_disabled_timer = 10.0
                    beam_on = False
                    consecutive_beam_disables += 1
                    if consecutive_beam_disables >= 2:
                        unlock_achievement("double_disable") # <-- Achievement trigger
                    last_abducted_msg = "Obstacle Cow (-5 Health/Disabled Beam)"
            elif cow["type"] == "health":
                score += 1
                total_cows_abducted += 1
                consecutive_beam_disables = 0
                last_abducted_msg = "+10 Health Cow"
            elif cow["type"] == "slow_time":
                score += 1
                total_cows_abducted += 1
                consecutive_beam_disables = 0
                cow_speed_modifier = 0.3
                cow_speed_timer = 6.0
                last_abducted_msg = "Slow Timer Cow (Cows Slowed 6s)"
            elif cow["type"] == "fast":
                score += 1
                total_cows_abducted += 1
                consecutive_beam_disables = 0
                cow_speed_modifier = 2.0
                cow_speed_timer = 6.0
                last_abducted_msg = "Fast Cow (Cows Hasted 6s)"
            else:
                score += 1
                total_cows_abducted += 1
                consecutive_beam_disables = 0
                last_abducted_msg = "Normal Cow"
            
            # Health rule: abducted cow affects UFO health
            ufo_health += cow["health_value"]
            if ufo_health > MAX_UFO_HEALTH:
                ufo_health = MAX_UFO_HEALTH

            if ufo_health <= 0:
                ufo_health = 0
                game_over = True
                beam_on = False
                beam_radius = 0
                game_over_reason = "UFO health reached 0"
                break

            
    for cow in cows_to_remove:
        cows.remove(cow)
        
    global high_score
    if score > high_score:
        high_score = score
        
def draw_beam():
    if not beam_on:
        return

    glPushMatrix()
    glTranslatef(ufo_pos[0], ufo_pos[1], 0.0)

    glColor3f(0.0, 1.0, 0.5)

    ufo_z = ufo_pos[2] - 10.0
    if ufo_z <= 0:
        glPopMatrix()
        return

    if ultimate_active:
        # Image 2 structure: massive cylinder at the bottom, tapering cone at the top
        bottom_height = max(10.0, ufo_z * 0.6)  # 60% of the height is the massive cylinder
        top_height = max(5.0, ufo_z - bottom_height)
        
        bottom_cylinder_cap_radius = max(5.0, beam_radius * 0.15) # Very narrow at the UFO

        # 1. Massive cylinder covering the area (ground level)
        gluCylinder(gluNewQuadric(), beam_radius, beam_radius, bottom_height, 20, 10)
        
        # 2. Cone connecting the massive cylinder up to the UFO
        glTranslatef(0.0, 0.0, bottom_height)
        gluCylinder(gluNewQuadric(), beam_radius, bottom_cylinder_cap_radius, top_height, 20, 10)

    else:
        gluCylinder(gluNewQuadric(), beam_radius, 5.0, ufo_z, 20, 10)

    glPopMatrix()


# ---------------- COW VARIANTS SYSTEM ---------------------
# - Different colors/types
# - Speed differences
# - Special abilities (slow cows, +health cows)

def create_cow_variant():
    """Builds a dictionary for a newly spawned cow with random traits"""
    x = random.uniform(-GRID_LENGTH + 20, GRID_LENGTH - 20)
    y = random.uniform(-GRID_LENGTH + 20, GRID_LENGTH - 20)
    z = 0.0 # Standard ground level
    
    base_speed = 30.0
    angle = random.uniform(0, 360)
    
    # Count current special cows to maintain ratio
    num_health = sum(1 for c in cows if c["type"] == "health")
    num_slow = sum(1 for c in cows if c["type"] == "slow_time")
    num_obstacle = sum(1 for c in cows if c["type"] == "obstacle")
    
    # Allow max 20% of current cows (minimum 1) for each special type
    total_cows = max(len(cows), 1)
    max_special = max(1, int(total_cows * 0.20))

    roll = random.random()
    
    if roll < 0.10 and num_health < max_special:
        # 10% Health cow (Neon Green) -> grants +10 health
        c_type = "health"
        color = (0.2, 0.9, 0.2)
        speed = base_speed * random.uniform(0.9, 1.1)
        health_val = 25
    elif roll < 0.20 and num_slow < max_special:
        # 10% Slow-time cow (Soft Blue) -> slows other cows temporarily
        c_type = "slow_time"
        color = (0.2, 0.5, 0.9)
        speed = base_speed * random.uniform(0.9, 1.1)
        health_val = 1
    elif roll < 0.30 and num_obstacle < max_special:
        # 10% Obstacle cow (Bright Red, uniquely blocky) -> disables beam for 5s
        c_type = "obstacle"
        color = (1.0, 0.0, 0.0) # Pure vibrant red, very unique
        speed = base_speed * random.uniform(0.8, 1.0)
        health_val = -5  # Negative health impact
    elif roll < 0.45:
        # 15% Fast cow (Orange hue)
        c_type = "fast"
        color = (0.8, 0.4, 0.1)
        speed = base_speed * random.uniform(1.8, 2.5)
        health_val = 1
    else:
        # 55% Normal cow (White or Brown)
        c_type = "normal"
        color = (1.0, 1.0, 1.0) if random.random() > 0.3 else (0.55, 0.27, 0.07)
        speed = base_speed * random.uniform(0.8, 1.2)
        health_val = 1

    return {
        "pos": [x, y, z],
        "color": color,
        "speed": speed,
        "type": c_type,
        "health_value": health_val,
        "angle": angle,
        "dir": 1.0
    }

def init_initial_cows():
    """Initializes cow movement/respawn system state."""
    initialize_cows_in_section()

# ---------------- DAY / NIGHT SYSTEM ----------------------
# - Auto toggle based on time or score

def update_day_night(dt):
    global cycle_timer, time_of_day, sky_color, scene_brightness
    
    cycle_timer += dt
    cycle_pos = cycle_timer % 90.0
    
    if cycle_pos < 30.0:
        time_of_day = "Day"
        sky_color = [0.4, 0.7, 1.0]  # Light Blue
        scene_brightness = 1.0
    elif cycle_pos < 60.0:
        time_of_day = "Dusk"
        ratio = (cycle_pos - 30.0) / 30.0
        sky_color = [0.4 + (0.4 * ratio), 0.7 - (0.4 * ratio), 1.0 - (0.7 * ratio)] 
        scene_brightness = 1.0 - (0.4 * ratio)
    else:
        time_of_day = "Night"
        ratio = (cycle_pos - 60.0) / 30.0
        sky_color = [0.8 - (0.8 * ratio), 0.3 - (0.3 * ratio), 0.3 - (0.2 * ratio)]
        scene_brightness = 0.6 - (0.4 * ratio)

def draw_sky():
    # Render a screen-filling 2D quad as a colored background
    glMatrixMode(GL_PROJECTION)
    glPushMatrix()
    glLoadIdentity()
    gluOrtho2D(0, 800, 0, 640)

    glMatrixMode(GL_MODELVIEW)
    glPushMatrix()
    glLoadIdentity()
    
    glColor3f(sky_color[0], sky_color[1], sky_color[2])
    glBegin(GL_QUADS)
    glVertex2f(0, 0)
    glVertex2f(800, 0)
    glVertex2f(800, 640)
    glVertex2f(0, 640)
    glEnd()
    
    glPopMatrix()
    glMatrixMode(GL_PROJECTION)
    glPopMatrix()
    glMatrixMode(GL_MODELVIEW)
    

    glClear(GL_DEPTH_BUFFER_BIT)


# ---------------- SCORE SYSTEM ----------------------------
# - +1 per cow abducted
# - High score tracking
# - Display on screen

# PUT CODE HERE:
# def update_score():
#     pass


# =========================================================
#                KAWSER LATIF KABBO (YOU)
# =========================================================

# ---------------- HEALTH SYSTEM ---------------------------
# - Health increases when cows abducted
# - Decreases over time / beam usage
# - Health bar UI

# PUT CODE HERE:
# def update_health():
#     pass


# ---------------- ULTIMATE ABILITY ------------------------
# - Unlock at threshold score
# - Massive beam (global abduction)
# - Triggered by X key

"""def ultimate():
    global ultimate_active, ultimate_timer, beam_on, ultimate_at
    ultimate_active = True
    beam_on = True
    ultimate_timer = 20.0
    ultimate_at += 5"""

# ---------------- ACHIEVEMENTS SYSTEM ----------------------
# - Track conditions (10 cows, survival, etc.)
# - Achievement menu UI

# ---------------- ACHIEVEMENTS SYSTEM ----------------------
def unlock_achievement(ach_id):
    for ach in achievements:
        if ach["id"] == ach_id and not ach["unlocked"]:
            ach["unlocked"] = True
            print(f"Achievement Unlocked: {ach['title']}!")

def check_achievements():
    global health_dropped_low
    if score >= 100:
        unlock_achievement("score_100")
    if total_cows_abducted >= 50:
        unlock_achievement("cows_50")
    if total_cows_abducted >= 100:
        unlock_achievement("cows_100")
    
    # Altitude Check
    if ufo_pos[2] >= ufo_max_z - 1.0:
        unlock_achievement("max_alt")
        
    # Speed Check
    speed_xy = (ufo_vel[0]**2 + ufo_vel[1]**2)**0.5
    if speed_xy >= ufo_speed * 2.1:
        unlock_achievement("max_speed")
        
    # Health Recovery Check
    health_ratio = ufo_health / MAX_UFO_HEALTH
    if health_ratio < 0.10:
        health_dropped_low = True
    elif health_ratio > 0.50 and health_dropped_low:
        unlock_achievement("recovery")
        
    # Game Over Cow Check
    if game_over and "Too many cows" in game_over_reason:
        unlock_achievement("cow_invasion")

# ---------------- GAME CONTROL BUTTONS ---------------------
# - R = restart game
# - ESC = pause/play
# - UI buttons (optional mouse)

def reset_game():
    global score, beam_on, beam_radius, beam_disabled_timer
    global camera_mode, side_cam_yaw, side_cam_pitch
    global ufo_health, game_over, last_abducted_msg, game_paused
    global cow_speed_modifier, cow_speed_timer
    global ultimate_active, ultimate_timer, cheat_mode, game_over_reason, ultimate_next_score
    global ultimate_recharging, ultimate_amount
    global total_cows_abducted, consecutive_beam_disables, health_dropped_low
    global cycle_timer, sky_color, time_of_day, scene_brightness

    cycle_timer = 0.0
    time_of_day = "Day"
    sky_color = [0.4, 0.7, 1.0]
    scene_brightness = 1.0

    total_cows_abducted = 0
    consecutive_beam_disables = 0
    health_dropped_low = False

    ufo_pos[0], ufo_pos[1], ufo_pos[2] = 0.0, 0.0, 220.0
    ufo_vel[0], ufo_vel[1], ufo_vel[2] = 0.0, 0.0, 0.0
    score = 0
    beam_on = False
    beam_radius = 0
    beam_disabled_timer = 0.0
    cow_speed_modifier = 1.0
    cow_speed_timer = 0.0
    camera_mode = SIDE_VIEW
    side_cam_yaw = -42.0
    side_cam_pitch = 15.0
    ufo_health = MAX_UFO_HEALTH
    game_over = False
    game_paused = False
    last_abducted_msg = "None"
    cheat_mode = False
    init_initial_cows()
    game_over_reason = "None"
    ultimate_active = False
    ultimate_amount = 0.0
    ultimate_timer = 0.0
    ultimate_next_score = ULTIMATE_START_SCORE
    ultimate_recharging = False

def toggle_pause():
    global game_paused, menu_open
    game_paused = not game_paused
    menu_open = game_paused

    # Freeze movement immediately when pausing, but do not change beam state
    if game_paused:
        ufo_vel[0], ufo_vel[1], ufo_vel[2] = 0.0, 0.0, 0.0

def draw_restart_button():
    glMatrixMode(GL_PROJECTION)
    glPushMatrix()
    glLoadIdentity()
    gluOrtho2D(0, 1000, 0, 800)

    glMatrixMode(GL_MODELVIEW)
    glPushMatrix()
    glLoadIdentity()

    glColor3f(0.18, 0.18, 0.18)
    glBegin(GL_QUADS)
    glVertex2f(RESTART_BUTTON_X1, RESTART_BUTTON_Y1)
    glVertex2f(RESTART_BUTTON_X2, RESTART_BUTTON_Y1)
    glVertex2f(RESTART_BUTTON_X2, RESTART_BUTTON_Y2)
    glVertex2f(RESTART_BUTTON_X1, RESTART_BUTTON_Y2)
    glEnd()

    glColor3f(0.95, 0.95, 0.95)
    glBegin(GL_LINES)
    # Bottom edge
    glVertex2f(RESTART_BUTTON_X1, RESTART_BUTTON_Y1)
    glVertex2f(RESTART_BUTTON_X2, RESTART_BUTTON_Y1)
    # Right edge
    glVertex2f(RESTART_BUTTON_X2, RESTART_BUTTON_Y1)
    glVertex2f(RESTART_BUTTON_X2, RESTART_BUTTON_Y2)
    # Top edge
    glVertex2f(RESTART_BUTTON_X2, RESTART_BUTTON_Y2)
    glVertex2f(RESTART_BUTTON_X1, RESTART_BUTTON_Y2)
    # Left edge
    glVertex2f(RESTART_BUTTON_X1, RESTART_BUTTON_Y2)
    glVertex2f(RESTART_BUTTON_X1, RESTART_BUTTON_Y1)
    glEnd()

    draw_text(RESTART_BUTTON_X1 + 15, RESTART_BUTTON_Y1 + 10, "RESTART")

    glPopMatrix()
    glMatrixMode(GL_PROJECTION)
    glPopMatrix()
    glMatrixMode(GL_MODELVIEW)




def draw_play_pause_button():
    glMatrixMode(GL_PROJECTION)
    glPushMatrix()
    glLoadIdentity()
    gluOrtho2D(0, 1000, 0, 800)

    glMatrixMode(GL_MODELVIEW)
    glPushMatrix()
    glLoadIdentity()

    cx = (PAUSE_BUTTON_X1 + PAUSE_BUTTON_X2) * 0.5
    cy = (PAUSE_BUTTON_Y1 + PAUSE_BUTTON_Y2) * 0.5
    w = (PAUSE_BUTTON_X2 - PAUSE_BUTTON_X1)
    h = (PAUSE_BUTTON_Y2 - PAUSE_BUTTON_Y1)

    # Button body
    glColor3f(0.18, 0.18, 0.18)
    glPushMatrix()
    glTranslatef(cx, cy, 0.0)
    glScalef(w, h, 0.08)
    glutSolidCube(1.0)
    glPopMatrix()

    # Border
    glColor3f(0.95, 0.95, 0.95)
    t = 2.5

    glPushMatrix()
    glTranslatef(PAUSE_BUTTON_X1 + t * 0.5, cy, 0.0)
    glScalef(t, h, 0.08)
    glutSolidCube(1.0)
    glPopMatrix()

    glPushMatrix()
    glTranslatef(PAUSE_BUTTON_X2 - t * 0.5, cy, 0.0)
    glScalef(t, h, 0.08)
    glutSolidCube(1.0)
    glPopMatrix()

    glPushMatrix()
    glTranslatef(cx, PAUSE_BUTTON_Y2 - t * 0.5, 0.0)
    glScalef(w, t, 0.08)
    glutSolidCube(1.0)
    glPopMatrix()

    glPushMatrix()
    glTranslatef(cx, PAUSE_BUTTON_Y1 + t * 0.5, 0.0)
    glScalef(w, t, 0.08)
    glutSolidCube(1.0)
    glPopMatrix()

    glColor3f(1.0, 1.0, 1.0)

    if game_paused:
        tri_size = 18.0
        tri_thickness = 2.6

        glPushMatrix()
        glTranslatef(cx, cy, 0.0)
        glRotatef(-90.0, 0.0, 0.0, 1.0)

        glPushMatrix()
        glTranslatef(0.0, -7.0, 0.0)
        glScalef(tri_size, tri_thickness, 0.08)
        glutSolidCube(1.0)
        glPopMatrix()

        glPushMatrix()
        glTranslatef(-4.8, 1.5, 0.0)
        glRotatef(60.0, 0.0, 0.0, 1.0)
        glScalef(tri_size * 0.93, tri_thickness, 0.08)
        glutSolidCube(1.0)
        glPopMatrix()

        glPushMatrix()
        glTranslatef(4.8, 1.5, 0.0)
        glRotatef(-60.0, 0.0, 0.0, 1.0)
        glScalef(tri_size * 0.93, tri_thickness, 0.08)
        glutSolidCube(1.0)
        glPopMatrix()

        glPopMatrix()
    else:
        bar_w = 7.0
        bar_h = 22.0
        gap = 8.0

        glPushMatrix()
        glTranslatef(cx - gap, cy, 0.0)
        glScalef(bar_w, bar_h, 0.08)
        glutSolidCube(1.0)
        glPopMatrix()

        glPushMatrix()
        glTranslatef(cx + gap, cy, 0.0)
        glScalef(bar_w, bar_h, 0.08)
        glutSolidCube(1.0)
        glPopMatrix()

    glPopMatrix()
    glMatrixMode(GL_PROJECTION)
    glPopMatrix()
    glMatrixMode(GL_MODELVIEW)

def draw_health_bar():
    ratio = float(ufo_health) / float(MAX_UFO_HEALTH)
    if ratio < 0.0:
        ratio = 0.0
    if ratio > 1.0:
        ratio = 1.0

    if ratio <= 0.15:
        fill_color = (1.0, 0.1, 0.1)   # red
    elif ratio <= 0.50:
        fill_color = (1.0, 0.9, 0.1)   # yellow
    else:
        fill_color = (0.1, 0.9, 0.1)   # green

    # Fixed frame (right side)
    frame_cx = 970.0
    frame_cy = 400.0
    frame_w = 34.0
    frame_h = 300.0
    frame_t = 5.0

    # Inner fill area
    inner_w = 18.0
    inner_h = 268.0
    inner_bottom = frame_cy - inner_h * 0.5
    fill_h = inner_h * ratio

    glMatrixMode(GL_PROJECTION)
    glPushMatrix()
    glLoadIdentity()
    gluOrtho2D(0, 1000, 0, 800)

    glMatrixMode(GL_MODELVIEW)
    glPushMatrix()
    glLoadIdentity()


    # Optional dark inner background so empty bar is visible
    glColor3f(0.08, 0.08, 0.08)
    glPushMatrix()
    glTranslatef(frame_cx, frame_cy, 0.0)
    glScalef(inner_w, inner_h, 0.08)
    glutSolidCube(1.0)
    glPopMatrix()

    # Light-blue fixed border (4 cubes)
    glColor3f(0.60, 0.85, 1.00)

    glPushMatrix()  # left
    glTranslatef(frame_cx - frame_w * 0.5 + frame_t * 0.5, frame_cy, 0.0)
    glScalef(frame_t, frame_h, 0.08)
    glutSolidCube(1.0)
    glPopMatrix()

    glPushMatrix()  # right
    glTranslatef(frame_cx + frame_w * 0.5 - frame_t * 0.5, frame_cy, 0.0)
    glScalef(frame_t, frame_h, 0.08)
    glutSolidCube(1.0)
    glPopMatrix()

    glPushMatrix()  # top
    glTranslatef(frame_cx, frame_cy + frame_h * 0.5 - frame_t * 0.5, 0.0)
    glScalef(frame_w, frame_t, 0.08)
    glutSolidCube(1.0)
    glPopMatrix()

    glPushMatrix()  # bottom
    glTranslatef(frame_cx, frame_cy - frame_h * 0.5 + frame_t * 0.5, 0.0)
    glScalef(frame_w, frame_t, 0.08)
    glutSolidCube(1.0)
    glPopMatrix()

    # Inner actual bar as cylinder, grows from bottom
    if fill_h > 0.0:
        glColor3f(fill_color[0], fill_color[1], fill_color[2])

        glPushMatrix()
        glTranslatef(frame_cx, inner_bottom, 0.0)
        glRotatef(-90.0, 1.0, 0.0, 0.0)

        # Keep screen-depth very thin so it is not clipped by gluOrtho2D near/far
        # local x -> screen x (bar width), local y -> screen z (depth), local z -> screen y (bar height)
        glScalef(inner_w * 0.5, 0.15, fill_h)
        gluCylinder(gluNewQuadric(), 1.0, 1.0, 1.0, 24, 1)
        glPopMatrix()


    glPopMatrix()
    glMatrixMode(GL_PROJECTION)
    glPopMatrix()
    glMatrixMode(GL_MODELVIEW)



def draw_ultimate_bar():
    # Bar reflects logical ultimate amount directly.
    ratio = ultimate_amount
    if ratio < 0.0:
        ratio = 0.0
    if ratio > 1.0:
        ratio = 1.0

    # Always blue
    fill_color = (0.15, 0.55, 1.0)

    # Mirror of health bar frame, but on the left side
    frame_cx = 30.0
    frame_cy = 400.0
    frame_w = 34.0
    frame_h = 300.0
    frame_t = 5.0

    inner_w = 18.0
    inner_h = 268.0
    inner_bottom = frame_cy - inner_h * 0.5
    fill_h = inner_h * ratio

    glMatrixMode(GL_PROJECTION)
    glPushMatrix()
    glLoadIdentity()
    gluOrtho2D(0, 1000, 0, 800)

    glMatrixMode(GL_MODELVIEW)
    glPushMatrix()
    glLoadIdentity()

    # Dark inner background
    glColor3f(0.08, 0.08, 0.08)
    glPushMatrix()
    glTranslatef(frame_cx, frame_cy, 0.0)
    glScalef(inner_w, inner_h, 0.08)
    glutSolidCube(1.0)
    glPopMatrix()

    # Blue border
    glColor3f(0.60, 0.85, 1.00)

    glPushMatrix()  # left
    glTranslatef(frame_cx - frame_w * 0.5 + frame_t * 0.5, frame_cy, 0.0)
    glScalef(frame_t, frame_h, 0.08)
    glutSolidCube(1.0)
    glPopMatrix()

    glPushMatrix()  # right
    glTranslatef(frame_cx + frame_w * 0.5 - frame_t * 0.5, frame_cy, 0.0)
    glScalef(frame_t, frame_h, 0.08)
    glutSolidCube(1.0)
    glPopMatrix()

    glPushMatrix()  # top
    glTranslatef(frame_cx, frame_cy + frame_h * 0.5 - frame_t * 0.5, 0.0)
    glScalef(frame_w, frame_t, 0.08)
    glutSolidCube(1.0)
    glPopMatrix()

    glPushMatrix()  # bottom
    glTranslatef(frame_cx, frame_cy - frame_h * 0.5 + frame_t * 0.5, 0.0)
    glScalef(frame_w, frame_t, 0.08)
    glutSolidCube(1.0)
    glPopMatrix()

    # Blue fill growing from bottom
    if fill_h > 0.0:
        glColor3f(fill_color[0], fill_color[1], fill_color[2])

        glPushMatrix()
        glTranslatef(frame_cx, inner_bottom, 0.0)
        glRotatef(-90.0, 1.0, 0.0, 0.0)
        glScalef(inner_w * 0.5, 0.15, fill_h)
        gluCylinder(gluNewQuadric(), 1.0, 1.0, 1.0, 24, 1)
        glPopMatrix()

    glPopMatrix()
    glMatrixMode(GL_PROJECTION)
    glPopMatrix()
    glMatrixMode(GL_MODELVIEW)


def idle():
    global ufo_health, game_over, beam_on, game_over_reason
    global ultimate_active, ultimate_timer, ultimate_recharging, ultimate_amount
    global total_cows_abducted, consecutive_beam_disables, health_dropped_low


    if game_paused or menu_open:
        glutPostRedisplay()
        return

    if not game_paused:
        # Drain while active.
        if ultimate_active:
            ultimate_amount -= ULTIMATE_DRAIN_RATE * 0.016
            if ultimate_amount <= 0.0:
                ultimate_amount = 0.0
                ultimate_active = False
                beam_on = False

        # Recharge while inactive.
        if ultimate_recharging and not ultimate_active:
            ultimate_amount += ULTIMATE_RECHARGE_RATE * 0.016
            if ultimate_amount >= ULTIMATE_MAX_AMOUNT:
                ultimate_amount = ULTIMATE_MAX_AMOUNT
                ultimate_recharging = False

        # Keep timer synced to amount for any existing timer displays.
        ultimate_timer = ultimate_amount * ULTIMATE_DURATION

        dt = 0.016
        move_ufo(dt)
        update_beam(dt)
        update_cows()
        respawn_cows()
        check_achievements()
        update_day_night(dt)

    glutPostRedisplay()


def showScreen():
    """
    Display function to render the game scene:
    - Clears the screen and sets up the camera.
    - Draws everything of the screen
    """
    global cheat_mode
    
    # Clear color and depth buffers
    glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT)
    glLoadIdentity()  # Reset modelview matrix
    glViewport(0, 0, 800, 640)  # Set viewport size

    if menu_open:
        glClearColor(0.0, 0.0, 0.0, 1.0)
        glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT)
        
        draw_text(400, 750, "ACHIEVEMENTS")
        
        # Display the achievement list
        y_pos = 680
        for ach in achievements:
            if ach["unlocked"]:
                status = "UNLOCKED"
                prefix = "[X]"
            else:
                status = "LOCKED"
                prefix = "[ ]"
                
            draw_text(150, y_pos, f"{prefix} {ach['title']} ({status}) - {ach['desc']}")
            y_pos -= 50
            
        draw_text(320, 150, "Press ESC to return to game")
        draw_play_pause_button()
        glutSwapBuffers()
        return


    setupCamera()  # Configure camera perspective
    
    draw_sky()
    draw_grid()

    # Display game info text at a fixed screen position
    if beam_disabled_timer > 0:
        draw_text(10, 770, f"Score: {score}  |  High: {high_score}  |  Beam Disabled! ({int(beam_disabled_timer)}s)")
    else:
        draw_text(10, 770, f"Score: {score}  |  High: {high_score}")
    
    if game_over:
        draw_text(330, 770, "GAME OVER - Press R or click RESTART")
        
    draw_text(10, 740, f"UFO Altitude: {int(ufo_pos[2])}")
    draw_text(10, 710, f"Last Abducted: {last_abducted_msg}")
    #draw_text(10,700, f"{ultimate_timer}")
    #draw_text(10, 680, f"Ultimate Active: {ultimate_active}")
    draw_text(10, 650, f"Cows on field: {len(cows)}")
    draw_text(10, 620, f"Cheat Mode: {'ON' if cheat_mode else 'OFF'}")
    draw_text(10, 590, f"Time: {time_of_day} ({int(cycle_timer % 90)}s)")
        
    draw_beam()
    draw_ufo()
    
    for cow in cows:
        pos = cow["pos"]
        draw_cow(pos[0], pos[1], pos[2], cow["color"], cow["angle"], is_obstacle=(cow["type"] == "obstacle"))

    draw_ultimate_bar()
    draw_health_bar()
    draw_play_pause_button()
    draw_restart_button()
    if game_paused:
        draw_text(430, 770, "PAUSED")
    draw_text(10, 680, f"Reason: {game_over_reason}")
    # Swap buffers for smooth rendering (double buffering)
    glutSwapBuffers()


# Main function to set up OpenGL window and loop
def main():
    glutInit()
    glutInitDisplayMode(GLUT_DOUBLE | GLUT_RGB | GLUT_DEPTH)  # Double buffering, RGB color, depth test
    glutInitWindowSize(800, 640)  # Window size
    glutInitWindowPosition(0, 0)  # Window position
    wind = glutCreateWindow(b"3D OpenGL Intro")  # Create the window

    init_initial_cows()

    glutDisplayFunc(showScreen)  # Register display function
    glutKeyboardFunc(keyboardListener)  # Register keyboard listener
    glutSpecialFunc(specialKeyListener)
    glutMouseFunc(mouseListener)
    glutIdleFunc(idle)  # Register the idle function to move the bullet automatically

    glutMainLoop()  # Enter the GLUT main loop

if __name__ == "__main__":
    main()
