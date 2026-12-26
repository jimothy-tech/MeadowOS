#!/bin/bash
# Runs only in the disposable upgrade-test overlay, with no host or internet access.
set -euo pipefail
test "$(cat /sys/block/vda/serial)" = MEADOWBUILD
target=/run/target
mount /dev/vda2 "$target"
for name in dev proc sys; do mount --bind "/$name" "$target/$name"; done
mount -t tmpfs tmpfs "$target/run"
cp -r /run/meadow "$target/run/"
chroot "$target" /bin/bash -es <<'TEST'
set -euo pipefail
export LC_ALL=C DEBIAN_FRONTEND=noninteractive
cd /run/meadow
cp meadowos-archive.asc /usr/share/keyrings/
cp meadowos.pref /etc/apt/preferences.d/
sed 's|^URIs: .*|URIs: file:/run/meadow/feed/|' meadowos.sources >/etc/apt/sources.list.d/meadowos.sources
options=(-o Dir::Etc::sourcelist=/etc/apt/sources.list.d/meadowos.sources -o Dir::Etc::sourceparts=- -o Acquire::Languages=none)
sha256sum /home/meadow/.config/{kwinrc,kdeglobals} >/run/profile.sha256
dpkg -i old.deb
apt-get "${options[@]}" update --error-on=any
apt-cache "${options[@]}" policy meadowos-desktop
apt-get "${options[@]}" -y install --only-upgrade meadowos-desktop
version=$(awk '/^Version: / {print $2}' feed/Packages)
test "$version" != 0.0.0-1
test "$(dpkg-query -W -f='${Version}' meadowos-desktop)" = "$version"
test "$(cat /usr/share/meadowos/version)" = "$version"
sha256sum -c /run/profile.sha256
sed -i 's/^Label: MeadowOS$/Label: WrongLabel/' feed/InRelease
rm -f /var/lib/apt/lists/*_InRelease
if apt-get "${options[@]}" update --error-on=any >/run/bad-signature.log 2>&1; then
    echo "APT accepted a modified InRelease" >&2
    exit 1
fi
cat /run/bad-signature.log
grep -Ei 'signature|BADSIG|verification' /run/bad-signature.log
echo "Verified signed upgrade to $version and rejected altered metadata"
TEST
for name in run sys proc dev; do umount "$target/$name"; done
