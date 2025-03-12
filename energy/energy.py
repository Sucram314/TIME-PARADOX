import pygame,sys
import pygame.gfxdraw
from math import pi,sin,cos
import random
random.seed(69420)

video = True
folder = r"C:\Users\marcu\dontsyncthispls\time paradox\energy\frames"

BLACK = 0x000000
WHITE = 0xffffff

pygame.init()

music = pygame.mixer.music.load(r"C:\Users\marcu\OneDrive\Music\T I M E P A R A D O X.wav")
w = 1920
h = 1080
w2 = w//2
h2 = h//2
screen = pygame.display.set_mode((w,h))

if not video: pygame.mixer.music.play(start=120)

framenum = 0

clock = pygame.time.Clock()
t = 0
scene = 0

paused = False

class Particle:
    def __init__(self,x,y,r):
        self.x = x
        self.y = y
        self.r = r

        self.xv = 0
        self.yv = 0

        self.xa = (w2 - x) / (5 * self.r)
        self.ya = (h2 - y) / (5 * self.r)

    def update(self):
        self.xv += self.xa
        self.yv += self.ya

        self.x += self.xv
        self.y += self.yv

        if (self.x > w2) ^ (self.xa < 0): return False
        if (self.y > h2) ^ (self.ya < 0): return False
        return True
    
    def draw(self):
        pygame.draw.circle(screen,WHITE,(self.x,self.y),self.r)

particles : list[Particle] = []

for i in range(20):
    ang = random.uniform(0,2*pi)
    particles.append(Particle(1500*cos(ang)+w2,1500*sin(ang)+h2,random.uniform(1,20)))

    for p in particles:
        p.update()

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

    ang = random.uniform(0,2*pi)
    particles.append(Particle(1500*cos(ang)+w2,1500*sin(ang)+h2,random.uniform(1,50)))

    c = min(255,round(255 * t / 2))
    screen.fill(c | (c << 8) | (c << 16))

    #draw

    particles = [p for p in particles if p.update()]
    for p in particles:
        p.draw()


    R = 10 + round(200*t**3)

    pygame.draw.circle(screen,WHITE,(w2,h2),R)
    pygame.gfxdraw.aacircle(screen,w2,h2,R,(255,255,255))

    for i in range(15):
        glow = pygame.surface.Surface((w,h))
        pygame.draw.circle(glow,0x0f0f0f,(w2,h2),R+i*3)
        screen.blit(glow,(0,0),special_flags=pygame.BLEND_RGB_ADD)

    pygame.display.flip()

    if video:
        pygame.image.save(screen,f"{folder}\\frame{framenum}.png")
    
    framenum += 1