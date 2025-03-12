import pygame,sys
from math import pi,sin,cos

video = True
highresscale = 4
folder = r"C:\Users\marcu\dontsyncthispls\time paradox\sirens\frames"

BLACK = 0x000000
WHITE = 0xffffff

pygame.init()

music = pygame.mixer.music.load(r"C:\Users\marcu\OneDrive\Music\T I M E P A R A D O X.wav")
w = 1920
h = 1080
w2 = w//2
h2 = h//2
screen = pygame.display.set_mode((w,h))
highres = pygame.surface.Surface((w*highresscale,h*highresscale))

if not video: pygame.mixer.music.play(start=74)

framenum = 0

clock = pygame.time.Clock()
t = 0
scene = 0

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

    screen.fill(BLACK)
    highres.fill(BLACK)

    ang = 4 * pi * t
    cang = cos(ang)

    highres.fill((0,0,255) if cang > 0 else (255,0,0),(0,0,w*2,h*4))
    highres.fill((255,0,0) if cang > 0 else (0,0,255),(w*2,0,w*2,h*4))

    grad = pygame.surface.Surface((2,1))
    grad.set_at((0,0),(0,0,255) if cang > 0 else (255,0,0))
    grad.set_at((1,0),(255,0,0) if cang > 0 else (0,0,255))

    width = max(1,int(abs(w * 4 * cang)))
    grad = pygame.transform.smoothscale(grad,(width,h*4))
    highres.blit(grad,(w*2 - width//2,0))

    pygame.transform.smoothscale(highres,(w,h),screen)
    pygame.display.flip()

    if video:
        pygame.image.save(screen,f"{folder}\\frame{framenum}.png")
    
    framenum += 1