# adamite-pkgs

RPMs for software that isn't in the Fedora repos, built from pinned upstream
sources on GitHub Actions and published as a signed dnf repository on GitHub
Pages. It exists so [Ruizite](https://github.com/lutvzn/ruizite) doesn't depend
on other people's COPRs.

| Package | Version | Notes |
|---|---|---|
| `hyprland` | 0.57.2 | No UWSM session or default wallpapers (saves 48 MB) |
| `hyprpm` | 0.57.2 | Plugin manager without a compiler or headers; no header download |
| `adamite-hyprland-plugin-sdk` | 0.57.2 | Headers, `hyprland.pc` and toolchain from the same build as `hyprland`, for building plugins (usually in a Fedora Space) |
| `aquamarine` | 0.16.0 | |
| `hyprcursor` | 0.1.14 | |
| `hyprgraphics` | 0.7.0 | |
| `hyprlang` | 0.6.8 | |
| `hyprutils` | 0.14.4 | Newer than Fedora's 0.7.1 and replaces it |
| `hyprwire` | 0.3.1 | |
| `xdg-desktop-portal-hyprland` | 1.5.0 | Screen sharing, screenshots and global shortcuts under Hyprland |
| `hyprtoolkit` | 0.7.0 | GUI toolkit for the screen share picker and hyprland-guiutils |
| `hyprland-guiutils` | 0.2.2 | Dialogs, run prompt and welcome screen Hyprland calls |
| `hypridle` | 0.1.8 | Idle daemon |
| `hyprlock` | 0.9.7 | Screen locker. Checks passwords through PAM's `login` stack |
| `hyprpaper` | 0.8.5 | Wallpaper utility |
| `hyprpicker` | 0.4.8 | Color picker |
| `hyprsunset` | 0.4.0 | Blue-light filter |
| `hyprpolkitagent` | 0.2.0 | Polkit agent. Its user service is off until you enable it |
| `hyprpwcenter` | 0.1.2 | PipeWire control center |
| `hyprshutdown` | 0.1.2 | Closes apps gracefully before exiting Hyprland. Bundles glaze 6.1.0 |
| `hyprsysteminfo` | 0.2.0 | System info window. Bundles glaze 6.1.0 |
| `hyprlauncher` | 0.1.7 | App launcher and picker |
| `hyprland-qt-support` | 0.1.0 | QML style for Hyprland's Qt apps |
| `hyprqt6engine` | 0.1.0 | Qt 6 platform theme, replaces qt6ct. Tied to the exact Qt version it was built with |
| `adamite-greeter` | 0.3.0 | Touch-friendly login window for greetd, and the same window as a lock screen (`adamite-lock`). Its Rust libraries come in a second source, so it builds offline |
| `adamite-installer` | 0.6.1 | Rune-based installer for Adamite that works with touch or a controller alone, for the ISO's live system. Its Rust libraries come in a second source, so it builds offline |
| `adamite-keyboard` | 0.2.0 | On-screen keyboard for touch and game controllers, for niri, Hyprland, Sway and labwc. Written in Blood, in the `adamite-tools` repo, and built like `adamite-toolkit` |
| `adamite-gamepad` | 0.1.0 | Drives niri and Hyprland with a game controller, as a user service in Adamite's image. Written in Blood, in the `adamite-tools` repo |
| `adamite-unlock` | 0.1.2 | Asks for the disk password at startup with touch, a mouse, a game controller or a keyboard, from the initramfs. Written in Blood, in the `adamite-tools` repo |
| `adamite-toolkit` | 0.5.0 | The `adamite` command: checks and sets up Adamite features (installs Bazaar from Flathub, sets up Hyprland plugins built in a Fedora Space). Written in Blood: built with upstream's prebuilt Blood compiler and `wgpu-native`, as Fedora has neither |
| `adamite-toolkit-gui` | 0.5.0 | `adamite-gui`, a settings window over `adamite`: apps, games, password and fingerprints, and Hyprland plugins |
| `ffmpeg-full` | 9.1 | `ffmpeg` and `ffprobe` with x264 and x265 (8/10/12-bit) linked in, plus VA-API, NVENC/NVDEC and Vulkan. Its libraries live in a private `/usr/lib64/ffmpeg-full` that only these two programs load, so they don't clash with Fedora's `libav*-free`. Conflicts with `ffmpeg-free` |
| `steamos-manager` | 26.4.1 | Valve's SteamOS Manager, from its GitHub mirror: TDP, GPU clocks and performance profiles in Steam's quick menu. Device profiles include the ROG Ally and Legion Go. The daemon is in `/usr/libexec`, so SELinux runs it unconfined like other services. Its Rust libraries come in a second source, attached to this repo's release of the same name |
| `vpower` | 1.6.5 | Valve's battery figures for Steam's interface, from its GitHub mirror. Its Rust libraries come in a second source, attached to this repo's release of the same name |
| `oplusplus` | 0.7.1 | O++, the Lua 5.5 interpreter with a JIT compiler that Adamite runs its Lua configuration with. Upstream's prebuilt release archive, checked by SHA-256, so Blood isn't needed here. `oplusplus-devel` has the C headers and `libopp.so` |
| `hhd` | 4.1.12 | Handheld Daemon: makes a handheld's built-in controls one controller Steam knows, and can manage TDP and fans. Upstream's spec |
| `hyprland-protocols-devel` | 0.8.0 | Build-only |
| `hyprwayland-scanner-devel` | 0.4.6 | Build-only. Fedora's 0.4.2 generates code GCC 16 rejects |

Built for the Fedora release Anatase uses (currently 45), x86_64.

## Trust

- **Sources**: every source tarball has a SHA-256 in `specs/<package>/sources`.
  `build.sh` refuses to build a source without one, so a version only changes
  through a reviewed commit.
- **Build**: a clean `fedora:45` container on GitHub Actions, with actions
  pinned to commit SHAs. Build dependencies come only from Fedora and from this
  repo's own signed packages. Only the publish job, which builds nothing, gets
  the signing key.
- **Source RPMs**: every package's source RPM, built from those checked
  sources, is published and signed next to the binaries, under
  `fedora/<release>/source/`. `ffmpeg-full` is GPL, so its sources must be
  available. To get one:
  `dnf download --source --repofrompath='lutvzn-source,https://pkgs.adamite.org/fedora/$releasever/source/' --repo lutvzn-source ffmpeg-full`
- **Signing**: RPMs, source RPMs and `repomd.xml` are signed with the key in
  [`RPM-GPG-KEY-lutvzn-packages`](./RPM-GPG-KEY-lutvzn-packages):

  ```
  A7CC 0893 6B30 B427 873E  2B2D 15DF 8D57 EA7D 3A64
  ```

  The private key only exists as the `GPG_PRIVATE_KEY` Actions secret. If it's
  ever lost or leaked, generate a new one, replace the public key and
  fingerprint here and in the workflow, and update the pinned key in Ruizite.

## Using the repository

In a Containerfile, pin the key from this repo and limit the repo to the
packages you need:

```dockerfile
RUN --mount=type=bind,source=keys/lutvzn-packages.gpg,target=/tmp/lutvzn-packages.gpg \
    dnf -y install --setopt=install_weak_deps=False \
        --repofrompath='lutvzn,https://pkgs.adamite.org/fedora/$releasever/$basearch/' \
        --setopt=lutvzn.gpgcheck=1 \
        --setopt=lutvzn.repo_gpgcheck=1 \
        --setopt=lutvzn.gpgkey=file:///tmp/lutvzn-packages.gpg \
        --setopt=lutvzn.includepkgs='hyprland,aquamarine,hyprcursor,hyprgraphics,hyprlang,hyprutils,hyprwire,hyprtoolkit,xdg-desktop-portal-hyprland,hyprland-guiutils' \
        hyprland xdg-desktop-portal-hyprland hyprland-guiutils
```

On a regular Fedora system:

```bash
sudo curl -o /etc/yum.repos.d/lutvzn-packages.repo https://pkgs.adamite.org/lutvzn-packages.repo
```

## Adding or updating a package

1. Add or edit `specs/<name>/<name>.spec`.
2. Put the SHA-256 of every source in `specs/<name>/sources`
   (`sha256sum <file> > sources`).
3. Open a PR against `master`. Merging it triggers the signed Pages deployment.

`plan.py` reads the published repo's signed index and builds only the packages
whose exact name-version-release isn't there yet. The rest are published again
as they are. It finds the build order from the specs' `BuildRequires` and
`Requires`, and packages that don't need each other build in separate jobs. If a
job fails, use **Re-run failed jobs**, which keeps what the others built. So:

- When you change a spec or its `sources` without changing `Version`, bump
  `Release`. The plan fails if you forget.
- When a library's soname changes, also bump `Release` on everything that
  builds against it, so they get rebuilt against the new one. This includes
  Fedora's libraries: if Fedora moves, say, libvpx or SVT-AV1 to a new soname,
  installing `ffmpeg-full` fails until its `Release` is bumped.
- `hyprqt6engine` uses Qt's private API and requires the exact Qt version it
  was built with. Bump its `Release` whenever Fedora updates Qt.

For a new `adamite-greeter` or `adamite-installer` version, change its version in `Cargo.toml` and tag it `v<version>`. Make the
second source from that commit, and attach it to the GitHub release:

```bash
cargo vendor --locked vendor
tar --sort=name --mtime=@0 --owner=0 --group=0 --numeric-owner --mode=u=rwX,go=rX -c vendor |
    gzip -n9 > <package>-<version>-vendor.tar.gz
```

For a new `adamite-toolkit` version, change its version in `package.blood` and tag it `v<version>`; it has no vendor
tarball. To move to a newer Blood, change `blood_version` in the spec and the tag in the toolkit's
`tools/build-gui.sh` together.

For a new `adamite-keyboard` version, change its version in `keyboard/blood/package.blood` in `adamite-tools` and tag it
`keyboard-v<version>`. Its Blood version is also in `keyboard/blood/tools/build.sh`.
`adamite-gamepad` works the same, with `gamepad/package.blood` and `gamepad-v<version>`.
So does `adamite-unlock`, with `unlock/package.blood` and `unlock-v<version>`. It also builds in the keyboard's code.

The greeter and the installer use the older Rust keyboard from the `adamite-keyboard` repo as a library, named by its tag in their `Cargo.toml`. When that
tag changes, change it in `%prep` of their specs too, or the build looks for it on the network and fails.
The installer also uses Rune from a Git revision named in its `Cargo.toml`; keep that revision in `%prep` too.

The **Check upstream releases** workflow runs daily and can also run on demand.
It proposes stable updates in separate PRs for FFmpeg and the Hyprland stack.
It updates the spec and primary source checksum together, leaves any bundled
dependency pins unchanged, and bumps `Release` for transitive dependents in the
repo so they rebuild. An open update PR is left untouched until it is merged or
closed.

In **Settings → Actions → General**, enable **Allow GitHub Actions to create
and approve pull requests** to let the workflow open PRs. The bot does not
approve or merge them. On each bot PR, choose **Approve workflows to run** to
start the unsigned build. Review the upstream release and source changes before
merging; a downloaded checksum pins the proposed bytes, not their provenance.

To build locally without publishing, either everything that isn't published yet
or only the packages you name:

```bash
podman run --rm -v "$PWD:/src:Z" -w /src registry.fedoraproject.org/fedora:45 ./build.sh [package...]
```

When Anatase moves to a new Fedora release, change the containers and
`REPO_URL` in `.github/workflows/build.yml` and run the workflow again.
