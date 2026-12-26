import numpy as np
import os, time, cv2
import threading
import functools
import http.server
import subprocess
from stitch import align, merge
import json
import shutil
import queue
FAKE = True
PHASE = True
NOISE = 2
CALIB = True
TRIGGER = False
CAM_BUS = [10, 11]
def sensor_write(bus, reg, val):
    subprocess.run(['i2ctransfer', '-f', '-y', str(bus), 'w3@0x60', hex(reg >> 8), hex(reg & 0xff), hex(val)])

def trigger_on():
    if FAKE:
        print('trigger on (fake)')
        return
    for bus in CAM_BUS:
        sensor_write(bus, 0x3823, 0x30)
if CALIB:
    rc = np.load('rectify.npz')
    FX = float(rc['f'])
    CX = float(rc['cx'])
    CY = float(rc['cy'])
    B = float(rc['B'])
else:
    FX, CX, CY, B = 1067, 640, 400, 100
rng = np.random.default_rng(0)
if not FAKE:
    from gpiozero import Button, LED
    from picamera2 import Picamera2

    led = LED(27)
    sw1 = Button(25)
    sw2 = Button(22)
    camL = Picamera2(0)
    camR = Picamera2(1)
    for cam in (camL, camR):
        cfg = cam.create_still_configuration(main={'size': (1280, 800), 'format': 'YUV420'})
        cam.configure(cfg)
        cam.set_controls({'AeEnable': False, 'ExposureTime': 16667, 'AnalogueGain': 1.0})
        cam.start()
    subprocess.run(['i2cset', '-y', '3', '0x1b', '0x0c', '0x00', '0x00', '0x00', '0x1b', 'i'])
    subprocess.run(['i2cset', '-y', '3', '0x1b', '0x0b', '0x00', '0x00', '0x00', '0x00', 'i'])
    subprocess.run(['i2cset', '-y', '3', '0x1b', '0x16', '0x00', '0x00', '0x00', '0x02', 'i'])
cv2.namedWindow('projector', cv2.WINDOW_NORMAL)
cv2.setWindowProperty('projector', cv2.WND_PROP_FULLSCREEN, cv2.WINDOW_FULLSCREEN)
if TRIGGER:
    trigger_on()
def noisy(img):
    f = cv2.GaussianBlur(img.astype(float), (0, 0), 1.0)
    f = f + rng.normal(0, NOISE, img.shape)
    return np.clip(np.round(f), 0, 255).astype(np.uint8)

def take_photos(i):
    if FAKE:
        left = cv2.imread(f'patterns/cam_L_{i:02d}.png', cv2.IMREAD_GRAYSCALE)
        right = cv2.imread(f'patterns/cam_R_{i:02d}.png', cv2.IMREAD_GRAYSCALE)
        left = noisy(left)
        right = noisy(right)
    else:
        camL.capture_array('main')
        camR.capture_array('main')
        left = camL.capture_array('main')[:800]
        right = camR.capture_array('main')[:800]
    if CALIB:
        left = cv2.remap(left, rc['mxL'], rc['myL'], cv2.INTER_LINEAR)
        right = cv2.remap(right, rc['mxR'], rc['myR'], cv2.INTER_LINEAR)
    return left, right
def read_sw2():
    while True:
        sw2.wait_for_press()
        t = time.time()
        sw2.wait_for_release()
        if time.time() - t > 3:
            led.on()
            subprocess.run(['sudo', 'shutdown', '-h', 'now'])
        else:
            keys.put('r')

names = []
for b in range(6, -1, -1):
    names.append(f'patterns/gray_{b}.png')
for n in [0, 1, 2, 0]:
    names.append(f'patterns/sine_{n}.png')


def show_pattern(i):
    img = cv2.imread(names[i], cv2.IMREAD_GRAYSCALE)
    cv2.imshow('projector', img)
    cv2.waitKey(1 if FAKE else 33)


def modulation(stack):
    I = stack[7:10].astype(float)
    return np.sqrt(3 * (I[1] - I[2])**2 + (2 * I[0] - I[1] - I[2])**2) / 3

def lit_mask(stack):
    return modulation(stack) > 25

def moved(stack):
    mod = modulation(stack)
    diff = np.abs(stack[10].astype(float) - stack[7].astype(float))
    return diff > 0.3 * np.maximum(mod, 1)


def gray_code(stack):
    s = stack.astype(float)
    dc = s[7:10].mean(axis=0)
    code = np.zeros((800, 1280), int)
    for k in range(7):
        bit = s[k] > dc
        code = code + bit * 2 ** (6 - k)
    return code


def to_column(code, mask):
    col = code.copy()
    s = code // 2
    while s.any():
        col = col ^ s
        s = s // 2
    col = col * 8 + 4
    col = np.where(mask, col, -1)
    return col


def match_row(cL, cR, r):
    u = np.arange(1280)
    rowL = cL[r]
    rowR = cR[r]
    both = np.intersect1d(rowL[rowL >= 0], rowR[rowR >= 0])
    out = []
    for c in both:
        xl = u[rowL == c].mean()
        xr = u[rowR == c].mean()
        if np.ptp(u[rowL == c]) > 5 or np.ptp(u[rowR == c]) > 5:
            continue
        d = xl - xr
        Z = 1067 * 100 / d
        X = (xl - 640) * Z / 1067 - 50
        Y = (r - 400) * Z / 1067
        out.append((X, Y, Z))
    return out

def phase(stack):
    I = stack[7:10].astype(float)
    ph = np.arctan2(np.sqrt(3) * (I[1] - I[2]), 2 * I[0] - I[1] - I[2])
    return ph % (2 * np.pi)
def fine_column(col, ph):
    f = (col // 16) * 16 + ph / (2 * np.pi) * 16
    f = np.where(f - col > 8, f - 16, f)
    f = np.where(col - f > 8, f + 16, f)
    return np.where(col >= 0, f, np.nan)
def match_row_fine(fL, fR, r):
    u = np.arange(1280)
    a = fL[r]
    b = fR[r]
    has_b = ~np.isnan(b)
    if has_b.sum() < 2:
        return np.zeros((0, 3))
    xb = u[has_b]
    cb = b[has_b]
    up = np.concatenate([[True], np.diff(cb) > 0])
    xb = xb[up]
    cb = cb[up]
    has_a = ~np.isnan(a) & (a >= cb.min()) & (a <= cb.max())
    xl = u[has_a]
    xr = np.interp(a[has_a], cb, xb)
    j = np.clip(np.searchsorted(cb, a[has_a]), 1, len(cb) - 1)
    ok = (xb[j] - xb[j - 1] <= 1) & (cb[j] - cb[j - 1] <= 3)
    xl = xl[ok]
    xr = xr[ok]
    d = xl - xr
    Z = FX * B / d
    X = (xl - CX) * Z / FX - B / 2
    Y = (r - CY) * Z / FX
    return np.column_stack([X, Y, Z])
def calib_shot(n):
    if FAKE:
        left = cv2.imread(f'calib/L_{n:02d}.png', cv2.IMREAD_GRAYSCALE)
        right = cv2.imread(f'calib/R_{n:02d}.png', cv2.IMREAD_GRAYSCALE)
    else:
        cv2.imshow('projector', cv2.imread('patterns/white.png', cv2.IMREAD_GRAYSCALE))
        cv2.waitKey(50)
        camL.capture_array('main')
        camR.capture_array('main')
        left = camL.capture_array('main')[:800]
        right = camR.capture_array('main')[:800]
    if left is None or right is None:
        print('no photo, try again')
        return False
    cL, iL, _, _ = det.detectBoard(left)
    cR, iR, _, _ = det.detectBoard(right)
    if iL is None or iR is None:
        print('board not found, try again')
        return False
    both = len(np.intersect1d(iL, iR))
    if both < 6:
        print('only', both, 'shared corners, try again')
        return False
    os.makedirs('calib_cap', exist_ok=True)
    cv2.imwrite(f'calib_cap/L_{n:02d}.png', left)
    cv2.imwrite(f'calib_cap/R_{n:02d}.png', right)
    print('pose', n, 'saved,', both, 'shared corners')
    return True
def preview(P, name):
    u = np.round((P[:, 0] + B / 2) * FX / P[:, 2] + CX).astype(int)
    v = np.round(P[:, 1] * FX / P[:, 2] + CY).astype(int)
    ok = (u >= 0) & (u < 1280) & (v >= 0) & (v < 800)
    u, v, Z = u[ok], v[ok], P[ok, 2]
    near, far = Z.min(), Z.max()
    image = np.zeros((800, 1280), np.uint8)
    image[v, u] = np.clip((far - Z) / (far - near) * 254 + 1, 1, 255).astype(np.uint8)
    col = cv2.applyColorMap(image, cv2.COLORMAP_JET)
    col[image == 0] = 0
    cv2.imwrite(name, col)

def led_mode(m):
    if FAKE:
        print('LED', m)
        return
    if m == 'ready':
        led.blink(1, 1)
    elif m == 'scan':
        led.on()
    elif m == 'fail':
        led.blink(0.1, 0.1, n=10, background=False)
        led.blink(1, 1)

def do_scan():
    t0 = time.time()
    if FAKE:
        print('LED ON')
    else:
        led_mode('scan')
    lefts = []
    rights = []
    for i in range(11):
        show_pattern(i)
        L, R = take_photos(i)
        lefts.append(L)
        rights.append(R)
    stack_L = np.array(lefts)
    stack_R = np.array(rights)

    t1 = time.time()
    if FAKE:
        print('LED OFF')
    else:
        led_mode('ready')
    stamp = time.strftime('%Y%m%d_%H%M%S')
    np.savez(f'scans/scan_{stamp}.npz', L=stack_L, R=stack_R)
    print('saved', f'scans/scan_{stamp}.npz')
    mL = lit_mask(stack_L)
    mR = lit_mask(stack_R)
    gL = gray_code(stack_L)
    gR = gray_code(stack_R)
    cL = to_column(gL, mL)
    cR = to_column(gR, mR)
    if PHASE:
        fL = fine_column(cL, phase(stack_L))
        fR = fine_column(cR, phase(stack_R))
        bad = (moved(stack_L) & mL).sum() / mL.sum()
        print('moved', round(bad * 100, 1), '%')
        if bad > 0.15:
            print('too much motion, hold still')
            return None
        fL = np.where(moved(stack_L), np.nan, fL)
        fR = np.where(moved(stack_R), np.nan, fR)
        pts = []
        for r in range(800):
            pts.append(match_row_fine(fL, fR, r))
        P = np.vstack(pts)
    else:
        pts = []
        for r in range(800):
            pts += match_row(cL, cR, r)
        P = np.array(pts)
    t2 = time.time()
    plyname = f'scans/scan_{stamp}.ply'
    with open(plyname, 'w') as f:
        f.write('ply\nformat ascii 1.0\n')
        f.write(f'element vertex {len(P)}\n')
        f.write('property float x\nproperty float y\nproperty float z\nend_header\n')

        for x, y, z in P:
            f.write(f'{x:.3f} {y:.3f} {z:.3f}\n')
        print('saved', plyname)
        preview(P, f'scans/scan_{stamp}.png')
    print('capture', round(t1 - t0, 1), 's  depth', round(t2 - t1, 1), 's  total', round(time.time() - t0, 1), 's')
    print(len(P), P[:, 2].min())
    print(mL.sum(), mR.sum())
    return P


os.makedirs('scans', exist_ok=True)
shutil.copytree('web', 'scans', dirs_exist_ok=True)
keys = queue.Queue()

class Handler(http.server.SimpleHTTPRequestHandler):
    def do_POST(self):
        if self.path == '/scan':
            keys.put('')
        elif self.path == '/reset':
            keys.put('r')
        self.send_response(204)
        self.end_headers()

def read_keys():
    while True:
        k = input()
        keys.put(k)
        if k == 'q':
            break

def read_button():
    while True:
        sw1.wait_for_press()
        t = time.time()
        sw1.wait_for_release()
        keys.put('c' if time.time() - t > 1 else '')
handler = functools.partial(Handler, directory='scans')
server = http.server.ThreadingHTTPServer(('', 8000), handler)
threading.Thread(target=server.serve_forever, daemon=True).start()
reader = read_keys if FAKE else read_button
threading.Thread(target=reader, daemon=True).start()
if not FAKE:
    threading.Thread(target=read_sw2, daemon=True).start()
print('preview at port 8000')
det = cv2.aruco.CharucoDetector(cv2.aruco.CharucoBoard((7, 5), 30, 22, cv2.aruco.getPredefinedDictionary(cv2.aruco.DICT_5X5_100)))
shots = 0
model = None
led_mode('ready')
while True:

    print('Enter = scan, c = calib photo, r = reset, q = quit')
    key = keys.get()
    if key == 'q':
        break
    if key == 'r':
        model = None
        print('model reset')
        with open('scans/status.json', 'w') as f:
            json.dump({'time': time.strftime('%H:%M:%S'), 'scan': 0, 'model': 0, 'msg': 'model reset'}, f)
        continue
    if key == 'c':
        if calib_shot(shots):
            shots += 1
        if shots == 20:
            print('20 poses saved, run calibrate.py')
        continue
    if shutil.disk_usage('.').free < 1e9:
        print('SD card almost full, delete old scans')
        led_mode('fail')
        continue
    P = do_scan()
    if P is None:
        led_mode('fail')
        continue
    if model is None:
        model = merge(P, P[:0])
        msg = 'first scan'
    else:
        Rt, tt, gap, kept = align(model, P)
        print('stitch gap', gap, 'kept', kept)
        if gap > 0.2 or kept < 1000:
            print('stitch failed, move less between scans')
            msg = 'stitch fail, move less'
            led_mode('fail')
        else:
            model = merge(model, P @ Rt.T + tt)
            msg = f'stitched, gap {gap:.3f} mm'
    print('model', model.shape)
    np.savetxt('scans/model.ply', model, fmt='%.3f', comments='',
               header=f'ply\nformat ascii 1.0\nelement vertex {len(model)}\nproperty float x\nproperty float y\nproperty float z\nend_header')
    k = np.floor(model / 1.0).astype(int)
    _, idx = np.unique(k, axis=0, return_index=True)
    small = model[idx]
    with open('scans/model_small.ply', 'wb') as f:
        f.write(f'ply\nformat binary_little_endian 1.0\nelement vertex {len(small)}\nproperty float x\nproperty float y\nproperty float z\nend_header\n'.encode())
        f.write(small.astype('<f4').tobytes())
    with open('scans/status.json', 'w') as f:
        json.dump({'time': time.strftime('%H:%M:%S'), 'scan': len(P), 'model': len(model), 'msg': msg}, f)
# camera_auto_detect=0
# dtoverlay=ov9281,cam0
# dtoverlay=ov9281,cam1
# dtoverlay=vc4-kms-dpi-generic,clock-frequency=15000000
# dtparam=hactive=640,hfp=14,hsync=4,hbp=12
# dtparam=vactive=360,vfp=2,vsync=3,vbp=9
# dtoverlay=i2c-gpio,i2c_gpio_sda=23,i2c_gpio_scl=24,i2c_gpio_delay_us=2,bus=3

# [Unit]
# Description=3D scanner
# After=graphical.target
#
# [Service]
# User=YOURNAME
# WorkingDirectory=/home/YOURNAME/ScannerTesting
# Environment=DISPLAY=:0
# Environment=PYTHONUNBUFFERED=1
# ExecStart=/home/YOURNAME/ScannerTesting/.venv/bin/python scanner.py
# Restart=always
# RestartSec=3
#
# [Install]
# WantedBy=graphical.target