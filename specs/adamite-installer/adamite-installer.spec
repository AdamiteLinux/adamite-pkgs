Name:           adamite-installer
Version:        0.6.1
Release:        1%{?dist}
Summary:        Touch- and controller-friendly installer for Adamite

# The installer: AGPL-3.0-only
# The Rust libraries built into it: the rest, also listed in LICENSE.dependencies
License:        AGPL-3.0-only AND MIT AND (Apache-2.0 OR MIT) AND (Unlicense OR MIT)
URL:            https://github.com/AdamiteLinux/adamite-installer
Source0:        %{url}/archive/v%{version}/%{name}-%{version}.tar.gz
# The Rust libraries named in Cargo.lock, so the build needs no network and the source RPM is complete.
# README.md says how to make it.
Source1:        %{url}/releases/download/v%{version}/%{name}-%{version}-vendor.tar.gz

BuildRequires:  cargo-rpm-macros

# What it runs: bootc installs, the rest checks the disk and the PC and keeps it awake, changes
# partitions and filesystems, encrypts with the TPM, joins Wi-Fi, and adds firmware boot entries.
Requires:       bootc
Requires:       btrfs-progs
Requires:       cryptsetup
Requires:       dosfstools
Requires:       e2fsprogs
Requires:       efibootmgr
Requires:       mokutil
Requires:       NetworkManager
Requires:       ntfsprogs
Requires:       systemd
Requires:       systemd-udev
Requires:       tzdata
Requires:       util-linux
Requires:       xkeyboard-config

%description
A graphical installer for Adamite that works with touch, a game controller or a
keyboard alone. It joins Wi-Fi, asks for a disk, where on it to install (the
whole disk, next to Windows or another Linux, or partitioned by hand), whether
to encrypt it with the TPM, a user, a keyboard layout and a time zone, then
installs Adamite with bootc. It runs as root, on the ISO's live system.

%prep
%autosetup -p1 -a1
%cargo_prep -v vendor
# The vendor folder also has dependencies that aren't from crates.io. The tag and revision are the ones in Cargo.toml.
cat >> .cargo/config.toml <<'CONFIG'

[source.adamite-keyboard]
git = "https://github.com/AdamiteLinux/adamite-keyboard"
tag = "v0.1.0"
replace-with = "vendored-sources"

[source."git+https://github.com/anomalyco/rune?rev=6302c68f4489fc01457eb3be45df658712b8ad21"]
git = "https://github.com/anomalyco/rune"
rev = "6302c68f4489fc01457eb3be45df658712b8ad21"
replace-with = "vendored-sources"
CONFIG

%build
%cargo_build
%cargo_license_summary
%{cargo_license} > LICENSE.dependencies
%cargo_vendor_manifest

%install
install -Dpm755 -t %{buildroot}%{_bindir} target/rpm/%{name}
install -Dpm644 -t %{buildroot}%{_datadir}/%{name} data/ublue.der

%check
%cargo_test

%files
%license LICENSE LICENSE.dependencies cargo-vendor.txt
%{_bindir}/%{name}
%{_datadir}/%{name}/
