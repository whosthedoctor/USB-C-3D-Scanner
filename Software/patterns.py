import numpy as np, cv2, os
from pathlib import Path

W = 640
H = 360
STRIPE = 8
PERIOD = 16
BITS = 10

storage = Path(__file__).parent

arr = np.arange(W)
k = arr // STRIPE
g = k ^ (k >> 1)

for b in range(6, -1, -1):
    img = np.zeros((H, W), np.uint8)
    img[:, ((g >> b) & 1) == 1] = 255
    cv2.imwrite(str(storage / f"gray_{b}.png"), img)
for n in range(3):
    s = 127.5 + 127.5 * np.cos(2 * np.pi * arr / PERIOD - 2 * np.pi * n / 3)
    img = np.tile(np.round(s).astype(np.uint8), (H, 1))
    cv2.imwrite(str(storage / f"sine_{n}.png"), img)
cv2.imwrite(str(storage / "white.png"), np.full((H, W), 255, np.uint8))
import cv2
for b in range(6,-1,-1): print(b, cv2.imread(str(storage / f'gray_{b}.png'),0)[0,292])
for n in range(3): print('sine',n, cv2.imread(str(storage / f'sine_{n}.png'),0)[0,292])