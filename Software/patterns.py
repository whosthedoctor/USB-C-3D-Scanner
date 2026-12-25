import numpy as np, cv2, os
from pathlib import Path

W = 640
H = 360
BITS = 10

storage = Path("patterns")

arr = np.arange(W)

g=arr^(arr>>1)

for b in range (9,-1,-1):
    img = np.zeros((H,W),dtype=np.uint8)
    img[:,((g>>b)&1)==1] = 255
    cv2.imwrite(str(storage/f"pattern_{b}.png"),img)
    cv2.imwrite(str(storage / f"pattern_{b}_inv.png"), 255-img)

white = np.full((360, 640), 255, np.uint8)
black = np.zeros((360, 640), np.uint8)
cv2.imwrite('../patterns/white.png', white)
cv2.imwrite('../patterns/black.png', black)