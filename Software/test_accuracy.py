import numpy as np,glob
name = sorted(glob.glob('scans/scan_*.ply'))[-1]
P = np.loadtxt(name,skiprows=7)
r=np.linalg.norm(P-[0,0,275],axis=1)
ball = r[r<44]
print(name,len(ball),'ball points')
print('rms error',np.sqrt(np.mean((ball-40)**2)),'mm')