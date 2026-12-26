"""Build a Kubuntu disk in offline QEMU guests. The host never mounts a guest filesystem."""
import argparse
import hashlib
from pathlib import Path
import shutil
import subprocess
import tempfile

PROJECT = Path(__file__).resolve().parents[1]
CACHE = PROJECT / "cache"
WORK = PROJECT / "work"
ISO = CACHE / "kubuntu-26.04.1-desktop-amd64.iso"
BASE = WORK / "base.qcow2"
IMAGE = PROJECT / "output/MeadowOS-0.6-amd64.qcow2"
KEY = "843938DF228D22F7B3742BC0D94AA3F0EFE21092"


def run(*args, **kwargs):
    """Abort the build on the first failed command."""
    return subprocess.run(args, check=True, **kwargs)


def prepare():
    """Authenticate the ISO before allowing any of its contents to run."""
    result = run("gpgv", "--status-fd", "1", "--keyring", CACHE / "cdimage.gpg",
                 CACHE / "SHA256SUMS.gpg", CACHE / "SHA256SUMS", stdout=subprocess.PIPE)
    if f"VALIDSIG {KEY} " not in result.stdout.decode():
        raise ValueError("Unexpected Kubuntu signer")
    with ISO.open("rb") as source:
        digest = hashlib.file_digest(source, "sha256").hexdigest()
    if f"{digest} *{ISO.name}" not in (CACHE / "SHA256SUMS").read_text().splitlines():
        raise ValueError("ISO is incomplete or does not match Ubuntu's signed checksum")
    print(f"Verified {ISO.name}: {digest}", flush=True)
    for name in ("initrd", "vmlinuz"):
        with (WORK / name).open("wb") as target:
            run("bsdtar", "-xOf", ISO, f"casper/{name}", stdout=target)


def assemble(stage, disk, extra=None, secret=None):
    """Boot an isolated builder. A personal password hash stays out of the initramfs."""
    with tempfile.TemporaryDirectory(dir=WORK) as temp:
        tree = Path(temp)
        hook = tree / "scripts/init-premount/00-meadow"
        hook.parent.mkdir(parents=True)
        shutil.copyfile(PROJECT / "tools/premount.sh", hook)
        hook.chmod(0o755)
        (hook.parent / "ORDER").write_text("/scripts/init-premount/00-meadow\n")
        payload = tree / "meadow"
        payload.mkdir()
        shutil.copyfile(PROJECT / f"tools/{stage}.sh", payload / "build.sh")
        if extra is not None:
            shutil.copytree(extra, payload, dirs_exist_ok=True)
        if stage == "customize":
            from theme import populate
            populate(payload / "overlay")
        archive = WORK / "builder.img"
        shutil.copyfile(WORK / "initrd", archive)
        with archive.open("ab") as out:
            out.write(bytes(-out.tell() % 4))
            listing = "\n".join(str(p.relative_to(tree)) for p in tree.rglob("*")) + "\n"
            run("cpio", "-o", "-H", "newc", "--owner=0:0", cwd=tree,
                input=listing.encode(), stdout=out)
    log = WORK / f"{stage}.log"
    private_drive = []
    if secret is not None:
        private_drive = ["-drive", f"file={secret},format=raw,if=virtio,readonly=on"]
    with log.open("wb") as stream:
        run("qemu-system-x86_64", "-machine", "q35,accel=kvm", "-cpu", "host",
            "-smp", "4", "-m", "4096", "-display", "none", "-nic", "none",
            "-no-reboot", "-serial", "stdio", "-monitor", "none",
            "-drive", f"file={disk},format=qcow2,if=none,id=dest,discard=unmap",
            "-device", "virtio-blk-pci,drive=dest,serial=MEADOWBUILD",
            "-drive", f"file={ISO},format=raw,if=virtio,readonly=on",
            *private_drive,
            "-kernel", WORK / "vmlinuz", "-initrd", archive,
            "-append", "console=ttyS0 loglevel=3 panic=1 meadowbuild=1",
            stdout=stream, stderr=subprocess.STDOUT, timeout=900)
    if b"MEADOW-STAGE-OK" not in log.read_bytes():
        raise RuntimeError(log.read_text(errors="replace")[-2300:])
    run("qemu-img", "check", disk)


def build(stage):
    """Publish only completed images; retain the base to iterate on the theme offline."""
    WORK.mkdir(exist_ok=True)
    IMAGE.parent.mkdir(exist_ok=True)
    prepare()
    disk = WORK / f"{stage}.partial.qcow2"
    if disk.exists():
        raise FileExistsError(f"Move the previous staging disk before rebuilding: {disk}")
    if stage == "base":
        run("qemu-img", "create", "-f", "qcow2", disk, "48G")
        assemble(stage, disk)
        disk.replace(BASE)
    else:
        run("qemu-img", "create", "-f", "qcow2", "-F", "qcow2", "-b", BASE, disk)
        assemble(stage, disk)
        output = WORK / "flattened.qcow2"
        run("qemu-img", "convert", "-O", "qcow2", disk, output)
        run("qemu-img", "check", output)
        output.replace(IMAGE)
        disk.unlink()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=["base", "customize"])
    build(parser.parse_args().stage)
