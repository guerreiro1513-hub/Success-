from PIL import Image
import sys
W=Image.new('RGB',(4*640,2*1000))
for i,s in enumerate(['yara','asad','hawas-black','cdn-intense']):
    c=Image.open(f'cutouts/{s}.png')
    for j,b in enumerate([(0,0,0),(0xC9,0xA4,0x5C)]):
        t=Image.new('RGB',(640,1000),b); t.paste(c,((640-c.width)//2,(1000-c.height)//2),c); W.paste(t,(i*640,j*1000))
W.save('cutouts_contact_sheet.png')
