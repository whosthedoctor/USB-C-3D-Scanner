import numpy as np
import cv2
d = cv2.aruco.getPredefinedDictionary(cv2.aruco.DICT_5X5_100)
board = cv2.aruco.CharucoBoard((7, 5), 30, 22, d)
det = cv2.aruco.CharucoDetector(board)
objs, imgsL, imgsR = [], [], []
for k in range(20):
    L = cv2.imread(f'calib/L_{k:02d}.png', cv2.IMREAD_GRAYSCALE)
    R = cv2.imread(f'calib/R_{k:02d}.png', cv2.IMREAD_GRAYSCALE)
    cL, iL, _, _ = det.detectBoard(L)
    cR, iR, _, _ = det.detectBoard(R)
    if iL is None or iR is None:
        continue
    both = np.intersect1d(iL, iR)
    if len(both) < 6:
        continue
    keepL = np.isin(iL.ravel(), both)
    keepR = np.isin(iR.ravel(), both)
    o, pL = board.matchImagePoints(cL[keepL], iL[keepL])
    _, pR = board.matchImagePoints(cR[keepR], iR[keepR])
    objs.append(o)
    imgsL.append(pL)
    imgsR.append(pR)
    print(k, len(both), 'shared corners')
size = (1280, 800)
eL, KL, dL, _, _ = cv2.calibrateCamera(objs, imgsL, size, None, None)
eR, KR, dR, _, _ = cv2.calibrateCamera(objs, imgsR, size, None, None)
print('left  err', eL, 'fx', KL[0, 0], 'cx cy', KL[0, 2], KL[1, 2])
print('right err', eR, 'fx', KR[0, 0], 'cx cy', KR[0, 2], KR[1, 2])
e, KL, dL, KR, dR, R, T, _, _ = cv2.stereoCalibrate(objs, imgsL, imgsR, KL, dL, KR, dR, size, flags=cv2.CALIB_FIX_INTRINSIC)
print('stereo err', e)
print('baseline', np.linalg.norm(T), 'mm  T', T.ravel())
print('toe-in', np.degrees(np.linalg.norm(cv2.Rodrigues(R)[0])), 'deg')
np.savez('calib.npz', KL=KL, dL=dL, KR=KR, dR=dR, R=R, T=T)