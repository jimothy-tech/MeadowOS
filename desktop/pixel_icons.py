"""Make a small, original 24px pixel glyph set for the Meadow mockup."""
from PIL import Image, ImageDraw


def badge(name):
    """Use a single inky outline and a stepped shadow on every app tile."""
    image=Image.new('RGBA',(24,24))
    p=ImageDraw.Draw(image)
    ink='#302941'
    white='#fff7e5'
    def circle(x,y,r,c):
        p.ellipse((x-r,y-r,x+r,y+r),c)
    def disc(shadow,fill,highlight):
        circle(11,11,11,ink)
        circle(11,11,10,shadow)
        p.ellipse((1,1,21,19),fill)
        p.line((5,4,8,2,13,2),highlight)
    if name=='steam':
        disc('#1a295a','#3158a4','#629aea')
        p.line((2,12,8,15,15,8),white,3)
        circle(8,15,3,white)
        circle(8,15,2,'#274881')
        circle(15,8,4,white)
        circle(15,8,2,'#274881')
        p.line((1,12,8,15),white,2)
    elif name=='spotify-client':
        disc('#227149','#50ce75','#9eee77')
        for y,x in [(6,4),(10,5),(14,6)]:
            p.line([(x,y+2),(9,y+1),(14,y+1),(21-x,y+3)],ink,2)
    elif name=='discord':
        disc('#5040ac','#746df1','#b09efc')
        p.polygon([(4,15),(5,10),(7,7),(10,6),(10,8),(13,8),(13,6),(16,7),(18,10),(19,15),(15,17),(14,15),(9,15),(8,17)],white)
        for x in (8,14):p.rectangle((x,11,x+1,13),'#5242a3')
    elif name=='firefox':
        disc('#a63265','#ef5d3e','#ffb23b')
        circle(11,12,7,'#9443b1')
        circle(12,11,5,'#5354bc')
        p.polygon([(1,10),(4,3),(5,7),(11,8),(8,11),(9,13),(13,13),(9,16),(5,14)],'#ff9928')
        p.line([(5,8),(8,9),(6,10)],'#ffd161',2)
        p.line([(17,3),(20,9),(19,14),(15,18),(8,18)],'#ffb229',2)
    elif name=='plasmadiscover':
        p.rounded_rectangle((7,1,16,12),3,outline=ink,width=2)
        p.rectangle((2,6,21,22),ink)
        p.rectangle((3,7,20,21),'#438dc5')
        p.rectangle((3,7,20,18),'#58c6dd')
        p.rectangle((4,7,19,8),'#99efec')
        p.line([(10,10),(14,14),(10,18)],white,2)
        p.rectangle((6,13,7,14),white)
    elif name=='utilities-tweak-tool':
        for offset,color in [(0,ink),(1,'#478d89')]:
            for dx,dy in [(0,9),(9,0),(6,6),(6,-6)]:
                for direction in [-1,1]:
                    x,y=11+dx*direction,11+dy*direction
                    p.rectangle((x-2+offset,y-2+offset,x+2-offset,y+2-offset),color)
            circle(11,11,9-offset,color)
        circle(11,11,6,'#81c5ae')
        circle(11,11,4,ink)
        circle(11,11,3,white)
    image.save(name+'.png')


def mailbox(unread):
    """A little red postbox, with a side-mounted flag and a brass latch."""
    im=Image.new('RGBA',(32,38))
    p=ImageDraw.Draw(im)
    ink='#653944'
    p.ellipse((2,33,29,37),'#342c4555')
    p.rectangle((13,18,18,35),ink)
    p.rectangle((14,20,17,34),'#ab6051')
    p.rectangle((14,21,15,34),'#ef9f5f')
    p.line((23,22,18,28),ink,3)
    p.line((22,22,18,26),'#da8959')
    p.rectangle((2,19,29,22),ink)
    p.rectangle((3,20,28,21),'#fbb571')
    p.rounded_rectangle((3,3,28,19),6,ink)
    p.rectangle((3,12,28,19),ink)
    p.rounded_rectangle((4,4,27,18),6,'#bf4854')
    p.rectangle((5,11,27,17),'#c74951')
    p.rectangle((9,4,22,9),'#ff8690')
    p.rectangle((10,5,24,6),'#ffc8ac')
    p.rounded_rectangle((3,3,18,19),7,ink)
    p.rounded_rectangle((4,4,17,18),6,'#ff776f')
    p.rectangle((4,10,17,18),'#fa6c63')
    p.rectangle((5,10,16,17),'#ffd4a6')
    p.rectangle((6,9,15,10),ink)
    p.line((8,13,10,15,13,12),'#d63654',2)
    p.rectangle((9,18,12,19),'#ffdf71')
    if unread:
        p.rectangle((22,0,23,13),ink)
        p.rectangle((22,0,30,6),ink)
        p.rectangle((23,1,29,5),'#ff364f')
        p.line((24,1,28,1),'#ffae90')
    else:
        p.rectangle((22,12,30,13),ink)
        p.rectangle((26,11,30,16),ink)
        p.rectangle((27,12,29,15),'#e85152')
    p.rectangle((21,11,24,14),ink)
    p.rectangle((22,12,23,13),'#ffdb68')
    im.save('post-'+('up' if unread else 'down')+'.png')


def extra_icons():
    """Small standalone sprites for the weather widget and the notification tray."""
    moon=Image.new('RGBA',(29,29))
    p=ImageDraw.Draw(moon)
    p.ellipse((3,2,24,24),'#634454')
    p.ellipse((4,3,23,23),'#ffce66')
    p.ellipse((5,3,23,21),'#ffeb8c')
    p.ellipse((9,0,27,18),(0,0,0,0))
    for x,y in [(16,8),(24,4),(26,16)]:
        p.line((x-1,y,x+1,y),'#ed885a')
        p.line((x,y-2,x,y+2),'#ed885a')
    moon.save('moon.png')
    letter=Image.new('RGBA',(20,16))
    p=ImageDraw.Draw(letter)
    p.rounded_rectangle((0,1,19,14),2,'#643845')
    p.rectangle((1,2,18,13),'#ffe3a5')
    p.line((1,12,8,7,12,7,18,12),'#c88051')
    p.polygon((1,2,18,2,10,9),'#fff8df')
    p.line((1,3,9,9,10,9,18,3),'#955551')
    p.line((7,7,9,9,12,6),'#e54756',3)
    letter.save('letter.png')


if __name__=='__main__':
    mailbox(True)
    mailbox(False)
    extra_icons()
    for app in ['steam','spotify-client','discord','firefox','plasmadiscover','utilities-tweak-tool']:
        badge(app)
