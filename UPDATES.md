# Publishing updates

`main` is the source branch. `updates` is an independent flat APT repository, checked out at `work/updates` on the build host. For a fresh checkout, clone that branch there with `git clone --branch updates --single-branch https://github.com/jimothy-tech/MeadowOS.git work/updates`. Keep the existing packages and `by-hash/` files for clients with cached indexes.

Use the build prerequisites in the README, `dpkg-deb`, the verified Kubuntu cache and a built preview. Only the signing machine needs the archive secret key. GnuPG uses `~/.local/share/meadowos/signing` outside this tree. Keep an encrypted offline backup of that directory. Never commit it or include it in an image.

After committing the source changes, choose a **higher, unused version**. For example:

```sh
git -C work/updates pull --ff-only
python3 tools/release.py 0.6.1-1
python3 tools/test_updates.py
git -C work/updates status --short
git -C work/updates add InRelease Packages Packages.gz by-hash meadowos-desktop_0.6.1-1_all.deb
git -C work/updates commit -m "Release Meadow desktop 0.6.1-1"
git push origin main
git -C work/updates push origin updates
python3 tools/test_updates.py --remote
```

The test installs a lower test version in a disposable VM, upgrades via APT, checks two personal configuration files, and verifies rejection of an altered signature. `--remote` first compares the public HTTPS files with the staged files. GitHub caches may briefly serve an older index. Never disable signature checks to resolve a cache mismatch.

To undo a release, rebuild the last good source with a higher version. Keep the package name and archive key stable. The package file list is explicit in `tools/release.py`; updating a VM build script or a third-party download alone does not update existing machines.
