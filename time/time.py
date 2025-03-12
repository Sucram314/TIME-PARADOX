#ffmpeg -r 60 -i "C:\Users\marcu\dontsyncthispls\time paradox\frames\frame%01d.png" -vcodec mpeg4 -y -vb 40M "C:\Users\marcu\dontsyncthispls\time paradox\video.mp4"

import sys
import pygame
import pygame.gfxdraw
import random
from math import sin,cos,pi,sqrt,hypot

random.seed(6942069)

video = True
rendered = 0
highresscale = 4
folder = r"C:\Users\marcu\dontsyncthispls\time paradox\time\frames"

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

gears = []

class Gear:
    def __init__(self,x,y,z,R,r,a,nteeth,teethheight,speed,colour,vertices=None,inner=None,thick=1/10):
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
    def __init__(self,gears : list[Gear],tfunc,transform=None):
        self.gears : list[Gear] = gears
        self.tfunc = tfunc
        self.transform = transform

    def get_lines(self,t):
        t0 = self.tfunc(t)
        if self.transform: return (self.transform(line,t) for gear in self.gears for line in gear.get_lines(t0))
        return (line for gear in self.gears for line in gear.get_lines(t0))

def tfunctick(t):
    t += 40
    t *= 5.05
    return (int(t) + (0 if t%1 <= 0.95 else 20*(t%1 - 0.95))) * -pi/35

geargroups : list[GearGroup] = []

geargroups.append(GearGroup(
    [
        Gear(0,0,20,1000,100,0,50,1,0,0x333333,thick=1/4),
        Gear(0,0,20,90,0,0,0,0,1,0x333333,vertices=[(-1,-1),(-0.5,90),(0.5,90),(1,-1)],thick=1/2),
        Gear(0,0,20,90,0,0,0,0,1/20,0x333333,vertices=[(1,-1),(-80,-1),(-80,1),(1,1)],thick=1/2)
    ],
    tfunctick))

pygame.init()

music = pygame.mixer.music.load(r"C:\Users\marcu\OneDrive\Music\T I M E P A R A D O X.wav")
w = 1920
h = 1080
w2 = w//2
h2 = h//2
screen = pygame.display.set_mode((w,h))
pygame.mouse.set_visible(False)
pygame.mouse.set_pos((w2,h2))
if video: highres = pygame.surface.Surface((w*highresscale,h*highresscale))

if not video: pygame.mixer.music.play(start=135)

framenum = 0

clock = pygame.time.Clock()
t = 0
scene = 0

def aaline(surface, colour, p1, p2, width):
    if video:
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


def smoothstep(t):
    return 0 if t <= 0 else 1 if t >= 1 else 6*t**5-15*t**4+10*t**3

class Camera:
    def __init__(self):
        self.x = 0
        self.y = 0
        self.z = -110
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
        self.dz = self.cx*self.cy

    def proj(self,x,y,z):
        x = x - self.x
        y = y + self.y
        z = z - self.z

        dx = self.cy * (self.sz * y + self.cz * x) - self.sy * z
        dy = self.sx * (self.cy * z + self.sy * (self.sz * y + self.cz * x)) + self.cx * (self.cz * y - self.sz * x)
        dz = self.cx * (self.cy * z + self.sy * (self.sz * y + self.cz * x)) - self.sx * (self.cz * y - self.sz * x)

        return dx,dy,dz
    
    def clip(self,x1,y1,z1,x2,y2,z2,px,py,pz,nx,ny,nz):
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
        y1 = -y1
        y2 = -y2

        x1,y1,z1 = self.proj(x1,y1,z1)
        x2,y2,z2 = self.proj(x2,y2,z2)

        x1,y1,z1,x2,y2,z2 = self.clip(x1,y1,z1,x2,y2,z2,0,0,self.near,0,0,-1)
        if x1 != x1: return

        p1x = self.zoom * x1/z1 + w2
        p1y = self.zoom * y1/z1 + h2
        p2x = self.zoom * x2/z2 + w2
        p2y = self.zoom * y2/z2 + h2

        p1x,p1y,_,p2x,p2y,_ = self.clip(p1x,p1y,0,p2x,p2y,0,0,0,0,-1,0,0)
        if p1x != p1x: return
        p1x,p1y,_,p2x,p2y,_ = self.clip(p1x,p1y,0,p2x,p2y,0,0,0,0,0,-1,0)
        if p1x != p1x: return
        p1x,p1y,_,p2x,p2y,_ = self.clip(p1x,p1y,0,p2x,p2y,0,w,h,0,1,0,0)
        if p1x != p1x: return
        p1x,p1y,_,p2x,p2y,_ = self.clip(p1x,p1y,0,p2x,p2y,0,w,h,0,0,1,0)
        if p1x != p1x: return

        thick = 2 * self.zoom * width/(z1 + z2)
        aaline(highres if video else screen, colour, (p1x, p1y), (p2x, p2y), thick)

    def update(self,t):
        self.y = 0 if t >= 6 else 300 * smoothstep(1 - t/6)
        self.z = -110 - (0 if t >= 6 else 80 * smoothstep(1 - t/6))
        self.calc()
    
camera = Camera()

def lerp(p1,p2,t):
    return (p1[0] + t * (p2[0] - p1[0]), p1[1] + t * (p2[1] - p1[1]), p1[2] + t * (p2[2] - p1[2]))

def magic3D(line : Line):
    p1 = line.p1
    p2 = line.p2
    thick = line.thickness
    
    Z = random.uniform(-20,70)
    t = 1 - Z / camera.z

    c = (camera.x, camera.y, camera.z)
    p1 = lerp(c,p1,t)
    p2 = lerp(c,p2,t)
    thick *= (Z - camera.z) / -camera.z
    return Line(p1,p2,thick,line.colour)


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

    if scene == 0:
        if t > 18:
            scene = 1
            midilines = list(map(magic3D,midilines))
    elif scene == 1:
        if t > 20:
            scene = 2

    screen.fill(BLACK)
    if video: highres.fill(BLACK)

    # keys = pygame.key.get_pressed()
    # camera.x += (keys[pygame.K_d] - keys[pygame.K_a]) * camera.cy + (keys[pygame.K_w] - keys[pygame.K_s]) * camera.sy
    # camera.y += keys[pygame.K_SPACE] - keys[pygame.K_LSHIFT]
    # camera.z += (keys[pygame.K_w] - keys[pygame.K_s]) * camera.cy - (keys[pygame.K_d] - keys[pygame.K_a]) * camera.sy
    # mx,my = pygame.mouse.get_pos()
    # pygame.mouse.set_pos((w2,h2))
    # cx = w2 - mx
    # cy = h2 - my
    # camera.xa += cy * 0.005
    # camera.ya += -cx * 0.005

    camera.update(t)

    if scene <= 1:
        for group in geargroups:
            for line in group.get_lines(t):
                camera.drawline(*line.p1,*line.p2,line.thickness,line.colour)

    if video: pygame.transform.smoothscale(highres,(w,h),screen)
    pygame.display.flip()

    if video and framenum >= rendered:
        pygame.image.save(screen,f"{folder}\\frame{framenum}.png")
    
    framenum += 1