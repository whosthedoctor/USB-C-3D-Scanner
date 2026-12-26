import numpy as np
import cv2
c = np.load('calib.npz')
size = (1280, 800)
R1, R2, P1, P2, Q, _, _ = cv2.stereoRectify(c['KL'], c['dL'], c['KR'], c['dR'], size, c['R'], c['T'], alpha=1)
mxL, myL = cv2.initUndistortRectifyMap(c['KL'], c['dL'], R1, P1, size, cv2.CV_32FC1)
mxR, myR = cv2.initUndistortRectifyMap(c['KR'], c['dR'], R2, P2, size, cv2.CV_32FC1)
f = P1[0, 0]
cx = P1[0, 2]
cy = P1[1, 2]
B = -P2[0, 3] / f
print('f', f, 'cx cy', cx, cy, 'baseline', B)
np.savez('rectify.npz', mxL=mxL, myL=myL, mxR=mxR, myR=myR, f=f, cx=cx, cy=cy, B=B)
d = cv2.aruco.getPredefinedDictionary(cv2.aruco.DICT_5X5_100)
det = cv2.aruco.CharucoDetector(cv2.aruco.CharucoBoard((7, 5), 30, 22, d))
for rect in [False, True]:
    L = cv2.imread('calib/L_00.png', cv2.IMREAD_GRAYSCALE)
    R = cv2.imread('calib/R_00.png', cv2.IMREAD_GRAYSCALE)
    if rect:
        L = cv2.remap(L, mxL, myL, cv2.INTER_LINEAR)
        R = cv2.remap(R, mxR, myR, cv2.INTER_LINEAR)
    cL, iL, _, _ = det.detectBoard(L)
    cR, iR, _, _ = det.detectBoard(R)
    yL = dict(zip(iL.ravel(), cL.reshape(-1, 2)[:, 1]))
    yR = dict(zip(iR.ravel(), cR.reshape(-1, 2)[:, 1]))
    diffs = [abs(yL[i] - yR[i]) for i in yL if i in yR]
    print('rectified', rect, 'row difference', np.mean(diffs), 'px over', len(diffs), 'corners')
cv2.imwrite('rect_pair.png', np.hstack([L, R]))