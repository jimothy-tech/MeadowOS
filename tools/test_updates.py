"""Exercise a signed APT upgrade and tamper rejection in a temporary offline VM."""
import argparse
from pathlib import Path
import shutil
from tempfile import TemporaryDirectory
from urllib.request import urlopen

from image import IMAGE, WORK, assemble, prepare, run
from release import FEED, TOOLS, package


def test_feed(remote):
    """Test exactly the staged bytes or the anonymous HTTPS copies served to clients."""
    prepare()
    with TemporaryDirectory(dir=WORK) as temp:
        root = Path(temp)
        disk = root / "test.qcow2"
        payload = root / "payload"
        feed = payload / "feed"
        feed.mkdir(parents=True)
        old_deb, _ = package("0.0.0-1", payload)
        old_deb.replace(payload / "old.deb")
        for name in ["meadowos-archive.asc", "meadowos.pref", "meadowos.sources"]:
            shutil.copyfile(TOOLS / name, payload / name)
        url = next(line.split()[1] for line in (payload / "meadowos.sources").read_text().splitlines()
                   if line.startswith("URIs:"))
        for path in FEED.rglob("*"):
            relative = path.relative_to(FEED)
            if not path.is_file() or relative.parts[0].startswith("."):
                continue
            target = feed / relative
            target.parent.mkdir(parents=True, exist_ok=True)
            if remote:
                with urlopen(url + str(relative), timeout=30) as response:
                    if response.read() != path.read_bytes():
                        raise RuntimeError(f"Published content differs: {relative}")
            shutil.copyfile(path, target)
        run("qemu-img", "create", "-f", "qcow2", "-F", "qcow2", "-b", IMAGE, disk)
        assemble("test-updates", disk, payload)
        print("APT upgrade, preserved user settings and bad signature rejection passed.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--remote", action="store_true", help="check public bytes against the staged feed")
    test_feed(parser.parse_args().remote)
