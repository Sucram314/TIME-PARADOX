#ffmpeg -r 60 -i "C:\Users\marcu\dontsyncthispls\time paradox\frames\frame%01d.png" -vcodec mpeg4 -y -vb 40M "C:\Users\marcu\dontsyncthispls\time paradox\video.mp4"

import sys
import pygame
import pygame.gfxdraw
import random
from math import sin,cos,pi,sqrt,hypot
import mido

random.seed(6942069)

video = True
rendered = 0
highresscale = 4
folder = r"C:\Users\marcu\dontsyncthispls\time paradox\interlude\frames"

class Line:
    def __init__(self,p1,p2,thickness,colour):
        self.p1 = p1
        self.p2 = p2
        self.thickness = thickness
        self.colour = colour

    def copy(self):
        return Line(self.p1[:],self.p2[:],self.thickness,self.colour)

    def shift(self,dx,dy,dz):
        new = self.copy()
        new.p1[0] += dx
        new.p2[0] += dx
        new.p1[1] += dy
        new.p2[1] += dy
        new.p1[2] += dz
        new.p2[2] += dz
        return new

BLACK = 0x000000
WHITE = 0xffffff

mid = mido.MidiFile(r"C:\Users\marcu\dontsyncthispls\time paradox\time paradox piano.mid")
note_events = [msg for msg in mid if msg.type == "note_on" or msg.type == "note_off"]

whitewidth = 1
blackwidth = 7/12
timescale = 10 #how long is one second
NUM_WHITE_KEYS = 75
WHITE_NOTES = {0,2,4,5,7,9,11}
OFFSETS = {1:-7/72,3:7/72,6:-7/48,8:0,10:7/48}
linethick = 1/20
pos = []
x = -NUM_WHITE_KEYS * whitewidth / 2
for pitch in range(128):
    if pitch % 12 in WHITE_NOTES:
        pos.append(x)
        x += whitewidth
    else:
        pos.append(x+OFFSETS[pitch % 12]-blackwidth/2)

midilines : list[Line] = []
playing = [0]*128
lastplay = [0]*128
t = 0
for event in note_events:
    t += event.time

    width = whitewidth if event.note % 12 in WHITE_NOTES else blackwidth
    midilines.append(Line([pos[event.note],t * timescale,0],[pos[event.note]+width,t * timescale,0],linethick,WHITE))

    if event.type == "note_on":
        if playing[event.note] == 0: lastplay[event.note] = t
        playing[event.note] += 1
    else:
        playing[event.note] -= 1
        if playing[event.note] == 0:
            midilines.append(Line([pos[event.note],lastplay[event.note] * timescale,0],[pos[event.note],t * timescale,0],linethick,WHITE))
            midilines.append(Line([pos[event.note]+width,lastplay[event.note] * timescale,0],[pos[event.note]+width,t * timescale,0],linethick,WHITE))

gears = []

class Gear:
    def __init__(self,x,y,z,R,r,a,nteeth,teethheight,speed,colour,vertices=None,inner=None,thick=linethick):
        if vertices is None:
            vertices = []
            inner = []
            teethwidth = pi * R / nteeth
            shear = teethheight / 4
            for i in range(nteeth):
                ang = a + (2*pi * i/nteeth)
                dx = sin(ang)
                dy = cos(ang)

                vertices.append([(R-teethheight/2)*dx - (teethwidth + shear)*dy/2, (R-teethheight/2)*dy + (teethwidth + shear)*dx/2])
                vertices.append([(R+teethheight/2)*dx - (teethwidth - shear)*dy/2, (R+teethheight/2)*dy + (teethwidth - shear)*dx/2])
                vertices.append([(R+teethheight/2)*dx + (teethwidth - shear)*dy/2, (R+teethheight/2)*dy - (teethwidth - shear)*dx/2])
                vertices.append([(R-teethheight/2)*dx + (teethwidth + shear)*dy/2, (R-teethheight/2)*dy - (teethwidth + shear)*dx/2])

                if r: inner.append([r*dx,r*dy])

        self.x = x
        self.y = y
        self.z = z
        self.speed = speed
        self.vertices = vertices
        self.inner = inner
        self.colour = colour
        self.thick = thick

    def generate(self,a):
        lines = []
        sa = sin(a)
        ca = cos(a)

        last = self.vertices[-1]
        pre = [self.x + last[0] * ca - last[1] * sa, self.y + last[0] * sa + last[1] * ca, self.z]

        for x,y in self.vertices:
            cur = [self.x + x * ca - y * sa, self.y + x * sa + y * ca, self.z]
            lines.append(Line(pre,cur,self.thick,self.colour))
            pre = cur

        if self.inner:
            last = self.inner[-1]
            pre = [self.x + last[0] * ca - last[1] * sa, self.y + last[0] * sa + last[1] * ca, self.z]
            for x,y in self.inner:
                cur = [self.x + x * ca - y * sa, self.y + x * sa + y * ca, self.z]
                lines.append(Line(pre,cur,self.thick,self.colour))
                pre = cur

        return lines

    def get_lines(self,t) -> list[Line]:
        return self.generate(t * self.speed)
    
class GearGroup:
    def __init__(self,gears : list[Gear],tfunc,transform=None,baselineclip=True):
        self.gears : list[Gear] = gears
        self.tfunc = tfunc
        self.transform = transform
        self.baselineclip = baselineclip

    def get_lines(self,t):
        t0 = self.tfunc(t)
        if self.transform: return (self.transform(line,t) for gear in self.gears for line in gear.get_lines(t0))
        return (line for gear in self.gears for line in gear.get_lines(t0))

def descend(l : Line, t):
    return l.shift(0, -t * 10, 0)

def tfunc0(t):
    return t + 4 * (0 if t <= 4.5 else 1 if t >= 5.5 else (1-cos(pi*(t-4.5)))/2)

def tfunc1(t):
    return -t - 4 * (0 if t <= 5.5 else 1 if t >= 6.5 else (1-cos(pi*(t-5.5)))/2)

def tfunc2(t):
    return t + 8 * (0 if t <= 7 else 1 if t >= 9.5 else (1-cos(pi*(t-7)/2.5))/2)

def tfunc3(t):
    return -t - 5 * (0 if t <= 10 else 1 if t >= 11 else (1-cos(pi*(t-10)))/2)

def tfunc4(t):
    return t + 4 * (0 if t <= 11 else 1 if t >= 12.5 else (1-cos(pi*(t-11)/1.5))/2)

def tfunc5(t):
    return -t - 6 * (0 if t <= 12.5 else 1 if t >= 15 else (1-cos(pi*(t-12.5)/2.5))/2)

def tfunctick(t):
    t -= 3
    t *= 5.05
    return (int(t) + (0 if t%1 <= 0.95 else 20*(t%1 - 0.95))) * -pi/40

def ascend(l : Line, t):
    t -= 3
    if t <= 8.7: return l.shift(0,-100,0)
    if t <= 11.5: return l.shift(0,-50*(cos(pi*(t-8.7)/2.8)+1),0)
    return l

geargroups : list[GearGroup] = []

geargroups.append(GearGroup([
    Gear(0,-20,20,500,100,0,50,1,0,0x222222,thick=1/8),
    Gear(0,-20,20,90,0,0,0,0,1,0x333333,vertices=[(-1,-1),(-0.5,90),(0.5,90),(1,-1)],thick=1/8),
    Gear(0,-20,20,90,0,0,0,0,1/20,0x333333,vertices=[(1,-1),(-80,-1),(-80,1),(1,1)],thick=1/8)
],tfunctick,ascend))

geargroups.append(GearGroup([
    Gear(-20,80,-5,5,0,0,12,2,0.8,0xaaaaaa),
    Gear(-32.3,80,-5,20/3,0,pi/16,16,2,-0.6,0xaaaaaa)
],tfunc0,descend,False))

geargroups.append(GearGroup([
    Gear(30,100,6,8,0,0,20,2,1,0x999999),
    Gear(40.5,89.5,6,6,0,0.05,15,2,-4/3,0x999999)
],tfunc1,descend,True))

geargroups.append(GearGroup([
    Gear(-35,140,20,20,0,0,8,10,0.7,0x888888),
    Gear(-69.5,123,20,15,0,0,6,10,-0.7*4/3,0x888888),
    Gear(-78.5,150.5,20,10,0,0,4,10,1.4,0x888888)
],tfunc2,descend,True))

geargroups.append(GearGroup([
    Gear(40,160,13,15,0,0,25,4,1.2,0x8f8f8f),
    Gear(49.5,187,13,12,0,0,20,4,-1.5,0x8f8f8f)
],tfunc3,descend,True))

geargroups.append(GearGroup([
    Gear(-30,175,-10,7,0,0,6,3,1.3,0xbbbbbb),
    Gear(-32.5,164,-10,7/3,0,-0.5,2,3,-3.9,0xbbbbbb)
],tfunc4,descend,False))

geargroups.append(GearGroup([
    Gear(-50,190,-7,6,0,0,6,2.5,1.1,0xababab),
    Gear(-40.2,193.2,-7,3,0,-0.5,3,2.5,-2.2,0xababab)
],tfunc5,descend,False))

class Particle:
    def __init__(self,x,y,z,xv,yv,zv,lifetime,thick=linethick,colour=WHITE):
        self.x = x
        self.y = y
        self.z = z
        self.xv = xv
        self.yv = yv
        self.zv = zv
        self.lifetime = lifetime
        self.thick = thick
        self.colour = colour
        self.spawntime = t

        self.pre = [(self.x,self.y,self.z)]*5

    def update(self):
        self.yv -= 0.005

        self.x += self.xv
        self.y += self.yv
        self.z += self.zv
        self.pre.pop(0)
        self.pre.append((self.x,self.y,self.z))
        return self if t - self.spawntime <= self.lifetime else None

    def get_lines(self):
        return (Line(self.pre[i-1],self.pre[i],self.thick,self.colour) for i in range(1,len(self.pre)))

particles : list[Particle] = []
particle_probability = 0.2

pygame.init()

font = pygame.font.Font(r"C:\Users\marcu\dontsyncthispls\time paradox\cmunrm.ttf",size=120)
theend = [pygame.transform.scale_by(font.render(c,True,(255,255,255)),highresscale) for c in "THE END?"]
theendwidth = sum(surf.get_width() for surf in theend)
theendheight = font.get_linesize()*highresscale

music = pygame.mixer.music.load(r"C:\Users\marcu\OneDrive\Music\T I M E P A R A D O X.wav")
w = 1920
h = 1080
w2 = w//2
h2 = h//2
screen = pygame.display.set_mode((w,h))
pygame.mouse.set_visible(False)
pygame.mouse.set_pos((w2,h2))
highres = pygame.surface.Surface((w*highresscale,h*highresscale))
baseline = h2 * 7/4

if not video: pygame.mixer.music.play(start=51)

framenum = 0

clock = pygame.time.Clock()
t = 0
scene = 0

def aaline(surface, colour, p1, p2, width):
    p1 = (p1[0] * highresscale, p1[1] * highresscale)
    p2 = (p2[0] * highresscale, p2[1] * highresscale)
    width *= highresscale

    d = (p2[0] - p1[0], p2[1] - p1[1])
    dis = hypot(*d)
    if dis == 0: return
    n = (d[0]/dis, d[1]/dis)
    p = (-n[1], n[0])
    sp = (p[0]*width/2, p[1]*width/2)

    p1_1 = (p1[0] - sp[0], p1[1] - sp[1])
    p1_2 = (p1[0] + sp[0], p1[1] + sp[1])
    p2_1 = (p2[0] - sp[0], p2[1] - sp[1])
    p2_2 = (p2[0] + sp[0], p2[1] + sp[1])

    colour = ((colour >> 16) & 255, (colour >> 8) & 255, colour & 255)
    pygame.gfxdraw.filled_polygon(surface, (p1_1, p1_2, p2_2, p2_1), colour)
    pygame.gfxdraw.aapolygon(surface, (p1_1, p1_2, p2_2, p2_1), colour)

def drawpoint(surface, colour, p, width):
    p = (p[0] * highresscale, p[1] * highresscale)
    width *= highresscale

    c = int((colour & 255) * (width % 1))
    c = c | (c << 8) | (c << 16)

    pygame.draw.aacircle(surface,c,p,int(width)+1)
    pygame.draw.aacircle(surface,colour,p,int(width))

class Camera:
    def __init__(self):
        self.x = 0
        self.y = 0
        self.z = -30
        self.xa = 0
        self.ya = 0
        self.za = 0
        self.near = 0.1
        self.zoom = 500
        self.calc()

        self.y = (baseline - h2) * abs(self.z / self.zoom)

    def calc(self):
        self.sx = sin(self.xa)
        self.cx = cos(self.xa)
        self.sy = sin(self.ya)
        self.cy = cos(self.ya)
        self.sz = sin(self.za)
        self.cz = cos(self.za)
        self.dx = self.cx * self.sy
        self.dy = self.sx
        self.dz = self.cx*self.cy

    def proj(self,x,y,z):
        x = x - self.x
        y = y + self.y
        z = z - self.z

        dx = self.cy * (self.sz * y + self.cz * x) - self.sy * z
        dy = self.sx * (self.cy * z + self.sy * (self.sz * y + self.cz * x)) + self.cx * (self.cz * y - self.sz * x)
        dz = self.cx * (self.cy * z + self.sy * (self.sz * y + self.cz * x)) - self.sx * (self.cz * y - self.sz * x)

        return dx,dy,dz
    
    def clip(self,x1,y1,z1,px,py,pz,nx,ny,nz):
        dpp = px * nx + py * ny + pz * nz
        dp1 = x1 * nx + y1 * ny + z1 * nz
        return dp1 > dpp
    
    def draw(self,x,y,z,r,col=WHITE):
        x,y,z = self.proj(x,-y,z)
        if self.clip(x,y,z,0,0,self.near,0,0,-1): return False
        x = self.zoom * x / z + w2
        y = self.zoom * y / z + h2
        thick = r * self.zoom/z

        # if x + thick/2 < 0 or x - thick/2 > w: return False
        # if y + thick/2 < 0 or y - thick/2 > h: return False

        drawpoint(highres, col, (x,y), thick)
    
    def clipline(self,x1,y1,z1,x2,y2,z2,px,py,pz,nx,ny,nz):
        dpp = px * nx + py * ny + pz * nz
        dp1 = x1 * nx + y1 * ny + z1 * nz
        dp2 = x2 * nx + y2 * ny + z2 * nz
        
        if dp1 <= dpp and dp2 <= dpp: return x1,y1,z1,x2,y2,z2
        if dp1 > dpp and dp2 > dpp: return (float("nan"),)*6

        t = (dpp - dp1) / (dp2 - dp1)
        x = x1 + t * (x2 - x1)
        y = y1 + t * (y2 - y1)
        z = z1 + t * (z2 - z1)

        if dp1 > dpp: return x,y,z,x2,y2,z2
        return x1,y1,z1,x,y,z
    
    def drawline(self,x1,y1,z1,x2,y2,z2,width,colour=WHITE,transformy=False,baselineclip=True):
        if transformy:
            speed = width / linethick
            y1 = y1 - (t + 51) * timescale * speed
            y2 = y2 - (t + 51) * timescale * speed

        y1 = -y1
        y2 = -y2

        if baselineclip and scene <= 1:
            z = -sqrt(self.x**2 + self.y**2 + self.z**2)
            y = (baseline - h2) * abs(z / self.zoom)
            d = sqrt(y**2 + z**2)
            x1,y1,z1,x2,y2,z2 = self.clipline(x1,y1,z1,x2,y2,z2,0,0,0,0,-z/d,-y/d)
            if x1 != x1: return

        x1,y1,z1 = self.proj(x1,y1,z1)
        x2,y2,z2 = self.proj(x2,y2,z2)

        x1,y1,z1,x2,y2,z2 = self.clipline(x1,y1,z1,x2,y2,z2,0,0,self.near,0,0,-1)
        if x1 != x1: return

        p1x = self.zoom * x1/z1 + w2
        p1y = self.zoom * y1/z1 + h2
        p2x = self.zoom * x2/z2 + w2
        p2y = self.zoom * y2/z2 + h2

        p1x,p1y,_,p2x,p2y,_ = self.clipline(p1x,p1y,0,p2x,p2y,0,0,0,0,-1,0,0)
        if p1x != p1x: return
        p1x,p1y,_,p2x,p2y,_ = self.clipline(p1x,p1y,0,p2x,p2y,0,0,0,0,0,-1,0)
        if p1x != p1x: return
        p1x,p1y,_,p2x,p2y,_ = self.clipline(p1x,p1y,0,p2x,p2y,0,w,h,0,1,0,0)
        if p1x != p1x: return
        p1x,p1y,_,p2x,p2y,_ = self.clipline(p1x,p1y,0,p2x,p2y,0,w,h,0,0,1,0)
        if p1x != p1x: return

        thick = 2 * self.zoom * width/(z1 + z2)
        aaline(highres, colour, (p1x, p1y), (p2x, p2y), thick)

    def update(self,t):
        # self.calc()
        # return

        if t <= 5:
            self.z = 20 * cos(pi * t / 18) - 40
            self.y = (baseline - h2) * abs(self.z / self.zoom) - 50 * (1 - sin(pi * t / 10))
        elif t <= 18:
            self.z = 20 * cos(pi * t / 18) - 40
            self.y = (baseline - h2) * abs(self.z / self.zoom)
        
camera = Camera()

paused = False
while 1:
    dt = clock.tick(60)
    if not paused:
        if video: t += 1/60
        else: t += dt/1000

    for event in pygame.event.get():
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                print("\n".join([x + " = " + repr(y) for x,y in vars(camera).items()]))
                pygame.quit()
                sys.exit()
            elif event.key == pygame.K_BACKQUOTE:
                paused = not paused
            elif event.key == pygame.K_RETURN:
                t += 1/60

    screen.fill(BLACK)
    highres.fill(BLACK)

    if paused:
        keys = pygame.key.get_pressed()
        camera.x += (keys[pygame.K_d] - keys[pygame.K_a]) * camera.cy + (keys[pygame.K_w] - keys[pygame.K_s]) * camera.sy
        camera.y += keys[pygame.K_SPACE] - keys[pygame.K_LSHIFT]
        camera.z += (keys[pygame.K_w] - keys[pygame.K_s]) * camera.cy - (keys[pygame.K_d] - keys[pygame.K_a]) * camera.sy
        mx,my = pygame.mouse.get_pos()
        pygame.mouse.set_pos((w2,h2))
        cx = w2 - mx
        cy = h2 - my
        camera.xa += cy * 0.005
        camera.ya += -cx * 0.005

    camera.update(t)

    c = int(255 * (t / 200))
    c = c | (c << 8) | (c << 16)
    
    camera.draw(0,60,20,40,c)
    camera.draw(12,72,20,35,BLACK)

    for group in geargroups:
        for line in group.get_lines(t):
            camera.drawline(*line.p1,*line.p2,line.thickness,line.colour,baselineclip=group.baselineclip)

    for line in midilines:
        camera.drawline(*line.p1,*line.p2,line.thickness,transformy=True)

        if not paused and scene == 0 and min(line.p1[1], line.p2[1]) <= (t + 51) * timescale * line.thickness/linethick <= max(line.p1[1], line.p2[1]):
            particles.append(Particle(line.p1[0]+random.uniform(-0.5,0.5),0,0,random.uniform(-0.1,0.1),random.uniform(0.05,0.15),random.uniform(0,-0.1),random.uniform(0.05,0.1),random.uniform(0.1,0.01),0xeeeeee))

    camera.drawline(-50,0,0,50,0,0,linethick)

    if not paused: particles = [particle for particle in particles if particle.update() is not None]
    for particle in particles:
        for line in particle.get_lines():
            camera.drawline(*line.p1,*line.p2,line.thickness,line.colour)


    x = w*2-theendwidth//2
    for i in range(len(theend)):
        surf = theend[i]

        if t > 19.5 + (i - (i >= 3)) * 0.05:
            highres.blit(surf,(x,h*2-theendheight//2))

        x += surf.get_width()

    pygame.transform.smoothscale(highres,(w,h),screen)
    pygame.display.flip()

    if video and framenum >= rendered:
        pygame.image.save(screen,f"{folder}\\frame{framenum}.png")
    
    framenum += 1