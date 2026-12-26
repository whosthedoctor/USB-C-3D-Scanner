import numpy as np, glob
name = sorted(glob.glob('scans/scan_*.ply'))[-1]
P = np.loadtxt(name, skiprows=7)
r = np.linalg.norm(P - [0, 0, 275], axis=1)
ball = P[r < 44]
A = np.column_stack([2 * ball, np.ones(len(ball))])
b = (ball ** 2).sum(axis=1)
s = np.linalg.lstsq(A, b, rcond=None)[0]
centre = s[:3]
radius = np.sqrt(s[3] + centre @ centre)
err = np.linalg.norm(ball - centre, axis=1) - radius
print('centre', centre, 'radius', radius)
print('fit rms', np.sqrt(np.mean(err ** 2)), 'mm')