"""Produce the guest-only Plasma theme, pixel icon fallback and preview profile."""
from pathlib import Path
import json
import shutil

from PIL import Image, ImageColor
from upstream import delta_assets, pixelate

TOOLS = Path(__file__).resolve().parent
ART = TOOLS.parent / "desktop"
PANEL = "#e5efd6"
PINE = "#243d32"
MOSS = "#719764"
SAGE = "#accb98"
PARCHMENT = "#fff9e9"


def write(path, text):
    """Create an overlay file without writing outside the provided staging tree."""
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text.strip() + "\n")


def colors():
    """Keep reading surfaces warm and reserve the stronger greens for chrome."""
    def rgb(color):
        return ",".join(map(str, ImageColor.getrgb(color)))

    groups = {
        "Window": "#edf1dd", "Button": "#d2e6bf", "View": PARCHMENT,
        "Header": SAGE, "Tooltip": "#fff2cd", "Selection": "#a4ca92",
        "Complementary": "#304d3d",
    }
    scheme = ""
    for name, background in groups.items():
        dark = name == "Complementary"
        scheme += f"""
[Colors:{name}]
BackgroundNormal={rgb(background)}
BackgroundAlternate={rgb("#3a5846" if dark else PANEL)}
ForegroundNormal={rgb(PARCHMENT if dark else PINE)}
ForegroundInactive={rgb("#d0dec5" if dark else "#3e523e")}
ForegroundLink={rgb("#acebc6" if dark else "#115041")}
ForegroundActive={rgb("#d7eea4" if dark else "#234c30")}
ForegroundPositive={rgb("#bcf2b5" if dark else "#1c522d")}
ForegroundNegative={rgb("#ffbab9" if dark else "#812d3c")}
ForegroundNeutral={rgb("#ffdb94" if dark else "#6a4114")}
ForegroundVisited={rgb("#f5c4d7" if dark else "#69405a")}
DecorationHover={rgb("#bcd8a1" if dark else "#638854")}
DecorationFocus={rgb("#f4cf83" if dark else "#386b48")}
"""
    return scheme + f"""
[WM]
activeBackground={rgb(SAGE)}
activeForeground={rgb(PINE)}
inactiveBackground={rgb("#d3dfc4")}
inactiveForeground={rgb("#465b45")}
activeFont=Pixeloid Sans,11,-1,5,75,0,0,0,0,0
"""


def icons(share):
    """Export nearest-neighbor launchers at common physical panel sizes."""
    root = share / "icons/Meadow"
    glyphs = {
        "meadow-sunflower": "sunflower", "org.kde.dolphin": "satchel0",
        "system-file-manager": "satchel0", "preferences-system": "utilities-tweak-tool",
        "meadow-mail": "letter", "thunderbird": "letter", "firefox": "firefox",
        "plasmadiscover": "plasmadiscover", "steam": "steam", "discord": "discord",
        "spotify": "spotify-client", "user-trash": "trash", "folder": "satchel0",
        "folder-pictures": "satchel1", "folder-documents": "satchel2",
        "folder-download": "satchel3", "folder-music": "satchel4", "folder-videos": "satchel5",
    }
    sizes = [16, 22, 24, 32, 40, 48, 64, 96, 128]
    directories = ",".join(f"{n}x{n}/apps" for n in sizes)
    index = f"[Icon Theme]\nName=Meadow\nInherits=breeze,hicolor\nDirectories={directories}\n"
    for n in sizes:
        directory = root / f"{n}x{n}/apps"
        directory.mkdir(parents=True)
        index += f"\n[{n}x{n}/apps]\nSize={n}\nType=Fixed\nContext=Applications\n"
        for name, sprite in glyphs.items():
            with Image.open(ART / f"{sprite}.png") as original:
                icon = Image.new("RGBA", (n,n))
                scale = n / max(original.size)
                scaled = original.resize(tuple(round(k*scale) for k in original.size), Image.Resampling.NEAREST)
                icon.paste(scaled, ((n-scaled.width)//2, (n-scaled.height)//2))
                icon.save(directory / f"{name}.png")
    write(root / "index.theme", index)


def metadata(directory, name, structure):
    """Write the minimum package metadata recognized by Plasma 6."""
    data = {
        "KPackageStructure": "Plasma/" + structure,
        "KPlugin": {"Id": directory.name, "Name": name, "Version": "0.1",
                    "Icon": "meadow-sunflower", "Authors": [{"Name": "MeadowOS"}]},
        "X-Plasma-API-Minimum-Version": "6.0",
    }
    if structure == "LookAndFeel":
        data["X-Plasma-APIVersion"] = "2"
    write(directory / "metadata.json", json.dumps(data, indent=4))


def pixel_frame():
    """Nine-slice Plasma frame: each corner steps inward exactly three pixels."""
    svg = ['<svg xmlns="http://www.w3.org/2000/svg" width="48" height="48">']
    svg.append(f'<rect id="center" x="16" y="16" width="16" height="16" fill="{PANEL}"/>')
    # FrameSvg extracts each ID independently, dropping transforms on its ancestors.
    for side in ("top","right","bottom","left"):
        svg.append(f'<g id="{side}">')
        for offset, thickness, color in [(6,2,PINE),(8,2,MOSS),(10,6,PANEL)]:
            if side in ("right","bottom"):
                offset = 48-offset-thickness
            x,y,w,h = (offset,16,thickness,16) if side in ("left","right") else (16,offset,16,thickness)
            svg.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{color}"/>')
        svg.append(f'</g><rect id="hint-{side}-margin" x="22" y="0" width="10" height="10" fill="#ff00ff"/>')
    for corner in ("topleft","topright","bottomright","bottomleft"):
        svg.append(f'<g id="{corner}">')
        for color, points in [
            (PINE, [(6,16),(6,10),(9,10),(9,8),(11,8),(11,6),(16,6),(16,16)]),
            (MOSS, [(8,16),(8,12),(11,12),(11,10),(13,10),(13,8),(16,8),(16,16)]),
            (PANEL, [(10,16),(10,13),(13,13),(13,10),(16,10),(16,16)]),
        ]:
            coords = " ".join(f'{48-x if "right" in corner else x},{48-y if "bottom" in corner else y}'
                              for x,y in points)
            svg.append(f'<polygon fill="{color}" points="{coords}"/>')
        svg.append('</g>')
    return "".join(svg) + "</svg>"


def pixel_drift(share):
    """Package one fragment program for both KWin GL shader profiles."""
    source = TOOLS / "drift"
    package = share / "kwin/effects/meadow_pixel_drift"
    content = package / "contents"
    write(package / "metadata.json", (source / "metadata.json").read_text())
    write(content / "code/main.js", (source / "main.js").read_text())
    shader = (source / "drift.frag").read_text()
    for filename, header in {
        "drift.frag": """varying vec2 texcoord0;
#define SAMPLE texture2D
#define OUTPUT gl_FragColor
""",
        "drift_core.frag": """#version 140
in vec2 texcoord0;
out vec4 fragColor;
#define SAMPLE texture
#define OUTPUT fragColor
"""
    }.items():
        write(content / "shaders" / filename, header + shader)


def populate(root):
    """Install a real Plasma layout and a non-administrator local VM preview account."""
    share = root / "usr/share"
    profile = root / "etc/skel/.config"
    icons(share)
    delta_assets(share)
    pixelate(share)
    pixel_drift(share)
    fonts = root / "usr/local/share/fonts/meadow"
    fonts.mkdir(parents=True)
    for file in [*ART.glob("*.ttf"), *ART.glob("*-LICENSE.txt")]:
        shutil.copyfile(file, fonts / file.name)
    wallpaper = share / "plasma/wallpapers/org.meadowos.seasons"
    shutil.copytree(ART / "plasma", wallpaper)
    style = share / "plasma/desktoptheme/meadow"
    write(style / "metadata.json", json.dumps({
        "KPlugin": {"Id": "meadow", "Name": "Meadow", "Version": "0.1"},
        "X-Plasma-API": "5.0",
    }))
    write(style / "plasmarc", "[AdaptiveTransparency]\nenabled=false\n[ContrastEffect]\nenabled=false")
    for path in ["widgets/panel-background.svg", "dialogs/background.svg"]:
        write(style / path, pixel_frame())
    mailbox = share / "plasma/plasmoids/org.meadowos.mailbox"
    metadata(mailbox, "Meadow Mailbox", "Applet")
    write(mailbox / "contents/ui/main.qml", (TOOLS / "Mailbox.qml").read_text())
    shutil.copyfile(ART / "letter.png", mailbox / "contents/ui/letter.png")
    look = share / "plasma/look-and-feel/org.meadowos.desktop"
    metadata(look, "MeadowOS", "LookAndFeel")
    write(look / "contents/layouts/org.kde.plasma.desktop-layout.js", (TOOLS / "layout.js").read_text())
    write(look / "contents/defaults", """
[kdeglobals][General]
ColorScheme=Meadow
[kdeglobals][Icons]
Theme=PixelTux
[kdeglobals][KDE]
widgetStyle=Breeze
[plasmarc][Theme]
name=meadow
[KSplash]
Theme=org.kde.Breeze
""")
    write(share / "color-schemes/Meadow.colors", "[General]\nName=Meadow\nColorScheme=Meadow\n" + colors())
    write(profile / "kdeglobals", """
[KDE]
LookAndFeelPackage=org.meadowos.desktop
widgetStyle=Breeze
AnimationDurationFactor=0.8
[General]
ColorScheme=Meadow
font=Pixeloid Sans,11,-1,5,50,0,0,0,0,0
menuFont=Pixeloid Sans,11,-1,5,50,0,0,0,0,0
toolBarFont=Pixeloid Sans,10,-1,5,50,0,0,0,0,0
smallestReadableFont=Pixeloid Sans,10,-1,5,50,0,0,0,0,0
fixed=Pixeloid Mono,11,-1,5,50,0,0,0,0,0
[Icons]
Theme=PixelTux
""" + colors())
    for version in ("gtk-3.0","gtk-4.0"):
        write(profile / version / "settings.ini", """
[Settings]
gtk-theme-name=Breeze
gtk-font-name=Pixeloid Sans 11
gtk-icon-theme-name=PixelTux
""")
    write(profile.parent / ".gtkrc-2.0", 'gtk-font-name="Pixeloid Sans 11"\ngtk-icon-theme-name="PixelTux"')
    write(profile / "fontconfig/fonts.conf", """
<?xml version="1.0"?>
<!DOCTYPE fontconfig SYSTEM "urn:fontconfig:fonts.dtd">
<fontconfig>
    <alias binding="strong"><family>sans-serif</family><prefer><family>Pixeloid Sans</family></prefer></alias>
    <alias binding="strong"><family>monospace</family><prefer><family>Pixeloid Mono</family></prefer></alias>
</fontconfig>
""")
    # Keep launch progress on the taskbar, away from the pointer and its hotspot.
    write(profile / "klaunchrc", """
[FeedbackStyle]
BusyCursor=false
TaskbarButton=true
[BusyCursorSettings]
Bouncing=false
Blinking=false
""")
    # KWin's stock translucency otherwise leaves a fully reassembled window
    # at 80% opacity for as long as the user holds the title bar.
    write(profile / "kwinrc", """
[Plugins]
scaleEnabled=false
fadeEnabled=false
kwin6_effect_pixelateEnabled=true
meadow_pixel_driftEnabled=true
blurEnabled=false

[Effect-translucency]
MoveResize=100

[Effect-kwin6_effect_pixelate]
Duration=325
Noise=36
PixelSize=16
""")
    write(profile / "plasmarc", "[Theme]\nname=meadow")
    write(profile / "plasma-welcomerc", "[General]\nLastSeenVersion=6.6.5")
    write(profile / "ksplashrc", "[KSplash]\nEngine=none\nTheme=None")
    write(profile / "kscreenlockerrc", "[Daemon]\nAutolock=false\nLockOnResume=false")
    write(profile / "mimeapps.list", """
[Default Applications]
x-scheme-handler/mailto=meadow-mail.desktop
message/rfc822=meadow-mail.desktop
x-scheme-handler/http=meadow-browser.desktop
x-scheme-handler/https=meadow-browser.desktop
text/html=meadow-browser.desktop
""")
    for app, name, command, icon in [
        ("mail", "Thunderbird Mail", "thunderbird", "meadow-mail"),
        ("browser", "Firefox", "firefox", "firefox"),
    ]:
        write(share / f"applications/meadow-{app}.desktop", f"""
[Desktop Entry]
Type=Application
Name={name}
Icon={icon}
Exec=/usr/bin/snap run {command} %U
Categories=Network;
NoDisplay=true
""")
    greeter = share / "sddm/themes/meadow"
    write(greeter / "metadata.desktop", """
[SddmGreeterTheme]
Name=MeadowOS
Description=The cottage by moonlight
Author=MeadowOS
Version=0.2
Type=sddm-theme
MainScript=Main.qml
QtVersion=6
""")
    shutil.copyfile(TOOLS / "Greeter.qml", greeter / "Main.qml")
    write(greeter / "theme.conf", "[General]\nHint=Preview password: meadow")
    for sprite in ("bunny.png", "sprout.png"):
        shutil.copyfile(ART / sprite, greeter / sprite)
    shutil.copyfile(wallpaper / "contents/ui/art/spring-night.png", greeter / "lake.png")
    with Image.open(ART / "bunny.png") as bunny:
        bunny.resize((128,128), Image.Resampling.NEAREST).save(profile.parent / ".face", "PNG")
    write(root / "etc/sddm.conf.d/99-meadow.conf", """
[Autologin]
User=
Session=plasma.desktop
Relogin=false
[Theme]
Current=meadow
Font=Pixeloid Sans,11,-1,5,50,0,0,0,0,0
""")
    write(root / "etc/meadow-release", "MeadowOS 0.6 · Kubuntu 26.04.1 LTS · VM preview")
