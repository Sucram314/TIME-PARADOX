import pygame,sys
import pygame.gfxdraw
from math import sin,cos,sqrt

video = True
folder = r"C:\Users\marcu\dontsyncthispls\time paradox\tree\frames"

BLACK = 0x000000
WHITE = 0xffffff

pygame.init()

music = pygame.mixer.music.load(r"C:\Users\marcu\OneDrive\Music\T I M E P A R A D O X.wav")
w = 1920
h = 1080
w2 = w//2
h2 = h//2
screen = pygame.display.set_mode((w,h))

if not video: pygame.mixer.music.play(start=90)

framenum = 1

clock = pygame.time.Clock()
t = 0
scene = 0

paused = False

CONST = sqrt(3)/2
def recurse(x,y,s,cura,ang,dep):
    if dep == 0:
        return
    
    sa = sin(cura)
    ca = cos(cura)

    nx = x + sa * s
    ny = y + ca * s

    pygame.draw.line(screen,WHITE,(x,h-y),(nx,h-ny))

    recurse(nx,ny,s*CONST,cura+ang,ang,dep-1)
    recurse(nx,ny,s*CONST,cura-ang,ang,dep-1)

while 1:
    if not paused:
        if video: 
            t += 1/60
        else: 
            dt = clock.tick(60)
            t += dt/1000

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

    angle = t * 0.2
    recurse(w2,250,100,0,angle,dep=12)

    pygame.display.flip()

    if video:
        pygame.image.save(screen,f"{folder}\\frame{framenum}.png")
    
    framenum += 1