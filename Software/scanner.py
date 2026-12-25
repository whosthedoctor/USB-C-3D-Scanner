import numpy as np
import os, time, cv2
import threading
import functools
import http.server
import subprocess
from stitch import align, merge
FAKE = True
if not FAKE:
    from gpiozero import Button, LED
    from picamera2 import Picamera2
    led = LED(27)
    sw1 = Button(25)
    camL = Picamera2(0)
    camR = Picamera2(1)
    for cam in (camL, camR):
        cfg = cam.create_still_configuration(main={'size': (1280, 800), 'format': 'YUV420'})
        cam.configure(cfg)
        cam.set_controls({'AeEnable': False, 'ExposureTime': 16667, 'AnalogueGain': 1.0})
        cam.start()
    subprocess.run(['i2cset', '-y', '3', '0x1b', '0x0c', '0x00', '0x00', '0x00', '0x1b', 'i'])
    subprocess.run(['i2cset', '-y', '3', '0x1b', '0x0b', '0x00', '0x00', '0x00', '0x00', 'i'])
cv2.namedWindow('projector', cv2.WINDOW_NORMAL)
cv2.setWindowProperty('projector', cv2.WND_PROP_FULLSCREEN, cv2.WINDOW_FULLSCREEN)
def take_photos(i):
    if FAKE:
        left = cv2.imread(f'patterns/cam_L_{i:02d}.png', cv2.IMREAD_GRAYSCALE)
        right = cv2.imread(f'patterns/cam_R_{i:02d}.png', cv2.IMREAD_GRAYSCALE)
    else:
        camL.capture_array('main')
        camR.capture_array('main')
        left = camL.capture_array('main')[:800]
        right = camR.capture_array('main')[:800]
    return left, right
names = []
for b in range (9,-1,-1):
    names.append(f'patterns/pattern_{b}.png')
    names.append(f'patterns/pattern_{b}_inv.png')
names.append('patterns/white.png')
names.append('patterns/black.png')
def show_pattern(i):
    img = cv2.imread(names[i],cv2.IMREAD_GRAYSCALE)
    cv2.imshow('projector',img)
    cv2.waitKey(200)
def lit_mask(stack):
    white = stack[20].astype(int)
    black = stack[21].astype(int)
    return (white-black)>50
def gray_code(stack):
    s=stack.astype(int)
    code = np.zeros((800,1280),int)
    for k in range(10):
        bit = s[2*k] > s[2*k+1]
        code = code+bit*2**(9-k)
    return code
def to_column(code,mask):
    col = code.copy()
    s = code//2
    while s.any():
        col = col ^ s
        s = s//2
    col = np.where(mask,col,-1)
    return col
def match_row(cL,cR,r):
    u=np.arange(1280)
    rowL=cL[r]
    rowR=cR[r]
    both=np.intersect1d(rowL[rowL>=0],rowR[rowR>=0])
    out=[]
    for c in both:
        xl=u[rowL==c].mean()
        xr=u[rowR==c].mean()
        if np.ptp(u[rowL==c])>5 or np.ptp(u[rowR==c])>5:
            continue
        d=xl-xr
        Z=1067*100/d
        X = (xl - 640) * Z / 1067 - 50
        Y = (r - 400) * Z / 1067
        out.append((X,Y,Z))
    return out
def preview(P, name):
    u = np.round((P[:, 0] + 50) * 1067 / P[:, 2] + 640).astype(int)
    v = np.round(P[:, 1] * 1067 / P[:, 2] + 400).astype(int)
    img = np.zeros((800, 1280), np.uint8)
    val = np.clip((330 - P[:, 2]) / 100 * 255, 0, 255).astype(np.uint8)
    img[v, u] = val
    color = cv2.applyColorMap(img, cv2.COLORMAP_JET)
    color[img == 0] = 0
    cv2.imwrite(name, color)
def do_scan():
    t0=time.time()
    if FAKE:
        print('LED ON')
    else:
        led.on()
    lefts = []
    rights = []
    for i in range (22):
        show_pattern(i)
        L, R = take_photos(i)
        lefts.append(L)
        rights.append(R)
    stack_L = np.array(lefts)
    stack_R = np.array(rights)

    cv2.destroyAllWindows()
    t1=time.time()
    if FAKE:
        print('LED OFF')
    else:
        led.off()
    stamp = time.strftime('%Y%m%d_%H%M%S')
    np.savez(f'scans/scan_{stamp}.npz',L=stack_L,R=stack_R)
    print ('saved', f'scans/scan_{stamp}.npz')
    mL = lit_mask(stack_L)
    mR = lit_mask(stack_R)
    gL = gray_code(stack_L)
    gR = gray_code(stack_R)
    cL = to_column(gL, mL)
    cR = to_column(gR, mR)
    pts=[]
    for r in range(800):
        pts+=match_row(cL,cR,r)
    P=np.array(pts)
    t2=time.time()
    plyname = f'scans/scan_{stamp}.ply'
    with open(plyname,'w') as f:
        f.write('ply\nformat ascii 1.0\n')
        f.write(f'element vertex {len(P)}\n')
        f.write('property float x\nproperty float y\nproperty float z\nend_header\n')

        for x,y,z in P:
            f.write(f'{x:.3f} {y:.3f} {z:.3f}\n')
        print('saved',plyname)
        preview(P, f'scans/scan_{stamp}.png')
    print('capture', round(t1 - t0, 1), 's  depth', round(t2 - t1, 1), 's  total', round(time.time() - t0, 1), 's')
    print(len(P),P[:,2].min())
    print(mL.sum(), mR.sum())
    return P

os.makedirs('scans',exist_ok=True)
handler = functools.partial(http.server.SimpleHTTPRequestHandler, directory='scans')
server = http.server.ThreadingHTTPServer(('', 8000), handler)
threading.Thread(target=server.serve_forever, daemon=True).start()
print('preview at port 8000')
model = None
while True:
    if FAKE:
        key = input('Enter = scan, q = quit, r = reset:')
    else:
        sw1.wait_for_press()
        key = ''
    if key == 'q':
        break
    if key == 'r':
        model = None
        print('model reset')
        continue
    P = do_scan()
    if model is None:
        model = merge(P, P[:0])
    else:
        Rt, tt, gap, kept = align(model, P)
        print('stitch gap', gap, 'kept', kept)
        if gap > 0.2 or kept < 1000:
            print('stitch failed, move less between scans')
        else:
            model = merge(model, P @ Rt.T + tt)

    print('model', model.shape)
    np.savetxt('scans/model.ply', model, fmt='%.3f', comments='',header=f'ply\nformat ascii 1.0\nelement vertex {len(model)}\nproperty float x\nproperty float y\nproperty float z\nend_header')

# camera_auto_detect=0
# dtoverlay=ov9281,cam0
# dtoverlay=ov9281,cam1
# dtoverlay=vc4-kms-dpi-generic,clock-frequency=15000000
# dtparam=hactive=640,hfp=14,hsync=4,hbp=12
# dtparam=vactive=360,vfp=2,vsync=3,vbp=9
# dtoverlay=i2c-gpio,i2c_gpio_sda=23,i2c_gpio_scl=24,i2c_gpio_delay_us=2,bus=3