#!/bin/bash
# This entire script runs in QEMU. Accept only a new 48 GiB build disk.
set -euo pipefail
test "$(cat /sys/block/vda/serial)" = MEADOWBUILD
test "$(blockdev --getsize64 /dev/vda)" = 51539607552
test -z "$(wipefs --noheadings /dev/vda)"
export LC_ALL=C DEBIAN_FRONTEND=noninteractive
target=/run/target
sfdisk /dev/vda <<'TABLE'
label: gpt
size=768MiB,type=U
type=L
TABLE
udevadm settle || true
mkfs.fat -F32 -n MEADOWEFI /dev/vda1
mkfs.ext4 -q -L MeadowOS /dev/vda2
mount /dev/vda2 "$target"
unsquashfs -no-progress -processors 4 -f -d "$target" /run/iso/casper/filesystem.squashfs
mkdir -p "$target/boot/efi"
mount /dev/vda1 "$target/boot/efi"
for name in proc dev sys; do mount --bind "/$name" "$target/$name"; done
mount -t tmpfs tmpfs "$target/run"
cat >"$target/etc/fstab" <<FSTAB
UUID=$(blkid -s UUID -o value /dev/vda2) / ext4 defaults,errors=remount-ro 0 1
UUID=$(blkid -s UUID -o value /dev/vda1) /boot/efi vfat umask=0077 0 2
FSTAB
cp /run/iso/casper/vmlinuz "$target/boot/vmlinuz-$(uname -r)"
chroot "$target" /bin/bash -es <<'SETUP'
export HOME=/root PATH=/usr/sbin:/usr/bin:/sbin:/bin
echo meadowos >/etc/hostname
rm -f /etc/apt/sources.list.d/cdrom.sources
printf '127.0.0.1 localhost\n127.0.1.1 meadowos\n::1 localhost ip6-localhost ip6-loopback\n' >/etc/hosts
printf '#!/bin/sh\nexit 101\n' >/usr/sbin/policy-rc.d
chmod +x /usr/sbin/policy-rc.d
apt-get -y --no-download purge casper kubuntu-installer-prompt calamares calamares-data \
    calamares-settings-kubuntu calamares-settings-ubuntu-common calamares-settings-ubuntu-common-data
rm -f /usr/sbin/policy-rc.d
dpkg --audit
ls -la /etc/apt/sources.list.d /boot /usr/share/wayland-sessions /etc/skel /etc/sddm.conf.d || true
cat /etc/apt/sources.list.d/ubuntu.sources || true
mkdir -p /etc/default/grub.d /etc/sddm.conf.d
cat >/etc/default/grub.d/meadow.cfg <<'GRUB'
GRUB_DISTRIBUTOR=MeadowOS
GRUB_TIMEOUT=1
GRUB_DISABLE_OS_PROBER=true
GRUB_CMDLINE_LINUX_DEFAULT="quiet splash"
GRUB
echo RESUME=none >/etc/initramfs-tools/conf.d/resume
update-initramfs -c -k "$(uname -r)"
grub-install --target=x86_64-efi --efi-directory=/boot/efi --removable --no-nvram --no-uefi-secure-boot
update-grub
test -s /boot/efi/EFI/BOOT/BOOTX64.EFI
test -s "/boot/initrd.img-$(uname -r)"
grep -q 'root=UUID=' /boot/grub/grub.cfg
systemctl set-default graphical.target
systemctl enable sddm NetworkManager
truncate -s0 /etc/machine-id
rm -f /var/lib/dbus/machine-id /var/lib/systemd/random-seed
ln -s /etc/machine-id /var/lib/dbus/machine-id
SETUP
for name in boot/efi run sys dev proc; do umount "$target/$name"; done
