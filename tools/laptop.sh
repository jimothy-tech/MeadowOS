#!/bin/bash
# Only runs inside the offline builder, with the preview as a read-only backing file.
set -euo pipefail
export LC_ALL=C DEBIAN_FRONTEND=noninteractive
test "$(cat /sys/block/vda/serial)" = MEADOWBUILD
test "$(blkid -s LABEL -o value /dev/vda2)" = MeadowOS
test "$(cat /sys/block/vdc/ro)" = 1
test "$(blockdev --getsize64 /dev/vdc)" = 512
test "$(blockdev --getsize64 /dev/vda)" -gt 51539607552

# Preserve both partition starts and filesystem UUIDs while growing the root.
sfdisk --relocate gpt-bak-std /dev/vda
printf ',+\n' | sfdisk -N 2 /dev/vda
udevadm settle
sfdisk --verify /dev/vda
e2fsck -pf /dev/vda2 || test "$?" = 1
resize2fs /dev/vda2
target=/run/target
mount /dev/vda2 "$target"
mount /dev/vda1 "$target/boot/efi"
for name in proc sys dev; do mount --bind "/$name" "$target/$name"; done
mount -t tmpfs tmpfs "$target/run"
cp -r /run/meadow "$target/run/"
chroot "$target" /bin/bash -es <<'SETUP'
set -euo pipefail
export HOME=/root PATH=/usr/sbin:/usr/bin:/sbin:/bin
cd /run/meadow
install -m644 meadowos-archive.asc /usr/share/keyrings/
install -m644 meadowos.sources /etc/apt/sources.list.d/
install -m644 meadowos.pref /etc/apt/preferences.d/
dpkg -i desktop.deb
test -z "$(dpkg --audit)"
rm -f /usr/share/sddm/themes/meadow/theme.conf
! grep -q 'Preview password' /usr/share/sddm/themes/meadow/Main.qml || exit 1
echo 'MeadowOS 0.6 · Kubuntu 26.04.1 LTS' >/etc/meadow-release
cat >/etc/apt/sources.list <<'SOURCES'
deb https://archive.ubuntu.com/ubuntu/ resolute main restricted universe multiverse
deb https://security.ubuntu.com/ubuntu/ resolute-security main restricted universe multiverse
deb https://archive.ubuntu.com/ubuntu/ resolute-updates main restricted universe multiverse
SOURCES
ln -sf /usr/share/zoneinfo/America/New_York /etc/localtime
echo America/New_York >/etc/timezone
for home in /etc/skel /home/meadow; do
    rm -f "$home/.config/kscreenlockerrc"
done
usermod -c Meadow -aG sudo,adm,plugdev,lpadmin meadow
passwd -l root
# Never put a password or its hash on a command line or the serial console.
tr -d '\000' </dev/vdc | chpasswd -e
tr -d '\000' </dev/vdc | cut -d: -f2 | cmp - <(getent shadow meadow | cut -d: -f2)
passwd -S meadow | grep '^meadow P '
id meadow
sudo -l -U meadow
rm -f /etc/shadow-
test -z "$(awk -F: '$2 == "" {print $1}' /etc/shadow)"
test -s /etc/netplan/01-network-manager-all.yaml
systemctl enable NetworkManager systemd-resolved apt-daily.timer apt-daily-upgrade.timer
ln -sfn ../run/systemd/resolve/stub-resolv.conf /etc/resolv.conf
install -m600 /dev/null /swapfile
fallocate -l 4G /swapfile
mkswap /swapfile
echo '/swapfile none swap sw 0 0' >>/etc/fstab
cd /
echo ahci >>/etc/initramfs-tools/modules
update-initramfs -u -k "$(uname -r)"
grub-install --target=x86_64-efi --efi-directory=/boot/efi --bootloader-id=ubuntu --no-nvram --uefi-secure-boot
update-grub
# A laptop with no existing Ubuntu firmware entry must boot from the fallback path.
esp=/boot/efi/EFI
mkdir -p "$esp/BOOT"
cp "$esp/ubuntu/shimx64.efi" "$esp/BOOT/BOOTX64.EFI"
cp "$esp/ubuntu/"{grubx64.efi,mmx64.efi,grub.cfg} "$esp/BOOT/"
cmp /usr/lib/grub/x86_64-efi-signed/grubx64.efi.signed "$esp/BOOT/grubx64.efi"
grep -F "$(blkid -s UUID -o value /dev/vda2)" "$esp/BOOT/grub.cfg"
grep -q 'root=UUID=' /boot/grub/grub.cfg
df -h / /boot/efi
SETUP
for name in run dev sys proc boot/efi; do umount "$target/$name"; done
