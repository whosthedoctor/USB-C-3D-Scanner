import numpy as np
import cv2
d = cv2.aruco.getPredefinedDictionary(cv2.aruco.DICT_5X5_100)
board = cv2.aruco.CharucoBoard((7, 5), 30, 22, d)
img = board.generateImage((2100, 1500), marginSize=0)
cv2.imwrite('charuco.png', img)
print(img.shape, img.dtype, img[0, 0], img[0, 300])