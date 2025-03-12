import pygame,sys

video = True
folder = r"C:\Users\marcu\dontsyncthispls\time paradox\buzzer\frames"

BLACK = 0x000000
WHITE = 0xffffff

pygame.init()

music = pygame.mixer.music.load(r"C:\Users\marcu\OneDrive\Music\T I M E P A R A D O X.wav")
w = 1920
h = 1080
w2 = w//2
h2 = h//2
screen = pygame.display.set_mode((w,h))

if not video: pygame.mixer.music.play(start=43)

framenum = 0

clock = pygame.time.Clock()
t = 0
scene = 0

paused = False

c = 0
nextbuzz = 1
while 1:
    dt = clock.tick(60)
    if not paused:
        if video: t += 1/60
        else: t += dt/1000

    if t >= nextbuzz:
        nextbuzz += 1 + (nextbuzz % 4 == 3)
        c = 255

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


    screen.fill((c,0,0))
    c = max(0,c-5)

    pygame.display.flip()

    if video:
        pygame.image.save(screen,f"{folder}\\frame{framenum}.png")
    
    framenum += 1