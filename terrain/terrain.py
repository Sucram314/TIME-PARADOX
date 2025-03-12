#ffmpeg -r 60 -i "C:\Users\marcu\dontsyncthispls\time paradox\frames\frame%01d.png" -vcodec mpeg4 -y -vb 40M "C:\Users\marcu\dontsyncthispls\time paradox\video.mp4"

import sys
import pygame
import pygame.gfxdraw
import random
from math import sin,cos,pi,sqrt,hypot
from functools import reduce,lru_cache

random.seed(6942069)

video = False
rendered = 0
highresscale = 4
folder = r"C:\Users\marcu\dontsyncthispls\time paradox\terrain\frames"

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

pygame.init()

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

if not video: pygame.mixer.music.play(start=36)

framenum = 0

clock = pygame.time.Clock()
t = 0
scene = 0

MOD = (1 << 64)
CONST = 6283185307179586543
def hash(x : int):
    x = x * CONST % MOD
    return (((x << 56) & 0xff00000000000000) |
            ((x << 40) & 0x00ff000000000000) |
            ((x << 24) & 0x0000ff0000000000) |
            ((x <<  8) & 0x000000ff00000000) |
            ((x >>  8) & 0x00000000ff000000) |
            ((x >> 24) & 0x0000000000ff0000) |
            ((x >> 40) & 0x000000000000ff00) |
            ((x >> 56) & 0x00000000000000ff))

def combine(x,y):
    return x ^ ((((y + 29847458893032750101) % MOD + (x << 6) % MOD) % MOD + (x >> 2)) % MOD)

def hashall(*args):
    return reduce(combine,map(hash,args))

SEED = 0
def rand_gradient(freq,x,y):
    ang = 2 * pi * (hashall(SEED,freq,x,y) / MOD)
    return cos(ang),sin(ang)

def dot(freq,x0,y0,x,y):
    gx,gy = rand_gradient(freq,x0,y0)
    return (x - x0) * gx + (y - y0) * gy

def interpolate(a,b,t):
    return a + (b - a) * (6 * t**5 - 15 * t**4 + 10 * t**3)

@lru_cache(maxsize=None)
def noise(x,y,scale=100,resolution=5):
    res = 0
    x /= (1 + sqrt(5)) * 10
    y /= (1 + sqrt(5)) * 10
    
    for freq in range(resolution):
        sz = 1 / (2 ** freq)

        X = x / sz
        Y = y / sz

        x0 = int(x // sz)
        y0 = int(y // sz)
        x1 = x0 + 1
        y1 = y0 + 1

        sx = X - x0
        sy = Y - y0

        p = dot(freq,x0,y0,X,Y)
        q = dot(freq,x1,y0,X,Y)
        r = interpolate(p,q,sx)

        p = dot(freq,x0,y1,X,Y)
        q = dot(freq,x1,y1,X,Y)
        s = interpolate(p,q,sx)

        res += interpolate(r,s,sy) * scale * sz

    return res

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

origin = (0,0,0)
direction = 0

class Camera:
    def __init__(self):
        self.x = 0
        self.y = 0
        self.z = 0
        self.xa = 0
        self.ya = -0.81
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

        # cx = y1*z2 - y2*z1
        # cy = z1*x2 - z2*x1
        # cz = x1*y2 - x2*y1
        # dist = hypot(cx,cy,cz) / hypot(x1-x2,y1-y2,z1-z2)
        dist = hypot(x1+x2,y1+y2,z1+z2)/4
        thick = self.zoom * width / dist
        bright = int(255 * (1 if dist <= 80 else 0 if dist >= 160 else (160 - dist) / 80))
        colour = bright | (bright << 8) | (bright << 16)

        aaline(highres, colour, (p1x, p1y), (p2x, p2y), thick)
        return True

    def update(self,t):
        if paused: 
            self.calc()
            return
        
        if bruh == 8:
            self.ya = -0.81 + 0.3 * (1.25 * (t - 14)) ** 2
            self.xa = -0.1 * (1.25 * (t - 14))
            self.calc()

            self.x = origin[0] + (t - 14) * sin(-0.81) * 50
            self.y = origin[1] + 50 * (1.25 * (t - 14)) ** 2
            self.z = origin[2] + (t - 14) * cos(-0.81) * 50

            return
        
        self.calc()
        self.x = origin[0] + (t - nextswitch + 2) * self.dx * 50
        self.y = origin[1]
        self.z = origin[2] + (t - nextswitch + 2) * self.dz * 50
    
camera = Camera()

nextswitch = 0
bruh = 0
# bruh = 7
# t = 14
mults = [1,1.5069,3.23,4.38,2.898,4.89,2.34,5.123,3.1]
seeds = [0,420,42069,69420,6969420,6942069,42069420,6969696969]
origins = [(-48,32,50),(0,40,0),(-10,0,0),(-50,0,0),(31,41,252),(0,50,0),(0,60,0),(44,15,12)]

mult = 1

paused = False
while 1:
    dt = clock.tick(60)
    if not paused:
        if video: t += 1/60
        else: t += dt/1000

    if t > nextswitch:
        nextswitch += 2
        mult = mults[bruh]
        origin = origins[bruh]
        noise.cache_clear()
        SEED = seeds[bruh]
        bruh += 1
        if bruh == 8:
            nextswitch = 9999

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

    #draw here

    cx = int(camera.x // 10)
    cy = int(camera.z // 10)
    for i in range(cx - 35, cx + 35):
        for j in range(cy - 35, cy + 35):
            camera.drawline(10*(i-1),noise(i-1,j)*mult,10*j,10*i,noise(i,j)*mult,10*j,1/20)
            camera.drawline(10*i,noise(i,j-1)*mult,10*(j-1),10*i,noise(i,j)*mult,10*j,1/20)

    pygame.transform.smoothscale(highres,(w,h),screen)
    pygame.display.flip()

    if video and framenum >= rendered:
        pygame.image.save(screen,f"{folder}\\frame{framenum}.png")
    
    framenum += 1