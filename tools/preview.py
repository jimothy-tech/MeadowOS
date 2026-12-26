"""Start an isolated copy-on-write preview, or capture the first Plasma login under OVMF."""
import argparse
import json
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import time

from PIL import Image, ImageColor
from image import IMAGE, WORK
from theme import PANEL

FIRMWARE = Path("/usr/share/edk2/x64")


def command(folder, accelerated=True):
    """Pass only the QCOW2 overlay and private firmware variables to the guest."""
    disk = folder / "preview.qcow2"
    variables = folder / "vars.fd"
    shutil.copyfile(FIRMWARE / "OVMF_VARS.4m.fd", variables)
    subprocess.run(["qemu-img", "create", "-f", "qcow2", "-F", "qcow2", "-b", IMAGE, disk], check=True)
    video = "virtio-vga-gl" if accelerated else "virtio-vga"
    return [
        "qemu-system-x86_64", "-name", "MeadowOS Preview", "-machine", "q35,accel=kvm",
        "-cpu", "host", "-smp", "4", "-m", "4096", "-nic", "none",
        "-drive", f"if=pflash,format=raw,readonly=on,file={FIRMWARE}/OVMF_CODE.4m.fd",
        "-drive", f"if=pflash,format=raw,file={variables}",
        "-drive", f"if=virtio,format=qcow2,file={disk}",
        "-vga", "none", "-device", f"{video},xres=1600,yres=900",
        "-device", "qemu-xhci", "-device", "usb-tablet",
    ]


def capture(folder):
    """Check the guest's actual display after first-login setup and menu activation."""
    # Fix the guest RTC only in the automated test, to cover the spring harvest.
    # QMP can only dump a CPU-readable framebuffer. The interactive launcher uses GL.
    args = command(folder, accelerated=False) + [
        "-display", "none", "-qmp", "stdio", "-serial", f"file:{WORK}/guest.log",
        "-rtc", "base=2027-05-16T14:03:54"]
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
            raise RuntimeError("VM exited before screenshot")

        def screenshot(name):
            target = folder / "display.ppm"
            request("screendump", filename=str(target))
            with Image.open(target) as frame:
                frame.save(WORK / f"{name}.png")
                return frame.convert("RGB")

        def wait_for_screen(name, ready):
            """Do not type into the boot splash if first-run snap seeding takes longer."""
            deadline = time.monotonic() + 90
            while time.monotonic() < deadline:
                frame = screenshot(name)
                if ready(frame):
                    return
                time.sleep(1)
            raise RuntimeError(f"Timed out waiting for {name}; inspect work/{name}.png")

        def key(code):
            request("human-monitor-command", **{"command-line": "sendkey " + code + " 40"})

        def click(x, y):
            # QEMU maps tablet coordinates to the full unsigned 15-bit range.
            request("input-send-event", events=[
                {"type": "abs", "data": {"axis": "x", "value": round(x * 32767 / 1600)}},
                {"type": "abs", "data": {"axis": "y", "value": round(y * 32767 / 900)}},
            ])
            time.sleep(.25)
            for down in (True, False):
                request("input-send-event", events=[
                    {"type": "btn", "data": {"button": "left", "down": down}},
                ])
                time.sleep(.15)

        try:
            request("qmp_capabilities")
            # The temporary VM must display SDDM before we type the public preview password.
            time.sleep(15)
            # The cream password field and the time sit on a dark scene.
            wait_for_screen("login", lambda im: im.size == (1600,900)
                            and im.getpixel((800,536)) == (255,242,205)
                            and im.getpixel((20,20))[0] < 115)
            for char in "meadow":
                key(char)
                time.sleep(.12)
            key("ret")
            time.sleep(6)
            wait_for_screen("desktop", lambda im: im.size == (1600,900)
                            and im.getpixel((750,860)) == ImageColor.getrgb(PANEL))
            time.sleep(2)
            screenshot("harvest")
            time.sleep(3)
            screenshot("desktop")
            key("alt-f1")
            time.sleep(3)
            screenshot("menu")
            key("esc")
            time.sleep(1)
            key("meta_l-e")
            time.sleep(3)
            screenshot("files")
            key("alt-f4")
            time.sleep(1)
            key("alt-f2")
            time.sleep(2)
            for char in "notify-send -h string:desktop-entry:org.kde.dolphin files":
                key({" ": "spc", "-": "minus", ":": "shift-semicolon", ".": "dot"}.get(char, char))
                time.sleep(.1)
            time.sleep(1)
            key("ret")
            time.sleep(2)
            screenshot("notification")
            click(1401,861)
            time.sleep(2)
            screenshot("mailbox")
            time.sleep(7)
            screenshot("history")
            key("esc")
            time.sleep(1)
            click(240,861)
            time.sleep(14)
            screenshot("mail")
        finally:
            if vm.poll() is None:
                request("quit")


def launch(software):
    """Run a disposable desktop; keep the software path available on hosts without GL."""
    env = os.environ.copy()
    if not software and env.get("DISPLAY") and Path("/proc/driver/nvidia").exists():
        # Use SDL's GLX path on NVIDIA. QEMU's GTK EGL surface creation can fail on XWayland.
        env["SDL_VIDEODRIVER"] = "x11"
    with tempfile.TemporaryDirectory(dir=WORK) as temp:
        display = "gtk,zoom-to-fit=on,gl=off" if software else "sdl,gl=on"
        subprocess.run(command(Path(temp), not software) + ["-display", display], check=True, env=env)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--capture", action="store_true")
    parser.add_argument("--software", action="store_true", help="disable VirGL for troubleshooting")
    args = parser.parse_args()
    if args.capture:
        with tempfile.TemporaryDirectory(dir=WORK) as temp:
            capture(Path(temp))
    else:
        launch(args.software)
