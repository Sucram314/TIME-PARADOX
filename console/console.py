import pygame,sys

video = True
folder = r"C:\Users\marcu\dontsyncthispls\time paradox\console\frames"

BLACK = 0x000000
WHITE = 0xffffff

pygame.init()

font = pygame.font.Font(r"C:\Users\marcu\dontsyncthispls\time paradox\Consolas.ttf",24)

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

messages = [
"""[2024-09-18 21:55:24] WARNING - DeprecationWarning in c:/Users/marcu/dontsyncthispls/time paradox
    'test.py' v1.3.9 is incompatible with 'intro.py' v2.6.0, 'starfield.py' v2.6.0, 'interlude.py' v2.6.0, ... (12 more)
""",

"""attempting to upgrade 'test.py' [v1.3.9 -> v2.6.0]🅰️
""",

"""failed to retrieve 'test.py' v2.6.0 from 'https://sucram314.github.io/scripts/test.py'
""",

"""checking for ███████████████🅰️
""",

"""[2024-09-18 21:55:28] WARNING - 'UNSTABLE_VARIATION' found in '████████████████████████████████████████████████'
    '████████████████.mp4' is inconsistent with █████████ timeline
""",

"""attempting to repair '████████████████.mp4'🅰️
""",

"""using cached 'c:/Users/marcu/.failsafe/██████████████████████.exe'
""",

"""Python 3.14.159 (tags/████████████████, Jan  01 1900, 00:00:00) [MSC v.1940 64 bit (AMOGUS64)] on win32
Type "help", "help", "help" or "help" for █████████████████████████████.
""",

"""autorepairing ███████████████████: [🅱️]
""",

"""success!
""",
"""success!!
""",
"""success!!!
""",
"""success?
""",
]

eventtimes = [0.2,1.2,4.2,4.5,8,8.5,9.6,10.3,11.4,14,14.5,15,15.5,99999]
curevent = 0

message = ""

while 1:
    dt = clock.tick(60)
    if not paused:
        if video: t += 1/60
        else: t += dt/1000

    if t > eventtimes[curevent]:
        message = message.replace("🅰️","")
        message = message.replace("🅱️","hellowhyareyouactuallytakingthetimetoreadthistheseconsolemessagesdontactuallymeananythingjustdecorationlol")
        message += messages[curevent]
        curevent += 1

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

    msg = message.replace("🅰️","."*int(t * 5 % 4))
    done = round((t - 11.4) ** 3 * 5)
    msg = msg.replace("🅱️",("=" * done).ljust(15,"."))

    text = font.render(msg,True,(255,255,255))
    screen.blit(text,(10,10))

    pygame.display.flip()

    if video:
        pygame.image.save(screen,f"{folder}\\frame{framenum}.png")
    
    framenum += 1