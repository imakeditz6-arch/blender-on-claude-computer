import sys,glob,json,numpy as np; from PIL import Image,ImageDraw
d,out,cols,w=sys.argv[1],sys.argv[2],int(sys.argv[3]),int(sys.argv[4]); F=sorted(glob.glob(d+'/*.npy')); n=len(F); a,b=(int(sys.argv[5]),int(sys.argv[6])) if len(sys.argv)>6 else (0,n-1); m=int(sys.argv[7]) if len(sys.argv)>7 else cols*cols; I=[]
for i in np.linspace(a,min(b,n-1),m).round().astype(int): im=Image.fromarray(np.load(F[i])[...,::-1]).resize((w,w*9//16),Image.LANCZOS); ImageDraw.Draw(im).text((w-40,4),str(i),fill=(255,255,0)); I.append(np.asarray(im))
Image.fromarray(np.vstack([np.hstack(I[i:i+cols]) for i in range(0,len(I),cols)])).save(out); print('frames',n)
