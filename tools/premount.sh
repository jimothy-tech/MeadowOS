#!/bin/sh
# Runs inside the disposable build VM, before Ubuntu tries to find a normal root.
case "$1" in prereqs) exit 0;; esac
grep -qw meadowbuild=1 /proc/cmdline || exit 0
exec >/dev/ttyS0 2>&1
finish() {
    sync
    echo b >/proc/sysrq-trigger
}
trap finish EXIT
set -ex
for driver in virtio_pci virtio_blk isofs squashfs ext4 vfat nls_cp437 nls_iso8859-1 loop; do
    modprobe "$driver" || true
done
udevadm settle
test "$(cat /sys/block/vda/serial)" = MEADOWBUILD
test "$(cat /sys/block/vdb/ro)" = 1
mkdir -p /media/iso /system
mount -t iso9660 -o ro /dev/vdb /media/iso
mount -t squashfs -o ro,loop /media/iso/casper/filesystem.squashfs /system
mount -t tmpfs tmpfs /system/run
mount -t tmpfs tmpfs /system/tmp
mkdir -p /system/run/iso /system/run/target
for name in proc dev sys; do mount -o bind "/$name" "/system/$name"; done
mount -o bind /media/iso /system/run/iso
cp -a /meadow /system/run/
chroot /system /bin/bash /run/meadow/build.sh
umount /system/run/target
echo MEADOW-STAGE-OK
