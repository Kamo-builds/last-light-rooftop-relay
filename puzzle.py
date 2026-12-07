"""Handle the relay puzzles using ray intersections and vector reflection.

Keep puzzle logic separate from drawing so solutions can be tested without a game window.
"""
import math
from array import array

LEVELS = [
    dict(name='First Light', emitter=(-5.,0.), receiver=(4.,-3.),
         mirrors=[(-1.,0.,0),(-1.,-3.,2)], solution=(3,3),
         obstacles=[(-4,-3.8,1.5,1.5,1.3),(4,2.8,1.8,1.5,1.3),
                    (-3,3.5,2,1.2,.65),(2,4,2.4,1.3,.65)]),
    dict(name='Across the Block', emitter=(-5.,2.), receiver=(2.,3.),
         mirrors=[(-2.,2.,2),(-2.,-2.,0),(2.,-2.,2)], solution=(3,3,1),
         obstacles=[(-4,-3.8,1.5,1.5,1.3),(0,0,1.5,1.5,1.5),
                    (4,-4,2,1.2,.65),(-3,4.5,2,1,.65)]),
    dict(name='The Final Beacon', emitter=(-5.,3.), receiver=(5.,1.),
         mirrors=[(-3.,3.,0),(-3.,-3.,2),(2.,-3.,0),(2.,1.,2)], solution=(3,3,1,1),
         obstacles=[(-.5,-.5,1.5,1.8,1.5),(4,-1.5,1.4,1.4,1.3),
                    (-5,-3.8,1.5,1,.65),(4,4,2,1.2,.65)])
]


def cross(a,b):
    return a[0]*b[1]-a[1]*b[0]


def hit_segment(origin, direction, a, b):
    edge=(b[0]-a[0],b[1]-a[1])
    delta=(a[0]-origin[0],a[1]-origin[1])
    denom=cross(direction,edge)
    if abs(denom)<1e-8:
        return None
    t=cross(delta,edge)/denom
    u=cross(delta,direction)/denom
    return t if t>1e-5 and -1e-6<=u<=1+1e-6 else None


class Puzzle:
    def __init__(self):
        self.level=0
        self.results=[]
        self.reset()

    def reset(self):
        data=LEVELS[self.level]
        self.mirrors=[list(m) for m in data['mirrors']]
        self.emitter=data['emitter']
        self.receiver=data['receiver']
        self.obstacles=data['obstacles']
        self.results=self.results[:self.level]
        self.won=False
        self.charge=0.
        self.elapsed=0.
        self.turns=0
        self.segments=[]

    @property
    def finished(self):
        return self.won and self.level==len(LEVELS)-1

    @property
    def title(self):
        return f'Relay {self.level+1} / {len(LEVELS)} - {LEVELS[self.level]["name"]}'

    def advance(self):
        if not self.won or self.finished:
            return False
        self.level+=1
        self.reset()
        return True

    def restart(self):
        if self.finished:
            self.level=0
            self.results=[]
        self.reset()

    def victory_lines(self):
        if not self.finished:
            return None
        return ['THE LIGHTS ARE BACK ON', 'You have restored all three rooftop relays.',
                f'Total time: {sum(r[0] for r in self.results):.1f}s',
                f'Total mirror rotations: {sum(r[1] for r in self.results)}',
                'Press R to play again, or Esc to exit.']

    def nearest(self,x,z):
        distances=[math.hypot(x-m[0],z-m[1]) for m in self.mirrors]
        index=min(range(len(distances)),key=distances.__getitem__)
        return index if distances[index]<=1.6 else None

    def blocks_player(self,x,z):
        return any(math.hypot(x-a,z-b)<.82 for a,b in
                   [self.emitter,self.receiver]+[(m[0],m[1]) for m in self.mirrors])

    def tone(self,presentation,win=False):
        if not presentation.audio or presentation.muted:
            return
        import pygame
        rate,_,channels=pygame.mixer.get_init()
        duration=.6 if win else .12
        samples=array('h')
        for i in range(int(rate*duration)):
            t=i/rate
            frequency=(523,659,784)[min(2,int(t/.2))] if win else 440
            value=int(5000*math.sin(math.tau*frequency*t)*math.sin(math.pi*t/duration)**2)
            samples.extend([value]*channels)
        sound=pygame.mixer.Sound(buffer=samples.tobytes())
        sound.set_volume(presentation.volume)
        sound.play()

    def rotate(self,x,z,presentation):
        index=self.nearest(x,z)
        if index is not None and not self.won:
            self.mirrors[index][2]=(self.mirrors[index][2]+1)%4
            self.turns+=1
            self.tone(presentation)

    def trace(self,obstacles):
        walls=[((-6.7,-5.7),(6.7,-5.7)),((6.7,-5.7),(6.7,5.7)),
               ((6.7,5.7),(-6.7,5.7)),((-6.7,5.7),(-6.7,-5.7))]
        for x,z,w,d,h in obstacles:
            if h<1.05:  # The beam is high enough to pass over these panels.
                continue
            corners=[(x-w/2,z-d/2),(x+w/2,z-d/2),(x+w/2,z+d/2),(x-w/2,z+d/2)]
            walls.extend(zip(corners,corners[1:]+corners[:1]))
        surfaces=[(a,b,None) for a,b in walls]
        for index,(x,z,orientation) in enumerate(self.mirrors):
            theta=orientation*math.pi/4
            dx,dz=.65*math.cos(theta),.65*math.sin(theta)
            surfaces.append(((x-dx,z-dz),(x+dx,z+dz),index))
        origin=self.emitter
        direction=(1.,0.)
        segments=[]
        visited=set()
        for _ in range(12):  # Stop after 12 segments, even if the beam keeps looping between mirrors.
            hits=[(t,index,a,b) for a,b,index in surfaces
                  if (t:=hit_segment(origin,direction,a,b)) is not None]
            if not hits:
                break
            distance,index,a,b=min(hits,key=lambda item:item[0])
            rx,rz=self.receiver[0]-origin[0],self.receiver[1]-origin[1]
            along=rx*direction[0]+rz*direction[1]
            perpendicular=rx*rx+rz*rz-along*along
            if 0<along<=distance and perpendicular<=.32**2:
                segments.append((origin,(origin[0]+along*direction[0],origin[1]+along*direction[1])))
                return segments,len(visited)==len(self.mirrors)
            end=(origin[0]+distance*direction[0],origin[1]+distance*direction[1])
            segments.append((origin,end))
            if index is None:
                break
            visited.add(index)
            tangent=(b[0]-a[0],b[1]-a[1])
            length=math.hypot(*tangent)
            normal=(-tangent[1]/length,tangent[0]/length)
            dot=direction[0]*normal[0]+direction[1]*normal[1]
            direction=(direction[0]-2*dot*normal[0],direction[1]-2*dot*normal[1])
            origin=(end[0]+direction[0]*.0001,end[1]+direction[1]*.0001)
        return segments,False

    def update(self,dt,obstacles,presentation):
        self.segments,connected=self.trace(obstacles)
        if self.won:
            return
        self.elapsed+=dt
        self.charge=self.charge+dt if connected else 0.
        if self.charge>=1.2:
            self.won=True
            self.results.append((self.elapsed,self.turns))
            self.tone(presentation,True)

    def instructions(self,x,z):
        if self.won:
            return ['POWER RESTORED - RELAY COMPLETE',
                    f'Time: {self.elapsed:.1f}s   Rotations: {self.turns}   '+
                    ('R: play again' if self.finished else 'Enter: continue to the next rooftop')]
        index=self.nearest(x,z)
        hint=f'Press E to turn mirror {index+1}.' if index is not None else 'Move closer to a cyan mirror, then press E to turn it.'
        if self.charge:
            hint='The receiver is connected. Keep the beam in place...'
        return [f'Send the amber beam through all {len(self.mirrors)} mirrors into the green receiver.',hint]

    def draw(self,box,x,z):
        from OpenGL import GL as gl
        for px,pz,colour in [( *self.emitter,(.95,.55,.12)),(*self.receiver,(.2,.9,.45) if self.won else (.2,.45,.3))]:
            box(px,.45,pz,.65,.9,.65,colour)
            box(px,1.05,pz,.45,.3,.45,colour)
        near=self.nearest(x,z)
        for i,(mx,mz,orientation) in enumerate(self.mirrors):
            box(mx,.16,mz,.7,.32,.7,(.2,.3,.38))
            box(mx,.65,mz,.12,.8,.12,(.5,.6,.65))
            gl.glPushMatrix()
            gl.glTranslatef(mx,1.05,mz)
            gl.glRotatef(-orientation*45,0,1,0)
            box(0,0,0,1.3,.65,.07,(.4,.95,1) if near==i else (.15,.6,.75))
            gl.glPopMatrix()
        gl.glPushAttrib(gl.GL_ENABLE_BIT|gl.GL_CURRENT_BIT|gl.GL_LINE_BIT)
        gl.glDisable(gl.GL_LIGHTING)
        gl.glLineWidth(3)
        gl.glColor3f(1,.73,.2)
        gl.glBegin(gl.GL_LINES)
        for a,b in self.segments:
            gl.glVertex3f(a[0],1.05,a[1])
            gl.glVertex3f(b[0],1.05,b[1])
        gl.glEnd()
        gl.glPopAttrib()
