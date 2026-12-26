"""MeadowOS lake and orchard wallpaper, drawn on a shared 640 x 360 grid."""
from math import sin, cos, pi
from random import Random
from functools import lru_cache

import numpy as np
from PIL import Image, ImageDraw, ImageColor
from dock import draw_dock

WIDTH, HEIGHT = 640, 360
canvas = Image.new('RGB', (WIDTH, HEIGHT))
draw = ImageDraw.Draw(canvas)
rand = Random(41)
pick, number = rand.choice, rand.randint


@lru_cache(None)
def rgb(color):
    return ImageColor.getrgb('#' + color) if isinstance(color, str) else color


def box(x, y, w, h, color):
    draw.rectangle((x, y, x+w-1, y+h-1), fill=rgb(color))


def blob(x, y, w, h, color):
    draw.ellipse((x-w, y-h, x+w, y+h), fill=rgb(color))


def line(coords, color, width=1):
    draw.line(coords, fill=rgb(color), width=width)


def shape(coords, color):
    draw.polygon(coords, fill=rgb(color))


def gradient(y1, y2, a, b):
    for y in range(y1, y2):
        t = (y-y1)/(y2-y1)
        box(0, y, WIDTH, 1, tuple(round(c*(1-t)+d*t) for c,d in zip(rgb(a),rgb(b))))


def sprite(x, y, pattern, palette):
    for dy,row in enumerate(pattern.split('/')):
        for dx,c in enumerate(row):
            if c in palette:
                box(x+dx,y+dy,1,1,palette[c])


def cloud(x, y, size):
    """Light from upper left; small detached puffs break up the cloud bank."""
    puffs = [(0,0,0.61),(-.65,.16,.44),(.55,.22,.43),(.96,.29,.29),
             (-1.06,.36,.24),(-.37,-.25,.48),(.16,-.06,.43),(-1.37,.4,.12)]
    for n in range(27):
        a = rand.uniform(-1.25,1.18)
        puffs.append((a,.4-(1-abs(a))*rand.uniform(.12,.98),rand.uniform(.06,.19)))
    for offset, color in [(0,'ffd6cb'),(-.105,'ffe7ce'),(-.21,'fff8e3')]:
        for dx,dy,r in puffs:
            blob(round(x+dx*size),round(y+(dy+offset)*size),round(size*r),round(size*r*.79),color)
    for n in range(14):
        box(x+number(-size,size), y+number(size//4,size//2),number(4,size),number(1,2),pick(['fff2da','ffe4d3','ffd6cb']))


def ridge(points, amplitude):
    """One ridgeline with several scales of rocky variation."""
    xs=np.arange(WIDTH)
    heights=np.interp(xs,*zip(*points))
    for step in [16,8,4,2]:
        knots=list(range(0, WIDTH+step, step))
        heights += np.interp(xs,knots,[rand.uniform(-1,1)*amplitude*step**.5 for k in knots])
    return heights.astype(int)


def mountain(x,y,r):
    """Folded alpine peak with snow on the sunlit ridges."""
    spans = [(-1,1),(-.59,.58),(-.45,.5),(-.18,.19),(0,0),(.21,.24),(.35,.32),(.6,.65),(1,1)]
    top=ridge([(x+i*r,y+j*r*.77) for i,j in spans],.62)
    for i in range(max(0,x-r),min(x+r,WIDTH)):
        d=i-x
        h=int(top[i])
        if h>175: continue
        shade= d>0
        box(i,h,1,184-h,'9697ca' if shade else 'c8bce0')
        snow=int(y+.77*abs(d)*.36+(.19+.09*sin(i*.25)+.04*cos(i*.85))*r)
        if h<snow:
            box(i,h,1,snow-h,'dae0ef' if shade else 'fff2e6')
        if d < 0:
            for v in [-.6,-.34,-.22,-.04]:
                a=int(y+.22*r+(-d+r*v)*1.45+3*sin(i*.42))
                if h<=a<178 and -d+r*v>0:
                    box(i,a,1,max(1,int((-d+r*v)*.45)), 'a7a7d6' if a>snow else 'e6d8e7')
        elif d<r*.65:
            a=int(h+2+d*.95+sin(i*.3)*3)
            box(i,a,1,number(1,6),'b2addb' if a>snow else 'f9ebe7')


def fir(x, y, h, shade, light):
    box(x,y-h,1,h,shade)
    for k in range(2,h):
        r=round(k*.21*(.68+.32*sin(k*1.3+x)))
        line((x-r,y-h+k,x+r,y-h+k),shade)
        if k%3:line((x-r,y-h+k,x-r//2,y-h+k-1),light)


def canopy(x,y,w,h,colors):
    """Paint clustered, dappled foliage in bands of shade and light."""
    dark,mid,light,tip=colors
    blob(x,y,w,h,dark)
    for _ in range(w*3):
        a=rand.random()*pi*2
        dx,dy=int(w*cos(a)),int(h*sin(a))
        r=number(1,max(2,w//4))
        blob(x+dx,y+dy,r,round(.75*r),dark)
    for cy in range(h,-h-2,-max(1,h//4)):
        width=int(w*max(0,1-(cy/(h+1))**2)**.5)
        for _ in range(width//2+2):
            dx,dy=number(-width,width),cy+number(-2,2)
            c=dark if dy>h*.68 else mid if dy>h*.05 else light
            r=number(1,max(w//4,2))
            blob(x+dx,y+dy,r,max(1,r//2),c)
            for n in range(3):
                box(x+dx+number(-r,r),y+dy-number(0,r//2+1),number(1,3),1,
                    pick([light,tip]) if dy<h*.07 else pick([mid,light]))


def sky_and_lake():
    gradient(0,90,'75c7ea','b7e3f4')
    gradient(90,180,'b7e3f4','ffe3cf')
    for x,y,s in [(19,101,69),(129,111,28),(236,59,17),(365,92,28),
                  (473,53,56),(558,84,35),(623,30,68),(175,85,8)]:
        cloud(x,y,s)
    for x,y in [(278,52),(295,58),(289,45),(338,89),(208,93)]:
        line((x-3,y-1,x-1,y,x,y+1,x+2,y-1,x+4,y-1),'7486aa')
    for x,y,r in [(47,93,118),(177,104,108),(225,83,123),(364,94,105),(297,107,103),(419,77,90)]:
        mountain(x,y,r)
    for n,(points,low,high) in enumerate([
        ([(0,110),(80,134),(150,132),(220,153),(279,134),(356,141),(445,108),(639,143)],'8095b2','96acbf'),
        ([(0,126),(116,160),(195,147),(269,161),(323,143),(402,150),(531,116),(639,143)],'6595a0','77afb1'),
        ([(0,151),(114,171),(211,164),(290,174),(357,158),(464,141),(639,155)],'447f82','64a894')]):
        heights=ridge(points,.8)
        for x,h in enumerate(heights):
            h=int(h)
            box(x,h,1,186-h,low)
            if x%2==0:fir(x,h+3,number(3,7+n*4),low,high)
    box(0,183,640,4,'498d80')
    for x in range(0,640,2):
        h=int(181+3*sin(x*.044))
        blob(x,h,number(3,8),number(3,8),'498d80')
        blob(x-2,h-3,number(3,7),number(2,6),'80b777')
    for x in list(range(0,86,4))+list(range(317,421,4)):
        fir(x,186,number(12,32),'337074','51997d')
    box(0,187,640,2,'ffe5ae')
    gradient(189,264,'9edcd9','429fb9')
    for y in range(189,250):
        for x in range(0,430,3):
            color=np.array(canvas.getpixel((max(0,x+number(-2,2)),max(0,185-(y-189)*2))))
            t=0.52*(1-(y-189)/65)
            base=np.array(canvas.getpixel((x,y)))
            box(x,y,number(3,7),1,tuple((base*(1-t)+color*t).astype(int)))
    for _ in range(680):
        x,y=number(0,425),number(190,256)
        box(x,y,number(1,12),1,pick(['8ed7d2','abebda','74c4c7','64b8c6']))
    for _ in range(105):
        x,y=number(100,300),number(190,236)
        box(x,y,number(1,6),1,'fff8d3')
        if number(0,10)==0: box(x+1,y-1,1,3,'fffde5')
    for x,y in [(185,223),(199,220),(209,223)]:
        box(x-2,y+4,12,1,'c1e8d9')
        sprite(x,y,'....ww../....wkz./w.wwww../.wwwww..',dict(w='fffadc',k='67475d',z='ffb053'))


foliage=['356752','518747','80af4c','bdcf63']
cherry=['aa5171','de7189','ff9caa','ffdabd']


def terrain():
    land=ridge([(0,219),(67,235),(141,251),(226,249),(289,228),(351,210),(456,196),(639,182)],.52)
    for x,y in enumerate(land):
        y=int(y)
        box(x,y,1,HEIGHT-y,'a9ce58')
        box(x,y,1,number(1,3),'e1df76')
        box(x,y+3,1,number(1,3),'85b64a')
    for n in range(850):
        x=number(0,639)
        y=number(int(land[x])+4,359)
        blob(x,y,number(3,25),number(1,4),pick(['bfd765','91c34d','b7d75e','a3ca50']))
    for x in range(0,85,9):
        canopy(x,212+x//4,number(9,18),number(9,16),foliage)
    for x in range(321,639,7):
        canopy(x,212-(x-320)//14,number(8,16),number(7,16),foliage)
    for x in (340,361,380,594,607,620,633):
        fir(x,205,number(49,85),'31615a','48805c')
    for x,y,w,h in [(455,226,106,8),(521,224,120,11),(584,217,72,16)]:
        blob(x,y,w,h,'709f44')
    for y in range(222,360):
        t=(y-222)/138
        x=int(462-132*t+sin(t*9)*20)
        w=int(9+47*t)
        box(x-w+number(-4,3),y,2*w+number(-4,5),1,'faD486')
        for n in range(4):
            box(x+number(-w,w),y,number(1,6),1,pick(['eba86b','ffe19b','f4c277']))
    for _ in range(3200):
        x=number(0,639)
        y=number(int(land[x]),359)
        if canvas.getpixel((x,y))[0]>210:continue
        c=pick(['629741','89b541','e0e46a','fff087','78af40'])
        box(x,y,number(1,3),1,c)
        if y>=249 and number(0,2)==0:
            line((x-1,y-2,x,y,x+2,y-2),c)
    draw_dock(box,pick)


def tree(x,y,size,palette):
    for dx,dy in [(-.86,-.82),(.75,-1.28),(-.56,-1.2),(.29,-1.55)]:
        coords=[x,y,x-int(size*dx*.17),y-size//2,x+int(size*dx*.52),y-int(size*.73),x+int(size*dx),y+int(size*dy)]
        line(coords,'633b4b',max(4,size//9))
        line([t-2 if i%2==0 else t for i,t in enumerate(coords)],'a75c53',max(1,size//20))
    for dx,dy,s in [(-.7,-.93,.41),(.7,-.98,.48),(-.05,-1.13,.5),(-.5,-1.3,.53),(.44,-1.42,.6),(-.04,-1.65,.49)]:
        canopy(x+int(dx*size),y+int(dy*size),int(s*size),int(s*size*.75),palette)


def cottage():
    """Timber, terracotta shingles, arched doors and flower boxes."""
    timber='713b43'
    box(419,160,121,63,timber)
    box(424,163,112,54,'ffc989')
    box(429,165,57,52,'ffe8af')
    for i in range(6):
        for j in range(3):
            box(427+18*i,212+j*3,16,2,pick(['bd7057','d78a60','e09c71']))
    for x in (422,433,481,489,527,536):
        box(x,166,4,51,timber);box(x,166,1,50,'ac5b48')
    # Smoke is a separate moving layer.
    box(501,101,15,42,timber);box(503,102,11,33,'c56351')
    for i in range(6):
        box(503,102+i*5,number(3,10),2,'ec9666')
    box(498,98,21,6,timber);box(499,99,19,3,'ec9565')
    shape([408,171,446,115,512,115,551,171],timber)
    for j in range(10):
        y=118+j*5
        x=448+j*3
        for i in range(9):
            a=x+i*7
            box(a,y,7,6,'9c3e46')
            box(a+1,y,6,4,pick(['d14e50','da574e','e86753','c94b4a']))
            box(a+1,y,6,1,'ff9568')
    line([447,114,514,114,552,168,551,172,487,172],timber,3)
    line([447,115,513,115,550,167],'ed7b58',2)
    shape([409,174,454,110,501,174],timber)
    shape([419,171,454,124,490,171],'ffe7a6')
    for x in [434,453,473]:
        box(x,128+abs(x-453),3,44-abs(x-453),timber)
    for x1,x2 in [(430,450),(478,459)]:
        line((x1,171,x2,148),timber,3)
    line((407,172,454,106,504,172),'723b41',9)
    line((407,171,454,105,504,171),'ce4a4e',6)
    line((405,170,454,102,506,170),'ffa36c',2)
    box(419,171,73,4,timber)
    blob(454,148,11,11,timber);blob(454,148,8,8,'85cad1')
    line((454,139,454,157),timber,2);line((445,148,463,148),timber,2)
    for x in (425,469,502):
        y=181
        box(x,y,16,21,timber);box(x+2,y+2,12,17,'6db5c4')
        shape([x+2,y+3,x+13,y+3,x+2,y+16],'b0e5db')
        box(x+7,y+1,2,19,timber);box(x,y+9,16,2,timber)
        box(x-2,y+20,20,6,timber);box(x-1,y+21,18,3,'bd6750')
        for a in range(x-1,x+17,2):
            blob(a,y+19,2,2,'48834c');blob(a,y+number(15,19),1,1,pick(['fb6c77','fff8d9','ffc44b']))
    for c,dy,r in [(timber,0,11),('b2674d',2,9)]:
        blob(455,192+dy,r,r,c);box(455-r,192+dy,r*2+1,28-dy,c)
    for x in [450,454,458,462]:
        box(x,188,1,31,'8b4e42')
    blob(455,193,4,4,timber);blob(455,193,3,3,'ffd378')
    box(460,205,2,2,'ffdb76')
    for y in (219,223):
        box(440,y,32,4,timber);box(440,y,32,2,'f4bb85')
    for x in (409,419,483,494,525,540):
        canopy(x,219,11,7,foliage)
        for n in range(10):
            blob(x+number(-9,8),number(212,218),1,1,pick(['ff7973','ffcd48','fff7c3']))


def fence(start,end,y0,slope):
    for dy in (5,15):
        for offset,width,c in [(1,7,'764246'),(0,5,'cf8151'),(-2,2,'ffd38a')]:
            line((start,y0+dy+offset,end,y0+int((end-start)*slope)+dy+offset),c,width)
    for x in range(start,end+1,24):
        y=y0+int((x-start)*slope)
        box(x-4,y-4,10,29,'73454a');box(x-3,y-4,8,27,'af6548')
        box(x-3,y-4,5,26,'e69d64');box(x-3,y-4,2,27,'ffbd71')
        box(x-5,y-7,12,5,'7e4b49');box(x-4,y-6,10,3,'ffcb80')
        box(x-1,y+4,2,2,'754744');box(x-1,y+15,2,2,'754744')


def blooms():
    for _ in range(530):
        x,y=number(0,639),number(231,355)
        if canvas.getpixel((x,y))[1]-canvas.getpixel((x,y))[0]<7: continue
        r=number(1,2) if y>280 else 1
        c=pick(['fffde1','ffe55b','fff9dc','ff8192','ffa5a7','ffca44','fffbf6'])
        if 86<=x<=168 and y<=250:
            continue
        box(x,y,1,r*3,'588445')
        box(x-r,y+2,r,1,'5f9049')
        box(x-r,y,2*r+1,1,c);box(x,y-r,1,2*r+1,c)
        if r==2: box(x-1,y-1,3,3,c)
        box(x,y,1,1,'f39c47')


def decorate():
    tree(579,211,87,cherry)
    tree(394,211,44,cherry)
    tree(12,236,53,foliage)
    cottage()
    fence(-3,93,256,.15);fence(494,638,250,-.09)
    for x in list(range(0,146,16))+list(range(501,640,15)):
        canopy(x,312+int(17*sin(x*.05)),18,14,foliage)
    snowy = cherry[0]=='6285ad'
    if not snowy:
        blooms()
    mushrooms = [(476,279),(85,298),(71,289),(567,307),(345,272)]
    for x,y in ([] if snowy else mushrooms):
        blob(x,y+6,5,2,'689544')
        box(x-1,y,4,7,'ffe1ac');blob(x,y,6,4,'bc434f')
        blob(x,y-1,5,3,'f15956');box(x-3,y-3,3,2,'fff4cd');box(x+2,y-1,2,2,'fff4cd')
    for n in range(67):
        x=number(340,639);y=number(70,298)
        if 407<x<550 and y<220:continue
        line((x,y,x+1,y-1),pick(cherry[1:]),number(1,2))
    # A visitor on the bank.
    blob(457,286,15,3,'90a6cf' if snowy else '608b49')
    for x in (450,457):
        blob(x,264,3,10,'80505b');blob(x,264,2,9,'fff4d5');box(x-1,257,2,10,'f7a292')
    blob(459,279,10,7,'825059');blob(459,279,9,6,'f7d4b9')
    blob(467,278,4,4,'fffae1');blob(453,273,8,7,'865662');blob(453,272,7,7,'fff8de')
    box(448,272,2,2,'563b47');box(455,272,2,2,'563b47');box(451,274,2,1,'d37376')
    box(456,275,3,1,'ffb299');box(447,275,2,1,'ffb299');box(448,285,6,2,'ffe9ca')
    # Close branches frame the picture, leaving the upper left clear for the clock.
    line((641,23,565,18,495,34,434,29),'85485a',6)
    for x in range(414,660,21):
        canopy(x,number(-2,14)+int((x-420)*.055),number(22,39),number(14,27),cherry)
    for x in range(0,639,12):
        canopy(x,358+int(9*cos(x*.022)),19,14,foliage)


def night_scene(sky_color=None):
    """Blue hour palette with moonlight, reflections and warm window lamps."""
    pixels=np.asarray(canvas,dtype=float)/255
    luminance=pixels@np.array([.26,.62,.12])
    palette=np.array([[15,26,37],[22,38,57],[32,62,77],[55,92,116],[138,149,184]])
    levels=np.array([0,.26,.52,.74,1])
    result=np.stack([np.interp(luminance,levels,palette[:,k]) for k in range(3)],axis=-1)
    result+=np.array([52,42,40])*(pixels-luminance[:,:,None])
    # The clear part of the sky becomes a deep indigo-to-lavender gradient.
    for y in range(153):
        if sky_color is None:
            sky=(pixels[y,:,2]>pixels[y,:,0]) & (pixels[y,:,1]>.75) & (pixels[y,:,2]>.89)
        else:
            sky=(np.rint(pixels[y]*255)==sky_color[y]).all(axis=1)
        result[y,sky]=np.array([22,20,65])+np.array([101,78,106])*(y/153)**1.55
    canvas.paste(Image.fromarray(np.clip(result,0,255).astype('uint8')))
    for i in range(220):
        x,y=number(0,512),number(0,117)
        if canvas.getpixel((x,y))[0]>100:continue
        box(x,y,1,1,pick(['d5c4ef','9088c2','fff4ca']))
        if number(0,12)==0:
            line((x-1,y,x+1,y),'e0cef9');line((x,y-1,x,y+1),'fff8cb')
    blob(128,48,20,20,'ffdda2');blob(127,47,19,19,'fff4c8')
    for i in range(9):
        a=rand.random()*2*pi;r=number(5,16)
        blob(127+int(r*cos(a)),47+int(r*sin(a)),number(1,3),1,'ffe9b6')
    for _ in range(56):
        x,y=number(106,144),number(192,214)
        box(x,y,number(1,8),1,pick(['ffdd9c','ebbc87','faecbd']))
    lights=[(128,48,42,0.3)]
    for x in (425,469,502):
        for dx in (2,9):
            for dy in (183,192):
                box(x+dx,dy,5,7,'f9a35d');box(x+dx,dy,5,4,'ffdb77')
        lights.append((x+7,190,14,.45))
    blob(454,148,8,8,'ffd578');box(453,140,2,17,'934851');box(446,147,17,2,'934851')
    lights.append((454,148,12,.45))
    # Glowing insects are rendered by the simulation, not baked into the scenery.
    lit=np.array(canvas,dtype=float)
    for x,y,r,strength in lights:
        top,left=max(0,y-2*r),max(0,x-2*r)
        block=lit[top:y+2*r,left:x+2*r]
        yy,xx=np.ogrid[:block.shape[0],:block.shape[1]]
        glow=np.exp(-((xx+left-x)**2+(yy+top-y)**2)/(r*r))
        block+=glow[:,:,None]*np.array([255,172,67])*strength
    canvas.paste(Image.fromarray(lit.clip(0,255).astype('uint8')))


if __name__ == '__main__':
    sky_and_lake()
    terrain()
    decorate()
    canvas.save('day.png')
    night_scene()
    canvas.save('night.png')
