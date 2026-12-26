import numpy as np
import cv2
board = cv2.imread('charuco.png', cv2.IMREAD_GRAYSCALE)
S = 10
TOE = np.radians(0)
K = np.array([[1067, 0, 640], [0, 1067, 400], [0, 0, 1]], float)
rng = np.random.default_rng(1)
def rot(ax, ay, az):
    return cv2.Rodrigues(np.array([ax, ay, az], float))[0]
cams = {'L': (np.array([-50, 0, 0]), rot(0, TOE, 0)),
        'R': (np.array([50, 0, 0]), rot(0, -TOE, 0))}
for k in range(20):
    Rb = rot(*rng.uniform(-0.4, 0.4, 3))
    Tb = np.array([rng.uniform(-30, 30), rng.uniform(-20, 20), rng.uniform(240, 310)])
    for name, (C, Rc) in cams.items():
        A = np.column_stack([Rb[:, 0] / S, Rb[:, 1] / S, Rb @ [-105, -75, 0] + Tb - C])
        H = K @ Rc.T @ A
        img = cv2.warpPerspective(board, H, (1280, 800), borderValue=60)
        img = cv2.GaussianBlur(img, (0, 0), 1.0)
        cv2.imwrite(f'calib/{name}_{k:02d}.png', img)
print('done')