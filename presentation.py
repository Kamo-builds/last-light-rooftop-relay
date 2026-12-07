"""Generate the roof texture, draw the help panels and create the background audio."""
import math
import random
from array import array

import pygame
from OpenGL.GL import *


def texture(surface):
    handle = glGenTextures(1)
    glBindTexture(GL_TEXTURE_2D, handle)
    glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MIN_FILTER, GL_LINEAR)
    glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MAG_FILTER, GL_LINEAR)
    glTexImage2D(GL_TEXTURE_2D, 0, GL_RGBA, surface.get_width(), surface.get_height(),
                 0, GL_RGBA, GL_UNSIGNED_BYTE, pygame.image.tobytes(surface, 'RGBA', True))
    return handle


class Presentation:
    def __init__(self):
        rng = random.Random(42)
        roof = pygame.Surface((128, 128))
        for y in range(128):
            for x in range(128):
                noise = rng.randrange(-9, 10)
                roof.set_at((x, y), (96+noise, 116+noise, 130+noise))
        pygame.draw.rect(roof, (64, 83, 101), (0, 0, 128, 128), 2)
        self.roof = texture(roof)
        self.panels = {}
        self.audio = None
        self.muted = False
        self.hidden = False
        self.volume = .35
        self.audio_error = None
        try:
            if not pygame.mixer.get_init():
                pygame.mixer.init(22050, -16, 2)
            rate, fmt, channels = pygame.mixer.get_init()
            if fmt != -16:
                raise pygame.error('16-bit audio required')
            # Use whole periods so the eight-second wind and city loop repeats smoothly.
            # Seed the phases to create a consistent wind sound without loading recordings.
            harmonics = [(rng.randint(1, 190), rng.random()*math.tau,
                          rng.uniform(.003, .012)) for _ in range(30)]
            samples = array('h')
            for i in range(rate*8):
                t = i/rate
                wind = sum(a*math.sin(math.tau*k*t/8+p) for k,p,a in harmonics)
                hum = .035*math.sin(math.tau*55*t) + .012*math.sin(math.tau*110*t)
                value = int(max(-1, min(1, wind+hum))*32767)
                samples.extend([value]*channels)
            self.audio = pygame.mixer.Sound(buffer=samples.tobytes())
            self.audio.set_volume(self.volume)
            self.channel = self.audio.play(loops=-1, fade_ms=1000)
            if self.channel is None:
                raise pygame.error('No free audio channel')
        except pygame.error as error:
            self.audio_error = str(error)
            self.audio = None
            print('Audio unavailable; continuing silently:', error)

    def key(self, key):
        if key == pygame.K_m:
            self.muted = not self.muted
        elif key in (pygame.K_EQUALS, pygame.K_KP_PLUS):
            self.volume = min(1, self.volume+.1)
        elif key in (pygame.K_MINUS, pygame.K_KP_MINUS):
            self.volume = max(0, self.volume-.1)
        elif key == pygame.K_h:
            self.hidden = not self.hidden
        if self.audio:
            self.audio.set_volume(0 if self.muted else self.volume)

    def floor(self):
        glEnable(GL_TEXTURE_2D)
        glBindTexture(GL_TEXTURE_2D, self.roof)
        glColor3f(1, 1, 1)
        glNormal3f(0, 1, 0)
        glBegin(GL_QUADS)
        for uv, pos in [((0,0),(-6.7,.012,-5.7)), ((0,6),(-6.7,.012,5.7)),
                        ((7,6),(6.7,.012,5.7)), ((7,0),(6.7,.012,-5.7))]:
            glTexCoord2f(*uv)
            glVertex3f(*pos)
        glEnd()
        glDisable(GL_TEXTURE_2D)

    def panel(self, lines, width):
        key = (tuple(lines), width)
        if key not in self.panels:
            # Keep the text textures so they do not need to be recreated every frame.
            if len(self.panels) > 32:
                glDeleteTextures(list(self.panels.values()))
                self.panels.clear()
            surface = pygame.Surface((width, 22+len(lines)*25), pygame.SRCALPHA)
            surface.fill((9, 18, 32, 230))
            pygame.draw.rect(surface, (71, 204, 211), (0, 0, 4, surface.get_height()))
            font = pygame.font.Font(None, 23)
            for i, line in enumerate(lines):
                colour = (255, 198, 103) if i == 0 else (219, 231, 240)
                surface.blit(font.render(line, True, colour), (17, 12+i*25))
            self.panels[key] = texture(surface)
        return self.panels[key], 22+len(lines)*25

    def hud(self):
        status = 'UNAVAILABLE' if not self.audio else ('MUTED' if self.muted else f'{round(self.volume*100)}%')
        glPushAttrib(GL_ENABLE_BIT | GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT | GL_CURRENT_BIT)
        glDisable(GL_LIGHTING)
        glDisable(GL_DEPTH_TEST)
        glEnable(GL_BLEND)
        glBlendFunc(GL_SRC_ALPHA, GL_ONE_MINUS_SRC_ALPHA)
        glEnable(GL_TEXTURE_2D)
        glMatrixMode(GL_PROJECTION)
        glPushMatrix()
        glLoadIdentity()
        glOrtho(0, 1100, 720, 0, -1, 1)
        glMatrixMode(GL_MODELVIEW)
        glPushMatrix()
        glLoadIdentity()
        panels = [(22, 22, 430, ['LAST LIGHT / ROOFTOP RELAY', getattr(self, 'relay_title', 'Rooftop relay')])]
        if getattr(self, 'victory_lines', None):
            panels.append((260, 230, 580, self.victory_lines))
        if not self.hidden:
            panels.append((22, 555, 720, getattr(self, 'puzzle_lines', ['CONNECT THE BEAM TO RESTORE POWER']) + [
                'WASD / Arrows: move   E: turn a nearby mirror   R: restart',
                f'M: mute   +/-: volume ({status})   H: help   Esc: exit']))
        else:
            panels.append((22, 651, 280, ['Press H to show the controls']))
        for x,y,width,lines in panels:
            handle, height = self.panel(lines,width)
            glBindTexture(GL_TEXTURE_2D, handle)
            glColor4f(1,1,1,1)
            glBegin(GL_QUADS)
            for uv, pos in [((0,1),(x,y)),((1,1),(x+width,y)),
                            ((1,0),(x+width,y+height)),((0,0),(x,y+height))]:
                glTexCoord2f(*uv)
                glVertex2f(*pos)
            glEnd()
        glPopMatrix()
        glMatrixMode(GL_PROJECTION)
        glPopMatrix()
        glMatrixMode(GL_MODELVIEW)
        glPopAttrib()

    def close(self):
        if self.audio:
            self.audio.stop()
        glDeleteTextures([self.roof, *self.panels.values()])
