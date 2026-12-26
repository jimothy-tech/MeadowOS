"""Build the Meadow desktop Debian package and a signed, flat GitHub APT branch."""
import argparse
from datetime import datetime, timezone
from email.utils import format_datetime
import gzip
import hashlib
import os
from pathlib import Path
import re
import shutil
import subprocess
from tempfile import TemporaryDirectory

from image import PROJECT, WORK
from theme import populate, write

TOOLS = PROJECT / "tools"
FEED = WORK / "updates"
KEY_HOME = Path.home() / ".local/share/meadowos/signing"
FINGERPRINT = "E35E28DC0E771733E48120436AB5588CB8DCD4C2"
PACKAGE = "meadowos-desktop"


def package(version, destination):
    """Ship only shared Meadow assets. Home directories and machine settings stay local."""
    if not re.fullmatch(r"\d+\.\d+\.\d+-[1-9]\d*", version):
        raise ValueError("Use a new Debian version, e.g. 0.6.0-1")
    deb = destination / f"{PACKAGE}_{version}_all.deb"
    if deb.exists():
        raise FileExistsError(f"Use a new version instead of replacing {deb.name}")
    control = f"""Package: {PACKAGE}
Version: {version}
Architecture: all
Section: kde
Priority: optional
Maintainer: MeadowOS <89884624+jimothy-tech@users.noreply.github.com>
Depends: plasma-workspace (>= 6), sddm, plasma-discover
Homepage: https://github.com/jimothy-tech/MeadowOS
Description: MeadowOS desktop, seasonal wallpaper, mailbox and Pixel Drift
 Shared Plasma assets for MeadowOS on Kubuntu 26.04 LTS.
"""
    with TemporaryDirectory() as temp:
        overlay = Path(temp) / "overlay"
        root = Path(temp) / "package"
        populate(overlay)
        # The preview hint, third-party archives and /etc/skel are not updates.
        (overlay / "usr/share/sddm/themes/meadow/theme.conf").unlink()
        for relative in [
            "color-schemes/Meadow.colors", "plasma/desktoptheme/meadow",
            "plasma/look-and-feel/org.meadowos.desktop", "plasma/wallpapers/org.meadowos.seasons",
            "plasma/plasmoids/org.meadowos.mailbox", "sddm/themes/meadow",
            "kwin/effects/meadow_pixel_drift", "icons/Meadow",
        ]:
            target = root / "usr/share" / relative
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.move(overlay / "usr/share" / relative, target)
        write(root / "usr/share/meadowos/version", version)
        write(root / "usr/share/applications/org.meadowos.updates.desktop", """
[Desktop Entry]
Type=Application
Name=Meadow Updates
Comment=Check for MeadowOS and Kubuntu updates
Exec=plasma-discover --mode Update
Icon=meadow-sunflower
Categories=System;PackageManager;
Keywords=upgrade;software;updates;
""")
        write(root / "DEBIAN/control", control)
        root.chmod(0o755)
        dpkg = shutil.which("dpkg-deb") or WORK / "installer-tools/root/usr/bin/dpkg-deb"
        subprocess.run([dpkg, "--root-owner-group", "-Zxz", "--build", root, deb], check=True)
    return deb, control


def digest(path):
    """APT uses the hash of the exact bytes served, including compression."""
    return hashlib.sha256(path.read_bytes()).hexdigest()


def publish(version):
    """Stage an immutable package and signed index locally. Never push automatically."""
    FEED.mkdir(parents=True, exist_ok=True)
    gpg = ["gpg", "--homedir", KEY_HOME, "--batch", "--local-user", FINGERPRINT]
    exported = subprocess.check_output([*gpg, "--export", FINGERPRINT])
    pinned = subprocess.check_output(["gpg", "--dearmor"], input=(TOOLS / "meadowos-archive.asc").read_bytes())
    if not pinned or pinned != exported:
        raise RuntimeError("Local signing identity does not match the installed archive key")
    with TemporaryDirectory(dir=WORK) as temp:
        stage = Path(temp)
        deb, control = package(version, stage)
        if (FEED / deb.name).exists():
            raise FileExistsError(f"Refusing to replace {deb.name}")
        index = (control + f"Filename: {deb.name}\nSize: {deb.stat().st_size}\nSHA256: {digest(deb)}\n\n").encode()
        (stage / "Packages").write_bytes(index)
        (stage / "Packages.gz").write_bytes(gzip.compress(index, mtime=0))
        date = format_datetime(datetime.now(timezone.utc), usegmt=True)
        release = f"Origin: MeadowOS\nLabel: MeadowOS\nDate: {date}\nArchitectures: amd64 all\nAcquire-By-Hash: yes\nSHA256:\n"
        for name in ["Packages", "Packages.gz"]:
            path = stage / name
            checksum = digest(path)
            release += f" {checksum} {path.stat().st_size} {name}\n"
            # Old hashes remain accessible during GitHub CDN cache transitions.
            hashes = FEED / "by-hash/SHA256"
            hashes.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(path, hashes / checksum)
        subprocess.run([*gpg, "--digest-algo", "SHA256", "--clearsign", "--output", stage / "InRelease"],
                       input=release.encode(), check=True)
        for path in (deb, stage / "Packages", stage / "Packages.gz", stage / "InRelease"):
            path.replace(FEED / path.name)
    print(f"Review {FEED} before publishing the updates branch.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("version")
    os.umask(0o022)
    publish(parser.parse_args().version)
