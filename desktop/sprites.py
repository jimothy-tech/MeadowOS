"""Small hand-drawn Meadow icons, made for integer scaling."""
from PIL import Image, ImageDraw


def stamp(target, x, y, art, inks):
    for row, pattern in enumerate(art.strip().split()):
        for col, letter in enumerate(pattern):
            if letter in inks:
                target.putpixel((x+col,y+row),tuple(bytes.fromhex(inks[letter]))+(255,))


def icon(name, art, inks):
    rows=art.strip().split()
    size=max(max(map(len,rows)), len(rows))
    image=Image.new('RGBA',(size,size))
    stamp(image, (size-max(map(len,rows)))//2,(size-len(rows))//2,art,inks)
    image.save(name+'.png')


base=dict(k='653943',d='a75140',t='e38553',y='ffba3c',l='ffeb76',w='fff9e5',
          p='ffa2a6',r='ef5c65',g='569253',s='a6d85e',b='694355',m='ffd3b6')
icon('chicken','''
.........kk.kk.....
........krrkrrk....
........kprrrrkkk..
.........krrrkrpk..
........kkwwwmkk...
..kk...kwwwwwwwk...
.kwwk.kwwwwwwkwk...
.kwmwkkwwwwwwkwkk..
..kwwwwwwwwppwwyyk.
.kwwwwwwwwwwwwkkk..
.kmwwwmmmwwwwwkrk..
..kwmmwwwmwwwmkrk..
..kmwwwwtmwwmmkk...
...kmmmmmwwmmk.....
....kmmmmmmmk......
.....kkkkkkk.......
.......d..d........
......ddd.ddd......
''',base)
icon('bunny','''
...kkk....kkk...
..kwwwk..kwwwk..
..kwpwk..kwpwk..
..kwpwk..kwpwk..
..kwpwk..kwpwk..
..kwpwkkkkwpwk..
..kwwwwwwwwwwk..
.kwwwwwwwwwwwwk.
kwwwwwwwwwwwwwwk
kwwwkkwwwwkkwwwk
kwppkkwwwwkkppwk
kwppwwwkkwwwppwk
kwwwwwwwwwwwwwwk
.kmmwwwwwwwwmmk.
..kkmmmmmmmmkk..
....kkkkkkkk....
''',base)
icon('sunflower','''
.......kkk.......
...kk.klllk.kk...
..kllkylllykllk..
.klllyyyyyyylllk.
.klyyykkkkkyyylk.
..kyykdddddkyyk..
.kyykdtddtddkyyk.
klyykddkkkddkyylk
klyykddkkkddkyylk
klyykdddddddkyylk
.kyyykdddddkyyyk.
..kyyykkkkkyyyk..
.klyyyyyyyyyyylk.
.klyykyylyykyylk.
..kyk.klllk.kyk..
...k...kyk...k...
.......kkk.......
''',base)
icon('weather','''
...........yy................
....y......yy......y.........
.....y............y..........
.........yyyyyy..............
.......yyllllllyy............
......yylwwlllllyy...........
.....yylwwlllllllyy..........
.....ylwwllllllllly..........
.....ylwlllllllllly..........
.yy..ylllllllllllly..yy......
.....ylllllllllllly..........
.....yyllllllllbbbbb.........
......yylllllbbwwwwwbb.......
.......yylllbwwwwwwwwwb......
....y....yybwwwwwwwwwwb......
...y....bbbwwwwwwwwwwwwbbb...
.......bwwwwwwwwwwwwwwwwwwb..
......bwwwwwwwwwwwwwwwwwwwb..
......bawwwwwwwwwwwwwwwwawab.
......baaaawwwwwwwwwwwaaaaab.
.......bbbbbbbbbbbbbbbbbbbb..
''',dict(base,a='acdce6',b='625067',y='de8542'))
icon('sprout','''
...........kkkkk
.........kkssssgk
........ksssgggk.
kkkk...kssggggk..
ksssk..ksgggkk...
kgsssk.kggkk.....
.kgssskkgk.......
..kkggkgk........
....kkkgk........
......kgk........
.....kkkkk.......
''',base)
icon('trash','''
...kk...kk....
..kssk.kssk...
..kgssksggk...
...kkkgkkk....
.....kgk......
.kkkkkkkkkkkk.
ktmmmmmmmmmmtk
kttttttttttttk
.kkkkkkkkkkkk.
.ktytttttttdk.
.ktyttwwtttdk.
..kttwwwwtdk..
..ktttwwttdk..
..ktttttttdk..
...kddddddk...
....kkkkkk....
''',base)
icon('heart','''
..kkk...kkk..
.kpppk.kpppk.
kprrrrprrrrrk
krrwrrrrrrrrk
krrrrrrrrrrrk
.krrrrrrrrrk.
..krrrrrrrk..
...krrrrrk...
....krrrk....
.....krk.....
......k......
''',base)


def satchel(name, colors, emblem):
    """Use the same tabbed folder silhouette and change its badge and dye."""
    image=Image.new('RGBA',(32,32))
    draw=ImageDraw.Draw(image)
    ink='#673f49'
    dark, mid, light=['#'+c for c in colors.split()]
    def frame(x,y,w,h,fill):
        draw.rectangle((x+1,y,x+w-2,y+h-1),fill)
        draw.rectangle((x,y+1,x+w-1,y+h-2),fill)
    frame(2,4,13,12,ink);frame(1,7,30,21,ink)
    frame(3,5,11,9,light);frame(2,8,28,19,dark)
    draw.rectangle((3,8,27,9),mid)
    frame(3,9,26,9,ink);frame(4,10,24,7,'#fff7d7')
    frame(1,11,30,17,ink);frame(2,12,28,15,mid)
    draw.rectangle((3,12,28,13),light)
    draw.rectangle((2,14,2,24),light)
    draw.rectangle((3,25,28,26),dark)
    draw.rectangle((28,15,29,25),dark)
    draw.line((4,24,26,24),light)
    # The interface layers folder glyphs at display resolution instead of a clasp.
    if not emblem:
        draw.rectangle((13,11,18,20),ink)
        draw.rectangle((14,12,17,19),dark)
        draw.rectangle((14,16,17,18),'#ffdb68')
    image.save(name+'.png')


if __name__ == '__main__':
    colors=['c47746 f1ae63 ffdd94','ac626a f39598 ffd4bc','518c72 8fc7a1 cef1b8',
            '5387a8 83bdd7 c1e8ed','ae72ac eba4cf ffd1e6','ae703d f7b65b ffe497',
            '856aaf bfa7eb e4d7ff','b96d53 ee966f ffd7a6','649358 a4ca69 e3ed98']
    for i,palette in enumerate(colors):
        satchel('satchel'+str(i),palette,i)
