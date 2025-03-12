import pygame,sys
import pygame.gfxdraw

video = True
folder = r"C:\Users\marcu\dontsyncthispls\time paradox\sunset\frames"

BLACK = 0x000000
WHITE = 0xffffff

pygame.init()

music = pygame.mixer.music.load(r"C:\Users\marcu\OneDrive\Music\T I M E P A R A D O X.wav")
w = 1920
h = 1080
w2 = w//2
h2 = h//2
screen = pygame.display.set_mode((w,h))

if not video: pygame.mixer.music.play(start=118)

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

    H = h * 2 // 3

    pygame.draw.circle(screen,WHITE,(w2,h2+round(t*150)),300)
    pygame.gfxdraw.aacircle(screen,w2,h2+round(t*150),300,(255,255,255))

    for i in range(15):
        glow = pygame.surface.Surface((w,h))
        pygame.draw.circle(glow,0x0f0f0f,(w2,h2+round(t*150)),300+i*3)
        screen.blit(glow,(0,0),special_flags=pygame.BLEND_RGB_ADD)

    pygame.draw.rect(screen,BLACK,(0,H,w,H))
    pygame.draw.aaline(screen,WHITE,(0,H),(w,H))

    for i in range(-50,51):
        pygame.draw.aaline(screen,WHITE,(w2 + 200*i, h), (w2, H))

    pygame.draw.polygon(screen,WHITE,[(w2 + 200*-50,h), (w2, H), (0,H)])
    pygame.draw.polygon(screen,WHITE,[(w2 + 200*50,h), (w2, H), (w,H)])

    for i in range(2,30):
        y = H + (h - H) / (i - (5 * t) % 1)
        pygame.draw.aaline(screen,WHITE,(0,y),(w,y))

    screen.fill(WHITE,(0,H,w,13))

    pygame.display.flip()

    if video:
        pygame.image.save(screen,f"{folder}\\frame{framenum}.png")
    
    framenum += 1