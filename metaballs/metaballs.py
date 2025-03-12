import sys
from math import hypot
import random
import pygame

folder = r"C:\Users\marcu\dontsyncthispls\time paradox\metaballs\frames"

random.seed(69420)

pygame.init()

FRAMES = 60
video = False

num = 15
div = 10

clock = pygame.time.Clock()

width = 1920
height = 1080
screen = pygame.display.set_mode([width,height],pygame.NOFRAME)

table = (( ),((3,4),),((2,3),),((2,4),),((1,2),),((4,1),(2,3)),((1,3),),((4,1),),((4,1),),((1,3),),((1,2),(3,4)),((1,2),),((2,4),),((2,3),),((3,4),),( ))

class Metaball:
    def __init__(self):
        self.r = random.randint(10,40)
        self.x = random.randint(self.r,width-self.r)
        self.y = random.randint(self.r,height-self.r)
        self.xv = random.randint(5,15)*(random.randint(0,1)*2-1)
        self.yv = random.randint(5,15)*(random.randint(0,1)*2-1)

    def update(self,dt):
        self.x += self.xv*dt*40
        self.y += self.yv*dt*40

        if self.x > width-self.r or self.x < self.r:
            self.xv *= -1
            self.x = max(self.r,min(width-self.r,self.x))
        if self.y > height-self.r or self.y < self.r:
            self.yv *= -1
            self.y = max(self.r,min(height-self.r,self.y))

    def val(self,x,y):
        try: return self.r / hypot(x-self.x, y-self.y)
        except: return float("inf")

metaballs = [Metaball() for _ in range(num)]

framenum = 1
while 1:
    if video: dt = 1/60
    else: dt = clock.tick(FRAMES)/1000
    
    for event in pygame.event.get():
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                pygame.quit()
                sys.exit()

    screen.fill((0,0,0))

    grid = [[sum(metaball.val(x,y) for metaball in metaballs) for x in range(0,width+div,div)] for y in range(0,height+div,div)]

    for y in range(len(grid)-1):
        for x in range(len(grid[0])-1):
            v1 = grid[y][x]
            v2 = grid[y][x+1]
            v3 = grid[y+1][x+1]
            v4 = grid[y+1][x]
            ax = x*div
            ay = y*div
            m1 = (ax+div*((1-v1)/(v2-v1)),ay)
            m2 = (ax+div,ay+div*((1-v2)/(v3-v2)))
            m3 = (ax+div*((1-v4)/(v3-v4)),ay+div)
            m4 = (ax,ay+div*((1-v1)/(v4-v1)))
            lines = table[int(str(int(v1>=1))+str(int(v2>=1))+str(int(v3>=1))+str(int(v4>=1)),2)]
            for line in lines:
                pygame.draw.aaline(screen,(255,255,255),eval("m"+str(line[0])),eval("m"+str(line[1])))

    for metaball in metaballs: metaball.update(dt)

    pygame.display.flip()

    if video:
        pygame.image.save(screen,f"{folder}\\frame{framenum}.png")

    framenum += 1