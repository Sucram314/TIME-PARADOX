#ffmpeg -r 60 -i "C:\Users\marcu\dontsyncthispls\time paradox\frames\frame%01d.png" -vcodec mpeg4 -y -vb 40M "C:\Users\marcu\dontsyncthispls\time paradox\video.mp4"

import sys
import pygame
import pygame.gfxdraw
import random
from math import sin,cos,pi,hypot,sqrt

random.seed(6942069)

video = True
dohighres = True
rendered = 0
highresscale = 4
folder = r"C:\Users\marcu\dontsyncthispls\time paradox\strings\frames"

class Particle:
    def __init__(self,x,y,z,r,R,d):
        self.x = x
        self.y = y
        self.z = z
        self.r = r
        self.R = R
        self.d = d

    def update(self,t):
        t0 = t / self.d
        self.x = cos(t0) * self.R * 100
        self.z = sin(t0) * self.R * 100

class Particle2D:
    def __init__(self,x,y,r,xv,yv,col):
        self.x = x
        self.y = y
        self.r = r
        self.xv = xv
        self.yv = yv
        self.col = col

    def update(self):
        self.yv -= 0.5
        self.x += self.xv
        self.y += self.yv

    def draw(self):
        drawpoint(highres if dohighres else screen, self.col, (self.x,self.y), self.r)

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
    
class LineGroup:
    def __init__(self,lines : list[Line],func):
        self.lines : list[Line] = lines
        self.func = func

    def get_lines(self,t):
        return (self.func(line,t) for line in self.lines)
    
def ellipse(surf,col,x,y,w,h):
    if dohighres:
        x *= highresscale
        y *= highresscale
        w *= highresscale
        h *= highresscale

    pygame.draw.ellipse(surf, col, (x,y,w,h))

def polygon(surf,colour,points):
    if dohighres:
        points = list(map(lambda x:(x[0]*highresscale,x[1]*highresscale), points))

    colour = ((colour >> 16) & 255, (colour >> 8) & 255, colour & 255)
    pygame.gfxdraw.filled_polygon(surf, points, colour)
    pygame.gfxdraw.aapolygon(surf, points, colour)

tailpoints = [(0.0, 0.0), (0.01663, -0.23533), (0.06347, -0.44925), (0.13591, -0.64482), (0.22936, -0.8251), (0.33922, -0.99316), (0.46089, -1.15204), (0.58978, -1.3048), (0.72128, -1.45451), (0.8508, -1.60423), (0.97375, -1.757), (1.08552, -1.91589), (1.18152, -2.08397), (1.25715, -2.26428), (1.30781, -2.45988), (1.32891, -2.67384), (1.31584, -2.90922), (1.26401, -3.16906), (1.16883, -3.45643), (1.02569, -3.77439), (0.95143, -3.86935), (1.04509, -3.62777), (1.11275, -3.40089), (1.15619, -3.18837), (1.17717, -2.98984), (1.17746, -2.80496), (1.15883, -2.63337), (1.12306, -2.4747), (1.0719, -2.32862), (1.00712, -2.19475), (0.93051, -2.07275), (0.84382, -1.96226), (0.74883, -1.86292), (0.64731, -1.77438), (0.54102, -1.69628), (0.43173, -1.62827), (0.32121, -1.56999), (0.21124, -1.52109), (0.10358, -1.48121), (0.0, -1.45)]

timescale = 30
class Note:
    def __init__(self,t,pitch,value):
        steps = pitch // 12 * 7 + [0,0,1,1,2,3,3,4,4,5,5,6][pitch % 12]
        self.x = t * timescale * 0.5
        self.y = -7.5 + 1.25 * steps
        self.value = value
        self.up = pitch <= 11
        self.ledger = pitch <= 0 or pitch >= 21
        self.line = 1 - (steps % 2)
        self.measure = (t % 4 == 0)

        self.t = t

    def draw(self,t):
        if t * 2 < self.t: return

        lived = t * 2 - self.t
        if lived >= self.value * 2: return

        c = max(0,int(255 * (1 + cos(pi*lived/(self.value*2)))/2))
        col = c | (c << 8) | (c << 16)

        x = self.x - t * timescale
        y = self.y

        if self.measure:
            camera.drawline(x-5,-5.1,50,x-5,5.1,50,1/5,col,note=True)

        x,y,z = camera.proj(x,y,50)

        x = camera.zoom * x/z + w2
        y = camera.zoom * y/z + h2
        w = 4 * camera.zoom / z
        h = 2.8 * camera.zoom / z

        if z < camera.near: return
        if x + w < 0 or x - w > w2*2: return
        if y + h < 0 or y - h > h2*2: return

        ellipse(notesurf,col,x-w/2,y-h/2,w,h)

        thick = camera.zoom*0.5/z
        stemx = x + (w - thick) * (self.up * 2 - 1) / 2
        stemy = y + h*3 * (1 - self.up * 2)
    
        aaline(notesurf, col, (stemx,y), (stemx, stemy), width=thick)

        if self.value == 0.5:
            cx = stemx + thick/2
            cy = stemy

            func = lambda x:(x[0] * 2 * camera.zoom/z + cx, -x[1] * 2 * camera.zoom/z + cy)
            polygon(notesurf, col, list(map(func,tailpoints)))
        elif self.value == 1:
            pass
        elif self.value == 1.5:
            doty = y-h/6 - camera.zoom * self.line * 1.25 / z
            ellipse(notesurf,col,x+w*2/3,doty,h/3,h/3)
        elif self.value == 2:
            ellipse(notesurf,BLACK,x-0.8*w/2,y-0.8*h/2,0.8*w,0.8*h)

        if self.ledger:
            aaline(notesurf, col, (x-w*2/3,y), (x+w*2/3,y), camera.zoom * 0.3/z)

notes : list[Note] = []
notes.append(Note(0,11,1.5))
notes.append(Note(1.5,6,0.5))
notes.append(Note(2,13,1))
notes.append(Note(3,14,1))

notes.append(Note(4,11,1.5))
notes.append(Note(5.5,7,0.5))
notes.append(Note(6,13,1))
notes.append(Note(7,14,1))

notes.append(Note(8,16,1))
notes.append(Note(9,11,1))
notes.append(Note(10,14,1))
notes.append(Note(11,18,1))

notes.append(Note(12,16,1))
notes.append(Note(13,14,1))
notes.append(Note(14,13,1))
notes.append(Note(15,9,1))

notes.append(Note(16,11,1.5))
notes.append(Note(17.5,6,0.5))
notes.append(Note(18,13,1))
notes.append(Note(19,14,1))

notes.append(Note(20,11,1.5))
notes.append(Note(21.5,7,0.5))
notes.append(Note(22,13,1))
notes.append(Note(23,14,1))

notes.append(Note(24,16,1.5))
notes.append(Note(25.5,11,0.5))
notes.append(Note(26,14,1))
notes.append(Note(27,18,1))

notes.append(Note(28,16,2))
notes.append(Note(30,22,2))

BLACK = 0x000000
WHITE = 0xffffff

staff : list[Line] = []
ys = [-50.02832803227892, -25.5, -0.029018710509092216, 27.5, 51.25014190337299]
cols = [0xffffff,0xa6a6a6,0x606060,0x606060,0x606060]
for i in range(5):
    y = ys[i] / 10
    staff.append(Line([-1000,y,50],[1000,y,50],1/10,cols[i]))

pygame.init()

music = pygame.mixer.music.load(r"C:\Users\marcu\OneDrive\Music\T I M E P A R A D O X.wav")
w = 1920
h = 1080
w2 = w//2
h2 = h//2
screen = pygame.display.set_mode((w,h))
pygame.mouse.set_visible(False)
pygame.mouse.set_pos((w2,h2))
if dohighres: 
    highres = pygame.surface.Surface((w*highresscale,h*highresscale))
    highres.convert()
notesurf = pygame.surface.Surface((w*highresscale,h*highresscale) if dohighres else (w,h))
notesurf.convert()
screen.convert()


if not video: pygame.mixer.music.play(start=36)

framenum = 1

clock = pygame.time.Clock()
t = 0
scene = 0

def drawpoint(surface, colour, p, width):
    if dohighres:
        p = (p[0] * highresscale, p[1] * highresscale)
        width *= highresscale

    c = int((colour & 255) * (width % 1))
    c = c | (c << 8) | (c << 16)

    pygame.draw.aacircle(surface,c,p,int(width)+1)
    pygame.draw.aacircle(surface,colour,p,int(width))

def aaline(surface, colour, p1, p2, width):
    if dohighres:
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

class Camera:
    def __init__(self):
        self.x = -10
        self.y = 0
        self.z = 0
        self.xa = 0
        self.ya = 0
        self.za = 0
        self.near = 0.1
        self.zoom = 500
        self.calc()

    def calc(self):
        self.sx = sin(self.xa)
        self.cx = cos(self.xa)
        self.sy = sin(self.ya)
        self.cy = cos(self.ya)
        self.sz = sin(self.za)
        self.cz = cos(self.za)
        self.dx = self.cx * self.sy
        self.dy = self.sx
        self.dz = self.cx * self.cy

    def proj(self,x,y,z):
        x -= self.x
        y = -y + self.y
        z -= self.z

        dx = self.cy * (self.sz * y + self.cz * x) - self.sy * z
        dy = self.sx * (self.cy * z + self.sy * (self.sz * y + self.cz * x)) + self.cx * (self.cz * y - self.sz * x)
        dz = self.cx * (self.cy * z + self.sy * (self.sz * y + self.cz * x)) - self.sx * (self.cz * y - self.sz * x)

        return dx,dy,dz
    
    def invproj(self,x,y,z):
        dx = self.cz * (self.cy * x + self.sy * (self.sx * y + self.cx * z)) - self.sz * (self.cx * y - self.sx * z)
        dy = self.sz * (self.cy * x + self.sy * (self.sx * y + self.cx * z)) + self.cz * (self.cx * y - self.sx * z)
        dz = self.cy * (self.sx * y + self.cx * z) - self.sy * x

        dx += self.x
        dy = -dy + self.y
        dz += self.z

        return dx,dy,dz
    
    def clip(self,x1,y1,z1,px,py,pz,nx,ny,nz):
        dpp = px * nx + py * ny + pz * nz
        dp1 = x1 * nx + y1 * ny + z1 * nz
        return dp1 > dpp
    
    def draw(self, p : Particle):
        x,y,z = self.proj(p.x,p.y,p.z)
        if self.clip(x,y,z,0,0,self.near,0,0,-1): return False
        x = self.zoom * x / z + w2
        y = self.zoom * y / z + h2
        thick = p.r * self.zoom/z

        # if x + thick/2 < 0 or x - thick/2 > w: return False
        # if y + thick/2 < 0 or y - thick/2 > h: return False

        bright = int(255 * (1 if z <= 50000 else 0 if z >= 100000 else (100000 - z) / 50000))
        colour = bright | (bright << 8) | (bright << 16)
        drawpoint(highres if dohighres else screen, colour, (x,y), thick)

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
    
    def drawline(self,x1,y1,z1,x2,y2,z2,width,colour=WHITE,note=False):
        x1,y1,z1 = self.proj(x1,y1,z1)
        x2,y2,z2 = self.proj(x2,y2,z2)

        x1,y1,z1,x2,y2,z2 = self.clipline(x1,y1,z1,x2,y2,z2,0,0,self.near,0,0,-1)
        if x1 != x1: return False

        p1x = self.zoom * x1/z1 + w2
        p1y = self.zoom * y1/z1 + h2
        p2x = self.zoom * x2/z2 + w2
        p2y = self.zoom * y2/z2 + h2

        p1x,p1y,_,p2x,p2y,_ = self.clipline(p1x,p1y,0,p2x,p2y,0,0,0,0,-1,0,0)
        if p1x != p1x: return False
        p1x,p1y,_,p2x,p2y,_ = self.clipline(p1x,p1y,0,p2x,p2y,0,0,0,0,0,-1,0)
        if p1x != p1x: return False
        p1x,p1y,_,p2x,p2y,_ = self.clipline(p1x,p1y,0,p2x,p2y,0,w,h,0,1,0,0)
        if p1x != p1x: return False
        p1x,p1y,_,p2x,p2y,_ = self.clipline(p1x,p1y,0,p2x,p2y,0,w,h,0,0,1,0)
        if p1x != p1x: return False

        cx = y1*z2 - y2*z1
        cy = z1*x2 - z2*x1
        cz = x1*y2 - x2*y1
        dist = hypot(cx,cy,cz) / hypot(x1-x2,y1-y2,z1-z2)
        thick = 2 * self.zoom * width/dist

        aaline(notesurf if note else highres if dohighres else screen, colour, (p1x, p1y), (p2x, p2y), thick)
        return True

    def update(self,t):
        if t <= 14:
            self.z = 30 * (1 - cos(pi * t / 14)) / 2
        elif t <= 16:
            self.z = 30 * (1 + cos(pi * (t - 14) / 2)) / 2
        else:
            self.z = 0

        if t <= 14:
            self.ya = 0.03 * t
        elif t <= 16:
            self.ya = 0.42 * (1 + cos(pi*(t-14)/2)) / 2
        else:
            self.ya = 0

        if t <= 14:
            pass
        else:
            self.y = 60 * ((t - 14) / 2)**3

        self.calc()
    
camera = Camera()

paused = False
while 1:
    dt = clock.tick(60)
    if not paused:
        if video: t += 1/60
        else: t += dt/1000

    #do funny scene updates here

    for event in pygame.event.get():
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                #print("\n".join([x + " = " + repr(y) for x,y in vars(camera).items()]))
                pygame.quit()
                sys.exit()
            elif event.key == pygame.K_BACKQUOTE:
                paused = not paused
            elif event.key == pygame.K_RETURN:
                t += 1/60

    screen.fill(BLACK)
    notesurf.fill(BLACK)
    if dohighres: highres.fill(BLACK)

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

    for staffline in staff:
        if staffline.colour != WHITE: 
            c = (staffline.colour & 255) + 1
            staffline.colour = c | (c << 8) | (c << 16)

        camera.drawline(*staffline.p1,*staffline.p2,staffline.thickness,staffline.colour)

    for note in notes:
        note.draw(t)

    if dohighres: highres.blit(notesurf,(0,0),special_flags=pygame.BLEND_ADD)
    else: screen.blit(notesurf,(0,0),special_flags=pygame.BLEND_ADD)

    if dohighres: pygame.transform.smoothscale(highres,(w,h),screen)
    pygame.display.flip()

    if video and framenum >= rendered:
        pygame.image.save(screen,f"{folder}\\frame{framenum}.png")
    
    framenum += 1