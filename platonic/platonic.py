#ffmpeg -r 60 -i "C:\Users\marcu\dontsyncthispls\time paradox\frames\frame%01d.png" -vcodec mpeg4 -y -vb 40M "C:\Users\marcu\dontsyncthispls\time paradox\video.mp4"

import sys
import pygame
import pygame.gfxdraw
import random
from math import sin,cos,pi,hypot,sqrt

random.seed(6942069)

video = False
dohighres = True
rendered = 0
highresscale = 4
folder = r"C:\Users\marcu\dontsyncthispls\time paradox\platonic\frames"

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
    def __init__(self,p1,p2,thickness=1/50,colour=0xffffff):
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

solids : list[LineGroup] = []

p1 = [.5,.5,.5]
p2 = [.5,-.5,-.5]
p3 = [-.5,.5,-.5]
p4 = [-.5,-.5,.5]
tetrahedron : list[Line] = [Line(p1,p2),Line(p1,p3),Line(p1,p4),Line(p2,p3),Line(p2,p4),Line(p3,p4)]
solids.append(LineGroup(tetrahedron,lambda x,t:x))

cube : list[Line] = []
cube.append(Line([-.5,-.5,-.5],[.5,-.5,-.5]))
cube.append(Line([-.5,-.5,-.5],[-.5,.5,-.5]))
cube.append(Line([-.5,-.5,-.5],[-.5,-.5,.5]))
cube.append(Line([.5,.5,-.5],[.5,-.5,-.5]))
cube.append(Line([.5,.5,-.5],[-.5,.5,-.5]))
cube.append(Line([-.5,.5,.5],[-.5,-.5,.5]))
cube.append(Line([.5,-.5,.5],[.5,-.5,-.5]))
cube.append(Line([-.5,.5,.5],[-.5,.5,-.5]))
cube.append(Line([.5,-.5,.5],[-.5,-.5,.5]))
cube.append(Line([.5,.5,.5],[-.5,.5,.5]))
cube.append(Line([.5,.5,.5],[.5,-.5,.5]))
cube.append(Line([.5,.5,.5],[.5,.5,-.5]))
solids.append(LineGroup(cube,lambda x,t:x))

octahedron : list[Line] = []
p1 = [0,1/sqrt(2),0]
p2 = [0,-1/sqrt(2),0]
octahedron.extend([Line(p1,[.5,0,.5]),Line(p1,[.5,0,-.5]),Line(p1,[-.5,0,-.5]),Line(p1,[-.5,0,.5])])
octahedron.extend([Line(p2,[.5,0,.5]),Line(p2,[.5,0,-.5]),Line(p2,[-.5,0,-.5]),Line(p2,[-.5,0,.5])])
octahedron.extend([Line([.5,0,.5],[-.5,0,.5]),Line([.5,0,.5],[.5,0,-.5]),Line([-.5,0,-.5],[-.5,0,.5]),Line([-.5,0,-.5],[.5,0,-.5])])
solids.append(LineGroup(octahedron,lambda x,t:x))

phi = (1 + sqrt(5)) / 4
ihp = 1 / (1 + sqrt(5))
one = 1 / 2

dodecahedron : list[Line] = []
p1 = [one,one,one]
p2 = [one,one,-one]
p3 = [one,-one,one]
p4 = [one,-one,-one]
p5 = [-one,one,one]
p6 = [-one,one,-one]
p7 = [-one,-one,one]
p8 = [-one,-one,-one]
p9 = [0,phi,ihp]
p10 = [0,phi,-ihp]
p11 = [0,-phi,ihp]
p12 = [0,-phi,-ihp]
p13 = [phi,ihp,0]
p14 = [phi,-ihp,0]
p15 = [-phi,ihp,0]
p16 = [-phi,-ihp,0]
p17 = [ihp,0,phi]
p18 = [-ihp,0,phi]
p19 = [ihp,0,-phi]
p20 = [-ihp,0,-phi]
l = [p1,p2,p3,p4,p5,p6,p7,p8,p9,p10,p11,p12,p13,p14,p15,p16,p17,p18,p19,p20]
dist = hypot(p1[0]-p9[0],p1[1]-p9[1],p1[2]-p9[2])
for a in range(19):
    i = l[a]
    for b in range(a+1,20):
        j = l[b]
        if abs(hypot(i[0]-j[0],i[1]-j[1],i[2]-j[2]) - dist) <= 1e-5:
            dodecahedron.append(Line(i,j))

solids.append(LineGroup(dodecahedron,lambda x,t:x))


icosahedron : list[Line] = []
p1 = [phi,one,0]
p2 = [phi,-one,0]
p3 = [-phi,-one,0]
p4 = [-phi,one,0]

p5 = [one,0,phi]
p6 = [-one,0,phi]
p7 = [-one,0,-phi]
p8 = [one,0,-phi]

p9 = [0,phi,one]
p10= [0,phi,-one]
p11= [0,-phi,-one]
p12= [0,-phi,one]

icosahedron.extend([Line(p1,p2),Line(p1,p5),Line(p1,p8),Line(p1,p9),Line(p1,p10)])
icosahedron.extend([Line(p2,p5),Line(p2,p8),Line(p2,p11),Line(p2,p12)])
icosahedron.extend([Line(p3,p4),Line(p3,p6),Line(p3,p7),Line(p3,p11),Line(p3,p12)])
icosahedron.extend([Line(p4,p6),Line(p4,p7),Line(p4,p9),Line(p4,p10)])
icosahedron.extend([Line(p5,p6),Line(p5,p9),Line(p5,p12)])
icosahedron.extend([Line(p6,p9),Line(p6,p12)])
icosahedron.extend([Line(p7,p8),Line(p7,p10),Line(p7,p11)])
icosahedron.extend([Line(p8,p10),Line(p8,p11)])
icosahedron.extend([Line(p9,p10),Line(p11,p12)])
solids.append(LineGroup(icosahedron,lambda x,t:x))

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
if dohighres: highres = pygame.surface.Surface((w*highresscale,h*highresscale))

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

        # cx = y1*z2 - y2*z1
        # cy = z1*x2 - z2*x1
        # cz = x1*y2 - x2*y1
        # dist = hypot(cx,cy,cz) / hypot(x1-x2,y1-y2,z1-z2)
        thick = 2 * self.zoom * width/(z1 + z2)

        aaline(highres if dohighres else screen, colour, (p1x, p1y), (p2x, p2y), thick)
        return True

    def update(self,t):
        #self.calc()
        self.xa = t * 2
        self.ya = t * pi

        self.calc()

        dist = -2
        self.x = self.dx * dist
        self.y = self.dy * dist
        self.z = self.dz * dist
    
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


    for line in solids[[0,1,2,3,4,4,1,0,2,3,4,4,2,3,4,4][int(t)]].get_lines(t):
        camera.drawline(*line.p1,*line.p2,line.thickness,line.colour)

    if dohighres: pygame.transform.smoothscale(highres,(w,h),screen)
    pygame.display.flip()

    if video and framenum >= rendered:
        pygame.image.save(screen,f"{folder}\\frame{framenum}.png")
    
    framenum += 1