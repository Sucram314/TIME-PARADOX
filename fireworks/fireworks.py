import pygame,sys
import pygame.gfxdraw
from math import hypot,sin,cos
import random

random.seed(69420)

video = True
dohighres = True
rendered = 0
highresscale = 4
folder = r"C:\Users\marcu\dontsyncthispls\time paradox\fireworks\frames"

BLACK = 0x000000
WHITE = 0xffffff

pygame.init()

music = pygame.mixer.music.load(r"C:\Users\marcu\OneDrive\Music\T I M E P A R A D O X.wav")
w = 1920
h = 1080
w2 = w//2
h2 = h//2
screen = pygame.display.set_mode((w,h))
if dohighres: highres = pygame.surface.Surface((w*highresscale,h*highresscale))

if not video: pygame.mixer.music.play(start=116)

framenum = 0

clock = pygame.time.Clock()
t = 0
scene = 0

paused = False

GRAVITY = -0.3

class Particle:
    def __init__(self,x,y,z,xv,yv,zv,lifetime=100,thick=1/2,trail=5):
        self.x = x
        self.y = y
        self.z = z
        self.xv = xv
        self.yv = yv
        self.zv = zv
        self.thick = thick
        
        self.p = [(self.x - i * 0.1, self.y - i * 0.1,self.z - i * 0.1) for i in range(trail)]

        self.lifespan = lifetime
        self.lifetime = lifetime

    def update(self):
        self.yv += GRAVITY

        self.x += self.xv
        self.y += self.yv
        self.z += self.zv

        self.p.append((self.x,self.y,self.z))
        self.p.pop(0)

        self.lifetime -= 1
        return self.lifetime > 0
    
    def draw(self):
        c = int(255 * self.lifetime / self.lifespan)
        c = c | (c << 8) | (c << 16)
        for i in range(1,len(self.p)):
            camera.drawline(*self.p[i],*self.p[i-1],self.thick,c)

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
        self.x = 0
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
    
    def drawline(self,x1,y1,z1,x2,y2,z2,width=1/20,colour=WHITE,draw=True):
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

        if draw: aaline(highres if dohighres else screen, colour, (p1x, p1y), (p2x, p2y), thick)
        return True

    def update(self,t):
        camera.xa = -0.1*t - 0.1
        camera.ya = t

        self.calc()

        camera.x = camera.dx * -300
        camera.y = camera.dy * -300
        camera.z = camera.dz * -300
    
camera = Camera()
pygame.mouse.set_pos((w2,h2))
pygame.mouse.set_visible(False)

particles : list[Particle] = []

def burst():
    x,y,z = random.uniform(-100,100),random.uniform(-20,180),random.uniform(-100,100)

    for _ in range(50):
        particles.append(Particle(x,y,z,random.uniform(-5,5),random.uniform(-6,6),random.uniform(-5,5),lifetime=random.randint(20,120),thick=random.uniform(0.5,0.1)))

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

    if random.uniform(0,1) <= 0.09:
        burst()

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

    screen.fill(BLACK)
    if dohighres: highres.fill(BLACK)

    if not paused: particles = [particle for particle in particles if particle.update()]

    for particle in particles:
        particle.draw()

    if dohighres: pygame.transform.smoothscale(highres,(w,h),screen)
    pygame.display.flip()

    if video:
        pygame.image.save(screen,f"{folder}\\frame{framenum}.png")
    
    framenum += 1