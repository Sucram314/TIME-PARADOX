import pygame
import keyboard as k

video = True
dohighres = True
rendered = 0
highresscale = 4
folder = r"C:\Users\marcu\dontsyncthispls\time paradox\hilbert\frames"
framenum = 1

pygame.init()
width = 1920
height = 1080
hwidth = width//2
hheight = height//2

screen = pygame.display.set_mode((width,height))

screen.fill((0,0,0))

pos = [(0,0),(0,1),(1,1),(1,0)]

def last2bits(x): return x & 3
def hindex2xy(hindex, N):
    x,y = pos[last2bits(hindex)]
    hindex >>= 2

    n = 4
    while n <= N:
        n2 = n//2
        match last2bits(hindex):
            case 0:
                temp = x
                x = y
                y = temp
                
            case 1:
                y += n2
                
            case 2:
                x += n2
                y += n2

            case 3:
                temp = y
                y = (n2-1) - x
                x = (n2-1) - temp + n2

        hindex >>= 2
        n *= 2

    return camera(x*MAGNIFY,y*MAGNIFY)

order = 6

N = 2**order
SIZE = 500
MAGNIFY = SIZE / N

def camera(x,y): return (x + hwidth - SIZE/2, -y + hheight + SIZE/2)

def rainbow(x):
    return (max(min((abs(x-3*255)-255),255),0),max(min((-abs(x-2*255)+255*2),255),0),max(min((-abs(x-4*255)+255*2),255),0))

prev = camera(0,0)
colour = 0

refresh = 1

clock = pygame.time.Clock()

cnt = 0
capturerate = 5

for i in range(N**2):
    if k.is_pressed("esc"):
        pygame.quit()
        break
    pygame.event.pump()
    curr = hindex2xy(i,N)
    pygame.draw.line(screen,0xffffff,prev,curr)
    colour += 1
    if colour == 1530: colour = 0
    prev = curr
    pygame.display.update()


    if cnt == 0:
        cnt = capturerate
        if video:
            pygame.image.save(screen,f"{folder}\\frame{framenum}.png")
            framenum += 1
    
    cnt -= 1


while not k.is_pressed("esc"):
    pygame.event.pump()
    pygame.display.update()

pygame.quit()

