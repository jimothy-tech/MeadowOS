"""Build four permanent landscape layers and the corresponding after-dark palettes."""
from pathlib import Path
from random import Random

import numpy as np
from PIL import Image, ImageDraw

import landscape as scene


ART = Path(__file__).parent / 'plasma/contents/ui/art'
SPRING = ['aa5171', 'de7189', 'ff9caa', 'ffdabd']
GREEN = ['285646', '477c4d', '72a75e', 'b5ce7d']
TREES = {
    'spring': (SPRING, GREEN),
    'summer': (['255b48','438851','73ae55','bddb79'], ['214c41','366f47','609751','9dc565']),
    'autumn': (['923e36','c65c32','ed903f','ffcf68'], ['424f34','727936','b09f41','e9c665']),
    'winter': (['6285ad','90b2d9','ccdef3','fffafa'], ['234d48','49766b','abcfc6','ecfafe'])
}


def recolor_season(name):
    """Retint the distant hills, water and meadow before drawing the cottage."""
    image=np.asarray(scene.canvas,dtype=float).copy()
    r,g,b = image.transpose(2,0,1)
    y,x=np.ogrid[:scene.HEIGHT,:scene.WIDTH]
    grass=(g>r*.92)&(b<g*.88)&(y>150)
    lake=(y>=189)&(y<251)&(g>r)&(b>g*.83)&(x<377)
    sky=(y<150)&(r<g)&(g>182)&(b>210)
    # Retain evergreen needles beside the cottage when the meadow turns gold or white.
    pine_shadow=(image==[49,97,90]).all(axis=2)
    pine_tip=(image==[72,128,92]).all(axis=2)
    if name=='spring':
        image[grass]*=[.88,.97,1.12]
    if name=='summer':
        image[grass]*=[.79,.94,1.14]
        image[lake]*=[.84,.98,1.01]
        image[sky]*=[.88,.98,1.01]
    if name=='autumn':
        image[grass]=np.stack((g*1.14+20,g*.82,b*.76+12),-1)[grass]
        image[lake]*=[1.21,.96,1.01]
        image[sky]=np.stack((g*.98+20,g*.89,b*.86),-1)[sky]
        high=(y<188)&(b<200)&(r<125)
        image[high]=np.stack((g*1.08,g*.71,b*.63),-1)[high]
        image[pine_shadow]=[45,80,63]
        image[pine_tip]=[99,130,76]
    if name=='winter':
        ice=np.stack((g*.59+86,g*.46+126,g*.25+198),-1)
        image[grass]=ice[grass]
        image[sky]*=[1.17,1.03,1.02]
        image[lake]=image[lake]*.38+np.array([116,143,159])
        # Soften and partly cover the gravel path.
        path=(y>222)&(x>270)&(r>210)&(g>140)&(b<170)
        image[path]=[189,211,236]
        image[pine_shadow]=[44,88,84]
        image[pine_tip]=[166,205,198]
    scene.canvas.paste(Image.fromarray(image.clip(0,255).astype('uint8')))


def crop_patch(season):
    """Distinct foreground props without changing the original walk or rabbit."""
    rng=Random(970)
    if season=='summer':
        for x in [56,73,92,502,517,530,562,581,597,611]:
            y=rng.randint(242,272)
            scene.box(x,y,2,26,'436d38')
            scene.blob(x-3,y+14,4,2,'699730')
            scene.blob(x+4,y+18,4,2,'518739')
            for dx,dy in [(4,0),(-4,0),(0,4),(0,-4),(-3,-3),(3,-3),(-3,3),(3,3)]:
                scene.blob(x+dx,y+dy,2,2,rng.choice(['ffba18','ffd72b','ffe443']))
            scene.blob(x,y,3,3,'813c24')
            scene.box(x-1,y-1,2,1,'ce7130')
    if season=='autumn':
        for x,y in [(35,276),(51,274),(62,282),(508,270),(522,274),(546,264),(555,267),(602,260)]:
            scene.blob(x,y+6,10,2,'a2583b')
            scene.blob(x,y,9,7,'a9422b')
            for dx in [-6,-3,0,3,6]:
                scene.blob(x+dx,y,2,6-abs(dx)//3,'f67722')
                scene.box(x+dx-1,y-3,1,5,'ffac29')
            scene.line((x,y-5,x+1,y-9,x+4,y-9),'52652d',2)
            scene.blob(x-4,y-7,3,1,'8a9024')
    if season=='winter':
        # Snow banks sit on the actual shingle, gable and fence geometry.
        for path in [[453,110,513,110,551,165],[405,169,454,101,506,169]]:
            scene.line(path,'bed2ec',6)
            scene.line(path,'fffafa',4)
        for x in range(461,547):
            y=113+int(max(0,x-513)*1.44)
            scene.box(x,y,1,rng.randint(2,7),'eaf7ff')
        for x0,x1,y0,slope in [(-3,93,256,.15),(494,638,250,-.09)]:
            for x in range(x0,x1,24):
                scene.box(x-5,int(y0+(x-x0)*slope)-9,12,3,'ffffff')
            scene.line((x0,y0+1,x1,int(y0+(x1-x0)*slope)+1),'f7fbff',3)
        for x,y,r in [(543,269,13),(543,250,10)]:
            scene.blob(x,y,r,r,'91aed0')
            scene.blob(x-1,y-1,r-1,r-1,'fffafa')
        scene.box(534,257,18,4,'bc4451')
        scene.box(546,259,4,10,'ea6054')
        scene.box(537,248,2,2,'3b3552')
        scene.box(544,248,2,2,'3b3552')
        scene.line((540,251,533,252),'ec8136',2)
        scene.box(531,241,23,3,'58405a')
        scene.box(535,232,14,10,'58405a')
        scene.box(535,238,14,3,'e9564d')
        for y in [264,270]:scene.box(540,y,2,2,'3b3552')


def vegetable_beds(winter):
    """Leave the first strip of meadow and the dock landing clear of the plots."""
    rng=Random(117)
    for row in range(3):
        y=267+17*row
        x=175-6*row
        for dy in range(15):
            left=x-dy//3
            color=['e5f2ff' if winter else 'f7c788','b66c46','9d583e'][min(dy,2)]
            scene.box(left,y+dy,129,1,color if dy<13 else '6a4746')
            if 2<=dy<=11:
                for _ in range(9):
                    scene.box(left+rng.randrange(126),y+dy,rng.randint(1,3),1,rng.choice(['874239','c67b4b']))
        for j in range(6):
            scene.blob(x+9+j*21,y+8,7,2,'673c39')
    # A little sprout marker at the entrance.
    scene.box(152,283,4,19,'703d40')
    scene.box(153,284,2,17,'e6a465')
    scene.box(143,274,21,14,'744241')
    scene.box(144,275,19,11,'ffc37c')
    scene.box(145,276,17,1,'ffea94')
    scene.line((153,284,153,280,157,278),'427744',2)
    scene.blob(156,279,2,1,'69963d')
    scene.blob(150,280,2,1,'679143')


def growth_layers(name):
    """Five cached transparent layers let crops update without redrawing the meadow."""
    for stage in range(5):
        layer=Image.new('RGBA',(156,64))
        pen=ImageDraw.Draw(layer)
        def oval(x,y,w,h,color):
            pen.ellipse((x-w,y-h,x+w,y+h),'#'+color)
        for row in range(3):
            for j in range(6):
                x=34+j*21-row*6
                y=23+row*17
                if stage==0:
                    oval(x,y-1,1,1,'eeb46e')
                    continue
                height=stage*3 if name=='summer' else 2*stage
                pen.line((x,y,x,y-height),'#345439',2)
                for side in [-1,1]:
                    for n in range(min(stage,3)):
                        u=x+side*(3+n)
                        v=y-2-n*3
                        oval(u,v,min(4,stage+1),2,'34643b')
                        oval(u,v-1,min(3,stage),1,'8dc444' if side<0 else '68a93b')
                if stage==3:
                    oval(x,y-height-2,2,2,'fff3c9' if name!='winter' else 'd5aed5')
                    oval(x,y-height-2,1,1,'ffb738' if name!='winter' else '9869b5')
                if stage!=4:
                    continue
                if name in ['spring','summer']:
                    for dx,dy in [(-3,-4),(3,-7),(0,-height-1)]:
                        u,v=x+dx,y+dy
                        r=2 if name=='spring' else 3
                        oval(u,v,r,r,'962c43')
                        oval(u,v-1,r, r-1,'ff4863' if name=='spring' else 'f54124')
                        pen.point((u-1,v-1),'#fff4ac')
                        pen.line((u-1,v-r,u+1,v-r),'#446f2b')
                elif name=='autumn':
                    oval(x,y-4,7,5,'a53921')
                    for dx in [-4,0,4]:
                        oval(x+dx,y-5,2,4,'ff8c17')
                        pen.line((x+dx-1,y-7,x+dx-1,y-5),'#ffcb46')
                    pen.line((x,y-9,x+2,y-11),'#376237',2)
                else:
                    oval(x,y-5,6,5,'714584')
                    oval(x,y-7,5,4,'ad79c5')
                    oval(x-1,y-8,3,2,'edc5f0')
                    for dx in [-4,4]:oval(x+dx,y-3,3,2,'539676')
        def save_frame(key):
            """Night and day use identical crop positions and transparent edges."""
            layer.save(ART/f'{name}-{key}.png')
            rgba=np.asarray(layer).copy()
            rgba[:,:,:3]=rgba[:,:,:3]*[.51,.51,.65]+[14,15,44]
            Image.fromarray(rgba).save(ART/f'{name}-night-{key}.png')

        save_frame(stage)
        if stage == 4:
            # Snake across the beds starting at the path. Only swap this small layer per pick.
            for index in range(18):
                row, column = divmod(index, 6)
                x = 34 + (column if row == 1 else 5-column)*21 - row*6
                y = 23 + row*17
                # Pumpkin shadows extend one pixel below the planting line.
                pen.rectangle((x-9,y-17,x+9,y+int(name=='autumn')), fill=(0,0,0,0))
                save_frame(f'pick{index+1}')


def build(name):
    """Keep one seed for all seasons so every feature stays anchored."""
    scene.rand.seed(41)
    scene.cherry,scene.foliage=TREES[name]
    # Sample the gradient in isolation so mountains never get mistaken for sky.
    scene.gradient(0,90,'75c7ea','b7e3f4')
    scene.gradient(90,180,'b7e3f4','ffe3cf')
    recolor_season(name)
    sky_color=np.array(scene.canvas)[:153,270].copy()
    scene.sky_and_lake()
    scene.terrain()
    recolor_season(name)
    scene.decorate()
    crop_patch(name)
    vegetable_beds(name=='winter')
    growth_layers(name)
    scene.canvas.save(ART/f'{name}.png')
    scene.night_scene(sky_color)
    scene.canvas.save(ART/f'{name}-night.png')


if __name__=='__main__':
    for name in TREES:
        build(name)
