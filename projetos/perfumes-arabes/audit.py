import numpy as np, cv2
from PIL import Image
import sys
for s,f in [('yara','yara.webp'),('asad','asad.png'),('hawas-black','hawas-black.jpg'),('cdn-intense','cdn-intense.jpg')]:
    im=Image.open('source/'+f); print(s,im.size,im.mode,im.format)
    a=np.array(im.convert('RGBA')).astype(int)
    print(' corners',a[0,0],a[0,-1],a[-1,0],a[-1,-1])
    if s=='asad': m=a[...,3]>128; print(' alpha hist',np.histogram(a[...,3],8,(0,256))[0])
    else: m=(255-a[...,:3].min(2))>25
    n,l,st,_=cv2.connectedComponentsWithStats(m.astype('uint8')); 
    b=st[1+st[1:,4].argmax()]; print(' bbox xywh',b[:4], 'comps',n-1)
    bgdev=(255-a[...,:3].min(2)); print(' bg dev p50/p99 in outer 20px',np.percentile(bgdev[:20],[50,99]),np.percentile(bgdev[:,:20],[50,99]))
