"""Bundle the self-contained seasonal demo and the separate Plasma wallpaper."""
import base64
import json
from pathlib import Path
import re
import subprocess
from shutil import copyfile
from zipfile import ZipFile, ZIP_DEFLATED

import render
from seasons import ART


OUT = Path(__file__).resolve().parent.parent


def embed(file):
    """Return a local asset URL that works with the network disabled."""
    path=Path(file)
    mime="font/ttf" if path.suffix==".ttf" else "image/png"
    return f"data:{mime};base64,"+base64.b64encode(path.read_bytes()).decode()


def preview():
    """Keep all image, script, font and CSS dependencies inside one HTML file."""
    assets={p.stem:embed(p) for p in [*ART.glob('*.png'),*Path('demo').glob('*.png')]}
    for item in ['moon','weather','letter','firefox','satchel1','sprout','sunflower','post-up','post-down']:
        assets[item]=embed(item+'.png')
    bar=render.status_bar(1).replace(render.glyph('bell',23),
        '<span id="mailIcon" title="Mailbox"><img class="pixel" width="30" src="letter.png" alt="Mailbox"></span>')
    html=Path('demo/index.html').read_text().replace('<!-- DESKTOP -->',render.desktop()+bar)
    html=html.replace('/* COMPONENT_STYLES */',Path('interface.css').read_text())
    html=re.sub(r'url\(([\w.-]+\.(?:ttf|png))\)',lambda m:'url('+embed(m[1])+')',html)
    html=re.sub(r'src="([\w.-]+\.png)"',lambda m:'src="'+embed(m[1])+'"',html)
    html=html.replace('/* ASSET_MAP */',json.dumps(assets))
    html=html.replace('// SIMULATION',(ART.parent/'Meadow.js').read_text())
    (OUT/'MeadowOS-Seasons.html').write_text(html)


def package():
    """Produce a KPackage with metadata at its root and no desktop mockup assets."""
    for name in ['post-down.png','post-up.png','letter.png','moon.png','weather.png']:
        copyfile(name,ART/name)
    with ZipFile(OUT/'Meadow-Seasons.plasmoid','w',ZIP_DEFLATED) as archive:
        for file in sorted(Path('plasma').rglob('*')):
            if file.is_file():
                archive.write(file,file.relative_to('plasma'))


if __name__=='__main__':
    for script in ['sprites.py','pixel_icons.py','seasons.py','render.py']:
        subprocess.run(['python3',script],check=True)
    preview()
    package()
