Name:           adamite-keyboard
Version:        0.1.0
Release:        1%{?dist}
Summary:        On-screen keyboard for touch and game controllers

# The keyboard: AGPL-3.0-only
# The Rust libraries built into it: the rest, also listed in LICENSE.dependencies
License:        AGPL-3.0-only AND MIT AND (Apache-2.0 OR MIT) AND (Unlicense OR MIT)
URL:            https://github.com/AdamiteLinux/adamite-keyboard
Source0:        %{url}/archive/v%{version}/%{name}-%{version}.tar.gz
# The Rust libraries named in Cargo.lock, so the build needs no network and the source RPM is complete.
# README.md says how to make it.
Source1:        %{url}/releases/download/v%{version}/%{name}-%{version}-vendor.tar.gz

BuildRequires:  cargo-rpm-macros
BuildRequires:  desktop-file-utils
BuildRequires:  pkgconfig(gtk4) >= 4.16
BuildRequires:  pkgconfig(gtk4-layer-shell-0)

%description
The touch keyboard of Adamite's login window and installer, for niri, Hyprland
and other desktops with layer-shell. It also works with a game controller.
Running adamite-keyboard opens it, and running it again closes it.

%prep
%autosetup -p1 -a1
%cargo_prep -v vendor

%build
%cargo_build -f app
%{cargo_license_summary -f app}
%{cargo_license -f app} > LICENSE.dependencies
%cargo_vendor_manifest

%install
install -Dpm755 -t %{buildroot}%{_bindir} target/rpm/%{name}
install -Dpm644 -t %{buildroot}%{_datadir}/applications data/org.adamite.Keyboard.desktop

%check
%cargo_test -f app
desktop-file-validate %{buildroot}%{_datadir}/applications/org.adamite.Keyboard.desktop

%files
%license LICENSE LICENSE.dependencies cargo-vendor.txt
%doc README.md
%{_bindir}/%{name}
%{_datadir}/applications/org.adamite.Keyboard.desktop
