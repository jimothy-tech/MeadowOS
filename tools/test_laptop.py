"""Cold-boot a private copy of the laptop image on an emulated SATA controller."""
import argparse
import json
from pathlib import Path
import shutil
import subprocess
from tempfile import TemporaryDirectory
import time

from PIL import Image
from image import WORK, run
from preview import FIRMWARE


def cold_boot(source):
    """Require the themed SDDM screen with no inherited UEFI boot entries."""
    with TemporaryDirectory(dir=WORK) as temp:
        folder = Path(temp)
        disk = folder / "test.qcow2"
        variables = folder / "vars.fd"
        screen = folder / "screen.ppm"
        capture = WORK / f"{source.stem}-login.png"
        shutil.copyfile(FIRMWARE / "OVMF_VARS.4m.fd", variables)
        run("qemu-img", "create", "-f", "qcow2", "-F", "qcow2", "-b", source, disk)
        args = [
            "qemu-system-x86_64", "-machine", "q35,accel=kvm", "-cpu", "host",
            "-smp", "4", "-m", "4096", "-nic", "none", "-display", "none",
            "-drive", f"if=pflash,format=raw,readonly=on,file={FIRMWARE}/OVMF_CODE.4m.fd",
            "-drive", f"if=pflash,format=raw,file={variables}",
            "-drive", f"if=none,id=sata,format=qcow2,file={disk}",
            "-device", "ide-hd,bus=ide.0,drive=sata",
            "-vga", "none", "-device", "virtio-vga,xres=1600,yres=900", "-qmp", "stdio",
        ]
        with subprocess.Popen(args, stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True) as vm:
            def request(name, **params):
                vm.stdin.write(json.dumps({"execute": name, "arguments": params}) + "\n")
                vm.stdin.flush()
                for line in vm.stdout:
                    result = json.loads(line)
                    if "error" in result:
                        raise RuntimeError(result)
                    if "return" in result:
                        return
                raise RuntimeError("Guest exited unexpectedly")

            try:
                request("qmp_capabilities")
                deadline = time.monotonic() + 100
                while time.monotonic() < deadline:
                    time.sleep(2)
                    request("screendump", filename=str(screen))
                    with Image.open(screen) as frame:
                        frame.save(capture)
                        if frame.size == (1600, 900) and frame.getpixel((800, 536)) == (255, 242, 205):
                            print(f"Reached the Meadow greeter via SATA: {capture}")
                            return
                raise RuntimeError(f"Cold boot failed; see {capture}")
            finally:
                if vm.poll() is None:
                    request("quit")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--trial", action="store_true")
    cold_boot(WORK / ("trial.qcow2" if parser.parse_args().trial else "laptop.qcow2"))
