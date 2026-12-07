"""Last Light: the complete three-relay game. Models are generated in code; no external assets are loaded.

Run: python main.py
Use WASD or the arrow keys to move, R to restart, and Escape to close the game.
"""
import argparse
import math
from pathlib import Path

import pygame
from OpenGL.GL import *
from OpenGL.GLU import gluPerspective, gluLookAt
from presentation import Presentation
from puzzle import Puzzle


RADIUS = .38
puzzle = Puzzle()


def box(x, y, z, width, height, depth, colour):
    """Draw a solid box. Outward-facing normals allow its surfaces to be lit correctly."""
    glPushMatrix()
    glTranslatef(x, y, z)
    glScalef(width, height, depth)
    glColor3f(*colour)
    faces = [((0, 0, 1), [(-1,-1,1),(1,-1,1),(1,1,1),(-1,1,1)]),
             ((0,0,-1), [(1,-1,-1),(-1,-1,-1),(-1,1,-1),(1,1,-1)]),
             ((1,0,0), [(1,-1,1),(1,-1,-1),(1,1,-1),(1,1,1)]),
             ((-1,0,0), [(-1,-1,-1),(-1,-1,1),(-1,1,1),(-1,1,-1)]),
             ((0,1,0), [(-1,1,1),(1,1,1),(1,1,-1),(-1,1,-1)]),
             ((0,-1,0), [(-1,-1,-1),(1,-1,-1),(1,-1,1),(-1,-1,1)])]
    glBegin(GL_QUADS)
    for normal, vertices in faces:
        glNormal3f(*normal)
        for vertex in vertices:
            glVertex3f(*(v * .5 for v in vertex))
    glEnd()
    glPopMatrix()


def blocked(x, z):
    if abs(x) > 6.7 - RADIUS or abs(z) > 5.7 - RADIUS:
        return True
    if puzzle.blocks_player(x,z):
        return True
    for ox, oz, width, depth, _ in puzzle.obstacles:
        nx = max(ox-width/2, min(x, ox+width/2))
        nz = max(oz-depth/2, min(z, oz+depth/2))
        if (x-nx)**2 + (z-nz)**2 < RADIUS**2:
            return True
    return False


def move(x, z, dx, dz):
    # Check each axis on its own so the player can slide along a wall.
    if not blocked(x + dx, z):
        x += dx
    if not blocked(x, z + dz):
        z += dz
    return x, z


def setup():
    pygame.display.gl_set_attribute(pygame.GL_DEPTH_SIZE, 24)
    pygame.display.set_mode((1100, 720), pygame.OPENGL | pygame.DOUBLEBUF)
    pygame.display.set_caption('LAST LIGHT | WASD / Arrows: move | E: rotate | R: restart | Esc: exit')
    glViewport(0, 0, 1100, 720)
    glMatrixMode(GL_PROJECTION)
    glLoadIdentity()
    gluPerspective(48, 1100/720, .1, 120)
    glMatrixMode(GL_MODELVIEW)
    glEnable(GL_DEPTH_TEST)
    glEnable(GL_NORMALIZE)
    glEnable(GL_LIGHTING)
    glEnable(GL_LIGHT0)
    glEnable(GL_COLOR_MATERIAL)
    glColorMaterial(GL_FRONT_AND_BACK, GL_AMBIENT_AND_DIFFUSE)
    glLightfv(GL_LIGHT0, GL_DIFFUSE, (.9, .85, .72, 1))
    glLightModelfv(GL_LIGHT_MODEL_AMBIENT, (.3, .34, .48, 1))
    glClearColor(.035, .055, .11, 1)
    print('OpenGL:', glGetString(GL_VERSION).decode())
    print('Renderer:', glGetString(GL_RENDERER).decode())


def draw(x, z, angle, phase, presentation):
    glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT)
    glLoadIdentity()
    gluLookAt(0, 15, 17, 0, 0, 0, 0, 1, 0)
    glLightfv(GL_LIGHT0, GL_POSITION, (-5, 12, 5, 1))
    # Draw nearby buildings to show how high the rooftop is.
    for bx, bz, h in [(-11,-5,7), (10,-7,9), (-10,5,5), (11,5,6), (0,-12,8)]:
        box(bx, h/2-9, bz, 5, h, 5, (.10,.15,.23))
        for wy in range(2, int(h), 2):
            for wx in [-1.5, 0, 1.5]:
                box(bx+wx, wy-9, bz+2.51, .55,.7,.03, ((.95,.72,.25) if puzzle.won else (.09,.12,.16)))
    box(0, -4.2, 0, 14, 8, 12, (.13,.19,.27))
    box(0, -.15, 0, 14, .3, 12, (.28,.36,.43))
    presentation.floor()
    for wx in [-6.85, 6.85]:
        box(wx, .35, 0, .3,.7,12, (.4,.48,.53))
    for wz in [-5.85, 5.85]:
        box(0,.35,wz,14,.7,.3, (.4,.48,.53))
    # These edge lights and painted markings are decorative, so they do not block movement.
    for px in [-6.85, 6.85]:
        for pz in [-4,0,4]:
            box(px,.73,pz,.22,.06,.35,(.25,.85,.87))
    for ox, oz, w, d, h in puzzle.obstacles:
        for offset in [-.6,-.3,0,.3,.6]:
            box(ox+offset,.025,oz+d/2+.16,.16,.02,.16,(.92,.63,.2))
    # Draw the roof seams directly instead of loading a texture for them.
    for tx in range(-6,7,2):
        box(tx,.006,0,.025,.01,11.3,(.2,.28,.35))
    for tz in range(-5,6,2):
        box(0,.006,tz,13.3,.01,.025,(.2,.28,.35))
    for i, (ox, oz, w, d, h) in enumerate(puzzle.obstacles):
        box(ox,h/2,oz,w,h,d,(.22,.29,.34))
        if i < 2:
            for offset in [-.5,-.25,0,.25,.5]:
                box(ox+offset,h+.025,oz,.08,.05,d*.7,(.09,.14,.18))
        else:
            box(ox,h+.04,oz,w*.92,.08,d*.9,(.08,.3,.48))
            for offset in [-.5,0,.5]:
                box(ox+offset,h+.085,oz,.025,.01,d*.9,(.5,.7,.78))
    # Build the technician from boots, a body, a helmet and a cyan power pack.
    glPushMatrix()
    glTranslatef(x,0,z)
    glRotatef(angle,0,1,0)
    stride = math.sin(phase)*.12
    for side in [-1,1]:
        box(side*.17,.20,side*stride,.24,.4,.3,(.12,.16,.22))
    box(0,.69,0,.6,.6,.38,(.94,.52,.16))
    box(0,1.14,0,.43,.36,.4,(.95,.79,.48))
    box(0,1.15,-.21,.34,.12,.03,(.08,.17,.23))
    box(0,.72,.28,.4,.47,.2,(.1,.75,.8))
    for side in [-1,1]:
        box(side*.38,.7,0,.17,.48,.2,(.85,.42,.12))
    glPopMatrix()
    puzzle.draw(box, x, z)
    presentation.puzzle_lines = puzzle.instructions(x,z)
    presentation.relay_title = puzzle.title
    presentation.victory_lines = puzzle.victory_lines()
    presentation.hud()


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--smoke-test', action='store_true', help='Render 90 frames then exit')
    parser.add_argument('--screenshot', type=Path)
    args = parser.parse_args()
    pygame.mixer.pre_init(22050, -16, 2, 512)
    pygame.init()
    presentation = None
    try:
        setup()
        presentation = Presentation()
        clock = pygame.time.Clock()
        x, z, angle, phase, frames = 0., 3., 0., 0., 0
        running = True
        while running:
            dt = min(clock.tick(60)/1000, .05)
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False
                elif event.type == pygame.KEYDOWN:
                    presentation.key(event.key)
                    if event.key == pygame.K_ESCAPE:
                        running = False
                    elif event.key == pygame.K_r:
                        x,z = 0.,3.
                        puzzle.restart()
                    elif event.key == pygame.K_RETURN:
                        if puzzle.advance():
                            x,z,angle,phase = 0.,3.,0.,0.
                    elif event.key == pygame.K_e:
                        puzzle.rotate(x,z,presentation)
            keys = pygame.key.get_pressed()
            dx = int(keys[pygame.K_d] or keys[pygame.K_RIGHT])-int(keys[pygame.K_a] or keys[pygame.K_LEFT])
            dz = int(keys[pygame.K_s] or keys[pygame.K_DOWN])-int(keys[pygame.K_w] or keys[pygame.K_UP])
            length = math.hypot(dx,dz)
            if length and pygame.key.get_focused() and not puzzle.finished:
                x,z = move(x,z,dx/length*3.5*dt,dz/length*3.5*dt)
                angle = math.degrees(math.atan2(-dx,-dz))
                phase += dt*12
            else:
                phase = 0
            if pygame.key.get_focused():
                puzzle.update(dt, puzzle.obstacles, presentation)
            draw(x,z,angle,phase,presentation)
            if args.screenshot and frames == 60:
                pixels = glReadPixels(0,0,1100,720,GL_RGB,GL_UNSIGNED_BYTE)
                surface = pygame.image.frombytes(pixels,(1100,720),'RGB')
                pygame.image.save(pygame.transform.flip(surface,False,True),str(args.screenshot))
            pygame.display.flip()
            frames += 1
            if args.smoke_test and frames >= 90:
                running = False
        print('Closed normally. Frames rendered:', frames)
    finally:
        if presentation:
            presentation.close()
        pygame.quit()


if __name__ == '__main__':
    main()
