from OpenGL.GL import *
from OpenGL.GLUT import *
from OpenGL.GLU import *
import math  # radians/sin/cos for camera & movement (not part of OpenGL API)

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
ufo_speed = 200.0
ufo_z_speed = 180.0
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
# cows = []  # list of cow positions
# cow_speeds = []
# cow_colors = []

# GAME STATE
# score = 0
# high_score = 0
# game_over = False

# BEAM STATE
# beam_on = False
# beam_radius = 0

# HEALTH / ULTIMATE (Kabbo)
# ufo_health = 100
# ultimate_charge = 0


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
    global camera_mode
    k = key.lower()

    if k == b'c':
        camera_mode = TOP_VIEW if camera_mode == SIDE_VIEW else SIDE_VIEW
        return

    if k == b'r':
        ufo_pos[0], ufo_pos[1], ufo_pos[2] = 0.0, 0.0, 220.0
        ufo_vel[0], ufo_vel[1], ufo_vel[2] = 0.0, 0.0, 0.0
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
        # # Left mouse button fires a bullet
        # if button == GLUT_LEFT_BUTTON and state == GLUT_DOWN:

        # # Right mouse button toggles camera tracking mode
        # if button == GLUT_RIGHT_BUTTON and state == GLUT_DOWN:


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
    # Smooth movement update from current velocity
    ufo_pos[0] += ufo_vel[0] * dt
    ufo_pos[1] += ufo_vel[1] * dt
    ufo_pos[2] += ufo_vel[2] * dt

    # Boundary check: UFO cannot leave map
    ufo_pos[0] = max(-GRID_LENGTH + 20, min(ufo_pos[0], GRID_LENGTH - 20))
    ufo_pos[1] = max(-GRID_LENGTH + 20, min(ufo_pos[1], GRID_LENGTH - 20))
    ufo_pos[2] = max(ufo_min_z, min(ufo_pos[2], ufo_max_z))

    # Drag for smoother stop
    drag = max(0.0, 1.0 - 8.0 * dt)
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
# def update_cows():
#     pass


# ---------------- COW RESPAWN SYSTEM ----------------------
# - Spawn cows continuously
# - If cows >= 30 → game over
# - Increase speed over time

# PUT CODE HERE:
# def respawn_cows():
#     pass


# =========================================================
#                    SARJIL HASAN
# =========================================================

# ---------------- TRACTOR BEAM SYSTEM ---------------------
# Controls:
# - Right click toggles beam
# - Beam size depends on UFO height
# - Abduction if cow inside beam

# PUT CODE HERE:
# def update_beam():
#     pass


# ---------------- COW VARIANTS SYSTEM ---------------------
# - Different colors/types
# - Speed differences
# - Special abilities (slow cows, +health cows)

# PUT CODE HERE:
# def create_cow_variant():
#     pass


# ---------------- DAY / NIGHT SYSTEM ----------------------
# - Auto toggle based on time or score

# PUT CODE HERE:
# def update_day_night():
#     pass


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

# PUT CODE HERE:
# def activate_ultimate():
#     pass


# ---------------- ACHIEVEMENTS SYSTEM ----------------------
# - Track conditions (10 cows, survival, etc.)
# - Achievement menu UI

# PUT CODE HERE:
# def check_achievements():
#     pass


# ---------------- GAME CONTROL BUTTONS ---------------------
# - R = restart game
# - ESC = pause/play
# - UI buttons (optional mouse)

# PUT CODE HERE:
# def game_controls():
#     pass


def idle():
    """
    Idle function that runs continuously:
    - Triggers screen redraw for real-time updates.
    """
    move_ufo(0.016)
    glutPostRedisplay()


def showScreen():
    """
    Display function to render the game scene:
    - Clears the screen and sets up the camera.
    - Draws everything of the screen
    """
    # Clear color and depth buffers
    glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT)
    glLoadIdentity()  # Reset modelview matrix
    glViewport(0, 0, 800, 640)  # Set viewport size

    setupCamera()  # Configure camera perspective

    draw_grid()

    # Display game info text at a fixed screen position
    draw_text(10, 770, f"A Random Fixed Position Text")
    draw_text(10, 740, f"See how the position and variable change?: {rand_var}")

    draw_ufo()

    # Swap buffers for smooth rendering (double buffering)
    glutSwapBuffers()


# Main function to set up OpenGL window and loop
def main():
    glutInit()
    glutInitDisplayMode(GLUT_DOUBLE | GLUT_RGB | GLUT_DEPTH)  # Double buffering, RGB color, depth test
    glutInitWindowSize(800, 640)  # Window size
    glutInitWindowPosition(0, 0)  # Window position
    wind = glutCreateWindow(b"3D OpenGL Intro")  # Create the window

    glutDisplayFunc(showScreen)  # Register display function
    glutKeyboardFunc(keyboardListener)  # Register keyboard listener
    glutSpecialFunc(specialKeyListener)
    glutMouseFunc(mouseListener)
    glutIdleFunc(idle)  # Register the idle function to move the bullet automatically

    glutMainLoop()  # Enter the GLUT main loop

if __name__ == "__main__":
    main()
