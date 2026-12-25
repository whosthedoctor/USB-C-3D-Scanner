import numpy as np

P = np.load('points.npy')
with open('scan.ply','w') as f:
    f.write('ply\nformat ascii 1.0\n')
    f.write(f'element vertex {len(P)}\n')
    f.write('property float x\nproperty float y\nproperty float z\n')
    f.write('end_header\n')
    for x,y,z in P:
        f.write(f'{x:.3f} {y:.3f} {z:.3f}\n')
print('saved', len (P), 'points')