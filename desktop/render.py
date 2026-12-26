"""Build the Meadow desktop and pre-render two transparent window surfaces."""
from tempfile import TemporaryDirectory
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
import re
import subprocess
from PIL import Image


def glyph(name, size=24):
    source=Path(f'ui-{name}.svg').read_text()
    source=source[source.index('<svg'):]
    return re.sub(r'(width|height)="24"',rf'\g<1>="{size}"',source)


def art(name, size):
    suffix='png' if Path(name+'.png').exists() else 'svg'
    css='pixel' if suffix=='png' else ''
    return f'<img class="{css}" src="{name}.{suffix}" width="{size}" height="{size}">'


def panel(kind, content, layout=''):
    return f'<div class="{kind} panel"><div class="rim"><div class="surface {layout}">{content}</div></div></div>'


def status_bar(page):
    icons=['satchel0','firefox','steam','chicken','discord','spotify-client','plasmadiscover']
    pinned=''.join(f'<div class="pinned {"active" if page==3 and i==0 else ""}">{art(name, 46 if name!="chicken" else 38)}</div>' for i,name in enumerate(icons))
    return panel('bar',f'''
        <div class="row menu {"selected" if page==2 else ""}">{art('sunflower',36)} Menu</div>
        <i class="split"></i>{pinned}<div class="spacer"></div>
        <div class="row tray">{glyph('chevron-up',21)}{glyph('bluetooth',22)}{glyph('wifi',25)}{glyph('volume-2',25)}{glyph('bell',23)}</div>
        <i class="split"></i><div class="time"><b>4:32 PM</b>Fri, May 16</div>''','row')


def desktop():
    clock=panel('weather',f'''
        <div class="sky">{art("weather",64)}23°C</div><i class="split"></i>
        <div><div class="today">Friday, May 16</div><div class="bigtime">4:32 <small>PM</small></div></div>''','row')
    shortcuts=''.join(f'<div class="shortcut">{art(name,size)}<span>{label}</span></div>'
                      for name,size,label in [('chicken',67,'Stardew Valley'),('steam',74,'Steam'),('trash',64,'Trash')])
    return clock+f'<div class="shortcuts">{shortcuts}</div>'


def launcher():
    items=[('chicken','Stardew Valley'),('steam','Steam'),('discord','Discord'),('spotify-client','Spotify'),
           ('firefox','Firefox'),('satchel0','Files'),('plasmadiscover','Discover'),('utilities-tweak-tool','Settings')]
    apps=''.join(f'<div class="app {"highlight" if i==0 else ""}">{art(name,55 if i==0 else 60)}<span>{text}</span></div>'
                 for i,(name,text) in enumerate(items))
    quick=''.join(f'<div class="row">{art("satchel"+str(i),40)}{text}</div>'
                  for i,text in [(2,'Downloads'),(1,'Pictures'),(3,'Documents'),(6,'Videos')])
    return panel('launcher',f'''
      <div class="row welcome"><div class="portrait">{art('bunny',43)}</div><span class="name">Willow</span>
        <i class="spacer"></i><div class="btn">{glyph('lock-keyhole',19)}Lock</div><div class="btn power">{glyph("power",23)}</div></div>
      <div class="inside">
        <div class="row search">{glyph('search',23)} Search apps and files</div>
        <div class="row section"><h2>Favorites</h2><i class="spacer"></i><div class="row sub">All apps {glyph('chevron-right',19)}</div></div>
        <div class="apps">{apps}</div>
        <div class="row section"><h2>Places</h2></div>
        <div class="quick">{quick}</div>
      </div>''')


def file_manager():
    items=[('monitor','Desktop',8),('file-text','Documents',3),('download','Downloads',2),('gamepad-2','Games',7),
           ('music','Music',4),('image','Pictures',1),('camera','Screenshots',5),('video','Videos',6)]
    places=[('house','Home'), *(entry[:2] for entry in items if entry[1] not in ('Games','Screenshots')),('trash-2','Trash')]
    sidebar=''.join(f'<div class="place row {"highlight" if i==0 else ""}">{glyph(icon,22)} {name}</div>'
                    for i,(icon,name) in enumerate(places))
    folders=''.join(f'<div class="folder"><div class="folder-mark">{art("satchel"+str(n),96)}{glyph(icon,29)}</div>{name}</div>'
                    for icon,name,n in items)
    buttons=''.join(f'<div class="windowbutton">{glyph(name,18)}</div>' for name in ['minus','square','x'])
    return panel('files',f'''
      <div class="row title">{art("satchel0",36)}<span class="center">Home — Files</span><i class="spacer"></i>{buttons}</div>
      <div class="row toolbar">{glyph("chevron-left",26)}<span class="disabled row">{glyph("chevron-right",26)}</span>{glyph("arrow-up")}
      <div class="path row spacer">{glyph("house",21)} Home {glyph('chevron-right',15)}</div>
      {glyph('search')}<div class="tools-active">{glyph('layout-grid')}</div>{glyph('list')}{glyph('menu')}</div>
      <div class="content"><div class="places"><h2>Places</h2>{sidebar}
      <h2 class="group">Devices</h2><div class="place row">{glyph('hard-drive',22)}Meadow</div></div>
      <div class="folders">{folders}</div></div>
      <div class="status row">8 folders<i class="spacer"></i>172 GiB free <div class="meter"></div></div>''')


def lock_screen():
    return f'''
      <div class="lock"><div class="locktime">9:41</div><div class="lockdate">Friday, May 16</div></div>
      <div class="signin"><div class="portrait">{art('bunny',80)}</div><div class="name">Willow</div>
      <div class="pass row">{glyph("lock-keyhole",21)} Password<i class="spacer"></i><div class="btn">{glyph('arrow-right')}</div></div></div>
      <div class="brand row">{art('sprout',40)} MeadowOS</div>
      <div class="row locktray">{glyph("keyboard",28)}{glyph("wifi",28)}{glyph("volume-2",28)}{glyph("power",28)}</div>'''


def render(name):
    """Crop only the overlay, retaining transparency for a changing backdrop."""
    markup = launcher() if name=='menu' else file_manager()
    with TemporaryDirectory() as tmp:
        document=Path(tmp)/'window.html'
        document.write_text(f'''<!doctype html><meta charset="utf-8"><base href="{Path.cwd().as_uri()}/">
            <link rel="stylesheet" href="interface.css"><body>{markup}''')
        subprocess.run(['chromium','--headless','--disable-gpu','--no-first-run','--no-default-browser-check',
                        '--disable-background-networking',f'--user-data-dir={tmp}/chrome',
                        '--window-size=1920,1080','--force-device-scale-factor=1','--virtual-time-budget=2500',
                        '--default-background-color=00000000',f'--screenshot={tmp}/frame.png',document.as_uri()],check=True)
        with Image.open(Path(tmp)/'frame.png') as frame:
            crop=(0,240,684,1020) if name=='menu' else (146,157,1270,944)
            frame.crop(crop).save(f'demo/{name}.png')


if __name__=='__main__':
    with ThreadPoolExecutor(2) as workers:
        list(workers.map(render,['menu','files']))
