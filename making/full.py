import sys,numpy as np; from PIL import Image
Image.fromarray(np.vstack([np.load(f)[...,::-1] for f in sys.argv[2:]])).save(sys.argv[1])
