import numpy as np,cv2
from PIL import Image
for s in['yara','asad','hawas-black','cdn-intense']:
    c=Image.open(f'cutouts/{s}.png'); c.save(f'composition/assets/{s}.png')
    a=np.array(c)[...,3].astype(np.float32)/255; e=cv2.GaussianBlur(a,(0,0),7); r=np.clip(a*(1-e)*2.1,0,1)**1.1
    o=np.zeros(a.shape+(4,),'uint8'); o[...,:3]=255; o[...,3]=(r*255).astype('uint8'); Image.fromarray(o,'RGBA').save(f'composition/assets/{s}-rim.png')
    print(s,c.size)
