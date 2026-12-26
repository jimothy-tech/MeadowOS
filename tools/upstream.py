"""Stage pinned DeltaPixel assets and the upstream KWin 6 Pixelate effect offline."""
from pathlib import Path
import hashlib
import posixpath
import shutil
import tarfile
from urllib.request import urlopen

PROJECT = Path(__file__).resolve().parents[1]
CACHE = PROJECT / "cache"
DELTA = "18c486a600893fced4b06b8267d462e53600b1e1"
EFFECT = "kwin6_effect_pixelate"
SOURCES = {
    "delta.tar.gz": (
        f"https://codeload.github.com/MrDeltaMan/DeltaPixel-Theme/tar.gz/{DELTA}",
        "1f429de5c92f9f8a722bad2adef311c3c8d0fc56ed10c717d8f1c3afd9a9916c"),
    "kwin6_effect_pixelate.tar.gz": (
        "https://github.com/Schneegans/Burn-My-Windows/releases/download/v49/kwin6_effect_pixelate.tar.gz",
        "2e175ab2ad709cc6bddb133113ea63d04640719d6ebf281c122f7a0f61ec0f98"),
    "burn-license.txt": (
        "https://raw.githubusercontent.com/Schneegans/Burn-My-Windows/v49/LICENSE",
        "3972dc9744f6499f0f9b2dbf76696f2ae7ad8af9b23dde66d6af86c9dfb36986"),
}


def verified(name, fetch=False):
    """Downloads are opt-in, never part of guest customization."""
    url, checksum = SOURCES[name]
    path = CACHE / name
    if fetch and not path.exists():
        CACHE.mkdir(exist_ok=True)
        with urlopen(url, timeout=60) as response:
            data = response.read()
        if hashlib.sha256(data).hexdigest() != checksum:
            raise ValueError(f"Unexpected download: {name}")
        path.write_bytes(data)
    if hashlib.sha256(path.read_bytes()).hexdigest() != checksum:
        raise ValueError(f"Changed build input: {name}")
    return path


def delta_assets(share):
    """Resolve the reference theme's icon links inside the archive, never on the host."""
    docs = share / "doc/meadowos"
    docs.mkdir(parents=True)
    fonts = share / "fonts/truetype/pixeloid"
    fonts.mkdir(parents=True)
    theme = share / "icons/PixelTux"
    sections = {"apps": "Applications", "devices": "Devices", "places": "Places",
                "categories": "Categories", "mimetypes": "MimeTypes", "status": "Status",
                "actions": "Actions", "emblems": "Emblems", "symbolic": "Actions",
                "distributor-logo": "Applications"}
    directories = {}
    with tarfile.open(verified("delta.tar.gz")) as archive:
        entries = {m.name.split("/",1)[1]: m for m in archive if "/" in m.name}

        def contents(name):
            """A few inherited aliases in DeltaPixel are dangling or cyclic."""
            seen = set()
            while name in entries and name not in seen:
                seen.add(name)
                entry = entries[name]
                if entry.isfile():
                    return archive.extractfile(entry).read()
                if not entry.issym():
                    break
                name = posixpath.normpath(posixpath.join(posixpath.dirname(name), entry.linkname))
            return None

        for filename in ("PixeloidSans.ttf", "PixeloidSans-Bold.ttf", "PixeloidMono.ttf"):
            (fonts / filename).write_bytes(contents(".fonts/" + filename))
        for filename in ("LICENSE", "CREDITS"):
            (docs / ("DeltaPixel-" + filename)).write_bytes(contents(filename))
        ofl = (PROJECT / "desktop/PixelifySans-LICENSE.txt").read_text().split("\n",1)[1]
        (docs / "Pixeloid-OFL.txt").write_text("Copyright 2020–2022 GGBotNet\n" + ofl)

        # Flatten the reference inheritance order so Breeze cannot shadow pixel aliases.
        # Pixelitos' light variant points to the dark tree's actions-light/symbolic-light.
        choices = [
            ("PixelTux/apps/scalable", "scalable/apps"),
            ("pixora/scalable", "scalable"),
            ("Tux-on-Pixels/apps/scalable", "scalable/apps"),
            ("pixelitos-dark/16", "16"),
            ("pixelitos-dark/128", "128"),
        ]
        for source, dest in choices:
            prefix = ".icons/" + source + "/"
            for name in sorted(entries):
                if not name.startswith(prefix) or not name.endswith((".svg", ".png")):
                    continue
                relative = name[len(prefix):]
                if relative.startswith(("actions/", "symbolic/")):
                    continue
                directory, filename = posixpath.split(dest+"/"+relative.replace("-light/", "/"))
                category = directory.rsplit("/",1)[-1]
                if category not in sections:
                    continue
                file = theme / directory / filename
                if file.exists():
                    continue
                data = contents(name)
                if not data:
                    continue
                file.parent.mkdir(parents=True, exist_ok=True)
                file.write_bytes(data)
                directories[directory] = sections[category]

    # KDE and the Ubuntu snaps use several names for the same launcher.
    apps = theme / "scalable/apps"
    for alias, original in {
        "org.kde.konsole": "konsole", "meadow-mail": "thunderbird",
        "thunderbird_thunderbird": "thunderbird", "firefox_firefox": "firefox",
        "systemsettings": "preferences-system", "org.kde.discover": "software-store",
        "plasmadiscover": "software-store", "kubuntu-manage-software": "software-center",
        "org.kde.kate": "accessories-text-editor", "org.kde.ark": "ark",
        "org.kde.gwenview": "multimedia-photo-viewer",
    }.items():
        shutil.copyfile(apps / (original+".svg"), apps / (alias+".svg"))
    for size in ("16","128"):
        directory = theme / size / "apps"
        for alias in ("org.kde.plasma-systemmonitor", "utilities-system-monitor", "plasma-systemmonitor"):
            shutil.copyfile(directory / "cpu-sensors.png", directory / (alias+".png"))
    index = ("[Icon Theme]\nName=PixelTux · MeadowOS\nInherits=Meadow,breeze,hicolor\n"
             "Directories=" + ",".join(directories) + "\n")
    for directory, context in directories.items():
        scale = directory.split("/")[0]
        spec = ("Size=48\nType=Scalable\nMinSize=8\nMaxSize=512" if scale == "scalable"
                else f"Size={scale}\nType=Fixed")
        index += f"\n[{directory}]\nContext={context}\n{spec}\n"
    (theme / "index.theme").write_text(index)
    (docs / "sources.txt").write_text("\n".join(url for url, digest in SOURCES.values())+"\n")


def pixelate(share):
    """Install the released extension as-is so the KWin settings dialog also works."""
    effect = share / "kwin/effects" / EFFECT
    effect.mkdir(parents=True)
    with tarfile.open(verified("kwin6_effect_pixelate.tar.gz")) as archive:
        archive.extractall(effect, filter="data")
    shutil.copyfile(verified("burn-license.txt"), share / "doc/meadowos/Burn-My-Windows-GPL.txt")


if __name__ == "__main__":
    for item in SOURCES:
        print(verified(item, fetch=True))
