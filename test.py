SCENE = "pendulum"

import os
os.system(f'ffmpeg -r 60 -i "C:\\Users\marcu\\dontsyncthispls\\time paradox\\{SCENE}\\frames\\frame%01d.png" -vcodec mpeg4 -y -vb 40M "C:\\Users\\marcu\\dontsyncthispls\\time paradox\\{SCENE}\\{SCENE}.mp4"')

# p = [(0.98,4.7),(0.98,3.053),(3.3,3.037),(1.81,0.574)]
# q = [(0.98,3.25),(1.653,3.07),(2.716,2.336),(1.81,0.574)]

# def l(p1,p2,t):
#     return (p1[0] + (p2[0] - p1[0]) * t, p1[1] + (p2[1] - p1[1]) * t)

# def b(p,t):
#     return l(l(l(p[0],p[1],t),l(p[1],p[2],t),t),l(l(p[1],p[2],t),l(p[2],p[3],t),t),t)

# def bruh(p):
#     return (p[0] - 0.98, p[1] - 4.7)

# points = []
# points2 = []
# t = 0
# while t <= 1:
#     points.append(bruh(b(p,t)))
#     points2.append(bruh(b(q,t)))
#     t += 0.05

# points += points2[::-1]
# print(list(map(lambda x:(round(x[0],5),round(x[1],5)),points)))