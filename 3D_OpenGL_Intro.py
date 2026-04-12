from OpenGL.GL import *
from OpenGL.GLUT import *
from OpenGL.GLU import *

# -------------------- GLOBAL VARIABLES --------------------
# (ALL SHARED STATE GOES HERE)
# Camera-related variables

camera_pos = (0,500,500)

fovY = 120  # Field of view
GRID_LENGTH = 600  # Length of grid lines
rand_var = 423

# UFO STATE
# ufo_pos = [x, y, z]
# ufo_speed = ?
# ufo_angle = ?

# CAMERA STATE
# camera_mode = 1 (top view) / 2 (side view)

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
    # # Move forward (W key)
    # if key == b'w':  

    # # Move backward (S key)
    # if key == b's':

    # # Rotate gun left (A key)
    # if key == b'a':

    # # Rotate gun right (D key)
    # if key == b'd':

    # # Toggle cheat mode (C key)
    # if key == b'c':

    # # Toggle cheat vision (V key)
    # if key == b'v':

    # # Reset the game if R key is pressed
    # if key == b'r':


def specialKeyListener(key, x, y):
    """
    Handles special key inputs (arrow keys) for adjusting the camera angle and height.
    """
    global camera_pos
    x, y, z = camera_pos
    # Move camera up (UP arrow key)
    # if key == GLUT_KEY_UP:

    # # Move camera down (DOWN arrow key)
    # if key == GLUT_KEY_DOWN:

    # moving camera left (LEFT arrow key)
    if key == GLUT_KEY_LEFT:
        x -= 1  # Small angle decrement for smooth movement

    # moving camera right (RIGHT arrow key)
    if key == GLUT_KEY_RIGHT:
        x += 1  # Small angle increment for smooth movement

    camera_pos = (x, y, z)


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

    # Extract camera position and look-at target
    x, y, z = camera_pos
    # Position the camera and set its orientation
    gluLookAt(x, y, z,  # Camera position
              0, 0, 0,  # Look-at target
              0, 0, 1)  # Up vector (z-axis)


# =========================================================
#                KAZI TAHIYAT JAHAN NAMIRA
# =========================================================

# ---------------- UFO MOVEMENT SYSTEM --------------------
# Functions:
# - keyboardListener(): WASD movement
# - Q/E: altitude control
# - boundary check (UFO cannot leave map)

# PUT CODE HERE:
# def move_ufo():
#     pass

# ---------------- CAMERA SWITCH SYSTEM --------------------
# Controls:
# - C key toggles camera mode
# - Mode 1: top-down (UFO view + beam visible)
# - Mode 2: side/horizon view

# PUT CODE HERE:
# def update_camera():
#     pass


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
    # Ensure the screen updates with the latest changes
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

    # Draw a random points
    glPointSize(20)
    glBegin(GL_POINTS)
    glVertex3f(-GRID_LENGTH, GRID_LENGTH, 0)
    glEnd()

    # Draw the grid (game floor)
    glBegin(GL_QUADS)
    
    glColor3f(1, 1, 1)
    glVertex3f(-GRID_LENGTH, GRID_LENGTH, 0)
    glVertex3f(0, GRID_LENGTH, 0)
    glVertex3f(0, 0, 0)
    glVertex3f(-GRID_LENGTH, 0, 0)

    glVertex3f(GRID_LENGTH, -GRID_LENGTH, 0)
    glVertex3f(0, -GRID_LENGTH, 0)
    glVertex3f(0, 0, 0)
    glVertex3f(GRID_LENGTH, 0, 0)


    glColor3f(0.7, 0.5, 0.95)
    glVertex3f(-GRID_LENGTH, -GRID_LENGTH, 0)
    glVertex3f(-GRID_LENGTH, 0, 0)
    glVertex3f(0, 0, 0)
    glVertex3f(0, -GRID_LENGTH, 0)

    glVertex3f(GRID_LENGTH, GRID_LENGTH, 0)
    glVertex3f(GRID_LENGTH, 0, 0)
    glVertex3f(0, 0, 0)
    glVertex3f(0, GRID_LENGTH, 0)
    glEnd()

    # Display game info text at a fixed screen position
    draw_text(10, 770, f"A Random Fixed Position Text")
    draw_text(10, 740, f"See how the position and variable change?: {rand_var}")

    draw_shapes()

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
