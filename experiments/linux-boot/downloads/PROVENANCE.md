# Stage 4 downloads and verification record

Date: 2026-11-30. These records concern the exact files used for Stage 4.

## Docker Desktop

- Official release notes: Docker Desktop **4.101.0**, build **247714**, released 2026-11-30.
- Downloaded pinned Apple-silicon artifact from the URL linked by Docker's release notes: `https://desktop.docker.com/mac/main/arm64/247714/Docker.dmg`.
- Local audit copy: `/private/var/folders/9b/zvmyvhpx4qn2l5679mdc8xlr0000gn/T/opencode/Docker-4.101.0-arm64.dmg`.
- Size: **565,000,372 bytes**.
- SHA-256: `cb72602897311a808d84b76f83bfba9c77ac306fd9d17af3b39ab687f3c2dce0`.
- No publisher-published Docker.dmg SHA-256 sidecar was cross-checked; the local hash is recorded for identity/audit.
- `hdiutil verify`: **VALID**.
- Mounted app `codesign --verify --deep --strict`: **valid on disk**.
- `spctl --assess --type execute`: **accepted**, source `Notarized Developer ID`.
- Signer: `Developer ID Application: Docker Inc`, Team ID `9BNSXJN65R`; app bundle is arm64.
- Installed `/Applications/Docker.app`; installed bundle reports version 4.101.0, build 247714. Post-copy `codesign` and `spctl` checks passed.
- Docker's first visible screen was an optional sign-in welcome page. The sign-in was skipped. No license acceptance, system permission, or password prompt appeared; no license was accepted and no password was entered.
- Docker CLI is at `$HOME/.docker/bin/docker`; it was not in the existing OpenCode shell `PATH`, which was not edited. Engine is 29.10.1; Buildx 0.39.0; BuildKit 0.35.1; active context is `desktop-linux`.
- Docker reports Linux/aarch64, 12 CPUs, 8,319,172,608 bytes RAM. UI disk cap is 452.08 GB (~1 GB used); host had about 64 GiB free after setup. Docker resource settings were not changed. The `desktop-linux` builder runs; separate `default` builder reports a missing `/var/run/docker.sock`.
- Initial shell invocation `docker version` failed because the installed CLI directory was not in PATH; `docker pull` initially failed to find `docker-credential-desktop` for the same reason. Prefixing PATH with `$HOME/.docker/bin` fixed both without editing shell configuration. `docker buildx ls` still reports the separate default builder error; the explicit `desktop-linux` builder worked for the tools-image build.

Verification commands:

```sh
shasum -a 256 Docker-4.101.0-arm64.dmg
hdiutil verify Docker-4.101.0-arm64.dmg
codesign --verify --deep --strict --verbose=2 /Volumes/Docker/Docker.app
spctl --assess --type execute --verbose=4 /Volumes/Docker/Docker.app
```

## Buildroot 2026.08.2

- Official stable release page: `https://buildroot.org/download.html`; release announcement: `https://lists.buildroot.org/pipermail/buildroot/2026-November/816853.html`.
- Archive: `https://buildroot.org/downloads/buildroot-2026.08.2.tar.xz`.
- Archive size: **6,149,976 bytes**.
- Archive SHA-256: `bc9497c8e3a734c277e541e2f7fcf9a6275dc92f75bd2f753b05981c54be8705`.
- Official `.sign` file: `https://buildroot.org/downloads/buildroot-2026.08.2.tar.xz.sign`.
- Signature-file size: **1,252 bytes**.
- Signature-file SHA-256: `d0ddeafae8be8496175301121f0d32d7b1f4dbf4df40aa6d45bc90ef7d44d56b`.
- The `.sign` file is a **clear-signed checksum manifest**, not a detached signature. The signed SHA-256 line matches the local archive SHA-256.
- An initial `gpg --verify manifest.sign archive.tar.xz` attempt failed because the file is a clear-signed message, not a detached signature. The correct operation was verifying/decrypting the `.sign` file itself, then comparing its signed SHA-256 to the archive.
- GnuPG 2.4.7 in the isolated Debian container reports **Good signature** after importing key fingerprint `18C7 DF28 19C1 733D 822D 599E A500 D6EE 9CB0 E540` from `keyserver.ubuntu.com`. The key UID is `Arnout Vandecappelle <arnout@rnout.be>`, matching the author/email on the official Buildroot release announcement.
- **Trust caveat:** GnuPG marks the key `[unknown]` and warns it is not certified with a trusted signature. The official GitLab tag page is also marked “Unverified”; an independently published official fingerprint pin was not found. Therefore the cryptographic signature check passed and the signed digest matches, but a full independent signer trust chain is **not established**. Do not report this as fully trust-chain-verified.
- A WKD lookup for the signer email failed with `Unknown host`; the key was imported from `keyserver.ubuntu.com`. The official Buildroot mailing-list release announcement has the same author/email, but it does not independently publish the full fingerprint.
- Archive member-path inspection covered 20,191 entries; no absolute or `..` path entries were found. It was extracted to `buildroot-2026.08.2/`. Later, Buildroot's Kconfig/Makefile targets for defconfig, `olddefconfig`, `list-defconfigs` and `show-info` were run; no package recipe, compiler build, or Linux image build was run.
- Copies of the archive and `.sign` are in this `downloads/` directory. The downloaded Docker DMG remains in the temporary path above.

## Build environment container

- Base image: official Docker `debian:13-slim`, pulled as `linux/arm64`, digest `sha256:8aa5a7bf5a1955bddbe7d74fcdd0b91ab30e74362a8b73af672b0481b35b44a0`.
- Docker reports base image size **139,714,293 bytes**; the apt transaction fetched **110 MB** of package archives.
- Built tools image: `meilis/buildroot-tools:2026.08.2`, Linux/arm64, image ID/digest `sha256:3766de2a17bc4efaf004f039c169c111f79361104212e68ba2632023c3c723a7`, reported image size **736,632,333 bytes**.
- Installed inside the container: Debian GCC/G++ 14.2.0, GNU Make 4.4.1, binutils 2.44, Git 2.47.3, Python 3.13.5, GnuPG 2.4.7, Wget 1.25.0, rsync 3.5.0, cpio 2.15, Flex, and Buildroot host dependencies.
- No extra tool was installed on the macOS host. The Docker tools image was built and its Buildroot dependencies are installed inside that image. No Buildroot package-source archive was downloaded; no kernel/rootfs was built.
- Exact verification sequence in the Linux container: import the listed fingerprint with GnuPG, `gpg --decrypt --output manifest.txt buildroot-2026.08.2.tar.xz.sign`, then compare the signed `SHA256:` line against `sha256sum buildroot-2026.08.2.tar.xz`. The clear-signed manifest itself returned `Good signature`; GPG's `[unknown]` identity warning remains.
