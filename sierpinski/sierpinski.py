import pygame,sys
import pygame.gfxdraw
from math import sqrt

video = False
folder = r"C:\Users\marcu\dontsyncthispls\time paradox\sierpinski\frames"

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

framenum = 0

clock = pygame.time.Clock()
t = 0
scene = 0

paused = False

CONST = sqrt(3) / 2
def recurse(x,y,s,dep=7):
    if dep == 0:
        return

    s /= 2

    p1 = (x - s*0.5, y + s*CONST)
    p2 = (x + s*0.5, p1[1])
    p3 = (x, p1[1] + s*CONST)

    pygame.draw.polygon(screen,BLACK,[p1,p2,p3])

    recurse(x,y,s,dep-1)
    recurse(*p1,s,dep-1)
    recurse(*p2,s,dep-1)


H = h / CONST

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

    scale = 1 + (t % 1)

    pygame.draw.polygon(screen,WHITE,[(w2,0),(w2+H*scale*0.5,H*CONST*scale),(w2-H*scale*0.5,H*CONST*scale)])
    recurse(w2,0,H*scale,dep=7+(scale>=1.5))

    pygame.display.flip()

    if video:
        pygame.image.save(screen,f"{folder}\\frame{framenum}.png")
    
    framenum += 1