#ffmpeg -r 60 -i "C:\Users\marcu\dontsyncthispls\time paradox\frames\frame%01d.png" -vcodec mpeg4 -y -vb 40M "C:\Users\marcu\dontsyncthispls\time paradox\video.mp4"

import sys
import pygame
import pygame.gfxdraw
import random
from math import log,cos,pi

random.seed(6942069)

video = True
rendered = 0
folder = r"C:\Users\marcu\dontsyncthispls\time paradox\credits\frames"

BLACK = 0x000000
WHITE = 0xffffff

pygame.init()

font = pygame.font.Font(r"C:\Users\marcu\dontsyncthispls\time paradox\cmunrm.ttf",size=120)
line1 = [pygame.transform.scale_by(font.render(c,True,(255,255,255)),4) for c in "TIME"]
line2 = [pygame.transform.scale_by(font.render(c,True,(255,255,255)),4) for c in "PARADOX"]
line1w = sum(s.get_width() for s in line1)
line2w = sum(s.get_width() for s in line2)
height = font.get_linesize()*2*4
gap = 0
suc = pygame.transform.scale_by(font.render("sucram314",True,(200,200,200)),1)

music = pygame.mixer.music.load(r"C:\Users\marcu\OneDrive\Music\T I M E P A R A D O X.wav")
w = 1920
h = 1080
hw = w//2
hh = h//2
screen = pygame.display.set_mode((w,h))
highres = pygame.surface.Surface((w*4,h*4))
pygame.mouse.set_visible(False)
pygame.mouse.set_pos((hw,hh))

if not video: pygame.mixer.music.play(start=144)

framenum = 1

clock = pygame.time.Clock()
t = 0
scene = 0

paused = False
while 1:
    dt = clock.tick(60)
    if not paused:
        if video: t += 1/60
        else: t += dt/1000

    if t > 6.4:
        scene = 1

    for event in pygame.event.get():
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                pygame.quit()
                sys.exit()
            elif event.key == pygame.K_BACKQUOTE:
                paused = not paused
            elif event.key == pygame.K_RETURN:
                t += 1/60

    screen.fill(BLACK)
    highres.fill(BLACK)

    if scene == 0:
        gap = 15 * (log(t/10 + 1/100) - log(1/100)) * 4

        w1 = line1w + gap * (len(line1) - 1)
        w2 = line2w + gap * (len(line2) - 1)
        y1 = -height/2
        y2 = height/2 - line2[0].get_height()
        x1 = -w1/2
        x2 = -w2/2
        
        for letter in line1:
            highres.blit(letter,(int(x1) + w * 2, int(y1) + h * 2))
            x1 += letter.get_width() + gap

        for letter in line2:
            highres.blit(letter,(int(x2) + w * 2, int(y2) + h * 2))
            x2 += letter.get_width() + gap

        pygame.draw.line(highres,(244,244,244),(w*2 - gap * 10, h*2),(w*2 + gap * 10, h*2), width=10)
        pygame.draw.line(highres,(255,255,255),(w*2 - gap * 10, h*2),(w*2 + gap * 10, h*2), width=5)

        c = int(255 * (1 if t <= 3.2 else (1 + cos(pi * (t - 3.2) / 3.2)) / 2))
        c = c | (c << 8) | (c << 16)
        highres.fill(c,special_flags=pygame.BLEND_MULT)
    else:
        highres.blit(suc,(w*2-suc.get_width()//2,h*2-suc.get_height()//2))

    pygame.transform.smoothscale(highres,(w,h),screen)

    pygame.display.flip()

    if video and framenum >= rendered:
        pygame.image.save(screen,f"{folder}\\frame{framenum}.png")
    
    framenum += 1