# MeadowOS 0.6

MeadowOS is a seasonal, pixel-art KDE Plasma desktop built on Kubuntu 26.04 LTS. This branch contains the sources and build tools. Local VM disks, build cache and personal accounts are excluded.

## Desktop updates

On a provisioned laptop, connect to Wi-Fi, open **Meadow Updates** from the application menu, and apply updates in Discover. Sign out and back in for new desktop artwork and animations. Kubuntu supplies the OS and security updates; the [updates branch](https://github.com/jimothy-tech/MeadowOS/tree/updates) supplies `meadowos-desktop`. No GitHub login is required. The offline preview is separate.

To check manually, use `sudo apt update` and `apt policy meadowos-desktop`. To upgrade just this package, use `sudo apt install --only-upgrade meadowos-desktop`. It updates shared artwork, Plasma components, the greeter and Pixel Drift. It does not replace home directories, personal layout settings or the underlying distribution. Changes to `main` alone do not install anything.

The archive public key in `tools/meadowos-archive.asc` has fingerprint `E35E 28DC 0E77 1733 E481 2043 6AB5 588C B8DC D4C2`. APT restricts trust to the configured source using `Signed-By`. See [Publishing updates](UPDATES.md).

## Prepare a laptop image

After building the VM and checking out the signed `updates` branch as described in [UPDATES.md](UPDATES.md), run the following on a Manjaro desktop with `mkpasswd`, Zenity and GnuPG installed. The example capacity is in bytes; use the exact capacity of the destination with 512-byte logical sectors.

```sh
python3 tools/laptop.py 250059350016 --trial
python3 tools/test_laptop.py --trial
```

Run both commands without `--trial` for a private image. Enter a password twice locally for the `meadow` administrator. This sets up APT, enables screen locking defaults, expands ext4, adds 4 GiB of swap and installs signed x86-64 UEFI fallback boot files. The timezone defaults to America/New_York. The boot test uses a disposable SATA VM with fresh UEFI variables and stops at the login screen.

`work/laptop.qcow2` is an **unencrypted overlay** dependent on the original preview disk. Keep it private. These tools do not open a physical drive. The trial image has a random, discarded login and is only for boot testing.

## Local preview image

`output/MeadowOS-0.6-amd64.qcow2` is an installed, UEFI-bootable x86-64 virtual disk based on Kubuntu 26.04.1 LTS. It contains Plasma 6.6.6, the Meadow SDDM greeter and look-and-feel package, a seasonal wallpaper, a pixel mailbox panel widget, Thunderbird and Firefox. The Ubuntu identity and package sources are retained for compatibility. This is a development image, not a physical-disk installer.

## Open a fresh preview from Manjaro

```sh
python3 ~/Storage/MeadowOS/tools/preview.py
```

You can also right-click `Preview MeadowOS.sh` and choose **Run as a Program** in Files. At the bunny login screen, type **meadow** and press Enter. The `meadow` account and its public password are for the disposable preview only.

The launcher uses KVM, 4 vCPUs, 4 GiB of RAM, VirGL graphics and private OVMF variables. It presents a temporary copy-on-write disk with no host drives or network. Close the QEMU window to discard changes. The preview user has no administrator or email credentials. If the window cannot initialize OpenGL, use `python3 ~/Storage/MeadowOS/tools/preview.py --software`.

## Theme and motion

- **Meadow** uses sage title bars, light green panels, pine lettering and cream reading surfaces. The scenery uses softer meadow greens, evergreens in autumn and winter, and deep blue-green moonlight. See `output/Screenshots-0.6/` for captures from the installed desktop.
- The Plasma UI, GTK defaults and login screen use **Pixeloid Sans**, with **Pixeloid Mono** for fixed-width text. Application-specific content may choose its own fonts.
- **PixelTux** uses artwork from [DeltaPixel](https://github.com/MrDeltaMan/DeltaPixel-Theme/tree/18c486a600893fced4b06b8267d462e53600b1e1), with Pixora, Tux on Pixels and Pixelitos artwork grouped under one index and KDE launcher aliases. The sunflower, bunny and notification envelope are original Meadow sprites. Icons missing from the pixel themes fall back to Breeze.
- **Pixelate [Burn-My-Windows]** is the upstream [v49 KWin 6 effect](https://github.com/Schneegans/Burn-My-Windows/releases/tag/v49). Open and close a regular window like Dolphin to try it. The upstream effect excludes menus and tooltips. Use **System Settings → Desktop Effects** to adjust Pixelate.
- **Meadow Pixel Drift** is a separate KWin effect for moving windows. Grab either end of a title bar, or hold Meta and drag inside a window. Even gentle drags leave a trail. Sweep in an S shape and the tail follows the bends you made. Stop moving and the window reassembles in about 320 ms at the default animation speed, even with the button held. Move again to resume from the same grip. Resizing does not trigger the effect. Disable it independently in **Desktop Effects**. Use the default accelerated launcher for shader effects.
- New app launch feedback stays on the taskbar. The bouncing launch icon beside the pointer is disabled in `klaunchrc`.
- The wallpaper has its own **12 fps** default. It can be lowered to 8 or 4 fps, or switched off in wallpaper settings. This does not limit Plasma window animation rates.

`output/Screenshots-0.5/Pixel-Flock.webp` shows fast sweeps followed by gentle drags in the accelerated VM. The effect in `tools/drift/` samples the last 224 ms of window movement at 28 ms intervals. Eight groups of 8-pixel source tiles follow those positions, with more groups lingering toward the tail. The shader uses a shared path rather than a CPU simulation for each fragment. Only the rendered surface expands to accommodate the trail; the window and its input region keep their original dimensions.

`output/Screenshots-0.2/` includes the login and launcher, a recording of a real window closing (`Pixelate.webp`), and `gl-driver.png` showing the guest renderer and loaded KWin effect on the build host. In the accelerated preview, `glxinfo -B` should report `virgl`, not `llvmpipe`. To query KWin, run `qdbus6 org.kde.KWin /Effects org.kde.kwin.Effects.loadedEffects | grep pixel` in the guest.

The mailbox uses Plasma notification history. In a network-enabled persistent installation, add the email account to Thunderbird and leave it running with new-mail desktop alerts enabled. Reading a notification is separate from marking an email read. The wallpaper shows the unread flag; the panel envelope opens the mailbox. Harvesting is purely visual.

`MeadowOS-Seasons.html` is the separate browser mockup. Its mailbox contains examples and its field runs faster. The wallpaper uses the local calendar and clock and a five-minute garden cycle by default. The farmer appears for the last 26 seconds. Wallpaper settings also offer a daily cycle, always-ripe garden, still mode and a southern hemisphere calendar.

## Rebuild from the local cache

From this directory, on the build host. The theme archives in `cache/` are pinned and verified by `tools/upstream.py`. To restore missing theme archives with a network connection, run `python3 tools/upstream.py` once before the offline build.

```sh
(cd desktop && python3 build.py)
node tools/preview-check.mjs
node tools/test-drift.mjs
python3 tools/image.py base
python3 tools/image.py customize
python3 tools/preview.py --capture
```

`base` is only necessary when changing the underlying system. It checks the signed SHA256SUMS and ISO before running a networkless builder. The initramfs hook mounts the verified ISO and writes the OS to a new private virtual disk. `customize` uses a temporary overlay, stages the files from `desktop/` and `tools/`, then flattens and checks the standalone output. The two successful build stages replace their previous artifacts. The scripts `premount.sh`, `base.sh` and `customize.sh` are guest payloads; use only the Python entry points on the host.

For reproducible screenshots `--capture` uses a software framebuffer, sets a spring date only in the temporary guest, signs in through SDDM, and sends a local test notification. Normal preview windows use the current date and wait at login. The guest timezone defaults to UTC.

Build inputs: `cache/kubuntu-26.04.1-desktop-amd64.iso`, `SHA256SUMS`, `SHA256SUMS.gpg` from https://cdimage.ubuntu.com/kubuntu/releases/26.04/release/ and Ubuntu CD Image signing key `8439 38DF 228D 22F7 B374 2BC0 D94A A3F0 EFE2 1092`. Host tools include Python, NumPy, Pillow, Chromium, Node, GnuPG, bsdtar, cpio, QEMU/KVM and edk2. The image builder makes no network requests.
