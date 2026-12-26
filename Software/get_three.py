import urllib.request, os
os.makedirs('web', exist_ok=True)
base = 'https://unpkg.com/three@0.160.0/'
files = {'three.module.js': 'build/three.module.js',
         'OrbitControls.js': 'examples/jsm/controls/OrbitControls.js',
         'PLYLoader.js': 'examples/jsm/loaders/PLYLoader.js'}
for name, path in files.items():
    urllib.request.urlretrieve(base + path, 'web/' + name)
    print(name, os.path.getsize('web/' + name), 'bytes')