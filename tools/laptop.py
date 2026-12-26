"""Prepare a private laptop overlay in QEMU; this tool never opens a physical drive."""
import argparse
import hashlib
import os
from pathlib import Path
import secrets
import shutil
import subprocess
from tempfile import TemporaryDirectory

from image import IMAGE, WORK, assemble, prepare, run
from release import FEED, TOOLS


def account_hash(trial):
    """Use an unusably random trial login or ask twice via local masked dialogs."""
    def prompt(title):
        return subprocess.check_output(["zenity", "--password", "--title", title]).removesuffix(b"\n")

    password = secrets.token_hex(32).encode() if trial else prompt("MeadowOS laptop — New password for meadow")
    while not trial:
        if len(password) < 8 or b"\n" in password or b"\0" in password:
            password = prompt("MeadowOS — Please use at least 8 characters")
        elif password != prompt("MeadowOS laptop — Confirm your new password"):
            password = prompt("Passwords did not match — Choose a new password")
        else:
            break
    result = subprocess.check_output(["mkpasswd", "--method=yescrypt", "--stdin"], input=password + b"\n")
    if not result.startswith(b"$y$") or len(result) > 500:
        raise ValueError("Could not prepare the login")
    return (b"meadow:" + result).ljust(512, b"\0")


def stage_update(payload):
    """Verify signed metadata and copy the exact indexed desktop package."""
    for name in ("meadowos-archive.asc", "meadowos.sources", "meadowos.pref"):
        shutil.copyfile(TOOLS / name, payload / name)
    keyring = payload.parent / "archive.gpg"
    run("gpg", "--dearmor", "--output", keyring, payload / "meadowos-archive.asc")
    release = subprocess.check_output(["gpgv", "--keyring", keyring, "--output", "-", FEED / "InRelease"])
    index = (FEED / "Packages").read_bytes()
    if f" {hashlib.sha256(index).hexdigest()} {len(index)} Packages".encode() not in release.splitlines():
        raise ValueError("Unverified package index")
    fields = dict(line.split(": ", 1) for line in index.decode().splitlines() if ": " in line)
    name = f"meadowos-desktop_{fields['Version']}_all.deb"
    if "/" in name or fields["Filename"] != name:
        raise ValueError("Unexpected package filename")
    data = (FEED / name).read_bytes()
    if hashlib.sha256(data).hexdigest() != fields["SHA256"]:
        raise ValueError("Unverified desktop package")
    (payload / "desktop.deb").write_bytes(data)


def build_laptop(size, trial):
    """Build a grow-to-size overlay. The secret input exists only on a runtime tmpfs."""
    if size <= 48 * 1024**3 or size % 512:
        raise ValueError("Specify a 512-byte aligned capacity larger than the preview")
    disk = WORK / ("trial.qcow2" if trial else "laptop.qcow2")
    if disk.exists():
        raise FileExistsError(disk)
    prepare()
    with TemporaryDirectory(dir=WORK) as temp, TemporaryDirectory(dir=os.environ["XDG_RUNTIME_DIR"]) as private:
        payload = Path(temp) / "payload"
        payload.mkdir()
        stage_update(payload)
        secret = Path(private) / "login"
        secret.write_bytes(account_hash(trial))
        staging = Path(temp) / "stage.qcow2"
        run("qemu-img", "create", "-f", "qcow2", "-F", "qcow2", "-b", IMAGE, staging, str(size))
        assemble("laptop", staging, payload, secret)
        staging.chmod(0o600)
        staging.replace(disk)
    print(f"Prepared {disk}. It depends on {IMAGE.name}.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("size", type=int, help="target capacity in bytes")
    parser.add_argument("--trial", action="store_true", help="test the builder without collecting a password")
    args = parser.parse_args()
    build_laptop(args.size, args.trial)
