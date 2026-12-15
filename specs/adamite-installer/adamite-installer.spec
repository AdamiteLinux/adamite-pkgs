Name:           adamite-installer
Version:        0.1.0
Release:        1%{?dist}
Summary:        Touch- and controller-friendly installer for Adamite

# The installer: AGPL-3.0-only
# The Rust libraries built into it: the rest, also listed in LICENSE.dependencies
License:        AGPL-3.0-only AND MIT AND (Apache-2.0 OR MIT) AND (Unlicense OR MIT)
URL:            https://github.com/lutvzn/adamite-installer
Source0:        %{url}/archive/v%{version}/%{name}-%{version}.tar.gz
# The Rust libraries named in Cargo.lock, so the build needs no network and the source RPM is complete.
# README.md says how to make it.
Source1:        %{url}/releases/download/v%{version}/%{name}-%{version}-vendor.tar.gz

BuildRequires:  cargo-rpm-macros
BuildRequires:  pkgconfig(gtk4) >= 4.16
BuildRequires:  pkgconfig(libadwaita-1) >= 1.6

# What it runs: bootc installs, the rest checks the disk and the PC and keeps it awake.
Requires:       bootc
Requires:       mokutil
Requires:       systemd
Requires:       tzdata
Requires:       util-linux
Requires:       xkeyboard-config

%description
A graphical installer for Adamite that works with touch, a game controller or a
keyboard alone. It asks for a disk, a user, a keyboard layout and a time zone,
then installs the Adamite image on the ISO with bootc. It runs as root, on the
ISO's live system.

%prep
%autosetup -p1 -a1
%cargo_prep -v vendor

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
