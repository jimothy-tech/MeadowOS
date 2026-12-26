#!/bin/bash
# Apply the theme only to the private write layer over the offline base.
set -euo pipefail
test "$(cat /sys/block/vda/serial)" = MEADOWBUILD
test "$(blkid -s LABEL -o value /dev/vda2)" = MeadowOS
target=/run/target
mount /dev/vda2 "$target"
cp -a /run/meadow/overlay/. "$target/"
mount --bind /dev "$target/dev"
mount --bind /proc "$target/proc"
chroot "$target" /bin/bash -es <<'SETUP'
export PATH=/usr/sbin:/usr/bin:/sbin:/bin HOME=/root LC_ALL=C
rm -f /etc/skel/Desktop/org.kfocus.web.howtos.desktop /etc/skel/Desktop/org.kubuntu.web.home.desktop
useradd -m -U -s /bin/bash -c 'Meadow Preview' meadow
# This is a public demonstration login, not the account for the eventual SSD.
printf '%s\n' 'meadow:meadow' | chpasswd
fc-cache -f /usr/local/share/fonts/meadow /usr/share/fonts/truetype/pixeloid
test "$(fc-match -f '%{family}' 'Pixeloid Sans')" = 'Pixeloid Sans'
test -s /usr/share/kwin/effects/kwin6_effect_pixelate/contents/shaders/pixelate.frag
test -s /usr/share/kwin/effects/meadow_pixel_drift/contents/shaders/drift_core.frag
test -s /usr/share/kwin/effects/meadow_pixel_drift/contents/code/main.js
grep -qx 'BusyCursor=false' /home/meadow/.config/klaunchrc
test -s /usr/share/icons/PixelTux/scalable/apps/firefox.svg
test -s /usr/share/sddm/themes/meadow/Main.qml
update-desktop-database /usr/share/applications
test -r /home/meadow/.config/kdeglobals
test -r /usr/share/plasma/wallpapers/org.meadowos.seasons/metadata.json
test -r /usr/share/plasma/plasmoids/org.meadowos.mailbox/contents/ui/main.qml
test -r /var/lib/snapd/seed/seed.yaml
grep -q thunderbird /var/lib/snapd/seed/seed.yaml
dpkg --audit
SETUP
umount "$target/proc" "$target/dev"
