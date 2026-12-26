import numpy as np
import cv2
MOVE = 0
files = []
for b in range(6, -1, -1):
    files.append(f'gray_{b}.png')

def depth(ox,cx):
    CW=1280
    CH=800
    fx=fy=1067
    cx0,cy0=640,400
    u,v=np.meshgrid(np.arange(CW),np.arange(CH))


    dx = (u-cx0)/fx
    dy = (v-cy0)/fy

    a = dx**2 + dy**2 + 1
    b = 2 * ((ox - cx) * dx - 275)
    c = (ox - cx) ** 2 + 275 ** 2 - 40 ** 2

    disc = b**2 - 4 * a * c
    t = (-b - np.sqrt(np.maximum(disc,0))) / (2*a)

    Pz = np.where (disc>=0,t,320)

    return Pz,dx,dy

for name, ox in [('L', -50), ('R', 50)]:
    for i in range(11):
        cx = MOVE * i
        Pz, dx, dy = depth(ox, cx)
        Px = ox + Pz * dx
        Py = Pz * dy
        col = np.floor(1023 * Px / Pz + 320).astype(int)
        row = np.floor(1023 * Py / Pz + 180).astype(int)
        lit = (col >= 0) & (col < 640) & (row >= 0) & (row < 360)
        colf = 1023 * Px / Pz + 320
        D = np.sqrt(Px**2 + Py**2 + Pz**2)
        ex, ey, ez = Px / D, Py / D, Pz / D
        tc = ex * cx + ez * 275
        miss = np.sqrt(np.maximum(cx**2 + 275**2 - tc**2, 0))
        shadow = (miss < 40) & (tc - np.sqrt(np.maximum(40**2 - miss**2, 0)) < D - 0.01)
        lit = lit & ~shadow
        img = np.zeros((800, 1280), np.uint8)
        if i < 7:
            pattern = cv2.imread(files[i], cv2.IMREAD_GRAYSCALE)
            img[lit] = pattern[row[lit], col[lit]]
        else:
            n = (i - 7) % 3
            s = 127.5 + 127.5 * np.cos(2 * np.pi * colf / 16 - 2 * np.pi * n / 3)
            img[lit] = np.round(s[lit]).astype(np.uint8)
        cv2.imwrite(f'cam_{name}_{i:02d}.png', img)

