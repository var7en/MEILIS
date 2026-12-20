"""Original chess silhouettes, antialiased for the 54px squares."""
from PIL import Image,ImageDraw,ImageFilter
from pathlib import Path
with Path(__file__).with_name("pieces.h").open("w") as out:
 out.write("static const uint8_t pieces[6][48*48]={\n")
 for k in range(1,7):
    im=Image.new("L",(192,192));draw=ImageDraw.Draw(im)
    def poly(*p,v=255):draw.polygon([i*4 for i in p],v)
    def circle(x,y,r,v=255):draw.ellipse(tuple(i*4 for i in [x-r,y-r,x+r,y+r]),v)
    poly(9,41,12,36,36,36,39,41)
    poly(15,33,19,24,29,24,33,33)
    if k==1:
        circle(24,15,7);poly(15,23,33,23,33,25,15,25)
    if k==2:
        poly(14,32,23,19,12,24,8,20,18,9,18,5,24,9,29,9,35,16,36,32)
        circle(19,15,1.6,0)
    if k==3:
        poly(24,5,14,18,15,22,20,25,28,25,33,21,34,18)
        poly(29,9,31,11,23,19,21,17,v=0);circle(24,5,2)
    if k==4:poly(11,8,17,8,17,14,21,14,21,8,27,8,27,14,31,14,31,8,37,8,37,18,30,24,18,24,11,18)
    if k==5:
        poly(7,14,17,21,16,10,22,20,24,7,26,20,32,10,31,21,41,14,31,27,17,27)
        for x,y in [(7,14),(16,10),(24,7),(32,10),(41,14)]:circle(x,y,2)
    if k==6:
        poly(22,4,26,4,26,17,22,17);poly(18,7,30,7,30,11,18,11)
        circle(17,19,6);circle(31,19,6);poly(12,20,36,20,29,28,19,28)
    edge=im.filter(ImageFilter.MaxFilter(13)).resize((48,48),Image.Resampling.LANCZOS)
    im=im.resize((48,48),Image.Resampling.LANCZOS)
    out.write('{'+','.join(str((a//17)*16+b//17) for a,b in zip(edge.tobytes(),im.tobytes()))+'},\n')
 out.write('};\n')
