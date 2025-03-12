#ffmpeg -r 60 -i "C:\Users\marcu\dontsyncthispls\time paradox\frames\frame%01d.png" -vcodec mpeg4 -y -vb 40M "C:\Users\marcu\dontsyncthispls\time paradox\video.mp4"

import sys
import pygame
import pygame.gfxdraw
import random
from math import sin,cos,pi,sqrt,hypot

random.seed(6942069)

video = True
dohighres = True
rendered = 0
highresscale = 4
folder = r"C:\Users\marcu\dontsyncthispls\time paradox\milky way debug\frames"

class Particle:
    def __init__(self,x,y,z,r,xv,yv,zv):
        self.x = x
        self.y = y
        self.z = z
        self.r = r
        self.xv = xv
        self.yv = yv
        self.zv = zv

    def update(self):
        F = 0.1 / (self.x ** 2 + self.y ** 2 + self.z ** 2)
        self.xv -= self.x * F
        self.yv -= self.y * F
        self.zv -= self.z * F

        self.x += self.xv * 0.1
        self.y += self.yv * 0.1
        self.z += self.zv * 0.1

BLACK = 0x000000
WHITE = 0xffffff

bgstars : list[Particle] = []
particles : list[Particle] = []
for i in range(1000):
    bgstars.append(Particle(random.uniform(-100000,100000),random.uniform(-100000,100000),random.uniform(-100000,100000),100,0,0,0))

for i in range(10000):
    r = sqrt(random.uniform(100,10000))
    if random.uniform(0,1) <= 0.6:
        a = random.uniform(0,pi/6) + (1.230984032948 * pi) * random.randint(0,3) + r / 10
    else:
        a = random.uniform(0,2*pi)
    
    sa = sin(a)
    ca = cos(a)

    particles.append(Particle(r*sin(a),100*random.uniform(-1,1)/r,r*cos(a),random.uniform(0.01,0.1),-cos(a),0.1*random.uniform(-1,1),sin(a)))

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

if not video: pygame.mixer.music.play(start=20)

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

    global minx,miny,maxx,maxy
    minx = min(minx,p[0])
    maxx = max(maxx,p[0])
    miny = min(miny,p[1])
    maxy = max(maxy,p[1])

    c = int((colour & 255) * (width % 1))
    c = c | (c << 8) | (c << 16)

    pygame.draw.aacircle(surface,c,p,int(width)+1)
    pygame.draw.aacircle(surface,colour,p,int(width))

class Camera:
    def __init__(self):
        self.x = 0
        self.y = 10
        self.z = -40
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
    
    def draw(self, p : Particle):
        x,y,z = self.proj(p.x,-p.y,p.z)
        if self.clip(x,y,z,0,0,self.near,0,0,-1): return False
        x = self.zoom * x / z + w2
        y = self.zoom * y / z + h2
        thick = p.r * self.zoom/z

        # if x + thick/2 < 0 or x - thick/2 > w: return False
        # if y + thick/2 < 0 or y - thick/2 > h: return False

        bright = int(255 * (1 if z <= 50000 else 0 if z >= 100000 else (100000 - z) / 50000))
        colour = bright | (bright << 8) | (bright << 16)
        drawpoint(highres if dohighres else screen, colour, (x,y), thick)

    def update(self,t):
        self.xa = -pi/12 + 0.03 * t
        self.ya = 0.2 * t

        if t <= 5:
            self.za = -pi/10 + (pi/16 + pi/10) * sin(pi * t / 10)
            self.calc()
            dist = 2000 * (1 + (t/5-1)**5) - 2120
            self.x = self.dx * dist
            self.y = self.dy * dist
            self.z = self.dz * dist
        elif t <= 8:
            self.za = pi/16 + 0.005 * (t - 5) ** 5
            self.calc()
            dist = -120
            self.x = self.dx * dist
            self.y = self.dy * dist
            self.z = self.dz * dist
        # else:
        #     print("\n".join([x + " = " + repr(y) for x,y in vars(camera).items()]))

        self.calc()
    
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
                #print("\n".join([x + " = " + repr(y) for x,y in vars(camera).items()]))
                pygame.quit()
                sys.exit()
            elif event.key == pygame.K_BACKQUOTE:
                paused = not paused
            elif event.key == pygame.K_RETURN:
                t += 1/60

    if scene == 0:
        if t >= 8:
            particles = []
            scene = 1

    screen.fill(BLACK)
    if dohighres: highres.fill(BLACK)

    keys = pygame.key.get_pressed()
    camera.x += (keys[pygame.K_d] - keys[pygame.K_a]) * camera.cy + (keys[pygame.K_w] - keys[pygame.K_s]) * camera.sy
    camera.y += keys[pygame.K_SPACE] - keys[pygame.K_LSHIFT]
    camera.z += (keys[pygame.K_w] - keys[pygame.K_s]) * camera.cy - (keys[pygame.K_d] - keys[pygame.K_a]) * camera.sy
    # camera.xa += 0.01 * (keys[pygame.K_UP] - keys[pygame.K_DOWN])
    # camera.ya += 0.01 * (keys[pygame.K_RIGHT] - keys[pygame.K_LEFT])
    # camera.za += 0.01 * (keys[pygame.K_e] - keys[pygame.K_q])
    mx,my = pygame.mouse.get_pos()
    pygame.mouse.set_pos((w2,h2))
    cx = w2 - mx
    cy = h2 - my
    camera.xa += cy * 0.005
    camera.ya += -cx * 0.005

    camera.update(t)

    for particle in bgstars:
        camera.draw(particle)

    if scene == 0:
        minx = w*highresscale+1
        miny = h*highresscale+1
        maxx = maxy = -1

        for particle in particles:
            particle.update()
            camera.draw(particle)

        pygame.draw.rect(highres,(0,255,0),(minx,miny,maxx-minx,maxy-miny),width=5)
        text = font.render("OBJ3. M1LKY W4Y " + "".join(map(chr,random.choices(range(33,127),k=10))),True,(0,255,0))
        highres.blit(text,(minx,miny-text.get_height()))

    if dohighres: pygame.transform.smoothscale(highres,(w,h),screen)
    pygame.display.flip()

    if video and framenum >= rendered:
        pygame.image.save(screen,f"{folder}\\frame{framenum}.png")
    
    framenum += 1