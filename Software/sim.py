import numpy as np
import cv2

files=[]
for b in range (9,-1,-1):
    files.append(f'pattern_{b}.png')
    files.append(f'pattern_{b}_inv.png')
files.append('white.png')
files.append('black.png')

def depth(ox):
    CW=1280
    CH=800
    fx=fy=1067
    cx,cy=640,400
    u,v=np.meshgrid(np.arange(CW),np.arange(CH))


    dx = (u-cx)/fx
    dy = (v-cy)/fy

    a = dx**2 + dy**2 + 1
    b = 2*(ox*dx-275)
    c = ox**2+275**2-40**2

    disc = b**2 - 4 * a * c
    t = (-b - np.sqrt(np.maximum(disc,0))) / (2*a)

    Pz = np.where (disc>=0,t,320)

    return Pz,dx,dy

for name, ox in [('L',-50),('R',50)]:
    Pz,dx,dy=depth(ox)
    Px = ox + Pz*dx
    Py=Pz*dy

    col = np.floor(1023*Px/Pz+320).astype(int)
    row = np.floor(1023*Py/Pz+180).astype(int)
    lit = (col>=0) & (col<640) & (row>=0) & (row<360)
    colf = 1023 * Px / Pz + 320
    D = np.sqrt(Px**2 + Py**2 + Pz**2)
    ex, ey, ez = Px / D, Py / D, Pz / D
    tc = ez * 275
    miss = np.sqrt(np.maximum(275**2 - tc**2, 0))
    shadow = (miss < 40) & (tc - np.sqrt(np.maximum(40**2 - miss**2, 0)) < D - 0.01)
    lit = lit & ~shadow

    for i, f in enumerate(files):
        pattern = cv2.imread(f,cv2.IMREAD_GRAYSCALE)
        img = np.zeros((800,1280),np.uint8)
        img[lit] = pattern[row[lit],col[lit]]
        cv2.imwrite(f'cam_{name}_{i:02d}.png',img)

    for n in range(4):
        s = 127.5 + 127.5 * np.cos(2 * np.pi * colf / 16 - n * np.pi / 2)
        img = np.zeros((800, 1280), np.uint8)
        img[lit] = np.round(s[lit]).astype(np.uint8)
        cv2.imwrite(f'cam_{name}_{22 + n:02d}.png', img)