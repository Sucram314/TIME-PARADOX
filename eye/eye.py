import pygame,sys
import pygame.gfxdraw
from math import log,cos,pi

video = False
folder = r"C:\Users\marcu\dontsyncthispls\time paradox\eye\frames"

BLACK = 0x000000
WHITE = 0xffffff

pygame.init()

music = pygame.mixer.music.load(r"C:\Users\marcu\OneDrive\Music\T I M E P A R A D O X.wav")
w = 1920
h = 1080
w2 = w//2
h2 = h//2
screen = pygame.display.set_mode((w,h))

if not video: pygame.mixer.music.play(start=119)

framenum = 0

clock = pygame.time.Clock()
t = 0
scene = 0

paused = False

mask = pygame.surface.Surface((w,h))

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

    screen.fill(BLACK)

    ease = 0 if t <= 0.5 else 1 if t >= 0.6 else (1 - cos(10*pi*(t-0.5))) / 2

    #2*log(1+t)
    pygame.gfxdraw.bezier(screen,[(w2-300,h2),(w2,h2+300*ease),(w2+300,h2)],30,(255,255,255))
    pygame.gfxdraw.bezier(screen,[(w2-300,h2),(w2,h2-300*ease),(w2+300,h2)],30,(255,255,255))

    pygame.gfxdraw.bezier(mask,[(w2-300,h2),(w2,h2+300*ease),(w2+300,h2)],30,(255,255,255))
    pygame.gfxdraw.bezier(mask,[(w2-300,h2),(w2,h2-300*ease),(w2+300,h2)],30,(255,255,255))
    for i in range(1,h2+1):
        for j in range(w):
            if mask.get_at((j,i-1)) == (255,255,255):
                mask.set_at((j,i),(255,255,255))

    for i in range(h-2,h2,-1):
        for j in range(w):
            if mask.get_at((j,i+1)) == (255,255,255):
                mask.set_at((j,i),(255,255,255))

    pygame.draw.aacircle(screen,WHITE,(w2,h2),150,width=1)
    pygame.draw.aacircle(screen,WHITE,(w2,h2),70,width=1)
    pygame.draw.aacircle(screen,WHITE,(w2+45,h2-45),30)
    screen.blit(mask,(0,0),special_flags=pygame.BLEND_MULT)
    
    pygame.display.flip()

    if video:
        pygame.image.save(screen,f"{folder}\\frame{framenum}.png")
    
    framenum += 1