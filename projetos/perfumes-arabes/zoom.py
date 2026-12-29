import sys
from PIL import Image
T=[('yara',(0,0)),('yara',(200,0)),('yara',(10,720)),('yara',(200,720)),('hawas-black',(10,200)),('hawas-black',(300,700)),('cdn-intense',(0,0)),('cdn-intense',(250,180)),('cdn-intense',(0,790)),('asad',(0,380)),('asad',(200,0)),('asad',(200,720))]
W=Image.new('RGB',(6*400,4*400))
for i,(s,o) in enumerate(T):
    c=Image.open(f'cutouts/{s}.png').crop((o[0],o[1],o[0]+200,o[1]+200))
    for j,b in enumerate([(0,0,0),(0xC9,0xA4,0x5C)]):
        t=Image.new('RGB',(200,200),b); t.paste(c,(0,0),c); W.paste(t.resize((400,400),0),((i%6)*400,(i//6*2+j)*400))
W.save(sys.argv[1])
