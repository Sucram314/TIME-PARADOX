#ffmpeg -r 60 -i "C:\Users\marcu\dontsyncthispls\time paradox\frames\frame%01d.png" -vcodec mpeg4 -y -vb 40M "C:\Users\marcu\dontsyncthispls\time paradox\video.mp4"

import sys
import pygame
import pygame.gfxdraw
import random
from math import sin,cos,pi,hypot

random.seed(6942069)

video = True
dohighres = True
rendered = 0
highresscale = 4
folder = r"C:\Users\marcu\dontsyncthispls\time paradox\solar system debug\frames"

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

BLACK = 0x000000
WHITE = 0xffffff

bgstars : list[Particle] = []
for i in range(1000):
    bgstars.append(Particle(random.uniform(-100000,100000),random.uniform(-100000,100000),random.uniform(-100000,100000),100,0,0))

orbits : list[LineGroup] = []
radii = [0.39,0.72,1,1.52,5.2,9.54,19.22,30.06]
finalY = [-4,-3.5,10,8.5,0,0,0,0]
def createfunc(x):
    return lambda l,t : l if t <= 6.3 else l.shift(0,x,0) if t > 8 else l.shift(0,x * sin(pi*(t-6.3)/3.4), 0)

for radius in radii:
    radius *= 100
    orbit : list[Line] = []
    pre = [0,0,radius]
    for i in range(1,51):
        ang = 2 * pi * i / 50
        dx = sin(-ang)
        dy = cos(-ang)
        cur = [dx * radius, 0, dy * radius]
        orbit.append(Line(pre,cur,1/20,WHITE))
        pre = cur[:]
    orbits.append(LineGroup(orbit,createfunc(finalY.pop(0))))

orbitalt = 392375
diameters = [0.383,0.949,1,0.532,11.21,9.45,4.01,3.88]
orbitalperiod = [88.0,224.7,365.2,687.0,4331,10747,30589,59800,90560]
planets : list[Particle] = []
for i in range(len(diameters)):
    planets.append(Particle(0,0,0,diameters[i]/2*10,radii[i],orbitalperiod[i]))
    planets[-1].update(orbitalt)

pygame.init()

font = pygame.font.Font(r"C:\Users\marcu\dontsyncthispls\time paradox\Consolas.ttf",96)

music = pygame.mixer.music.load(r"C:\Users\marcu\OneDrive\Music\T I M E P A R A D O X.wav")
w = 1920
h = 1080
w2 = w//2
h2 = h//2
screen = pygame.display.set_mode((w,h))
pygame.mouse.set_visible(False)
pygame.mouse.set_pos((w2,h2))
if dohighres: highres = pygame.surface.Surface((w*highresscale,h*highresscale))

if not video: pygame.mixer.music.play(start=28)

framenum = 0

clock = pygame.time.Clock()
t = 0
scene = 0

minx = w*highresscale+1
miny = h*highresscale+1
maxx = maxy = -1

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

    global minx,miny,maxx,maxy
    minx = min(minx,p1[0])
    maxx = max(maxx,p1[0])
    miny = min(miny,p1[1])
    maxy = max(maxy,p1[1])
    maxx = max(maxx,p2[0])
    minx = min(minx,p2[0])
    miny = min(miny,p2[1])
    maxy = max(maxy,p2[1])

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
        self.x = 0
        self.y = 10000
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
    
    def drawline(self,x1,y1,z1,x2,y2,z2,width,colour=WHITE):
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

        thick = 2 * self.zoom * width/(z1 + z2)

        aaline(highres if dohighres else screen, colour, (p1x, p1y), (p2x, p2y), thick)
        return True

    def update(self,t):
        if t <= 3:
            self.ya = 0.2 * t
        elif t <= 5:
            self.ya = 0.6 + 1.2 * (t - 3) - 4/pi * sin(pi*(t - 3)/4)
        elif t <= 8:
            t0 = (t - 5) / 3
            self.ya = (3 - 4/pi) * (2*t0**3 - 3*t0**2 + 1) + 3*1.2*(t0**3 - 2*t0**2 + t0) + 2*pi*(-2*t0**3 + 3*t0**2)
        # else:
        #     self.ya = 0
        
        if t <= 3:
            self.xa = -0.005*(t-3)**5 - 1.215
        elif t <= 8:
            self.xa = -1.215 + (1.215 * (1 - cos(pi * (t - 3) / 5))) / 2
        # else:
        #     self.xa = 0

        if t <= 8:
            self.y = (10 * t / 8 - 10) ** 4

        if t > 7:
            if t <= 8:
                self.x = 500 * (2 / pi * (1 - cos(pi * (t - 7) / 2)))
            # else:
            #     self.x = 500 * (t - 8 + 2/pi)

        self.calc()
    
camera = Camera()
prevcam = Camera()
prevcam.x = -119.92217732906006
prevcam.y = 2.6265167769783426
prevcam.z = 3.4311505763698826
prevcam.xa = -0.020449387799149427
prevcam.ya = 1.609
prevcam.za = 1.4052866787054374
prevcam.calc()

# print(camera.proj(*camera.invproj(1,2,3)))
# print(*camera.invproj(1,2,3))
# sys.exit()

for particle in bgstars:
    particle.x, particle.y, particle.z = camera.invproj(*prevcam.proj(particle.x, particle.y, particle.z))

def magic2D_damn_didnt_expect_that_didnt_you(p : Particle):
    x,y,z = camera.proj(p.x,p.y,p.z)
    if camera.clip(x,y,z,0,0,camera.near,0,0,-1): return None
    x = camera.zoom * x / z + w2
    y = camera.zoom * y / z + h2
    thick = p.r * camera.zoom/z
    if x + thick/2 < -w or x - thick/2 > w*2: return None
    if y + thick/2 < -h or y - thick/2 > h*2: return None
    bright = int(255 * (1 if z <= 50000 else 0 if z >= 100000 else (100000 - z) / 50000))
    colour = bright | (bright << 8) | (bright << 16)
    return Particle2D(x,y,thick,random.uniform(-20,20),random.uniform(-20,5),colour)

paused = False
nexevent = 0
rands = random.sample(range(8),2)
while 1:
    dt = clock.tick(60)
    if not paused:
        if video: t += 1/60
        else: t += dt/1000

    if scene == 0:
        if t > 6.3:
            scene = 1
            for orbit in orbits:
                orbit.lines = orbit.lines[:35]
                l = orbit.lines[0]
                p = l.p1
                for i in range(25):
                    orbit.lines.append(Line([p[0]+100*i,p[1],p[2]],[p[0]+100*(i+1),p[1],p[2]],l.thickness,WHITE))
            #bgstars = [p for p in map(magic2D_damn_didnt_expect_that_didnt_you,bgstars) if p is not None] this effect can wait
            #turn orbit lines into staff lines!!!!???

    if len(planets) == 8 and t > 6:
        planets.pop(4)

    if t > 6.4:
        planets = []

    if scene == 1:
        if t > 8:
            scene = 2
            bgstars = [p for p in map(magic2D_damn_didnt_expect_that_didnt_you,bgstars) if p is not None]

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

    if scene <= 1:
        for particle in bgstars:
            camera.draw(particle)
    else:
        for particle2d in bgstars:
            particle2d.update()
            particle2d.draw()

    if scene <= 1:
        if t >= nexevent:
            nexevent += random.uniform(0.02,0.1)
            rands = random.sample(range(8),2)

        num = 0
        for orbit in orbits:
            minx = w*highresscale+1
            miny = h*highresscale+1
            maxx = maxy = -1
            for line in orbit.get_lines(t):
                camera.drawline(*line.p1,*line.p2,line.thickness,line.colour)

            if num in rands:
                pygame.draw.rect(highres,(0,255,0),(minx,miny,maxx-minx,maxy-miny),width=2)
                text = font.render(f"ORBIT{num} " + "".join(map(chr,random.choices(range(33,127),k=7))),True,(0,255,0))
                highres.blit(text,(maxx-text.get_width(),miny-text.get_height()))
            num += 1

    if scene <= 1:
        orbitalt = 392375 + t * 100
        for planet in planets:
            planet.update(orbitalt)
            camera.draw(planet)

    if dohighres: pygame.transform.smoothscale(highres,(w,h),screen)
    pygame.display.flip()

    if video and framenum >= rendered:
        pygame.image.save(screen,f"{folder}\\frame{framenum}.png")
    
    framenum += 1