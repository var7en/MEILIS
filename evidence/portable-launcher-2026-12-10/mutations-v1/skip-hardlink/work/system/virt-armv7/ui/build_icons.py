"""Generate matching 64px monochrome masks for the editor and guest."""
from pathlib import Path
from PIL import Image, ImageDraw
import math

root = Path(__file__).resolve().parent
out = root.parents[2]/'OS-BUILDER/public/symbols'
out.mkdir(parents=True, exist_ok=True)
with (root/'symbols.h').open('w') as stream:
    stream.write('static const unsigned char symbols[16][4096] = {\n')
    for i in range(1,17):
        mask = Image.new("L",(256,256))
        draw=ImageDraw.Draw(mask)
        def line(*xy): draw.line([int(n*4) for n in xy],255,12,joint="curve")
        def box(x,y,w,h,r=3): draw.rounded_rectangle((4*x,4*y,4*(x+w),4*(y+h)),4*r,outline=255,width=11)
        def circle(x,y,r): draw.ellipse((4*(x-r),4*(y-r),4*(x+r),4*(y+r)),outline=255,width=11)
        if i==1:
            for y in (14,34):
                for x in (14,34): box(x,y,16,16,4)
        if i==2:
            for y,x in ((19,24),(32,39),(45,27)):
                line(13,y,x-5,y); line(x+5,y,51,y); circle(x,y,5)
        if i in (3,8,9):
            line(13,30,13,18,26,18,31,22,49,22,49,26)
            box(12,25,40,23,4)
        if i==4:
            box(16,11,32,42,6)
            line(23,22,41,22)
            for y in (32,42):
                for x in (24,32,40): circle(x,y,2)
        if i==5:
            line(16,16,22,14,28,24,23,29,27,35,35,41,40,36,50,42,48,48,42,50,33,47,24,40,17,31,14,22,16,16)
        if i==6:
            circle(32,35,17);line(32,35,39,26);line(26,12,38,12);line(32,12,32,19);line(45,22,49,18)
        if i==7:
            box(14,21,36,30,5)
            draw.arc((96,44,160,112),180,360,255,12)
            line(24,19,24,26);line(40,19,40,26)
            line(32,30,32,42);line(26,36,38,36)
        if i==10:
            line(14,49,50,49,47,43,17,43,14,49)
            line(21,43,23,27,17,24,17,14,25,14,25,20,29,20,29,14,35,14,35,20,39,20,39,14,47,14,47,24,41,27,43,43)
        if i==11:
            circle(32,32,19);circle(32,32,13)
        if i==12:
            box(13,16,38,34,5);line(24,12,24,21);line(40,12,40,21);line(14,27,50,27)
            for x in (23,32,41): line(x,34,x,40)
        if i==13:
            line(15,16,49,16,52,19,52,40,49,43,31,43,21,51,21,43,15,43,12,40,12,19,15,16)
            line(20,26,44,26);line(20,34,36,34)
        if i==14:
            circle(32,32,19);draw.ellipse((93,54,163,202),outline=255,width=10)
            line(14,32,50,32)
        if i==15:
            box(14,14,36,36,4);line(19,19,45,45);line(19,45,45,19)
        if i==16:
            box(13,13,38,38,4)
            for n in [26,38]:line(13,n,51,n);line(n,13,n,51)
        mask=mask.resize((64,64),Image.Resampling.LANCZOS)
        png=Image.new('RGBA',mask.size,'white');png.putalpha(mask);png.save(out/f'{i}.png')
        stream.write('{'+','.join(map(str,mask.tobytes()))+'},\n')
    stream.write('};\n')
